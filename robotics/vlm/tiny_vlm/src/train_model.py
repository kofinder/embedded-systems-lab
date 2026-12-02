import os
import torch
from tiny import load, save, dataset, BOS, EOS

torch.set_num_threads(1)
torch.manual_seed(123)
model, trained = load()
model.train()
x, q, y = dataset('train')
opt = torch.optim.AdamW(model.parameters(), lr=.003)
epochs = int(os.environ.get('EPOCHS') or '50')
if epochs < 1:
    raise ValueError('EPOCHS must be positive')
for epoch in range(epochs):
    total = 0.
    for idx in torch.randperm(len(y)).split(64):
        labels = y[idx]
        prefix = torch.stack((torch.full_like(labels, BOS), labels), dim=1)
        targets = torch.stack((labels, torch.full_like(labels, EOS)), dim=1)
        logits = model(x[idx], q[idx], prefix)
        loss = torch.nn.functional.cross_entropy(logits.reshape(-1, logits.shape[-1]), targets.flatten())
        opt.zero_grad(); loss.backward(); opt.step()
        total += loss.item()*len(idx)
    if epoch == 0 or (epoch+1)%10 == 0 or epoch+1 == epochs:
        print(f'epoch {epoch+1:3d}/{epochs} train_loss={total/len(y):.5f}', flush=True)
model.eval()
xt, qt, yt = dataset('test')
ids, _, _ = model.generate(xt, qt)
print(f'Held-out exact answer + EOS accuracy: {((ids[:,0]==yt)&(ids[:,1]==EOS)).float().mean().item():.2%}')
save(model, trained=True)
print('Saved trained PyTorch checkpoint and matching C++ weights.')
