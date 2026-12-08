from numeric_lab import fixture
p=fixture(__file__)
p.parent.mkdir(exist_ok=True)
p.write_text('4 0 0 0 0.5 0.25 0 0.25 0 0.5 0.25 1 0 0 0.25 0.5 1 0 0.25 0.25 0.5\n')
print(p)
