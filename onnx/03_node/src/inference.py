from pathlib import Path
import numpy as np
import onnx
import onnxruntime as ort

MODEL = Path(__file__).resolve().parents[1] / 'model/node.onnx'

def reference(x, b):
    z = x + b
    m = z * b
    r = m + z
    y = np.maximum(r, np.float32(0))
    return {'Z': z, 'M': m, 'R': r, 'Y': y}

def debug_model_bytes():
    # Load a separate in-memory copy. The saved model still exposes only Y.
    model = onnx.load(str(MODEL))
    infos = {v.name: v for v in model.graph.value_info}
    for name in ('Z', 'M', 'R'):
        model.graph.output.add().CopyFrom(infos[name])
    onnx.checker.check_model(model, full_check=True)
    return model.SerializeToString()

def verify(session, names, feed, expected, verbose):
    for name, actual in zip(names, session.run(names, feed)):
        want = expected[name]
        if actual.shape != want.shape or actual.dtype != want.dtype:
            raise ValueError(f'{name}: shape/type mismatch')
        np.testing.assert_allclose(actual, want, rtol=1e-6, atol=1e-6,
                                   equal_nan=False)
        if verbose:
            print(f'\n{name}: shape={actual.shape}, dtype={actual.dtype}\n{actual}\nPASS')


def main():
    session = ort.InferenceSession(str(MODEL), providers=['CPUExecutionProvider'])
    assert [o.name for o in session.get_outputs()] == ['Y']
    # Debug mode requests intermediate values explicitly as graph outputs.
    options = ort.SessionOptions()
    options.graph_optimization_level = ort.GraphOptimizationLevel.ORT_DISABLE_ALL
    debug = ort.InferenceSession(debug_model_bytes(), sess_options=options,
                                 providers=['CPUExecutionProvider'])
    cases = [([-2, 0, 2, 3, -4, 6], [1, 2, 3]),
             ([2, -3, 1, -5, 0, 4], [2, -1, 0.5])]
    for i, (xs, bs) in enumerate(cases, 1):
        x = np.array(xs, dtype=np.float32).reshape(2, 3)
        b = np.array(bs, dtype=np.float32)
        feed = {'X': x, 'B': b}
        expected = reference(x, b)
        print(f'\n=== Case {i} ===\nX:\n{x}\nB: {b}')
        print('Saved model: public output Y')
        verify(session, ['Y'], feed, expected, True)
        print('In-memory debug model: intermediate values')
        verify(debug, ['Z', 'M', 'R', 'Y'], feed, expected, True)
    print('\nAll node computations passed on both input cases.')