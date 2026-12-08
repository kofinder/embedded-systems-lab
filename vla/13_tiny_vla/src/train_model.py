from pathlib import Path
import numpy as np
import torch
from policy import Policy
from vla_core import sample_dataset
ROOT = Path(__file__).resolve().parents[1]

def main():
    torch.manual_seed(7)
    with np.load(ROOT / "dataset/train.npz") as data:
        x, y = data["x"], data["y"]
    with np.load(ROOT / "dataset/test.npz") as data:
        xv, yv = data["x"], data["y"]
    x, y, xv, yv = map(torch.from_numpy, (x, y, xv, yv))
    model = Policy()
    model.load_state_dict(torch.load(ROOT / "model/policy.pt", map_location="cpu", weights_only=True))
    opt = torch.optim.Adam(model.parameters(), lr=0.03)
    for epoch in range(401):
        opt.zero_grad()
        loss = torch.nn.functional.mse_loss(model(x), y)
        loss.backward()
        opt.step()
        if epoch % 100 == 0:
            print(f'epoch={epoch:3d} loss={loss.item():.8f}')
    with torch.no_grad():
        mse = torch.nn.functional.mse_loss(model(xv), yv).item()
    print(f'held-out MSE={mse:.8f}')
    if mse > 1e-4:
        raise RuntimeError('training failed accuracy check')
    out = ROOT / 'model'
    out.mkdir(exist_ok=True)
    torch.save(model.state_dict(), out / 'policy.pt')
    # two rows: four weights followed by bias; shared by NumPy and C++
    params = np.column_stack((model.head.weight.detach().numpy(), model.head.bias.detach().numpy()))
    np.savetxt(out / 'tiny_vla.csv', params, delimiter=',', fmt='%.9g')
    print('Saved policy.pt and tiny_vla.csv')

if __name__ == '__main__':
    main()
