from pathlib import Path
from lab import model_path
path=model_path()
path.parent.mkdir(parents=True,exist_ok=True)
path.write_text('255 0 0  0 0 255'+'\n')
print(f'Created {path}')
