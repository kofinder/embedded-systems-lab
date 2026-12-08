from pathlib import Path
import argparse
import numpy as np

MODEL = Path(__file__).resolve().parents[1] / 'model/io.onnx'


def sample(n):
    x = np.arange(1, n*3+1, dtype=np.float32).reshape(n, 3)
    b = np.array([1, 2, 3], dtype=np.float32)
    gain = np.array(2, dtype=np.float32)  # scalar: shape (), not (1,)
    return {'X': x, 'B': b, 'gain': gain}


def reference(feed):
    y = (feed['X'] + feed['B']) * feed['gain']
    return {'Y': y, 'score': y @ feed['B']}


def verify(name, actual, expected):
    assert actual.shape == expected.shape, (name, actual.shape, expected.shape)
    assert actual.dtype == expected.dtype, (name, actual.dtype, expected.dtype)
    np.testing.assert_allclose(actual, expected, rtol=1e-6, atol=1e-6)


def run_case(session, n):
    feed = sample(n)
    expected = reference(feed)
    print(f'\n=== Runtime batch N={n} ===')
    for name, value in feed.items():
        print(f'{name}: shape={value.shape}, dtype={value.dtype}, bytes={value.nbytes}')
    if session is None:
        actual = expected
    else:
        names = [o.name for o in session.get_outputs()]
        assert set(names) == set(expected)
        actual = dict(zip(names, session.run(None, feed)))
        # Request only one output, then request both in reversed order.
        verify('score only', session.run(['score'], feed)[0], expected['score'])
        reversed_outputs = session.run(['score', 'Y'], feed)
        for name, value in zip(['score', 'Y'], reversed_outputs):
            verify(name, value, expected[name])
    for name, value in actual.items():
        verify(name, value, expected[name])
        print(f'{name}: shape={value.shape}, dtype={value.dtype}\n{value}')
    print('Reference calculation complete' if session is None else 'Inference verification: PASSED')


def invalid_cases(session):
    from onnxruntime.capi import onnxruntime_pybind11_state as errors
    feed = sample(2)
    cases = [('missing gain', {k:v for k,v in feed.items() if k != 'gain'}, ['Y']),
             ('unknown input', {**feed, 'invalid': feed['B']}, ['Y']),
             ('wrong dtype', {**feed, 'X': feed['X'].astype(np.float64)}, ['Y']),
             ('wrong rank', {**feed, 'X': feed['X'].flatten()}, ['Y']),
             ('wrong fixed dimension', {**feed, 'X': np.ones((2,4), dtype=np.float32)}, ['Y']),
             ('unknown output', feed, ['Z'])]
    print('\n=== Expected validation failures ===')
    for label, bad_feed, outputs in cases:
        try:
            session.run(outputs, bad_feed)
        except (ValueError, errors.InvalidArgument) as exc:
            print(f'{label}: rejected ({type(exc).__name__})')
        else:
            raise AssertionError(f'{label}: invalid request was accepted')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--reference-only', action='store_true', help='NumPy only; no ONNX Runtime')
    args = parser.parse_args()
    session = None
    if not args.reference_only:
        import onnxruntime as ort
        session = ort.InferenceSession(str(MODEL), providers=['CPUExecutionProvider'])
        print('=== Runtime metadata ===')
        for label, specs in [('Input', session.get_inputs()), ('Output', session.get_outputs())]:
            for v in specs:
                print(f'{label} {v.name}: {v.type}, shape={v.shape}')
    for n in (1, 2, 4):
        run_case(session, n)
    if session is not None:
        invalid_cases(session)
        print('\nAll IO checks passed.')


if __name__ == '__main__':
    main()
