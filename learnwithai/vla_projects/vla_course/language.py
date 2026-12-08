"""Rule-based instructional parser. NOT a language model or general VLA policy."""
import re
from dataclasses import dataclass, asdict

COLORS = ('red','green','blue')

@dataclass(frozen=True)
class Instruction:
    intent: str
    color: str | None = None
    shape: str | None = None
    qualifier: str | None = None
    destination: str | None = None
    raw: str = ''
    def to_dict(self): return asdict(self)

class InstructionError(ValueError): pass


def parse(text: str) -> Instruction:
    s = text.strip().lower()
    if not s: raise InstructionError('Empty instruction')
    if re.search(r'\b(stop|halt|emergency)\b', s): return Instruction('stop',raw=text)
    if re.search(r'\b(wave)\b', s): return Instruction('wave',raw=text)
    if re.search(r'\b(open)\b.*\b(gripper|hand)\b', s): return Instruction('open',raw=text)
    if re.search(r'\b(close)\b.*\b(gripper|hand)\b', s): return Instruction('close',raw=text)
    color = next((c for c in COLORS if re.search(r'\b'+c+r'\b',s)),None)
    shape = 'rectangle' if re.search(r'\b(box|cube|block|square|rectangle)\b', s) else ('circle' if re.search(r'\b(ball|circle|sphere)\b',s) else None)
    qualifier = next((q for q in ('leftmost','rightmost','nearest','largest') if q in s),None)
    if not qualifier and not color and not shape:
        if re.search(r'\b(left|right)\b',s):
            qualifier = 'leftmost' if 'left' in s else 'rightmost'
    destination = None
    if re.search(r'\b(place|put|drop)\b',s):
        if re.search(r'\b(left)\b',s): destination='left'
        elif re.search(r'\b(right)\b',s): destination='right'
        else: destination='center'
    if re.search(r'\b(pick|grab|grasp|take)\b',s):
        intent = 'pick_place' if destination else 'pick'
    elif re.search(r'\b(move|go|approach|reach|point|find|inspect|look|track)\b',s):
        intent = 'inspect'
    elif destination: intent = 'place'
    else: raise InstructionError('Unknown intent; no robot action issued')
    return Instruction(intent,color,shape,qualifier,destination,text)
