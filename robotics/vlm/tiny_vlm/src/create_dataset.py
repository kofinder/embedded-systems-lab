"""Generate separate deterministic synthetic image/question splits."""
import random
from tiny import ROOT, QUESTIONS, VOCAB


def generate(split, seed, repeats):
    rng = random.Random(seed)
    rows = []
    # Balance all combinations. One image receives three distinct questions.
    for _ in range(repeats):
        for color in range(3):
            for shape in ('square', 'cross'):
                for side in ('left', 'right'):
                    image = [rng.randrange(0, 22) for _ in range(192)]
                    y0 = rng.choice((0, 1, 4, 5))
                    x0 = (0 if side == 'left' else 4) + rng.randrange(2)
                    for y in range(3):
                        for x in range(3):
                            if shape == 'cross' and x != 1 and y != 1:
                                continue
                            idx = ((y0+y)*8+x0+x)*3+color
                            image[idx] = rng.randrange(170, 256)
                    for question, answer in [('color', VOCAB[5+color]), ('shape', shape), ('position', side)]:
                        rows.append([QUESTIONS[question], VOCAB.index(answer), *image])
    rng.shuffle(rows)
    path = ROOT/'dataset'/f'{split}.txt'
    path.parent.mkdir(exist_ok=True)
    path.write_text(''.join(' '.join(map(str, row))+'\n' for row in rows))
    if split == 'test':
        (path.parent/'sample.ppm').write_text('P3\n8 8\n255\n' + ' '.join(map(str,rows[0][2:]))+'\n')
    print(f'{split}: {len(rows)} image/question examples ({len(rows)//3} images)')


if __name__ == '__main__':
    generate('train', 17, 32)
    generate('test', 93, 8)
