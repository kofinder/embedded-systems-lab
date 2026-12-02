from lab import model_path
p=model_path()
print('Fixture:', p)
print('Layout: vision transformer (see README)')
print(p.read_text().strip())
