from pathlib import Path
import time, json
import numpy as np
import onnxruntime as ort
ROOT=Path(__file__).resolve().parents[1]; M=ROOT/'model'

def main():
    x=np.loadtxt(M/'eval_input.txt',dtype=np.float32).reshape(32,256)
    ref=np.loadtxt(M/'eval_reference.txt',dtype=np.float32).reshape(32,64)
    reports=[]
    for name in ('quantization','dynamic_int8','static_qdq','static_qoperator'):
        p=M/(name+'.onnx'); opts=ort.SessionOptions(); opts.intra_op_num_threads=1
        opts.graph_optimization_level=ort.GraphOptimizationLevel.ORT_ENABLE_ALL
        t=time.perf_counter(); s=ort.InferenceSession(str(p),sess_options=opts,providers=['CPUExecutionProvider']); creation=(time.perf_counter()-t)*1000
        y=s.run(['Y'],{'X':x})[0]
        if y.shape!=ref.shape or y.dtype!=np.float32 or not np.isfinite(y).all(): raise RuntimeError('invalid output')
        err=y.astype(np.float64)-ref
        rmse=float(np.sqrt(np.mean(err**2))); nrmse=rmse/max(float(np.sqrt(np.mean(ref.astype(np.float64)**2))),1e-12)
        if name=='quantization': np.testing.assert_allclose(y,ref,atol=1e-5,rtol=1e-5)
        elif nrmse>0.10: raise RuntimeError(f'{name}: lab error budget exceeded: {nrmse}')
        np.savetxt(M/(name+'_python.txt'),y.reshape(-1),fmt='%.9g')
        for batch in (1,32):
            feed={'X':x[:batch]}
            for _ in range(20): s.run(['Y'],feed)
            ts=[]
            for _ in range(200):
                t=time.perf_counter(); s.run(['Y'],feed); ts.append((time.perf_counter()-t)*1000)
            row=dict(model=name,batch=batch,bytes=p.stat().st_size,session_ms=creation,rmse=rmse,nrmse=nrmse,max_abs=float(np.max(np.abs(err))),p50_ms=float(np.percentile(ts,50)),p95_ms=float(np.percentile(ts,95)),mean_ms=float(np.mean(ts)))
            reports.append(row); print(row)
    out=ROOT/'build'; out.mkdir(exist_ok=True); (out/'quantization_benchmark.json').write_text(json.dumps(reports,indent=2))
if __name__=='__main__': main()
