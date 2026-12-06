"""Train PyTorch model and export ONNX; generate cross-language fixtures."""
import json
import os
from pathlib import Path
import onnx
import torch
from network import train, cases

ROOT = Path(__file__).resolve().parents[1]
ARTIFACTS = ROOT / "build" / "conversion_artifacts"
MODEL = ROOT / "model" / "conversion.onnx"


def main():
    mode = os.environ.get("EXPORT_MODE", "modern")
    if mode not in ("modern", "legacy"):
        raise ValueError("EXPORT_MODE must be modern or legacy")
    ARTIFACTS.mkdir(parents=True, exist_ok=True)
    MODEL.parent.mkdir(parents=True, exist_ok=True)
    model, losses, mse = train()
    example = torch.zeros(2, 3, dtype=torch.float32)
    # Stage the ONNX file first: do not replace the baseline if export fails.
    staged = ARTIFACTS / "staged.onnx"
    with torch.no_grad():
        if mode == "modern":
            torch.onnx.export(
                model, (example,), str(staged), dynamo=True,
                input_names=["X"], output_names=["Y"], opset_version=18,
                dynamic_shapes=({0: torch.export.Dim("N", min=1)},),
                external_data=False,
            )
        else:
            torch.onnx.export(
                model, (example,), str(staged), dynamo=False,
                input_names=["X"], output_names=["Y"], opset_version=13,
                dynamic_axes={"X": {0: "N"}, "Y": {0: "N"}},
                export_params=True, keep_initializers_as_inputs=False,
            )
    exported = onnx.load(staged)
    # Keep the exporter-selected IR version. Never relabel it to force compatibility.
    onnx.checker.check_model(exported, full_check=True)
    assert [v.name for v in exported.graph.input] == ["X"]
    assert [v.name for v in exported.graph.output] == ["Y"]
    for value, features in [(exported.graph.input[0], 3), (exported.graph.output[0], 2)]:
        dims = value.type.tensor_type.shape.dim
        assert len(dims) == 2 and dims[0].WhichOneof("value") != "dim_value"
        assert dims[1].dim_value == features
    torch.save(model.state_dict(), ARTIFACTS / "weights.pt")
    (ARTIFACTS / "training.json").write_text(json.dumps({
        "torch_version": torch.__version__, "export_mode": mode,
        "loss": losses, "heldout_mse": mse,
    }, indent=2))
    # A small whitespace-separated test fixture: case count, then N, X, Y.
    # C++ consumes PyTorch results without linking to PyTorch or reading a .pt file.
    with (ARTIFACTS / "reference.txt").open("w") as f, torch.no_grad():
        inputs = cases()
        print(len(inputs), file=f)
        for x in inputs:
            print(x.shape[0], file=f)
            print(*[format(v, ".9g") for v in x.flatten().tolist()], file=f)
            print(*[format(v, ".9g") for v in model(x).flatten().tolist()], file=f)
    onnx.save_model(exported, MODEL, save_as_external_data=False)
    staged.unlink()
    print(f"Exported {MODEL} ({MODEL.stat().st_size} bytes), mode={mode}")
    print("IR:", exported.ir_version, "opsets:", [(o.domain, o.version) for o in exported.opset_import])
    print("Run make inspect, then make run MODE=python to verify conversion.")

if __name__ == "__main__":
    main()
