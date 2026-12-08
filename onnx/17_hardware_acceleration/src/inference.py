import os, time, json
from pathlib import Path
import numpy as np
from reference import sample, reference, BATCHES
from profile_report import providers
ROOT=Path(__file__).resolve().parents[1]
MODEL=ROOT/'model/hardware_acceleration.onnx'
OUT=ROOT/'build/acceleration_artifacts'

def check(y, expected):
    assert y.shape==expected.shape and y.dtype==np.float32
    np.testing.assert_allclose(y,expected,atol=1e-4,rtol=1e-4)

def bench(run,n):
    for _ in range(10): run()
    times=[]
    for _ in range(50):
        t=time.perf_counter(); run(); times.append((time.perf_counter()-t)*1000)
    return dict(p50_ms=float(np.median(times)),p95_ms=float(np.percentile(times,95)),samples_per_s=n*1000/float(np.mean(times)))

def main():
    import onnxruntime as ort
    OUT.mkdir(parents=True,exist_ok=True)
    mode=os.getenv('ACCEL_EP','cpu').lower()
    choices={'cpu':'CPUExecutionProvider','cuda':'CUDAExecutionProvider','tensorrt':'TensorrtExecutionProvider','openvino':'OpenVINOExecutionProvider'}
    if mode not in choices: raise ValueError('ACCEL_EP must be cpu, cuda, tensorrt or openvino')
    ep=choices[mode]; available=ort.get_available_providers(); print('Available:',available)
    chain=[ep]+(['CUDAExecutionProvider'] if mode=='tensorrt' else [])+(['CPUExecutionProvider'] if mode!='cpu' else [])
    if any(p not in available for p in chain): raise RuntimeError(f'Required providers unavailable: {chain}')
    device=int(os.getenv('ACCEL_DEVICE','0'))
    spec=[(p,{'device_id':str(device),'use_tf32':'0'}) if p=='CUDAExecutionProvider' else (p,{'device_id':str(device)}) if p=='TensorrtExecutionProvider' else p for p in chain]
    def session(profile=False):
        opts=ort.SessionOptions(); opts.intra_op_num_threads=1; opts.graph_optimization_level=ort.GraphOptimizationLevel.ORT_ENABLE_ALL
        if profile:
            opts.enable_profiling=True; opts.profile_file_prefix=str(OUT/f'python_{mode}_profile')
        s=ort.InferenceSession(str(MODEL),sess_options=opts,providers=spec); s.disable_fallback()
        if s.get_providers()[0]!=ep: raise RuntimeError('Requested provider failed initialization: '+str(s.get_providers()))
        return s
    t=time.perf_counter(); s=session(); print('Session creation ms:',(time.perf_counter()-t)*1000,'registered:',s.get_providers())
    report=[]
    for n in BATCHES:
        x=sample(n); expected=reference(x); run=lambda:s.run(['Y'],{'X':x})[0]
        check(run(),expected); row=dict(provider=ep,batch=n,method='host_run',**bench(run,n)); print(row); report.append(row)
        if mode=='cuda':
            dx=ort.OrtValue.ortvalue_from_numpy(x,'cuda',device)
            dy=ort.OrtValue.ortvalue_from_shape_and_type(expected.shape,np.float32,'cuda',device)
            binding=s.io_binding(); binding.bind_ortvalue_input('X',dx); binding.bind_ortvalue_output('Y',dy); binding.synchronize_inputs()
            def bound():
                s.run_with_iobinding(binding); binding.synchronize_outputs()
            bound(); check(dy.numpy(),expected)
            row=dict(provider=ep,batch=n,method='device_bound',**bench(bound,n)); print(row); report.append(row)
    prof=session(True); prof.run(['Y'],{'X':sample(32)}); path=prof.end_profiling(); counts=providers(path); print('Profile provider events:',dict(counts))
    if ep not in counts: raise RuntimeError('Requested provider execution not confirmed by profile: '+path)
    (OUT/f'python_{mode}.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__': main()
