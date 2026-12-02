import hashlib
import io
import json
import subprocess
import numpy as np
from shared import ROOT, MODEL, EOS, read_rows
from inference import open_session, predict
meta=json.loads((MODEL.parent/'export.json').read_text())
for p in (MODEL,MODEL.parent/'test.txt',MODEL.parent/'reference.npz'):
    if hashlib.sha256(p.read_bytes()).hexdigest()!=meta['sha256'][p.name]: raise ValueError(f'Artifact changed: {p}; re-export')
rows=read_rows(MODEL.parent/'test.txt')
with np.load(MODEL.parent/'reference.npz',allow_pickle=False) as ref:
    expected_ids=ref['ids']; expected_logits=np.concatenate((ref['first'],ref['second']),axis=1)
session=open_session()
results=[predict(session,row) for row in rows]
py_ids=np.asarray([r[0] for r in results]); py_logits=np.asarray([np.concatenate(r[1:]) for r in results])
app=ROOT/'build/tiny_vlm_demo'
if not app.is_file(): raise SystemExit('Run make build first')
cpp=np.loadtxt(io.StringIO(subprocess.check_output([str(app),str(MODEL),'--eval'],text=True)),ndmin=2)
assert cpp.shape==(len(rows),26),cpp.shape
for name,ids,logits in [('Python ORT',py_ids,py_logits),('C++ ORT',cpp[:,:2],cpp[:,2:])]:
    np.testing.assert_array_equal(ids,expected_ids)
    np.testing.assert_allclose(logits,expected_logits,rtol=1e-4,atol=2e-4)
    print(f'{name}: {len(rows)}/{len(rows)} token pairs match PyTorch; max logit error {np.max(np.abs(logits-expected_logits)):.6g}')
acc=np.mean((expected_ids[:,0]==rows[:,1])&(expected_ids[:,1]==EOS))
print(f'Held-out answer + EOS accuracy: {acc:.2%}')
assert acc>=.90,'Source model accuracy below 90%; train it further and re-export.'
