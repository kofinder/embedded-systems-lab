from vla_course.dataset import generate,write_jsonl
from vla_course.util import OUT
records=generate(240,seed=17)
path=write_jsonl(OUT/'dataset'/'episodes.jsonl',records)
print('Dataset:',path)
print('Samples:',len(records),'Episodes:',len({r['episode_id'] for r in records}))
print('First instruction:',records[0]['instruction'],'Expert action:',records[0]['action'])
