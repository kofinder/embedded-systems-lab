"""Helpers using Python's standard library only (no Isaac Sim required)."""
from __future__ import annotations
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def output(project: str, filename: str) -> Path:
    target = ROOT / "outputs" / project / filename
    target.parent.mkdir(parents=True, exist_ok=True)
    return target

def write_json(project: str, filename: str, data) -> Path:
    target = output(project, filename)
    target.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {target}")
    return target

def write_csv(project: str, filename: str, fieldnames, rows) -> Path:
    target = output(project, filename)
    with target.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {target}")
    return target

def usd_scene(objects) -> str:
    """Emit a small, self-contained ASCII USD stage of built-in primitive shapes."""
    parts = []
    for o in objects:
        kind = o.get("kind", "Cube")
        if kind not in {"Cube", "Sphere"}:
            raise ValueError("Only Cube and Sphere are supported in this lesson")
        name = o["name"]
        if not name.replace("_", "").isalnum():
            raise ValueError(f"Invalid USD prim identifier: {name}")
        x, y, z = o["position"]
        size = float(o.get("size", 0.3))
        parts.append(f"""    def {kind} "{name}"
    {{
        double {"radius" if kind == "Sphere" else "size"} = {size}
        double3 xformOp:translate = ({x}, {y}, {z})
        uniform token[] xformOpOrder = ["xformOp:translate"]
    }}""")
    return '#usda 1.0\n(\n    defaultPrim = "World"\n    metersPerUnit = 1\n    upAxis = "Z"\n)\n\ndef Xform "World"\n{\n' + '\n\n'.join(parts) + '\n}\n'

def write_usda(project: str, objects) -> Path:
    p = output(project, "scene.usda")
    p.write_text(usd_scene(objects), encoding="utf-8")
    print(f"Wrote {p} (open in Isaac Sim on a supported RTX workstation)")
    return p
