from coursekit.io import json_file
r=[0.2,0.1,0.5,1.0];v=[0.5,0.6,0.4,0.3,0.0];done=[False,False,False,True]
gamma=0.99;lam=0.95;gae=0.0;adv=[0.0]*len(r)
for t in reversed(range(len(r))):
    keep=0.0 if done[t] else 1.0
    delta=r[t]+gamma*v[t+1]*keep-v[t]
    gae=delta+gamma*lam*keep*gae
    adv[t]=gae
assert abs(adv[-1]-(r[-1]-v[-2]))<1e-10
json_file('14_gae_advantages','gae.json',{'rewards':r,'values':v,'advantages':adv,'value_targets':[a+b for a,b in zip(adv,v)]})
print('GAE:',[round(x,4) for x in adv])
