"""Toy tabletop observation and action contract. No physical robot I/O."""
import numpy as np

SIZE = 8
COMMANDS = ('pick red', 'pick blue')
FEATURE_DIM = 8  # red xy, blue xy, language one-hot, robot xy
ACTION_DIM = 2  # normalized planar displacement
STEP_LIMIT = 1.0 / (SIZE - 1)

def scene(red=(6, 5), blue=(1, 2)):
    image = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
    for (x, y), c in ((red, 0), (blue, 2)):
        if not (0 <= x < SIZE and 0 <= y < SIZE):
            raise ValueError('object outside grid')
        image[y, x, c] = 1.0
    return image

def vision(image):
    if image.shape != (SIZE, SIZE, 3) or not np.isfinite(image).all():
        raise ValueError('expected finite 8x8 RGB image')
    result = []
    for c in (0, 2):
        yy, xx = np.where(image[:, :, c] == 1.0)
        if len(xx) != 1:
            raise ValueError('expected exactly one pixel for each target')
        result += [xx[0] / (SIZE - 1), yy[0] / (SIZE - 1)]
    return np.array(result, dtype=np.float32)

def language(command):
    if command not in COMMANDS:
        raise ValueError(f'unsupported command: {command}')
    return np.array([command == c for c in COMMANDS], dtype=np.float32)

def observe(image, command, state):
    state = np.asarray(state, dtype=np.float32)
    if state.shape != (2,) or not np.isfinite(state).all() or np.any((state < 0) | (state > 1)):
        raise ValueError('expected normalized xy state in [0,1]')
    return np.concatenate((vision(image), language(command), state))

def fuse(x):
    """Select target coordinates with language gates, then append state."""
    x = np.asarray(x, dtype=np.float32)
    return np.concatenate((x[..., :2] * x[..., 4:5] + x[..., 2:4] * x[..., 5:6], x[..., 6:8]), axis=-1)

def teacher(x):
    z = fuse(x)
    return z[..., :2] - z[..., 2:4]

def validate_action(action):
    action = np.asarray(action, dtype=np.float32)
    if action.shape != (2,) or not np.isfinite(action).all():
        raise ValueError('invalid action: stop simulation')
    return np.clip(action, -STEP_LIMIT, STEP_LIMIT)

def advance(state, action):
    return np.clip(np.asarray(state) + validate_action(action), 0, 1)

def sample_dataset(n=1024, seed=7):
    rng = np.random.default_rng(seed)
    rows = []
    for _ in range(n):
        red, blue = rng.integers(0, SIZE, size=(2, 2))
        state = rng.random(2)
        rows.append(observe(scene(red, blue), COMMANDS[rng.integers(2)], state))
    x = np.stack(rows)
    return x, teacher(x)
