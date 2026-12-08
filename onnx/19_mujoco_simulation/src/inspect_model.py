from pathlib import Path
import onnx
p=Path(__file__).resolve().parents[1]/'model'/'mujoco_simulation.onnx'
m=onnx.load(p); onnx.checker.check_model(m,full_check=True)
print(m.graph); print('IR',m.ir_version,'bytes',p.stat().st_size)
