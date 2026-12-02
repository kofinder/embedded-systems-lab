from pathlib import Path
import numpy as np
import torch
import onnx
import onnxruntime as ort
from policy import Policy
from vla_core import sample_dataset
ROOT = Path(__file__).resolve().parents[1]

def main():
    model = Policy().eval()
    model.load_state_dict(torch.load(ROOT / 'model/policy.pt', map_location='cpu', weights_only=True))
    path = ROOT / 'model/policy.onnx'
    # Fixed batch of one to keep the first ONNX graph simple.
    torch.onnx.export(model, (torch.zeros(1, 8),), str(path), input_names=['observation'],
                      output_names=['action'], opset_version=18, dynamo=True)
    onnx.checker.check_model(str(path))
    session = ort.InferenceSession(str(path), providers=['CPUExecutionProvider'])
    x, _ = sample_dataset(32, seed=9)
    with torch.no_grad():
        for obs in x:
            obs = obs[None, :]
            expected = model(torch.from_numpy(obs)).numpy()
            actual = session.run(['action'], {'observation': obs})[0]
            np.testing.assert_allclose(actual, expected, rtol=1e-5, atol=1e-6)
    graph = onnx.load(str(path)).graph
    print('Operators:', [node.op_type for node in graph.node])
    print('ONNX parity passed:', path)

if __name__ == '__main__':
    main()
