import argparse
from vla_course.vision import render,detect,box_overlay,save_ppm
from vla_course.control import World
from vla_course.language import parse
from vla_course.grounding import ground
from vla_course.planning import make_plan,execute
from vla_course.util import OUT,output
parser=argparse.ArgumentParser()
parser.add_argument('instruction',nargs='*',default=['pick','the','red','ball','and','place','on','the','right'])
args=parser.parse_args()
text=' '.join(args.instruction)
world=World()
frame=render(world.things.values())
save_ppm(OUT/'30_before.ppm',frame)
inst=parse(text)
if inst.intent not in ('pick','pick_place','inspect'):
    raise SystemExit('Capstone requires a pick, pick-place or inspect instruction')
detections=detect(frame)
target=ground(detections,inst)
# Link chosen image instance to world object by palette + center matching.
candidates=[t for t in world.things.values() if t.color==target.color]
thing=min(candidates,key=lambda t:(t.x-target.cx)**2+(t.y-target.cy)**2)
plan=make_plan(inst,target)
trace=execute(world,plan,thing.name)
after=render(world.things.values())
save_ppm(OUT/'30_after.ppm',after)
success=(inst.intent=='inspect') or (inst.intent=='pick' and world.robot.held==thing.name) or (
    inst.intent=='pick_place' and world.robot.held is None and
    (world.things[thing.name].x>58 if inst.destination=='right' else
     world.things[thing.name].x<22 if inst.destination=='left' else
     28<=world.things[thing.name].x<=52))
report={'instruction':text,'intent':inst.intent,'grounded_object':thing.name,
        'plan':[s.to_dict() for s in plan],'trace':trace,
        'final_state':world.state(),'task_success':success,
        'disclaimer':'Synthetic colors, hand-written planner; not a pretrained foundation VLA model'}
output('30_capstone.json',report)
print('Grounded:',thing.name,'Plan:',[s.name for s in plan])
print('Final:',world.state())
print('Task success:',success,'Saved: outputs/30_before.ppm, 30_after.ppm, 30_capstone.json')
assert success
