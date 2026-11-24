import math
from coursekit.io import csv_rows
# Standard cartpole equations; this is a tiny reference model, NOT the Isaac Lab physics backend.
g=9.81; masscart=1.0; masspole=0.1; length=0.5; dt=0.02
x=0.0; vx=0.0; theta=0.12; omega=0.0; rows=[]
for i in range(200):
    force=-8.0*theta-2.0*omega # simplistic feedback, deliberately not optimal
    total=masscart+masspole
    temp=(force+masspole*length*omega**2*math.sin(theta))/total
    acc=(g*math.sin(theta)-math.cos(theta)*temp)/(length*(4/3-masspole*math.cos(theta)**2/total))
    xacc=temp-masspole*length*acc*math.cos(theta)/total
    x+=dt*vx;vx+=dt*xacc;theta+=dt*omega;omega+=dt*acc
    rows.append({'time':round((i+1)*dt,4),'cart_x_m':x,'angle_rad':theta,'force_n':force})
assert math.isfinite(theta)
csv_rows('02_cartpole_dynamics','trajectory.csv',rows)
print('Final cart position:',round(x,3),'angle:',round(theta,3))
