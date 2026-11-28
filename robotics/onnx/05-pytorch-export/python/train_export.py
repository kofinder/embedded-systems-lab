from pathlib import Path
import torch
from torch import nn
import numpy as np
import onnx
import onnxruntime as ort
root=Path(__file__).resolve().parents[1]; out=root/"models"; out.mkdir(exist_ok=True)
torch.manual_seed(42); torch.set_num_threads(1)
x=torch.linspace(-2,2,128).reshape(-1,1); y=2*x+3
model=nn.Linear(1,1); opt=torch.optim.SGD(model.parameters(),lr=.1)
for epoch in range(200):
    opt.zero_grad(); loss=nn.functional.mse_loss(model(x),y); loss.backward(); opt.step()
model.eval(); torch.save(model.state_dict(),out/"linear.pt")
# Modern exporter, dynamic batch. Requires torch >= 2.6 and onnxscript.
example=torch.zeros(2,1); batch=torch.export.Dim("batch",min=1,max=1024)
torch.onnx.export(model,(example,),str(out/"trained.onnx"),input_names=["x"],output_names=["y"],
                  dynamo=True,dynamic_shapes=({0:batch},),opset_version=18,external_data=False)
onnx.checker.check_model(str(out/"trained.onnx"))
s=ort.InferenceSession(str(out/"trained.onnx"),providers=["CPUExecutionProvider"])
for test in [torch.tensor([[5.0]]),torch.tensor([[-2.0],[0.0],[3.0]])]:
    with torch.no_grad(): expected=model(test).numpy()
    actual=s.run(None,{"x":test.numpy()})[0]
    np.testing.assert_allclose(actual,expected,atol=1e-5,rtol=1e-5)
    np.testing.assert_allclose(actual,2*test.numpy()+3,atol=1e-3,rtol=1e-3)
    print("input:",test.flatten().tolist(),"output:",actual.ravel())
print("Final loss:",loss.item(),"PASS: export parity")
