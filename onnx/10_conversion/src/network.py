"""Source framework model, deterministic synthetic data and training."""
import torch
from torch import nn

class CalibrationModel(nn.Module):
    def __init__(self):
        super().__init__()
        self.linear = nn.Linear(3, 2)

    def forward(self, x):
        return self.linear(x)


def target(x):
    # nn.Linear stores W as [out_features, in_features].
    w = torch.tensor([[1.5, -2.0, 0.5], [-1.0, 0.25, 2.0]], dtype=torch.float32)
    b = torch.tensor([0.75, -0.5], dtype=torch.float32)
    return x @ w.T + b


def train():
    torch.manual_seed(42)
    torch.set_num_threads(1)
    model = CalibrationModel()
    x = torch.randn(512, 3, generator=torch.Generator().manual_seed(123))
    y = target(x)
    optimizer = torch.optim.SGD(model.parameters(), lr=0.1)
    criterion = nn.MSELoss()
    model.train()
    losses = []
    for epoch in range(200):
        optimizer.zero_grad()
        loss = criterion(model(x), y)
        if epoch in (0, 49, 99, 199):
            print(f"epoch {epoch+1:3d}: MSE={loss.item():.8g}")
        losses.append(loss.item())
        loss.backward()
        optimizer.step()
    model.eval()
    with torch.no_grad():
        heldout = torch.randn(64, 3, generator=torch.Generator().manual_seed(456))
        mse = criterion(model(heldout), target(heldout)).item()
    print(f"Held-out MSE: {mse:.8g}")
    print("Learned W:", model.linear.weight.detach())
    print("Learned B:", model.linear.bias.detach())
    if not mse < 1e-6:
        raise RuntimeError(f"Training failed to converge: {mse}")
    return model, losses, mse


def cases():
    # Independent from training; include signed values and multiple batch sizes.
    x = torch.tensor([[1., 2., 3.], [-1., 0., 2.], [0., 0., 0.],
                      [2., -1., 0.5], [-3., 1., -2.], [0.25, 0.5, -0.75],
                      [4., 2., -1.], [-2., -2., 2.]], dtype=torch.float32)
    return [x[:n].clone() for n in (1, 2, 8)]
