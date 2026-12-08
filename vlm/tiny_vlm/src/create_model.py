import torch
from tiny import TinyVLM, MODEL, WEIGHTS, save

if MODEL.exists() or WEIGHTS.exists():
    if not (MODEL.exists() and WEIGHTS.exists()):
        raise SystemExit('Incomplete checkpoint pair; use make clean or restore both files.')
    print('Model already exists. Reusing it; make clean to reset.')
else:
    torch.manual_seed(42)
    model = TinyVLM()
    save(model, trained=False)
    print(f'Initialized {sum(p.numel() for p in model.parameters())} parameters (not trained).')
    print(MODEL, WEIGHTS, sep='\n')
