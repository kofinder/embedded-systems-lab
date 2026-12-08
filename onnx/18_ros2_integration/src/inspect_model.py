from pathlib import Path
import onnx
m=onnx.load(Path(__file__).resolve().parents[1]/'model/ros2_integration.onnx')
onnx.checker.check_model(m,full_check=True)
print(m)
