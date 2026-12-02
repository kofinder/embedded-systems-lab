from pathlib import Path
from lab import model_path
path=model_path()
path.parent.mkdir(parents=True,exist_ok=True)
path.write_text('1 0  1 0  0 1'+'\n')
print(f'Created {path}')
