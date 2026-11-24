from pathlib import Path
from shutil import copy2
from ultralytics import YOLO
root=Path(__file__).resolve().parents[1]
# Run in a separate venv; first invocation downloads weights from Ultralytics.
path=YOLO("yolov8n.pt").export(format="onnx",imgsz=640,opset=13,dynamic=False,simplify=False,nms=False)
(root/"models").mkdir(exist_ok=True)
copy2(path,root/"models/yolov8n.onnx")
print("Exported models/yolov8n.onnx (COCO, 80 classes)")
