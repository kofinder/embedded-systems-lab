import random
rng=random.Random(14)
truth_x=42.0; estimate=None; raw_error=filtered_error=0
for t in range(30):
    noisy=truth_x+rng.gauss(0,5)
    estimate=noisy if estimate is None else .25*noisy+.75*estimate
    raw_error+=abs(noisy-truth_x)
    filtered_error+=abs(estimate-truth_x)
    if t%5==0:print(t,'noisy=',round(noisy,2),'filtered=',round(estimate,2))
print('Mean errors:',round(raw_error/30,2),round(filtered_error/30,2))
assert filtered_error<raw_error
