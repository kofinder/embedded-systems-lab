from lab import model_path
p=model_path()
print('Fixture:', p)
print('Layout: image patches (see README)')
print(p.read_text().strip())
