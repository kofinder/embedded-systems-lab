from numeric_lab import fixture
p=fixture(__file__)
p.parent.mkdir(exist_ok=True)
p.write_text('6 5 1 2 1 0 0 0.14285714285714285 10\n')
print(p)
