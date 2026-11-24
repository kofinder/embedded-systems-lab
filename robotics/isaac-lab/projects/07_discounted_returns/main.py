from coursekit.io import json_file
rewards=[0.0,0.1,0.1,1.0];gamma=0.97; G=0;returns=[]
for reward in reversed(rewards):
    G=reward+gamma*G
    returns.append(G)
returns=list(reversed(returns))
assert abs(returns[-1]-1)<1e-10
json_file('07_discounted_returns','returns.json',{'rewards':rewards,'gamma':gamma,'returns':returns})
print('Returns:',[round(x,4) for x in returns])
