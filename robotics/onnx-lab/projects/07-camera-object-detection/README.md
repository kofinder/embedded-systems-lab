# Project 07 — Camera and object detection

## Setup and smoke test
```bash
sudo apt install -y libopencv-dev
./run.sh
```
Expected `PASS` and `fixture_output.png`. The tiny deterministic fixture checks RGB preprocessing, tensor layout, scores, coordinate mapping and class-wise NMS. It is not a trained object detector. No webcam or network needed for this test once OpenCV is installed.

## Real YOLOv8n image / webcam inference
```bash
source ../env.sh
python3 -m venv "$ROBOT_WS/.venvs/onnx-yolo"
Y="$ROBOT_WS/.venvs/onnx-yolo/bin/python"
"$Y" -m pip install ultralytics onnx onnxruntime
"$Y" python/export_yolo.py
./build/detect image models/yolov8n.onnx /absolute/path/to/photo.jpg
./build/detect camera models/yolov8n.onnx 0
```
First export downloads pretrained weights. Image mode saves `detections.png`; webcam needs a display and camera permission, press q or Esc. Output labels are COCO numeric class IDs. Supports only raw, FP32, static 640×640 YOLOv8 detection output (84 features, no objectness column, no embedded NMS). Other YOLO variants need different decoding. Check Ultralytics license before distribution/commercial use. Use your own camera/image with consent. No motion actuation.
