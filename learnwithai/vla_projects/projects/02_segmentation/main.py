from vla_course.vision import default_things,render,mask,save_pgm
from vla_course.util import OUT
frame=render(default_things())
red=mask(frame,'red')
count=sum(sum(row) for row in red)
path=save_pgm(OUT/'02_red_mask.pgm',red)
print('Red pixels:',count)
print('Red segmentation mask:',path)
assert count>50
