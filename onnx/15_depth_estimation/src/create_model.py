import torch
import onnx
from transformers import AutoModelForDepthEstimation
from pipeline import ROOT, preprocess, read_image, save_result, validate_depth
import numpy as np

class DepthWrapper(torch.nn.Module):
    def __init__(self, model):
        super().__init__()
        self.model=model
    def forward(self, image):
        return self.model(pixel_values=image).predicted_depth

def main():
    folder=ROOT/'build/depth_artifacts'; folder.mkdir(parents=True,exist_ok=True)
    image=read_image(ROOT/'data/sample.png')
    x=preprocess(image)
    model=DepthWrapper(AutoModelForDepthEstimation.from_pretrained('depth-anything/Depth-Anything-V2-Small-hf', attn_implementation='eager')).eval()
    with torch.inference_mode():
        y=model(torch.from_numpy(x)).numpy()
    validate_depth(y)
    path=ROOT/'model/depth_estimation.onnx'; path.parent.mkdir(exist_ok=True)
    # Fixed shape and eager attention simplify the educational export.
    torch.onnx.export(model,(torch.from_numpy(x),),str(path),input_names=['image'],output_names=['depth'],opset_version=18,dynamo=False)
    onnx.checker.check_model(str(path),full_check=True)
    x.astype('<f4').tofile(folder/'reference_input.f32')
    save_result(folder,'pytorch_sample',image,y)
    print('Exported',path,'reference range',float(y.min()),float(y.max()))
if __name__=='__main__': main()
