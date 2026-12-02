"""Export the trained standalone model; never reinitialize or train it here."""
import argparse
import hashlib
import json
import os
import shutil
import sys
from pathlib import Path
import numpy as np
import torch
from shared import ROOT, MODEL, VOCAB, BOS, EOS, read_rows

def prepare():
    source = Path(os.environ.get('VLM_SOURCE') or ROOT.parents[1]/'vlm'/'tiny_vlm').resolve()
    for p in (source/'src/tiny.py', source/'model/tiny_vlm.pt', source/'dataset/test.txt'):
        if not p.is_file():
            raise SystemExit(f'Missing {p}. Train the standalone Tiny VLM first.')
    sys.path.insert(0, str(source/'src'))
    import tiny
    if tuple(tiny.VOCAB) != VOCAB:
        raise ValueError('Unsupported Tiny VLM vocabulary')
    model, trained = tiny.load()
    if not trained:
        raise SystemExit('Run make train in standalone vlm/tiny_vlm first.')
    torch.set_num_threads(1)
    x,q,y = tiny.dataset('test')
    rows = read_rows(source/'dataset/test.txt')
    with torch.inference_mode():
        ids, first, second = model.generate(x,q)
        # Fixed length 2 avoids dynamic graph shapes. Causal attention must
        # hide the filler BOS from position 0; verify on every test row.
        bos = torch.full((len(x),1), BOS, dtype=torch.long)
        fixed_first = model(x,q,torch.cat((bos,bos),dim=1))[:,0]
        fixed_second = model(x,q,torch.cat((bos,ids[:,:1]),dim=1))[:,1]
        torch.testing.assert_close(fixed_first,first,rtol=1e-4,atol=2e-4)
        torch.testing.assert_close(fixed_second,second,rtol=1e-4,atol=2e-4)
        assert torch.equal(fixed_first.argmax(-1),ids[:,0])
        assert torch.equal(fixed_second.argmax(-1),ids[:,1])
    print(f'Fixed-prefix contract verified for {len(rows)} rows; accuracy={((ids[:,0]==y)&(ids[:,1]==EOS)).float().mean():.2%}')
    return source,model,x,q,ids,first,second

def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--reference-only',action='store_true',help='Verify fixed-prefix behavior without ONNX export'); args=parser.parse_args()
    source,model,x,q,ids,first,second=prepare()
    if args.reference_only: return
    import onnx
    import onnxruntime as ort
    MODEL.parent.mkdir(exist_ok=True)
    temp=MODEL.with_name('tiny_vlm.tmp.onnx')
    try:
        # Explicit legacy exporter for a small fixed-shape teaching graph.
        torch.onnx.export(model,(x[:1],q[:1],torch.tensor([[BOS,BOS]],dtype=torch.long)),str(temp),input_names=['image','question','prefix'],output_names=['logits'],opset_version=17,dynamo=False,external_data=False)
        graph=onnx.load(temp); onnx.checker.check_model(graph)
        session=ort.InferenceSession(str(temp),providers=['CPUExecutionProvider'])
        out=session.run(['logits'],{'image':x[:1].numpy(),'question':q[:1].numpy(),'prefix':np.array([[BOS,BOS]],dtype=np.int64)})[0]
        np.testing.assert_allclose(out[0,0],first[0].numpy(),rtol=1e-4,atol=2e-4)
        temp.replace(MODEL)
    finally:
        temp.unlink(missing_ok=True)
    shutil.copyfile(source/'dataset/test.txt',MODEL.parent/'test.txt')
    np.savez(MODEL.parent/'reference.npz',ids=ids.numpy(),first=first.numpy(),second=second.numpy())
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source/'model/tiny_vlm.pt',MODEL,MODEL.parent/'test.txt',MODEL.parent/'reference.npz')}
    (MODEL.parent/'export.json').write_text(json.dumps({'opset':17,'torch':torch.__version__,'onnx':onnx.__version__,'ort':ort.__version__,'sha256':hashes},indent=2)+'\n')
    print('Exported',MODEL)
if __name__=='__main__': main()
