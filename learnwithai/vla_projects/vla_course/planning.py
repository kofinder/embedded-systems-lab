"""Deterministic task planner (not an LLM planner)."""
from dataclasses import dataclass, asdict
from .language import Instruction
from .vision import Detection, W, H

@dataclass(frozen=True)
class Step:
    name: str
    x: float | None = None
    y: float | None = None
    def to_dict(self): return asdict(self)


def make_plan(inst: Instruction, target: Detection):
    if inst.intent == 'pick':
        return [Step('APPROACH',target.cx,target.cy),Step('GRASP')]
    if inst.intent == 'pick_place':
        drop_x={'left':14,'right':65,'center':40}[inst.destination or 'center']
        drop_y=45
        return [Step('APPROACH',target.cx,target.cy),Step('GRASP'),Step('TRANSPORT',drop_x,drop_y),Step('RELEASE')]
    if inst.intent == 'inspect': return [Step('APPROACH',target.cx,target.cy),Step('OBSERVE')]
    raise ValueError('No plan for intent: '+inst.intent)


def execute(world, plan, target_name):
    logs=[]
    for step in plan:
        if step.name in ('APPROACH','TRANSPORT'):
            reached=world.move_until(step.x,step.y)
            if not reached: raise RuntimeError('Trajectory failed to reach target')
        elif step.name == 'GRASP': world.close(target_name)
        elif step.name == 'RELEASE': world.open()
        elif step.name == 'OBSERVE': pass
        else: raise ValueError('Unknown planning step')
        logs.append({'step':step.name,'state':world.state()})
    return logs
