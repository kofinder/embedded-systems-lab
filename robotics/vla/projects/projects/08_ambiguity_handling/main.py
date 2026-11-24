from vla_course.vision import Thing,render,detect
from vla_course.language import parse
from vla_course.grounding import ground,GroundingError
objects=detect(render([Thing('a','red',20,25),Thing('b','red',50,25)]))
for text in ('pick the red ball','pick the leftmost red ball'):
    try: print(text,'=>',ground(objects,parse(text)).to_dict())
    except GroundingError as exc: print(text,'=> NO ACTION:',exc)
