"""Optional genuine OpenVLA inference; print/save predictions only, never actuate."""
import argparse
import json
import re
from pathlib import Path


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--image', required=True, type=Path)
    p.add_argument('--instruction', required=True)
    p.add_argument('--revision', required=True, help='Reviewed 40-character checkpoint commit SHA')
    p.add_argument('--unnorm-key', required=True, help='Checkpoint-specific dataset normalization key')
    p.add_argument('--output', type=Path, default=Path('build/openvla_prediction.json'))
    p.add_argument('--allow-reviewed-model-code', action='store_true')
    args = p.parse_args()
    if not args.allow_reviewed_model_code or not re.fullmatch('[0-9a-fA-F]{40}', args.revision):
        p.error('Review checkpoint code and provide its exact commit SHA and explicit permission.')
    import torch
    import numpy as np
    from PIL import Image
    from transformers import AutoModelForVision2Seq, AutoProcessor
    if not torch.cuda.is_available() or not torch.cuda.is_bf16_supported():
        raise RuntimeError('This optional example requires a CUDA GPU with BF16 support and sufficient VRAM.')
    kwargs = dict(revision=args.revision, trust_remote_code=True)
    name = 'openvla/openvla-7b'
    processor = AutoProcessor.from_pretrained(name, **kwargs)
    model = AutoModelForVision2Seq.from_pretrained(name, torch_dtype=torch.bfloat16,
        low_cpu_mem_usage=True, **kwargs).to('cuda:0').eval()
    with Image.open(args.image) as im:
        image = im.convert('RGB')
    prompt = f'In: What action should the robot take to {args.instruction}?\nOut:'
    inputs = processor(prompt, image).to('cuda:0', dtype=torch.bfloat16)
    with torch.inference_mode():
        action = np.asarray(model.predict_action(**inputs, unnorm_key=args.unnorm_key, do_sample=False), dtype=np.float64)
    if action.shape != (7,) or not np.isfinite(action).all():
        raise ValueError('Unexpected action shape or nonfinite value')
    result = dict(model=name, revision=args.revision, instruction=args.instruction,
                  unnorm_key=args.unnorm_key, action=action.tolist(), execution='none')
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))

if __name__ == '__main__': main()
