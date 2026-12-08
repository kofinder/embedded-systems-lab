from vla_course.dataset import read_jsonl,split,write_jsonl
from vla_course.util import ensure_dataset,OUT
parts=split(read_jsonl(ensure_dataset()))
ids=[{r['episode_id'] for r in records} for records in parts.values()]
assert all(not (a & b) for i,a in enumerate(ids) for b in ids[i+1:])
for part,records in parts.items():
    path=write_jsonl(OUT/'dataset'/f'{part}.jsonl',records)
    print(part,len(records),len({r['episode_id'] for r in records}),'episodes',path)
