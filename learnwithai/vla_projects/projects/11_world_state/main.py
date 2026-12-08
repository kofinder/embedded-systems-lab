from vla_course.control import World
from vla_course.vision import render,detect,default_things
from vla_course.language import parse
from vla_course.grounding import ground
from vla_course.util import output
w=World(); target=ground(detect(render(default_things())),parse('inspect the green ball'))
trajectory=[]
for _ in range(25):
    reached=w.move(target.cx,target.cy,step=3)
    trajectory.append(w.state())
    if reached:break
print('States recorded:',len(trajectory),'Final:',trajectory[-1])
output('11_trajectory.json',trajectory)
