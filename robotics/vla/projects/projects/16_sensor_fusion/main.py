import random,statistics
rng=random.Random(16);target=35.0
sigma_a=4.;sigma_b=2.
errors_a=[];errors_fused=[]
for _ in range(1000):
    a=target+rng.gauss(0,sigma_a); b=target+rng.gauss(0,sigma_b)
    fused=(a/sigma_a**2+b/sigma_b**2)/(1/sigma_a**2+1/sigma_b**2)
    errors_a.append((a-target)**2);errors_fused.append((fused-target)**2)
print('Camera A RMSE:',round(statistics.mean(errors_a)**.5,3))
print('Fused RMSE:',round(statistics.mean(errors_fused)**.5,3))
assert statistics.mean(errors_fused)<statistics.mean(errors_a)
