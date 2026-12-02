from lab import model_path
from PIL import Image, ImageDraw
p=model_path(); p.parent.mkdir(parents=True, exist_ok=True)
# Shared image and prompt; weights are downloaded by the respective runtimes.
im=Image.new('RGB',(384,256),'white'); d=ImageDraw.Draw(im)
d.rectangle((40,65,155,180),fill='red'); d.ellipse((230,65,345,180),fill='blue')
im.save(p.parent/'scene.png')
p.write_text('scene.png\nDescribe this image.\n')
print('Created',p,p.parent/'scene.png')
