import random,math
from coursekit.io import json_file
rng=random.Random(123)
# One-step contextual bandit: state is signed goal direction. Action {left,right}.
w=0.0;alpha=0.06;baseline=0.0
for ep in range(4000):
    state=1.0 if rng.random()<0.5 else -1.0
    probability=1.0/(1.0+math.exp(-w*state))
    action=1 if rng.random()<probability else 0
    reward=1.0 if (action==1)==(state>0) else -1.0
    advantage=reward-baseline
    # Score function for a Bernoulli logistic policy.
    w+=alpha*advantage*(action-probability)*state
    baseline=0.99*baseline+0.01*reward
p_right=1/(1+math.exp(-w))
assert p_right>0.90
json_file('17_reinforce_policy_gradient','bandit_policy.json',{'w':w,'p_right_given_right_target':p_right})
print('Correct action probability:',round(p_right,4))
