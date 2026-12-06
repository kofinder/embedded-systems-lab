from pathlib import Path
import numpy as np

MODEL = Path(__file__).resolve().parents[1] / 'model/model.onnx'
SAMPLES = np.array([[1, 2, 3], [-2, 0, 2], [0, 0, 0], [3, -4, 1]], dtype=np.float32)


def reference(x):
    # Independent per-feature calculation, not read from the ONNX initializers.
    a, b, c = x.T
    return np.stack([np.maximum(0, a + 2*b - c + 0.5),
                     np.maximum(0, -a + 2*c - 0.5)], axis=1).astype(np.float32)


def run():
    import onnx
    import onnxruntime as ort
    from onnx import helper
    from google.protobuf.message import DecodeError

    raw = MODEL.read_bytes()
    m = onnx.load(str(MODEL))
    onnx.checker.check_model(m, full_check=True)
    providers = ['CPUExecutionProvider']
    file_session = ort.InferenceSession(str(MODEL), providers=providers)
    bytes_session = ort.InferenceSession(raw, providers=providers)

    # Modify a copy, not the original file or an existing session.
    v2 = onnx.ModelProto()
    v2.CopyFrom(m)
    v2.model_version = m.model_version + 1
    v2.producer_version = '1.0.1'
    v2.doc_string += ' Documentation-only revision.'
    props = {p.key: p.value for p in v2.metadata_props}
    props['lab.embedded.revision_note'] = 'metadata only'
    helper.set_model_props(v2, props)
    onnx.checker.check_model(v2, full_check=True)
    assert v2.graph == m.graph and v2.opset_import == m.opset_import and v2.ir_version == m.ir_version
    revision = ort.InferenceSession(v2.SerializeToString(), providers=providers)
    print('=== Runtime model metadata ===')
    for name, session, version in [('file', file_session, m.model_version), ('bytes', bytes_session, m.model_version), ('revision', revision, v2.model_version)]:
        meta = session.get_modelmeta()
        print(name, 'model version:', meta.version, 'producer:', meta.producer_name,
              'graph:', meta.graph_name, 'metadata:', meta.custom_metadata_map)
        assert meta.version == version and meta.graph_name == m.graph.name
        assert meta.custom_metadata_map['lab.embedded.lesson'] == '08-model'
        assert [i.name for i in session.get_inputs()] == ['X']
        assert [o.name for o in session.get_outputs()] == ['Y']
        for n in (1, 2, 4):
            x = SAMPLES[:n].copy()
            y = session.run(['Y'], {'X': x})[0]
            assert y.shape == (n, 2) and y.dtype == np.float32
            np.testing.assert_allclose(y, reference(x), rtol=1e-6, atol=1e-6)
            print(f'{name} Y [{n},2]:', y.ravel().tolist())
    assert MODEL.read_bytes() == raw
    print('File / bytes / metadata-only revision equivalence: PASSED')
    try:
        onnx.load_model_from_string(b'\xff')
    except DecodeError:
        print('Invalid protobuf rejected: PASSED')
    else:
        raise RuntimeError('Malformed protobuf was unexpectedly accepted')
    print('Model inference verification: PASSED')


if __name__ == '__main__':
    run()
