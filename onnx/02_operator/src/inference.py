""" Execute each operator in the model and verify the output with reference results. """
from pathlib import Path
import numpy as np
import onnxruntime as ort

MODEL = Path(__file__).resolve().parents[1] / 'model/operator.onnx'


def refrence(a, b):
    exp = np.exp(a - np.max(a, axis=1, keepdims=True))
    return {
        'add': a + b, 'sub': a - b, 'mul': a * b, 'div': a / b,
        'matmul': a @ b, 'relu': np.maximum(a, 0),
        'sigmoid': 1 / (1 + np.exp(-a)),
        'softmax': exp / np.sum(exp, axis=1, keepdims=True),
        'reshape': a.reshape(3, 2), 'transpose': a.T,
        'reduce_sum': a.sum(axis=1),
    }

def verify(session, a, b, verbose=True):
    names = [output.name for output in session.get_outputs()]
    results = session.run(names, {'A': a, 'B': b})
    expected = refrence(a, b)
    for name, value in zip(names, results):
        target = expected[name]
        assert value.shape == target.shape, (name, value.shape, target.shape)
        assert value.dtype == np.float32, (name, value.dtype)
        np.testing.assert_allclose(value, target, rtol=1e-5, atol=1e-6)
        if verbose:
            print(f'\n{name}: shape={value.shape}, dtype={value.dtype}\n{value}\nPASS')

if __name__ == '__main__':
    np.set_printoptions(precision=6, suppress=True)
    session = ort.InferenceSession(str(MODEL), providers=['CPUExecutionProvider'])
    a = np.array([[-2, 0, 2], [3, -4, 6]], dtype=np.float32)
    b = np.array([1, 2, 3], dtype=np.float32)

    print('A:', a, '\nB:', b)
    verify(session, a, b)  
    verify(session, a + 1, b + 1, verbose=False)
    print('\nAll 11 operators passed on both input cases.')