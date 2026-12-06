from pathlib import Path
from copy import deepcopy
import sys
import numpy as np

MODEL = Path(__file__).resolve().parents[1] / 'model/graph.onnx'


def reference(x):
    # Independent NumPy oracle for the baseline network.
    w1 = np.array([[1,0,-1,1],[0,1,1,0],[1,-1,0,1]], dtype=np.float32)
    b1 = np.array([0,1,0,-1], dtype=np.float32)
    w2 = np.array([[1,0,0],[0,1,0],[0,0,1],[-1,1,0]], dtype=np.float32)
    b2 = np.array([0.5,-0.5,1], dtype=np.float32)
    a = x @ w1
    z = a + b1
    h = np.maximum(z, 0)
    q = h @ w2
    f = q + b2
    l = f + x
    e = np.exp(l - l.max(axis=1, keepdims=True))
    y = e / e.sum(axis=1, keepdims=True)
    return dict(A=a, Z=z, H=h, Q=q, F=f, L=l, Y=y)


def cases():
    x = np.array([[1,2,3],[-2,0,2],[0,0,0],[3,-4,1]], dtype=np.float32)
    for n in (1,2,4):
        yield x[:n].copy()


def print_result(name, array):
    print(f'{name} [{",".join(map(str,array.shape))}]:', ' '.join(f'{v:.9g}' for v in array.flat))


def verify(actual, expected):
    if actual.dtype != np.float32 or actual.shape != expected.shape:
        raise AssertionError(f'Unexpected tensor type or shape: {actual.dtype}, {actual.shape}')
    np.testing.assert_allclose(actual, expected, rtol=1e-5, atol=1e-6)


def invalid_graph_experiments(model, onnx):
    def reject(label, mutate):
        bad = deepcopy(model)
        mutate(bad.graph)
        try:
            onnx.checker.check_model(bad)
        except onnx.checker.ValidationError as exc:
            print(f'Expected rejection ({label}): {str(exc).splitlines()[0]}')
        else:
            raise AssertionError(f'Invalid graph accepted: {label}')

    def reorder(g):
        nodes = [deepcopy(n) for n in g.node]
        nodes[0], nodes[1] = nodes[1], nodes[0]
        del g.node[:]
        g.node.extend(nodes)

    reject('consumer before producer', reorder)
    reject('missing dependency', lambda g: g.node[3].input.__setitem__(0, 'Missing'))
    reject('duplicate output name', lambda g: g.node[1].output.__setitem__(0, 'A'))
    reject('cycle', lambda g: g.node[0].input.__setitem__(0, 'L'))


def main():
    if sys.argv[1:] == ['--reference-only']:
        for x in cases():
            ref = reference(x)
            for name in ('L','Y'):
                print_result(name, ref[name])
        return
    import onnx
    import onnxruntime as ort
    model = onnx.load(str(MODEL))
    onnx.checker.check_model(model, full_check=True)
    session = ort.InferenceSession(str(MODEL), providers=['CPUExecutionProvider'])
    if [v.name for v in session.get_inputs()] != ['X'] or [v.name for v in session.get_outputs()] != ['L','Y']:
        raise AssertionError('Unexpected public model IO')
    debug = deepcopy(model)
    # Graph outputs are the only values requestable by name. Expose the others in a copy.
    debug.graph.output.extend(deepcopy(v) for v in debug.graph.value_info)
    onnx.checker.check_model(debug, full_check=True)
    options = ort.SessionOptions()
    options.graph_optimization_level = ort.GraphOptimizationLevel.ORT_DISABLE_ALL
    debug_session = ort.InferenceSession(debug.SerializeToString(), sess_options=options,
                                         providers=['CPUExecutionProvider'])
    names = ['A','Z','H','Q','F','L','Y']
    for x in cases():
        ref = reference(x)
        for name, value in zip(('L','Y'), session.run(['L','Y'], {'X': x})):
            verify(value, ref[name]); print_result(name, value)
            if name == 'Y':
                np.testing.assert_allclose(value.sum(axis=1), 1, atol=1e-6)
        for name, value in zip(names, debug_session.run(names, {'X': x})):
            verify(value, ref[name])
            if len(x) == 2 and name not in ('L','Y'):
                print_result(name, value)
    invalid_graph_experiments(model, onnx)
    print('Graph inference and validation experiments: PASSED')


if __name__ == '__main__':
    main()
