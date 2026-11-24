import json
from coursekit.offline import output
p=output("09_vla_dataset","demonstrations.jsonl")
with p.open("w",encoding="utf-8") as f:
    for i in range(12):
        goal=[0.25,0.0,0.3]
        obs={"camera_id":"front","object_xyz_m":[0.1+i*0.01,0.0,0.3],"joint_positions_rad":[i*0.01,-i*0.005]}
        action={"type":"cartesian_delta","delta_xyz_m":[0.01,0.0,0.0],"gripper":"open" if i<10 else "close"}
        f.write(json.dumps({"instruction":"move toward the cube and grasp it","observation":obs,"action":action,"goal_xyz_m":goal})+"\n")
print("Wrote",p)
