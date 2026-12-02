from pathlib import Path
from lab import model_path
path=model_path()
path.parent.mkdir(parents=True,exist_ok=True)
path.write_text('red square blue robot'+'\n')
print(f'Created {path}')
