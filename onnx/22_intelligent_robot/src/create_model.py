from pathlib import Path
import torch, onnx
from training import train, observe
root=Path(__file__).resolve().parents[1]
m=train(); x=tuple(torch.from_numpy(a) for a in observe(3,17,'move to red',0.,0.))
p=root/'model/intelligent_robot.onnx'; p.parent.mkdir(exist_ok=True)
torch.onnx.export(m,x,str(p),input_names=['image','language','state'],output_names=['action'],opset_version=18,dynamo=True,external_data=False)
onnx.checker.check_model(str(p),full_check=True)
print(p)
