"""Download official pretrained weights, export, and generate parity fixtures."""
import os
import numpy as np
import onnx
import torch
from torchvision.models import mobilenet_v3_small, MobileNet_V3_Small_Weights
from pipeline import ROOT, MODEL, SAMPLE, ART, preprocess, top5


def main():
    torch.set_num_threads(1)
    weights = MobileNet_V3_Small_Weights.IMAGENET1K_V1
    net = mobilenet_v3_small(weights=weights).cpu().eval()
    labels = weights.meta['categories']
    assert len(labels) == 1000
    _, _, x = preprocess(SAMPLE)
    with torch.inference_mode():
        reference = net(torch.from_numpy(x)).numpy()
    MODEL.parent.mkdir(parents=True, exist_ok=True)
    ART.mkdir(parents=True, exist_ok=True)
    mode = os.getenv('EXPORT_MODE', 'modern')
    if mode not in ('modern', 'legacy'):
        raise ValueError('EXPORT_MODE must be modern or legacy')
    # Fixed batch and spatial dimensions make the first vision lab simpler.
    tmp = ART / 'export.onnx'
    torch.onnx.export(net, (torch.from_numpy(x),), str(tmp),
                      input_names=['image'], output_names=['logits'],
                      opset_version=18 if mode == 'modern' else 13,
                      dynamo=(mode == 'modern'), external_data=False)
    model = onnx.load(str(tmp))
    onnx.helper.set_model_props(model, {
        'lab.model': 'mobilenet_v3_small.IMAGENET1K_V1',
        'lab.layout': 'NCHW', 'lab.color': 'RGB',
        'lab.resize': 'short edge 256, OpenCV INTER_LINEAR_EXACT; floor crop 224',
        'lab.normalization': 'RGB /255; mean .485,.456,.406; std .229,.224,.225',
        'lab.output': 'ImageNet-1K logits', 'lab.export': mode,
    })
    onnx.checker.check_model(model)
    onnx.save(model, str(MODEL))
    (ART / 'labels.txt').write_text('\n'.join(labels)+'\n', encoding='utf-8')
    # Plain text is portable across Python/C++ and sufficient for a small fixture.
    np.savetxt(ART / 'reference_input.txt', x.reshape(-1), fmt='%.9g')
    np.savetxt(ART / 'reference_logits.txt', reference.reshape(-1), fmt='%.9g')
    print('Model:', MODEL, 'IR:', model.ir_version,
          'opsets:', [(o.domain, o.version) for o in model.opset_import])
    print('PyTorch sample top-5:', [(labels[i], p) for i,p in top5(reference)])
    print('Generated parity fixtures:', ART)

if __name__ == '__main__':
    main()
