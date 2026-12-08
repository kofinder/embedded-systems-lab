from vla_course.vision import default_things, render, save_ppm, W, H
from vla_course.util import OUT, output
things=default_things()
path=save_ppm(OUT/'01_camera.ppm',render(things))
meta={'resolution':[W,H],'encoding':'RGB8/P6',
      'objects':[t.__dict__ for t in things],
      'warning':'Synthetic images, not a learned camera perception model'}
output('01_camera.json',meta)
print('Camera image:',path)
print('Resolution:',W,'x',H)
print('Objects:',[t.name for t in things])
