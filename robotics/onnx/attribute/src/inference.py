"""Verify each branch against independent NumPy calculations."""
from pathlib import Path
import sys
import numpy as np

MODEL = Path(__file__).resolve().parents[1] / 'model/attribute.onnx'


def softmax(x, axis):
    e = np.exp(x - x.max(axis=axis, keepdims=True))
    return e / e.sum(axis=axis, keepdims=True)


def pool(p, kernel, stride, pads):
    # Padding must not win a maximum, even when all pixels are negative.
    pt, pl, pb, pr = pads
    padded = np.pad(p, ((0, 0), (0, 0), (pt, pb), (pl, pr)),
                    constant_values=-np.inf)
    kh, kw = kernel
    sh, sw = stride
    oh = (padded.shape[2] - kh) // sh + 1
    ow = (padded.shape[3] - kw) // sw + 1
    y = np.empty((1, 1, oh, ow), dtype=np.float32)
    for i in range(oh):
        for j in range(ow):
            y[:, :, i, j] = padded[:, :, i*sh:i*sh+kh, j*sw:j*sw+kw].max(axis=(2, 3))
    return y


def reference(x, p):
    return {
        'L_default': np.where(x >= 0, x, x * np.float32(0.01)),
        'L_custom': np.where(x >= 0, x, x * np.float32(0.2)),
        'S_rows': softmax(x, 1), 'S_cols': softmax(x, 0),
        'T_same': x.copy(), 'T_swap': x.T.copy(),
        'R_keep': x.sum(axis=1, keepdims=True), 'R_drop': x.sum(axis=1),
        'P_slide': pool(p, (2, 2), (1, 1), (0, 0, 0, 0)),
        'P_stride': pool(p, (2, 2), (2, 2), (0, 0, 1, 0)),
    }


def cases():
    x = np.array([[-2, 0, 2], [3, -4, 6]], dtype=np.float32)
    p = np.arange(1, 13, dtype=np.float32).reshape(1, 1, 3, 4)
    yield x, p
    yield -x, -p


def main():
    reference_only = '--reference-only' in sys.argv
    session = None
    if not reference_only:
        import onnxruntime as ort
        options = ort.SessionOptions()
        options.intra_op_num_threads = 1
        session = ort.InferenceSession(str(MODEL), sess_options=options,
                                       providers=['CPUExecutionProvider'])
    for i, (x, p) in enumerate(cases(), 1):
        expected = reference(x, p)
        actual = expected if session is None else dict(zip(
            expected, session.run(list(expected), {'X': x, 'P': p})))
        print(f'\n=== Case {i} ===\nX =\n{x}\nP =\n{p[0,0]}')
        for name, y in actual.items():
            ref = expected[name]
            if y.shape != ref.shape or y.dtype != np.float32:
                raise RuntimeError(f'{name}: shape/type mismatch')
            np.testing.assert_allclose(y, ref, atol=1e-6, rtol=1e-5)
            print(f'{name}: {list(y.shape)}\n{y}')
        np.testing.assert_allclose(actual['S_rows'].sum(axis=1), 1, atol=1e-6)
        np.testing.assert_allclose(actual['S_cols'].sum(axis=0), 1, atol=1e-6)
    print('Reference calculations only (no runtime test).' if reference_only else
          'PASS: all 10 ONNX outputs verified for both cases.')


if __name__ == '__main__':
    main()
