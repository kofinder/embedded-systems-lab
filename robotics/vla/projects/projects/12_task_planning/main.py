from vla_course.vision import default_things,detect,render
from vla_course.language import parse
from vla_course.grounding import ground
from vla_course.planning import make_plan
from vla_course.util import output
inst=parse('pick the red ball and place on the right')
target=ground(detect(render(default_things())),inst)
steps=make_plan(inst,target)
print('Intent:',inst.intent)
for i,step in enumerate(steps,1): print(i,step)
output('12_plan.json',[s.to_dict() for s in steps])
