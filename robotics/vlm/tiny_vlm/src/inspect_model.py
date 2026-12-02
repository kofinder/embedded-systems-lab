from tiny import load, VOCAB
model, trained = load()
print(model)
print('Trained:', trained, '\nVocabulary:', VOCAB)
for name, value in model.state_dict().items():
    print(f'{name:24s} {str(tuple(value.shape)):12s} {value.dtype}')
print('Total parameters:', sum(p.numel() for p in model.parameters()))
