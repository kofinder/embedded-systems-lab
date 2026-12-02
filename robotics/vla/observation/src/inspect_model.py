from lab import fixture_path, load_fixture, vision, language, observe
p = fixture_path(__file__)
image, command, state = load_fixture(p)
print('Fixture:', p.read_text().strip())
print('Image shape: [8, 8, 3]')
print('Vision features:', vision(image))
print('Instruction:', command, 'Language features:', language(command))
print('Robot state:', state)
print('Observation:', observe(image, command, state))
