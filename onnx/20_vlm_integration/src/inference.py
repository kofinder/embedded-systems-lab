import numpy as np, onnxruntime as ort
from pipeline import ART,MODEL,scores
from time import perf_counter

def run():
    x=np.fromfile(ART/'image.f32',dtype='<f4').reshape(1,3,224,224)
    ids=np.fromfile(ART/'ids.i64',dtype='<i8').reshape(4,77); mask=np.fromfile(ART/'mask.i64',dtype='<i8').reshape(4,77)
    opts=ort.SessionOptions(); opts.intra_op_num_threads=1
    v,t=[ort.InferenceSession(str(MODEL/(n+'.onnx')),sess_options=opts,providers=['CPUExecutionProvider']) for n in ('vlm_integration','text_encoder')]
    start=perf_counter(); a=v.run(['embedding'],{'pixel_values':x})[0]; b=t.run(['embedding'],{'input_ids':ids,'attention_mask':mask})[0]; print('encoder time ms',(perf_counter()-start)*1000)
    c,p=scores(a,b,float((ART/'scale.txt').read_text()))
    for i in np.argsort(-p): print((ART/'prompts.txt').read_text().splitlines()[i],c[i],p[i])
    np.savetxt(ART/'python_image.txt',a); np.savetxt(ART/'python_text.txt',b); np.savetxt(ART/'python_scores.txt',np.stack([c,p],axis=1))
if __name__=='__main__': run()
