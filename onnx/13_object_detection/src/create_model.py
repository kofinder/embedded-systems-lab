"""Download official YOLOv8n weights, export, and verify against eager PyTorch."""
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
ART=ROOT/'build'/'detection_artifacts'
MODEL=ROOT/'model'/'object_detection.onnx'

def main():
    ART.mkdir(parents=True,exist_ok=True); MODEL.parent.mkdir(exist_ok=True)
    # Bare official checkpoint name permits Ultralytics' built-in download.
    old=Path.cwd(); os.chdir(ART)
    try:
        detector=YOLO('yolov8n.pt')
        if detector.task!='detect' or len(detector.names)!=CLASSES:
            raise RuntimeError('Expected COCO YOLOv8n detector')
        names=[detector.names[i] for i in range(CLASSES)]
        image=read_image(ROOT/'data'/'sample.png'); x,g=preprocess(image)
        torch.set_num_threads(1)
        net=detector.model.cpu().float().eval()
        with torch.inference_mode():
            pred=net(torch.from_numpy(x))
            if isinstance(pred,(tuple,list)): pred=pred[0]
            ref=pred.detach().cpu().numpy().copy()
        detections=decode(ref,g)
        # Use official exporter, raw one-to-many output, no embedded NMS.
        exported=Path(detector.export(format='onnx',imgsz=SIZE,batch=1,device='cpu',
                                       dynamic=False,simplify=False,half=False,nms=False,opset=17)).resolve()
        onnx.checker.check_model(str(exported),full_check=True)
        session=ort.InferenceSession(str(exported),providers=['CPUExecutionProvider'])
        inp,out=session.get_inputs(),session.get_outputs()
        if len(inp)!=1 or len(out)!=1 or tuple(inp[0].shape)!=INPUT_SHAPE or tuple(out[0].shape)!=OUTPUT_SHAPE or inp[0].type!='tensor(float)' or out[0].type!='tensor(float)':
            raise RuntimeError('Export interface differs from YOLOv8 raw contract')
        actual=session.run([out[0].name],{inp[0].name:x})[0]
        verify_raw(actual,ref)
        (ART/'labels.txt').write_text('\n'.join(names)+'\n',encoding='utf-8')
        x.astype('<f4').tofile(ART/'reference_input.f32')
        ref.astype('<f4').tofile(ART/'reference_raw.f32')
        save_results(image,detections,names,ART,'pytorch_sample')
        shutil.copyfile(exported,MODEL)
        print('PyTorch/ORT raw parity PASSED:',MODEL)
    finally: os.chdir(old)

if __name__=='__main__': main()
