from lab import model_path
from PIL import Image
p=model_path(); image,prompt=p.read_text().splitlines()
with Image.open(p.parent/image) as im:
    print('Image:',im.size,im.mode)
print('Default prompt:',prompt)
print('Python: HuggingFaceTB/SmolVLM-256M-Instruct')
print('C++: ggml-org/SmolVLM-256M-Instruct-GGUF')
