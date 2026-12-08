from pathlib import Path
import numpy as np
import onnxruntime as ort
path = Path(__file__).resolve().parents[1] / "models/linear.onnx"
s = ort.InferenceSession(str(path), providers=["CPUExecutionProvider"])
for x in [0, 1, 5, 10, -5]:
    y = s.run(["y"], {"x": np.array([x], dtype=np.float32)})[0][0]
    np.testing.assert_allclose(y, 2*x+3)
    print(f"Python: {x} -> {y}")
