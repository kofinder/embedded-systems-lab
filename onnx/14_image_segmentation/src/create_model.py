"""Download official YOLOv8n-seg weights, export, and verify against eager PyTorch."""
from pathlib import Path
import os
import shutil
import numpy as np
import torch
import onnx
import onnxruntime as ort
from ultralytics import YOLO
from pipeline import *
ROOT=Path(__file__).resolve().parents[1]
ART=ROOT/'build'/'segmentation_artifacts'
MODEL=ROOT/'model'/'image_segmentation.onnx'

def main():
    ART.mkdir(parents=True,exist_ok=True); MODEL.parent.mkdir(exist_ok=True)
    # Bare official checkpoint name permits Ultralytics' built-in download.
    old=Path.cwd(); os.chdir(ART)
    try:
        detector=YOLO('yolov8n-seg.pt')
        if detector.task!='segment' or len(detector.names)!=CLASSES:
            raise RuntimeError('Expected COCO YOLOv8n-seg detector')
        names=[detector.names[i] for i in range(CLASSES)]
        image=read_image(ROOT/'data'/'sample.png'); x,g=preprocess(image)
        torch.set_num_threads(1)
        net=detector.model.cpu().float().eval()
        with torch.inference_mode():
            pred=net(torch.from_numpy(x))
            # Eager outputs may nest prototypes inside tuples or dictionaries.
            def tensors(v):
                if isinstance(v,torch.Tensor): yield v
                elif isinstance(v,(tuple,list)):
                    for item in v: yield from tensors(item)
                elif isinstance(v,dict):
                    for item in v.values(): yield from tensors(item)
            all_tensors=list(tensors(pred))
            def find(shape):
                for v in all_tensors:
                    if tuple(v.shape)==shape: return v.detach().cpu().numpy().copy()
                raise RuntimeError(f'Eager YOLO output missing {shape}; check Ultralytics version')
            ref,proto=find(OUTPUT_SHAPE),find(PROTO_SHAPE)
        detections=decode(ref,g)
        # Use official exporter, raw one-to-many output, no embedded NMS.
        exported=Path(detector.export(format='onnx',imgsz=SIZE,batch=1,device='cpu',
                                       dynamic=False,simplify=False,half=False,nms=False,opset=17)).resolve()
        onnx.checker.check_model(str(exported),full_check=True)
        session=ort.InferenceSession(str(exported),providers=['CPUExecutionProvider'])
        inp,out=ports(session)
        actual,actual_proto=session.run(out,{inp:x})
        verify_raw(actual,ref,actual_proto,proto)
        (ART/'labels.txt').write_text('\n'.join(names)+'\n',encoding='utf-8')
        x.astype('<f4').tofile(ART/'reference_input.f32')
        ref.astype('<f4').tofile(ART/'reference_raw.f32')
        proto.astype('<f4').tofile(ART/'reference_proto.f32')
        save_results(image,detections,ref,proto,g,names,ART,'pytorch_sample')
        shutil.copyfile(exported,MODEL)
        print('PyTorch/ORT raw parity PASSED:',MODEL)
    finally: os.chdir(old)

if __name__=='__main__': main()
