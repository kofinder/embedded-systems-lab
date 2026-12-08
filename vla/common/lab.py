"""Lesson 01: dependency-free observation encoding for an 8x8 RGB scene."""
import math

SIZE = 8
COMMANDS = ('pick red', 'pick blue')


def scene(red=(6, 5), blue=(1, 2)):
    # Independent RGB lists; indexing is image[y][x][channel].
    image = [[[0.0, 0.0, 0.0] for _ in range(SIZE)] for _ in range(SIZE)]
    for (x, y), c in ((red, 0), (blue, 2)):
        if not (isinstance(x, int) and isinstance(y, int) and 0 <= x < SIZE and 0 <= y < SIZE):
            raise ValueError("object outside grid")
        image[y][x][c] = 1.0
    return image


def vision(image):
    if len(image) != SIZE or any(len(row) != SIZE for row in image):
        raise ValueError('expected 8x8 RGB image')
    if any(len(pixel) != 3 or not all(math.isfinite(v) for v in pixel)
           for row in image for pixel in row):
        raise ValueError('expected finite RGB pixels')
    features = []
    for channel in (0, 2):
        points = [(x, y) for y, row in enumerate(image)
                  for x, pixel in enumerate(row) if pixel[channel] == 1.0]
        if len(points) != 1:
            raise ValueError('expected one target pixel per color')
        x, y = points[0]
        features.extend([x / (SIZE - 1), y / (SIZE - 1)])
    return features


def language(instruction):
    if instruction not in COMMANDS:
        raise ValueError('unsupported instruction')
    return [float(instruction == command) for command in COMMANDS]


def observe(image, instruction, state):
    if len(state) != 2 or not all(math.isfinite(v) and 0 <= v <= 1 for v in state):
        raise ValueError('expected normalized robot x,y')
    return vision(image) + language(instruction) + list(state)



from pathlib import Path

def fixture_path(entry):
    lab = Path(entry).resolve().parents[1]
    return lab / 'model' / (lab.name.split('_',1)[1] + '.txt' if lab.name[:2].isdigit() and lab.name[2]=='_' else lab.name + '.txt')

def create_fixture(entry):
    path = fixture_path(entry)
    path.parent.mkdir(exist_ok=True)
    path.write_text('6 5 1 2 red 0 0\n')
    print(path)

def load_fixture(path):
    rx, ry, bx, by, color, sx, sy = path.read_text().split()
    return scene((int(rx),int(ry)), (int(bx),int(by))), 'pick ' + color, [float(sx),float(sy)]

def print_values(values):
    print(' '.join(format(v, '.9g') for v in values))
