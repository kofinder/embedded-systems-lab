import torch
from tiny import load, sample, VOCAB

torch.set_num_threads(1)
model, trained = load()
image, question = sample()
ids, first, second = model.generate(image, question)
print('Trained:', trained)
print('Image:', tuple(image.shape), 'Question:', VOCAB[question.item()])
print('Answer:', ' '.join(VOCAB[i] for i in ids[0].tolist()))
print('logits1:', ' '.join(f'{v:.9g}' for v in first[0].tolist()))
print('logits2:', ' '.join(f'{v:.9g}' for v in second[0].tolist()))
