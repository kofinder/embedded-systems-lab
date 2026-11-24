import random,math
from coursekit.io import json_file
rng=random.Random(42);data=[]
for _ in range(300):
    error=rng.uniform(-1.0,1.0)
    expert_action=0.7*error-0.15+ rng.gauss(0.0,0.015)
    data.append((error,expert_action))
w=0.0;b=0.0;lr=0.08
for epoch in range(400):
    gw=sum(2*(w*x+b-y)*x for x,y in data)/len(data)
    gb=sum(2*(w*x+b-y) for x,y in data)/len(data)
    w-=lr*gw;b-=lr*gb
mse=sum((w*x+b-y)**2 for x,y in data)/len(data)
assert abs(w-0.7)<0.03 and mse<0.002
json_file('16_behavior_cloning','policy.json',{'weight':w,'bias':b,'train_mse':mse,'observations':'relative target error','action':'delta joint radians'})
print('Learned weight,bias:',round(w,4),round(b,4),'MSE:',round(mse,6))
