from vla_course.dataset import read_jsonl,validate_record
from vla_course.util import ensure_dataset
records=read_jsonl(ensure_dataset())
bad={'id':'corrupted','action':'TELEPORT','features':[0,1]}
tests=records+[bad]
invalid=[(i,validate_record(r)) for i,r in enumerate(tests) if validate_record(r)]
print('Checked:',len(tests),'Invalid:',invalid)
assert len(invalid)==1
