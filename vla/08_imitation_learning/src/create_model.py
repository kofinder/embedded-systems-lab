from numeric_lab import fixture
p=fixture(__file__)
p.parent.mkdir(exist_ok=True)
p.write_text('3 -1 -0.5 0 0 1 0.5 0.4\n')
print(p)
