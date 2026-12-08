"""Report mask IoU for matching sample candidates; nonzero exit on mismatch."""
from pathlib import Path
import csv
from pipeline import *
ART=Path(__file__).resolve().parents[1]/'build/segmentation_artifacts'
def load(tag):
    with (ART/f'{tag}.csv').open(newline='') as f:
        return {int(row['candidate']):row for row in csv.DictReader(f)}
def main():
    tags=['pytorch_sample','python_sample','cpp_sample'];ref=load(tags[0]); ok=True
    for tag in tags[1:]:
        rows=load(tag)
        if rows.keys()!=ref.keys():
            print(tag,'candidate IDs differ:',sorted(set(ref)^set(rows)));ok=False
        for i in sorted(ref.keys()&rows.keys()):
            a,b=ref[i],rows[i]
            ma=cv2.imread(str(ART/(tags[0]+'_masks')/a['mask_file']),cv2.IMREAD_GRAYSCALE)
            mb=cv2.imread(str(ART/(tag+'_masks')/b['mask_file']),cv2.IMREAD_GRAYSCALE)
            if ma is None or mb is None or ma.shape!=mb.shape: raise ValueError('Missing/incompatible mask')
            iou_value=mask_iou(ma,mb);same_class=a['class_id']==b['class_id']
            score_ok=abs(float(a['score'])-float(b['score']))<=.002
            box_ok=all(abs(float(a[k])-float(b[k]))<=1 for k in ['x1','y1','x2','y2'])
            print(tag,i,f'mask IoU={iou_value:.6f}',f'class={same_class}',f'score={score_ok}',f'box={box_ok}')
            ok &= same_class and score_ok and box_ok and iou_value>=.98
    if not ref: print('No reference detections; no masks were compared');ok=False
    print('Mask parity:', 'PASSED' if ok else 'FAILED (inspect threshold/tie/boundary differences)')
    return 0 if ok else 1
if __name__=='__main__': raise SystemExit(main())
