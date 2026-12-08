import random
from coursekit.io import json_file
rng=random.Random(110);rows=[]
for ep in range(40):
    rows.append({'episode':ep,'mass_kg':round(rng.uniform(0.5,1.5),4),
        'friction':round(rng.uniform(0.3,1.2),4),
        'motor_strength':round(rng.uniform(0.7,1.3),4),
        'sensor_noise_std':round(rng.uniform(0.0,0.04),5)})
assert len(rows)==40
json_file('10_domain_randomization','domain_parameters.json',rows)
