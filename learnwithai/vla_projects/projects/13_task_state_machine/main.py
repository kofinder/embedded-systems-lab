from vla_course.control import World
from vla_course.vision import render,detect,default_things
from vla_course.language import parse
from vla_course.grounding import ground
from vla_course.planning import make_plan,execute
from vla_course.util import output
world=World()
inst=parse('pick the red ball and place on the right')
target=ground(detect(render(world.things.values())),inst)
logs=execute(world,make_plan(inst,target),'red_ball')
for log in logs: print(log['step'],log['state']['robot_xy'],'holding=',log['state']['held'])
assert world.things['red_ball'].x>60 and world.robot.held is None
output('13_fsm.json',logs)
