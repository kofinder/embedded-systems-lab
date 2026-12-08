from vla_course.language import parse
from vla_course.vision import render,default_things,detect
from vla_course.grounding import ground
objects=detect(render(default_things()))
for text in ('pick the red ball','inspect the blue box','move toward the green ball'):
    target=ground(objects,parse(text))
    print(text,'=>',target.to_dict())
