from pathlib import Path
from lab import model_path
path=model_path()
path.parent.mkdir(parents=True,exist_ok=True)
path.write_text('-2 -1 0 0.6 2'+'\n')
print(f'Created {path}')
