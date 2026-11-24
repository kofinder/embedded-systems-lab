from vla_course.dataset import read_jsonl,split,ACTIONS
from vla_course.ml import load_weights,predict,accuracy
from vla_course.util import ensure_dataset,ensure_policy,output
weights=load_weights(ensure_policy())
test=split(read_jsonl(ensure_dataset()))['test']
matrix={truth:{pred:0 for pred in ACTIONS} for truth in ACTIONS}
for r in test:
    label,confidence=predict(weights,r['features'])
    matrix[r['action']][label]+=1
result={'test_size':len(test),'accuracy':round(accuracy(weights,test),4),'confusion':matrix}
print('Holdout:',result)
output('21_metrics.json',result)
