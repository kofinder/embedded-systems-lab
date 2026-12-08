import random,statistics
from coursekit.io import json_file
rng=random.Random(22)
def evaluate(policy,episodes=200):
    wins=0;returns=[];violations=0
    for _ in range(episodes):
        goal=rng.choice([-1.0,1.0]);a=policy(goal)
        wins+=int((a>0)==(goal>0));violations+=int(abs(a)>1.0)
        returns.append(1.0-abs(a-goal))
    return {'success_rate':wins/episodes,'mean_reward':statistics.mean(returns),'unsafe_action_count':violations}
result={'random':evaluate(lambda goal:rng.choice([-1.0,1.0])),
        'expert':evaluate(lambda goal:goal),
        'poor':evaluate(lambda goal:-goal)}
assert result['expert']['success_rate']==1
json_file('18_policy_evaluation','evaluation.json',result)
print(result)
