import math
from coursekit.offline import write_json
joint_limits={"shoulder":(-1.2,1.2),"elbow":(-1.8,0.1)}
requests={"shoulder":1.9,"elbow":-3.0}
safe={}
for joint,target in requests.items():
    if not math.isfinite(target): raise ValueError("Invalid command")
    lo,hi=joint_limits[joint]
    safe[joint]=max(lo,min(hi,target))
write_json("08_joint_safety","validated_action.json",{"requested":requests,"safe":safe,"limits":joint_limits})
print("Safe commands:",safe)
