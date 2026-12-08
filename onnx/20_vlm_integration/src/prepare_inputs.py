import argparse,numpy as np
from pipeline import ROOT,ART,prepare

def write_inputs(x,ids,mask,prompts):
    if x.shape!=(1,3,224,224) or ids.shape!=(4,77) or mask.shape!=(4,77): raise ValueError('fixed contract: four prompts')
    ART.mkdir(parents=True,exist_ok=True)
    x.astype('<f4').tofile(ART/'image.f32'); ids.astype('<i8').tofile(ART/'ids.i64'); mask.astype('<i8').tofile(ART/'mask.i64')
    (ART/'prompts.txt').write_text('\n'.join(prompts)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--image',default=str(ROOT/'data/sample.png')); p.add_argument('--prompts',default=str(ROOT/'data/prompts.txt')); a=p.parse_args()
    from pathlib import Path
    prompts=Path(a.prompts).read_text().splitlines()
    if len(prompts)!=4 or not all(s.strip() for s in prompts): raise ValueError('provide four nonempty prompts')
    write_inputs(*prepare(a.image,prompts),prompts)
