from coursekit.offline import write_csv
import math
start=0.0; goal=1.4; duration=2.0
rows=[]
for k in range(101):
    t=k*duration/100; u=t/duration
    s=10*u**3-15*u**4+6*u**5
    ds=(30*u**2-60*u**3+30*u**4)/duration
    rows.append({"time_s":round(t,4),"position_rad":round(start+(goal-start)*s,6),"velocity_rad_s":round((goal-start)*ds,6)})
write_csv("05_quintic_trajectory","joint_trajectory.csv",rows[0].keys(),rows)
