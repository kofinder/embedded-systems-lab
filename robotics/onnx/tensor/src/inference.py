"""Create actual runtime tensors and verify Identity inference."""
from pathlib import Path

import numpy as np
import onnxruntime as ort

MODEL_PATH = Path(__file__).resolve().parents[1] / "model" / "tensor.onnx"


def describe(label, data):
    print(f"=== {label} ===")
    print(data)
    print(f"Shape: {data.shape}; rank: {data.ndim}; elements: {data.size}")
    print(f"Type: {data.dtype}; bytes: {data.nbytes}; strides: {data.strides}")
    print(f"C contiguous: {data.flags.c_contiguous}")


def main():
    # Learn scalar, vector, matrix and rank-3 tensor independently of the model.
    for name, data in [
        ("Scalar", np.array(5, dtype=np.float32)),
        ("Vector", np.arange(1, 7, dtype=np.float32)),
        ("Matrix", np.arange(1, 7, dtype=np.float32).reshape(2, 3)),
        ("Rank 3", np.arange(1, 7, dtype=np.float32).reshape(1, 2, 3)),
    ]:
        describe(name, data)

    session = ort.InferenceSession(str(MODEL_PATH), providers=["CPUExecutionProvider"])
    for values in (np.arange(1, 7), np.arange(-3, 3)):
        x = np.ascontiguousarray(values.reshape(2, 3), dtype=np.float32)
        describe("Input X", x)
        y, = session.run(["Y"], {"X": x})
        describe("Output Y", y)
        assert y.shape == x.shape and y.dtype == x.dtype
        np.testing.assert_array_equal(y, x)
    print("Tensor verification: PASSED (2 inputs)")


if __name__ == "__main__":
    main()
