from pathlib import Path
import sys
import numpy as np

MODEL = Path(__file__).resolve().parents[1] / 'model/initializer.onnx'
# Independent baseline expectations: update deliberately if changing the model.
W = np.array([[1, 2], [3, 4], [5, 6]], dtype=np.float32)
B = np.array([0.5, -1], dtype=np.float32)


def cases():
    return [np.arange(1, n * 3 + 1, dtype=np.float32).reshape(n, 3) for n in (1, 2, 4)]


def reference(x, w=W, b=B):
    return x @ w + b


def print_result(y):
    print(f'Y [{y.shape[0]},2]:', ' '.join(f'{v:g}' for v in y.flat))


def verify(actual, expected):
    if actual.dtype != np.float32 or actual.shape != expected.shape:
        raise AssertionError(f'Unexpected type/shape: {actual.dtype} {actual.shape}')
    np.testing.assert_allclose(actual, expected, rtol=1e-6, atol=1e-6)


def run():
    import onnx
    import onnxruntime as ort
    from onnx import helper as h, numpy_helper, TensorProto as T

    def session(source):
        return ort.InferenceSession(source, providers=['CPUExecutionProvider'])

    def variant(model):
        onnx.checker.check_model(model, full_check=True)
        return session(model.SerializeToString())

    base = session(str(MODEL))
    print('Required inputs:', [(v.name, v.shape, v.type) for v in base.get_inputs()])
    print('Outputs:', [(v.name, v.shape, v.type) for v in base.get_outputs()])
    assert [v.name for v in base.get_inputs()] == ['X']
    assert not base.get_overridable_initializers()
    for x in cases():
        y = base.run(['Y'], {'X': x})[0]
        verify(y, reference(x))
        print_result(y)
    print('Baseline inference: PASSED')

    x = cases()[1]
    # Experiment 1: change stored bias in an in-memory model, then load a NEW session.
    changed = onnx.load(str(MODEL))
    b_new = np.array([10, 20], dtype=np.float32)
    next(t for t in changed.graph.initializer if t.name == 'B').CopyFrom(
        numpy_helper.from_array(b_new, name='B'))
    y = variant(changed).run(['Y'], {'X': x})[0]
    verify(y, reference(x, b=b_new))
    print('Modified initializer (new session):'); print_result(y)
    verify(base.run(['Y'], {'X': x})[0], reference(x))

    # Experiment 2: same bias, but a Constant node produces it instead.
    constant = onnx.load(str(MODEL))
    bias = T()
    bias.CopyFrom(next(t for t in constant.graph.initializer if t.name == 'B'))
    for i, t in enumerate(constant.graph.initializer):
        if t.name == 'B':
            del constant.graph.initializer[i]
            break
    constant.graph.node.insert(0, h.make_node('Constant', [], ['B'], name='BiasConstant', value=bias))
    verify(variant(constant).run(['Y'], {'X': x})[0], reference(x))
    print('Constant node equivalence: PASSED')

    # Experiment 3: B is both an initializer and graph input (default/override).
    default = onnx.load(str(MODEL))
    default.graph.input.append(h.make_tensor_value_info('B', T.FLOAT, [2]))
    s = variant(default)
    print('Overridable initializers:', [v.name for v in s.get_overridable_initializers()])
    assert 'B' in [v.name for v in s.get_overridable_initializers()]
    verify(s.run(['Y'], {'X': x})[0], reference(x))
    verify(s.run(['Y'], {'X': x, 'B': b_new})[0], reference(x, b=b_new))
    verify(s.run(['Y'], {'X': x})[0], reference(x))
    print('Default/override/default bias: PASSED (saved model unchanged)')

    # Experiment 4: a missing initializer leaves an undefined node input.
    broken = onnx.load(str(MODEL))
    for i, t in enumerate(broken.graph.initializer):
        if t.name == 'W':
            del broken.graph.initializer[i]
            break
    try:
        onnx.checker.check_model(broken)
    except onnx.checker.ValidationError as exc:
        print('Expected missing-W validation error:', exc)
    else:
        raise AssertionError('Missing W should fail graph validation')
    print('All initializer experiments: PASSED')


if __name__ == '__main__':
    if sys.argv[1:] == ['--reference-only']:
        for x in cases():
            print_result(reference(x))
    elif not sys.argv[1:]:
        run()
    else:
        raise SystemExit('Usage: inference.py [--reference-only]')
