from pathlib import Path
import os
from time import perf_counter
import numpy as np
import onnxruntime as ort
from pipeline import *
ROOT=Path(__file__).resolve().parents[1]; ART=ROOT/'build'/'segmentation_artifacts'

def main():
    labels=(ART/'labels.txt').read_text().splitlines()
    if len(labels)!=CLASSES: raise ValueError('Wrong label count')
    options=ort.SessionOptions(); options.intra_op_num_threads=1
    session=ort.InferenceSession(str(ROOT/'model'/'image_segmentation.onnx'),sess_options=options,providers=['CPUExecutionProvider'])
    inp,outputs=ports(session)
    def run(path,tag,check):
        image=read_image(path); t=perf_counter(); x,g=preprocess(image); prep=(perf_counter()-t)*1000
        def infer(): return session.run(outputs,{inp:x})
        raw,proto=infer()
        if check:
            np.testing.assert_allclose(x,np.fromfile(ART/'reference_input.f32',dtype='<f4').reshape(INPUT_SHAPE),rtol=0,atol=1e-7)
            verify_raw(raw,np.fromfile(ART/'reference_raw.f32',dtype='<f4').reshape(OUTPUT_SHAPE),proto,np.fromfile(ART/'reference_proto.f32',dtype='<f4').reshape(PROTO_SHAPE))
            print('Sample input and raw PyTorch parity: PASSED')
        for _ in range(3): infer()
        times=[]
        for _ in range(10):
            t=perf_counter(); infer(); times.append((perf_counter()-t)*1000)
        t=perf_counter(); detections=decode(raw,g); post=(perf_counter()-t)*1000
        print(f'{path}: {len(detections)} detections; preprocess {prep:.2f} ms; inference P50/P95 {np.percentile(times,[50,95])}; decode/NMS {post:.2f} ms')
        for d in detections: print(labels[d.cls],f'{d.score:.3f}',d.box)
        t=perf_counter(); save_results(image,detections,raw,proto,g,labels,ART,tag)
        print(f'Mask reconstruction + overlay + disk output: {(perf_counter()-t)*1000:.2f} ms')
        proto.astype('<f4').tofile(ART/f'{tag}_proto.f32')
        raw.astype('<f4').tofile(ART/f'{tag}_raw.f32')
    run(ROOT/'data'/'sample.png','python_sample',True)
    if os.getenv('SEGMENTATION_IMAGE'): run(Path(os.environ['SEGMENTATION_IMAGE']).resolve(),'python_custom',False)

if __name__=='__main__': main()
