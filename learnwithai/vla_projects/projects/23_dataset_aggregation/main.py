import random
from vla_course.dataset import read_jsonl,split,oracle,features
from vla_course.ml import train,accuracy
from vla_course.util import ensure_dataset,output
records=read_jsonl(ensure_dataset())
parts=split(records)
baseline=train(parts['train'],epochs=80)
rng=random.Random(23)
corrections=[]
for i in range(160):
    # Expert visits near the goal, including edge cases underrepresented in random samples.
    x=rng.uniform(20,60);y=rng.uniform(15,45)
    goal=[min(79,max(0,x+rng.uniform(-12,12))),min(59,max(0,y+rng.uniform(-12,12)))]
    feats=features((x,y),goal,'red')
    corrections.append({'features':feats,'action':oracle(feats[0],feats[1])})
updated=train(parts['train']+corrections,epochs=80)
report={'original_test_accuracy':round(accuracy(baseline,parts['test']),3),
        'retrained_test_accuracy':round(accuracy(updated,parts['test']),3),
        'expert_corrections':len(corrections)}
print(report);output('23_dagger.json',report)
