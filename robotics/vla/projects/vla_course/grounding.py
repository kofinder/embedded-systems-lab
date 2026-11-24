"""Map simple language constraints to detected image regions."""
from .vision import Detection
from .language import Instruction

class GroundingError(ValueError): pass

def ground(detections: list[Detection], instruction: Instruction, robot_xy=(40, 30)) -> Detection:
    candidates = [d for d in detections if (not instruction.color or d.color == instruction.color)
                  and (not instruction.shape or d.shape == instruction.shape)]
    if not candidates: raise GroundingError('No visible object matches instruction')
    if instruction.qualifier in ('leftmost','rightmost'):
        key = lambda d: d.cx
        return (min if instruction.qualifier == 'leftmost' else max)(candidates, key=key)
    if instruction.qualifier == 'largest': return max(candidates, key=lambda d:d.area)
    if instruction.qualifier == 'nearest':
        x,y=robot_xy; return min(candidates,key=lambda d:(d.cx-x)**2+(d.cy-y)**2)
    if len(candidates) != 1:
        raise GroundingError(f'Ambiguous target: {len(candidates)} matches. Specify a color or qualifier.')
    return candidates[0]
