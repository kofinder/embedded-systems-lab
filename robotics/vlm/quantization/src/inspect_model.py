from lab import model_path
p=model_path()
print('Fixture:', p)
print('Layout: quantization (see README)')
print(p.read_text().strip())
