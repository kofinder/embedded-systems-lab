import math
from coursekit.offline import write_csv
radius=0.05; axle=0.28; dt=0.02
x=y=yaw=0.0; rows=[]
for k in range(200):
    wl=8.0; wr=8.0 if k<100 else 11.0
    v=radius*(wr+wl)/2.0; w=radius*(wr-wl)/axle
    yaw+=w*dt; x+=v*math.cos(yaw)*dt; y+=v*math.sin(yaw)*dt
    rows.append({"t":round((k+1)*dt,2),"x":round(x,4),"y":round(y,4),"yaw_rad":round(yaw,4)})
write_csv("06_differential_drive","odometry.csv",rows[0].keys(),rows)
print("Final estimated pose:",rows[-1])
