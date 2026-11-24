from vla_course.vision import default_things,render,detect,W,H
from vla_course.util import output
result=[]
for d in detect(render(default_things())):
    result.append({'color':d.color,'center_normalized':[round(d.cx/W,3),round(d.cy/H,3)],
       'area_fraction':round(d.area/(W*H),4),'aspect':round(d.width/d.height,3),'shape_guess':d.shape})
print(result)
output('04_features.json',result)
