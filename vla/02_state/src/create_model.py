from numeric_lab import fixture
p=fixture(__file__)
p.parent.mkdir(exist_ok=True)
p.write_text('0.25 0.5 0.1 -0.2 0.5\n')
print(p)
