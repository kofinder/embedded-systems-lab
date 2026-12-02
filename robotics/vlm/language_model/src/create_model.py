from pathlib import Path
from lab import model_path
path=model_path()
path.parent.mkdir(parents=True,exist_ok=True)
path.write_text('0 4 1 0  0 0 5 1  0 0 0 5  0 0 0 5'+'\n')
print(f'Created {path}')
