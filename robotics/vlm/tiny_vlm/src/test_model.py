import os
import subprocess
import torch
from tiny import ROOT, WEIGHTS, load, dataset, EOS

torch.set_num_threads(1)
model, trained = load()
if not trained:
    raise SystemExit('Run make train first.')
x, q, y = dataset('test')
train_images, _, _ = dataset('train')
# Dataset contains 3 questions per image, but no identical train/test images.
train_keys = {row.numpy().tobytes() for row in train_images}
assert not any(row.numpy().tobytes() in train_keys for row in x), 'Image leakage across splits' 
ids, first, second = model.generate(x, q)
app = ROOT/'build/tiny_vlm_demo'
clean_env = {**os.environ, 'PROMPT':'', 'SAMPLE':'0'}
output = subprocess.check_output([str(app), str(WEIGHTS), '--eval'], text=True, env=clean_env)
cpp = torch.tensor([list(map(int, line.split())) for line in output.splitlines()])
assert torch.equal(cpp, ids), 'Python/C++ greedy tokens differ'
max_error = 0.
for i in (0, 1, 2, 17, 53):
    output = subprocess.check_output([str(app), str(WEIGHTS)], text=True, env={**clean_env, 'SAMPLE':str(i)})
    for step, expected in ((1, first[i]), (2, second[i])):
        line = next(s for s in output.splitlines() if s.startswith(f'logits{step}:'))
        actual = torch.tensor(list(map(float,line.split()[1:])))
        torch.testing.assert_close(actual,expected,atol=5e-4,rtol=1e-4)
        max_error=max(max_error,(actual-expected).abs().max().item())
correct = (ids[:,0]==y)&(ids[:,1]==EOS)
acc = correct.float().mean().item()
print(f'Python/C++ greedy token parity: {len(ids)}/{len(ids)}')
print(f'Max absolute sampled logit error: {max_error:.6g}')
for i,name in ((2,'color'),(3,'shape'),(4,'position')):
    print(f'{name} accuracy: {correct[q==i].float().mean().item():.2%}')
print(f'Held-out accuracy: {acc:.2%}')
assert acc>=.90, 'Accuracy below 90%; train for more epochs.'
