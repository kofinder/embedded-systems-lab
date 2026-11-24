from vla_course.vision import default_things,render,detect,box_overlay,save_ppm
from vla_course.util import OUT,output
frame=render(default_things()); objects=detect(frame)
assert len(objects)==3
print('Detected objects:',len(objects))
for d in objects: print(d.to_dict())
output('03_detections.json',[d.to_dict() for d in objects])
save_ppm(OUT/'03_boxes.ppm',box_overlay(frame,objects))
