import numpy as np
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / 'build' / 'vlm_artifacts'
MODEL = ROOT / 'model'
ID = 'openai/clip-vit-base-patch32'

def scores(image, text, scale):
    image, text = np.asarray(image, dtype=np.float64), np.asarray(text, dtype=np.float64)
    if image.shape != (1,512) or text.ndim != 2 or text.shape[1] != 512 or not len(text):
        raise ValueError('embedding shape')
    if not np.isfinite(image).all() or not np.isfinite(text).all() or not np.isfinite(scale) or scale <= 0:
        raise ValueError('invalid values')
    a,b = np.linalg.norm(image,axis=1,keepdims=True),np.linalg.norm(text,axis=1,keepdims=True)
    if np.any(a == 0) or np.any(b == 0): raise ValueError('zero norm')
    cosine = ((image/a) @ (text/b).T)[0]
    logits = cosine * scale
    if not np.isfinite(logits).all(): raise ValueError('invalid logits')
    p = np.exp(logits-logits.max()); p /= p.sum()
    return cosine,p

def prepare(image_path, prompts):
    from PIL import Image
    from transformers import CLIPProcessor
    processor = CLIPProcessor.from_pretrained(ID)
    with Image.open(image_path) as im:
        image = processor(images=im.convert('RGB'),return_tensors='np')['pixel_values']
    t = processor.tokenizer(prompts,padding='max_length',truncation=True,max_length=77,return_tensors='np')
    return image.astype(np.float32),t['input_ids'].astype(np.int64),t['attention_mask'].astype(np.int64)
