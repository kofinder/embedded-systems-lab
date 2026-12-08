"""Compare original PyTorch, exported ONNX and analytical target."""
from pathlib import Path
import numpy as np
import torch
import onnxruntime as ort
from network import CalibrationModel, target, cases

ROOT = Path(__file__).resolve().parents[1]

def main():
    torch.set_num_threads(1)
    model = CalibrationModel()
    model.load_state_dict(torch.load(ROOT / "build/conversion_artifacts/weights.pt", map_location="cpu", weights_only=True))
    model.eval()
    options = ort.SessionOptions()
    options.intra_op_num_threads = 1
    session = ort.InferenceSession(str(ROOT / "model/conversion.onnx"), sess_options=options, providers=["CPUExecutionProvider"])
    print("Providers:", session.get_providers())
    print("Inputs:", [(v.name, v.shape, v.type) for v in session.get_inputs()])
    print("Outputs:", [(v.name, v.shape, v.type) for v in session.get_outputs()])
    with torch.inference_mode():
        for x in cases():
            reference = model(x).numpy()
            actual = session.run(["Y"], {"X": x.numpy()})[0]
            truth = target(x).numpy()
            assert actual.shape == reference.shape == (x.shape[0], 2)
            assert actual.dtype == np.float32
            np.testing.assert_allclose(actual, reference, rtol=1e-5, atol=1e-5)
            print(f"Batch {x.shape[0]}: max export error={np.max(np.abs(actual-reference)):.8g}; target MSE={np.mean((reference-truth)**2):.8g}")
            print(actual)
    print("PyTorch / ONNX Runtime parity: PASSED")

if __name__ == "__main__":
    main()
