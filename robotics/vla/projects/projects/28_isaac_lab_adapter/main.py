from vla_course.util import output
JOINTS=['shoulder','elbow','wrist']
LIMITS=[(-1.4,1.4),(0.0,2.2),(-1.0,1.0)]
command={'shoulder':0.3,'elbow':2.6,'wrist':-0.2}
values=[];warnings=[]
for name,(low,high) in zip(JOINTS,LIMITS):
    desired=command[name]
    target=max(low,min(high,desired))
    if desired!=target:warnings.append(f'{name}: limited {desired} -> {target}')
    values.append(target)
packet={'action_type':'joint_position_target','units':'radians','joint_names':JOINTS,
        'targets':values,'warnings':warnings,'execution':'DRY_RUN'}
print(packet)
output('28_isaac_adapter.json',packet)
