import math
from coursekit.io import csv_rows
angle=0.0;speed=0.0;goal=0.7;kp=10.0;kd=2.5;dt=0.01
inertia=0.2;damping=0.25;rows=[]
for k in range(400):
    torque=max(-3.0,min(3.0,kp*(goal-angle)-kd*speed))
    acceleration=(torque-damping*speed)/inertia
    speed+=acceleration*dt;angle+=speed*dt
    rows.append({'time_s':round(k*dt,3),'position_rad':angle,'velocity_rad_s':speed,'torque_nm':torque})
assert abs(angle-goal)<0.03, f'PD did not settle: {angle}'
csv_rows('03_pd_joint_control','pd_trace.csv',rows)
print('Settled joint angle:',round(angle,4),'rad')
