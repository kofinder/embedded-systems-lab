import math
from vla_course.control import World,Robot
from vla_course.vision import detect,render,default_things
from vla_course.grounding import ground
from vla_course.language import parse
world=World(robot=Robot(x=5,y=52))
target=ground(detect(render(default_things())),parse('inspect the blue box'))
for i in range(30):
    done=world.move(target.cx,target.cy,step=4)
    if i%3==0 or done: print(f'step={i:02d} pos=({world.robot.x:.1f},{world.robot.y:.1f})')
    if done: break
assert math.hypot(world.robot.x-target.cx,world.robot.y-target.cy)<4.1
