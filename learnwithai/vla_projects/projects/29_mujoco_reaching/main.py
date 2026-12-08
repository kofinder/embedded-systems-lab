import math
from pathlib import Path
try:
    import mujoco
except ImportError:
    raise SystemExit('MuJoCo not found. Use robotics/.venvs/mujoco/bin/python or set VLA_PYTHON to that interpreter.')
from vla_course.vision import Thing,detect,render,W,H
from vla_course.language import parse
from vla_course.grounding import ground
from vla_course.util import output
model_path=Path(__file__).with_name('model.xml')
model=mujoco.MjModel.from_xml_path(str(model_path))
data=mujoco.MjData(model)
# Calibrated toy overhead camera maps world x/y [-1,1] to 80x60 pixels.
world_target=(.65,-.45)
pixel=((world_target[0]+1)*.5*(W-1),(1-world_target[1])*.5*(H-1))
red=Thing('target','red',round(pixel[0]),round(pixel[1]),4)
observation=detect(render([red]))
match=ground(observation,parse('reach toward the red ball'))
goal_x=(match.cx/(W-1))*2-1
goal_y=1-(match.cy/(H-1))*2
positions=[]
for i in range(300):
    data.ctrl[0]=goal_x;data.ctrl[1]=goal_y
    mujoco.mj_step(model,data)
    if i%30==0:positions.append([float(data.qpos[0]),float(data.qpos[1])])
error=math.hypot(data.qpos[0]-goal_x,data.qpos[1]-goal_y)
print('MuJoCo version:',mujoco.__version__)
print('Target:',round(goal_x,3),round(goal_y,3),'Reached:',data.qpos[:2].tolist(), 'error:',round(error,4))
assert error<.05
output('29_mujoco_rollout.json',{'target':[goal_x,goal_y],'error':error,'trace':positions})
