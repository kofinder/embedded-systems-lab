from pathlib import Path
from lab import model_path
path=model_path()
path.parent.mkdir(parents=True,exist_ok=True)
path.write_text('1 2 3 4  1 0 1 0 1 1  0.5 0 0  9 8 7'+'\n')
print(f'Created {path}')
