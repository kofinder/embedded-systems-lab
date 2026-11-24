from vla_course.dataset import read_jsonl,split
from vla_course.ml import train,accuracy,save_weights
from vla_course.util import ensure_dataset,OUT
parts=split(read_jsonl(ensure_dataset()))
weights=train(parts['train'],epochs=130)
path=save_weights(OUT/'models'/'toy_policy.json',weights)
print('Train accuracy:',round(accuracy(weights,parts['train']),3))
print('Validation accuracy:',round(accuracy(weights,parts['val']),3))
print('Saved weights:',path)
