import math
from coursekit.sim_core import IsaacSession
from coursekit.offline import write_json
instruction="move the robot to the blue cube"
# This is an instructional rule-based policy, NOT a pretrained VLA foundation model.
def policy(text):
    if "blue cube" in text.lower(): return (0.9,0.4)
    raise ValueError("Unknown target: stop safely instead of guessing")
goal=policy(instruction)
with IsaacSession("30_vla_task_pipeline") as sim:
    sim.ground()
    sim.cube("TargetBlueCube",(goal[0],goal[1],0.25),0.32,(0.1,0.2,0.95))
    sim.group("Robot",(0,0,0.35))
    sim.cube("Robot/Body",(0,0,0),0.3,(0.7,0.7,0.7))
    poses=[]
    for i in range(60):
        ratio=(i+1)/60
        x,y=goal[0]*ratio,goal[1]*ratio
        sim.translate("Robot",(x,y,0.35))
        poses.append({"step":i,"x_m":x,"y_m":y})
        sim.step(1)
    write_json("30_vla_task_pipeline","policy_trace.json",{"instruction":instruction,"goal_xy_m":goal,"trace":poses})
