from pathlib import Path
from lab import model_path
path=model_path()
path.parent.mkdir(parents=True,exist_ok=True)
path.write_text('1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16'+'\n')
print(f'Created {path}')
