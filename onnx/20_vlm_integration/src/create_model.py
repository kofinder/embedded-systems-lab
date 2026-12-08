import torch, onnx, numpy as np
from transformers import CLIPModel
from pipeline import ROOT,ART,MODEL,ID,prepare,scores
class Vision(torch.nn.Module):
    def __init__(self,m): super().__init__(); self.m=m
    def forward(self,pixel_values):
        return self.m.visual_projection(self.m.vision_model(pixel_values=pixel_values,return_dict=True).pooler_output)
class Text(torch.nn.Module):
    def __init__(self,m): super().__init__(); self.m=m
    def forward(self,input_ids,attention_mask):
        return self.m.text_projection(self.m.text_model(input_ids=input_ids,attention_mask=attention_mask,return_dict=True).pooler_output)
def main():
    ART.mkdir(parents=True,exist_ok=True); MODEL.mkdir(exist_ok=True)
    prompts=(ROOT/'data/prompts.txt').read_text().splitlines()
    if len(prompts)!=4 or not all(s.strip() for s in prompts): raise ValueError("provide four nonempty prompts")
    x,ids,mask=prepare(ROOT/'data/sample.png',prompts)
    m=CLIPModel.from_pretrained(ID,attn_implementation='eager').eval()
    v,t=Vision(m).eval(),Text(m).eval()
    a,b,c=map(torch.from_numpy,(x,ids,mask))
    with torch.no_grad():
        ve=v(a).numpy(); te=t(b,c).numpy(); scale=float(m.logit_scale.exp())
        for wrapper,args,name,inputs in [(v,(a,),'vlm_integration',['pixel_values']),(t,(b,c),'text_encoder',['input_ids','attention_mask'])]:
            torch.onnx.export(wrapper,args,str(MODEL/(name+'.onnx')),input_names=inputs,output_names=['embedding'],opset_version=18,dynamo=False)
            onnx.checker.check_model(str(MODEL/(name+'.onnx')),full_check=True)
    # Text batch fixed at the number of supplied prompts during export.
    np.savez(ART/'reference.npz',image=ve,text=te,scale=scale)
    (ART/'scale.txt').write_text(f'{scale:.17g}\n')
    np.savetxt(ART/'reference_image.txt',ve); np.savetxt(ART/'reference_text.txt',te)
    from prepare_inputs import write_inputs
    write_inputs(x,ids,mask,prompts)
    print(list(zip(prompts,*scores(ve,te,scale))))
if __name__=='__main__': main()
