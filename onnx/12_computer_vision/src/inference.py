import os
from pathlib import Path
from time import perf_counter
import numpy as np
import onnxruntime as ort
from pipeline import MODEL, SAMPLE, ART, SHAPE, preprocess, top5, annotate


def main():
    labels = (ART / 'labels.txt').read_text(encoding='utf-8').splitlines()
    if len(labels) != 1000:
        raise ValueError('Invalid label file; run make generate')
    options = ort.SessionOptions()
    options.intra_op_num_threads = 1
    session = ort.InferenceSession(str(MODEL), sess_options=options,
                                   providers=['CPUExecutionProvider'])
    ins, outs = session.get_inputs(), session.get_outputs()
    if len(ins)!=1 or len(outs)!=1 or (ins[0].name,ins[0].type,tuple(ins[0].shape))!=('image','tensor(float)',SHAPE) or (outs[0].name,outs[0].type,tuple(outs[0].shape))!=('logits','tensor(float)',(1,1000)):
        raise ValueError('Unexpected model interface')
    def run(path, tag, verify):
        start = perf_counter()
        _, crop, x = preprocess(path)
        prep = (perf_counter()-start)*1000
        logits = session.run(['logits'], {'image':x})[0]
        if verify:
            np.testing.assert_allclose(x.reshape(-1),np.loadtxt(ART/'reference_input.txt'),rtol=0,atol=2e-6)
            np.testing.assert_allclose(logits.reshape(-1),np.loadtxt(ART/'reference_logits.txt'),rtol=1e-3,atol=1e-3)
            print('Sample preprocessing and PyTorch logit parity: PASSED')
        for _ in range(5): session.run(['logits'], {'image':x})
        timings=[]
        for _ in range(20):
            t=perf_counter(); session.run(['logits'], {'image':x}); timings.append((perf_counter()-t)*1000)
        results=top5(logits)
        print(path, 'shape:', x.shape, 'prep ms:', round(prep,3), 'inference P50/P95 ms:',np.percentile(timings,[50,95]))
        for i,p in results: print(f'{i:4} {labels[i]} {p*100:.2f}%')
        annotate(crop, results, labels, ART/f'python_{tag}.png')
        np.savetxt(ART/f'python_{tag}_logits.txt',logits.reshape(-1),fmt='%.9g')
    run(SAMPLE, 'sample', True)
    if os.getenv('VISION_IMAGE'):
        run(Path(os.environ['VISION_IMAGE']).expanduser().resolve(), 'custom', False)

if __name__ == '__main__':
    main()
