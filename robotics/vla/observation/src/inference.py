from lab import fixture_path, load_fixture, observe, print_values
x = observe(*load_fixture(fixture_path(__file__)))
print_values(x)
