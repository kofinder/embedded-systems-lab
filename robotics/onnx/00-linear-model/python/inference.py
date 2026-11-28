
from pathlib import Path

import numpy as np
import onnxruntime as ort


MODEL_PATH = (
    Path(__file__).resolve().parents[1]
    / "models"
    / "linear.onnx"
)

session = ort.InferenceSession(
    str(MODEL_PATH),
    providers=["CPUExecutionProvider"]
)

print("=== ONNX PYTHON INFERENCE ===")
print("Providers:", session.get_providers())

for value in [0.0, 1.0, 5.0, 10.0, -5.0]:

    input_tensor = np.array(
        [value],
        dtype=np.float32
    )

    outputs = session.run(
        ["y"],
        {"x": input_tensor}
    )

    result = outputs[0][0]

    print(f"Input: {value:6.1f} | Output: {result:6.1f}")
