import random
from coursekit.offline import write_json
rng=random.Random(42)
samples=[]
for i in range(20):
    samples.append({"episode":i,"friction":round(rng.uniform(0.4,1.1),3),"mass_kg":round(rng.uniform(0.1,1.0),3),"light_intensity":round(rng.uniform(500,1800),1),"object_x":round(rng.uniform(-0.6,0.6),3)})
write_json("07_domain_randomization","scene_parameters.json",samples)
