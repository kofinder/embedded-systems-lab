import os
import time
from pathlib import Path
from lab import model_path
from PIL import Image
import torch
from transformers import AutoProcessor, AutoModelForImageTextToText

p=model_path(); image,prompt=p.read_text().splitlines()
image=Path(os.environ.get('VLM_IMAGE') or p.parent/image)
prompt=os.environ.get('PROMPT') or prompt
local = p.parent/'pretrained'/'python'
model_id = os.environ.get('VLM_PYTHON_MODEL') or (str(local) if (local/'.download-complete').is_file() else 'HuggingFaceTB/SmolVLM-256M-Instruct')
print('Model:', model_id)
processor=AutoProcessor.from_pretrained(model_id)
model=AutoModelForImageTextToText.from_pretrained(model_id,torch_dtype=torch.float32).eval()

with Image.open(image) as im:
    rgb=im.convert('RGB')
messages=[{'role':'user','content':[{'type':'image'},{'type':'text','text':prompt}]}]
text=processor.apply_chat_template(messages,add_generation_prompt=True)
inputs=processor(text=text,images=[rgb],return_tensors='pt')
for name,value in inputs.items():
    print(name,tuple(value.shape),value.dtype)
t0=time.perf_counter()
with torch.inference_mode():
    ids=model.generate(**inputs,max_new_tokens=64,do_sample=False)
print('Answer:',processor.batch_decode(ids[:,inputs['input_ids'].shape[1]:],skip_special_tokens=True)[0])
print(f'Generation time: {time.perf_counter()-t0:.3f}s')
