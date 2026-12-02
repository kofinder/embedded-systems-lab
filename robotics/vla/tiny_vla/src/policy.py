import torch
from torch import nn

class Policy(nn.Module):
    """Fixed language-gated fusion, learned linear action head."""
    def __init__(self):
        super().__init__()
        self.head = nn.Linear(4, 2)

    def forward(self, x):
        target = x[..., :2] * x[..., 4:5] + x[..., 2:4] * x[..., 5:6]
        fused = torch.cat((target, x[..., 6:8]), dim=-1)
        return self.head(fused)
