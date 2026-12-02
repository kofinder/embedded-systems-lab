from lab import fixture_path, load_fixture, observe, print_values
x = observe(*load_fixture(fixture_path(__file__)))
raw = [x[i]*x[4] + x[i+2]*x[5] - x[i+6] for i in range(2)]
bounded = [max(-1/7, min(1/7, v)) for v in raw]
print_values(raw + bounded)
