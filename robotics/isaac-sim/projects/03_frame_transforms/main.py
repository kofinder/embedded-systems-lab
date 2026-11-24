import math
from coursekit.offline import write_json
base=(1.0, 2.0, math.radians(90))  # x, y, yaw in world
sensor=(0.25, 0.0)                # sensor in base frame
x=base[0]+math.cos(base[2])*sensor[0]-math.sin(base[2])*sensor[1]
y=base[1]+math.sin(base[2])*sensor[0]+math.cos(base[2])*sensor[1]
write_json("03_frame_transforms","frames.json",{"world_T_base":base,"base_p_sensor":sensor,"world_p_sensor":[x,y]})
print(f"Sensor world position: ({x:.3f}, {y:.3f})")
