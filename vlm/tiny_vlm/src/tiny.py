"""Small trainable image-conditioned autoregressive model, CPU only."""
from pathlib import Path
import os
import torch
from torch import nn

ROOT = Path(__file__).resolve().parents[1]
MODEL = ROOT / 'model' / 'tiny_vlm.pt'
WEIGHTS = ROOT / 'model' / 'tiny_vlm.txt'
VOCAB = ('<bos>', '<eos>', 'color', 'shape', 'position', 'red', 'green', 'blue', 'square', 'cross', 'left', 'right')
BOS, EOS = 0, 1
QUESTIONS = {'color': 2, 'shape': 3, 'position': 4}
D = 32

class TinyVLM(nn.Module):
    def __init__(self):
        super().__init__()
        self.vision = nn.Linear(48, 16)
        self.projector = nn.Linear(16, D)
        self.global_vision = nn.Linear(4 * D, D)
        self.embedding = nn.Embedding(len(VOCAB), D)
        self.position = nn.Parameter(torch.randn(7, D) * .1)
        self.q = nn.Linear(D, D)
        self.k = nn.Linear(D, D)
        self.v = nn.Linear(D, D)
        self.out = nn.Linear(D, D)
        self.ff = nn.Linear(D, D)
        self.head = nn.Linear(D, len(VOCAB))

    def forward(self, image, question, prefix):
        # image [B,8,8,3]; patch order TL, TR, BL, BR; HWC within patch
        b = image.shape[0]
        patches = image.reshape(b, 2, 4, 2, 4, 3).permute(0, 1, 3, 2, 4, 5).reshape(b, 4, 48)
        visual = self.projector(torch.tanh(self.vision(patches)))
        question_emb = self.embedding(question[:, None])
        text = torch.cat((question_emb, self.embedding(prefix) + question_emb + self.global_vision(visual.flatten(1))[:, None]), dim=1)
        x = torch.cat((visual, text), dim=1)
        x = x + self.position[:x.shape[1]]
        scores = self.q(x) @ self.k(x).transpose(-2, -1) / D**.5
        mask = torch.ones(x.shape[1], x.shape[1], dtype=torch.bool, device=x.device).triu(1)
        attention = scores.masked_fill(mask, float('-inf')).softmax(dim=-1)
        h = x + self.out(attention @ self.v(x))
        h = h + torch.tanh(self.ff(h))
        return self.head(h[:, 5:])  # BOS and optional answer positions

    @torch.no_grad()
    def generate(self, image, question):
        bos = torch.full((len(image), 1), BOS, dtype=torch.long)
        first = self(image, question, bos)[:, -1]
        answer = first.argmax(-1, keepdim=True)
        second = self(image, question, torch.cat((bos, answer), dim=1))[:, -1]
        return torch.cat((answer, second.argmax(-1, keepdim=True)), dim=1), first, second


def save(model, trained):
    MODEL.parent.mkdir(parents=True, exist_ok=True)
    # .pt is a PyTorch state_dict checkpoint. Text is the same tensors for C++.
    torch.save({'state_dict': model.state_dict(), 'trained': trained}, MODEL)
    with WEIGHTS.open('w') as f:
        f.write(f'TINY_VLM_V1 {int(trained)}\n')
        for name, tensor in model.state_dict().items():
            flat = tensor.detach().cpu().flatten().tolist()
            f.write(f'{name} {len(flat)} ' + ' '.join(format(v, '.9g') for v in flat) + '\n')


def load():
    checkpoint = torch.load(MODEL, map_location='cpu', weights_only=True)
    model = TinyVLM()
    model.load_state_dict(checkpoint['state_dict'])
    return model.eval(), checkpoint['trained']


def dataset(split):
    # Each row: question ID, answer ID, 192 uint8 RGB values.
    rows = [list(map(int, line.split())) for line in (ROOT/'dataset'/f'{split}.txt').read_text().splitlines()]
    data = torch.tensor(rows, dtype=torch.long)
    if data.ndim != 2 or data.shape[1] != 194:
        raise ValueError('Expected 194 integers per example')
    return data[:, 2:].reshape(-1, 8, 8, 3).float()/255, data[:, 0], data[:, 1]


def sample():
    images, questions, answers = dataset('test')
    i = int(os.environ.get('SAMPLE') or '0')
    if not 0 <= i < len(images):
        raise ValueError('SAMPLE out of range')
    prompt = os.environ.get('PROMPT', '')
    if prompt:
        if prompt not in QUESTIONS:
            raise ValueError('PROMPT must be color, shape or position')
        questions[i] = QUESTIONS[prompt]
    return images[i:i+1], questions[i:i+1]
