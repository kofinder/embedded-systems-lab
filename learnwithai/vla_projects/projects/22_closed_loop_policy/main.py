import math
from vla_course.dataset import features
from vla_course.ml import load_weights,predict
from vla_course.util import ensure_policy,output
from vla_course.vision import W,H
weights=load_weights(ensure_policy())
robot=[5.0,50.0];target=[58.0,12.0];trajectory=[]
step_size=2.5
moves={'RIGHT':(1,0),'LEFT':(-1,0),'UP':(0,-1),'DOWN':(0,1),'HOLD':(0,0)}
for t in range(150):
    label,conf=predict(weights,features(robot,target,'blue'))
    dx,dy=moves[label]
    if label=='HOLD': break
    robot[0]=min(W-1,max(0,robot[0]+dx*step_size))
    robot[1]=min(H-1,max(0,robot[1]+dy*step_size))
    trajectory.append({'t':t,'position':robot[:],'action':label,'confidence':conf})
    if math.dist(robot,target)<5:break
error=math.dist(robot,target)
print('End-effector position:',robot,'Target:',target,'Error px:',round(error,2),'Steps:',len(trajectory))
assert error<10, 'Policy did not converge; inspect policy classifier and dataset distribution'
output('22_rollout.json',trajectory)
