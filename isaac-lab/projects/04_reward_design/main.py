from coursekit.io import csv_rows
samples=[]; previous=0.0
for t in range(20):
    error=0.5/(t+1)
    action=0.3 if t<10 else 0.05
    tracking=1.0-error**2
    effort=-0.04*action**2
    smoothness=-0.2*(action-previous)**2
    total=tracking+effort+smoothness
    samples.append({'step':t,'tracking':tracking,'effort':effort,'smoothness':smoothness,'reward':total})
    previous=action
csv_rows('04_reward_design','reward_terms.csv',samples)
print('Reward first,last:',round(samples[0]['reward'],3),round(samples[-1]['reward'],3))
