"""Bounded 2D educational gripper. No hardware interface, torque control or collision safety guarantee."""
import math
from dataclasses import dataclass
from .vision import Thing, W, H

class SafetyError(ValueError): pass

@dataclass
class Robot:
    x: float = 40
    y: float = 52
    gripper_closed: bool = False
    held: str | None = None

@dataclass(frozen=True)
class Command:
    type: str
    x: float | None = None
    y: float | None = None

def validate(cmd: Command, max_w=W, max_h=H):
    if cmd.type not in ('MOVE','OPEN','CLOSE','STOP'): raise SafetyError('Action not allowlisted')
    if cmd.type == 'MOVE':
        if cmd.x is None or cmd.y is None or not math.isfinite(cmd.x) or not math.isfinite(cmd.y):
            raise SafetyError('Non-finite or missing MOVE coordinates')
        if not (0 <= cmd.x < max_w and 0 <= cmd.y < max_h): raise SafetyError('Outside workspace')
    elif cmd.x is not None or cmd.y is not None:
        raise SafetyError('Unexpected coordinates for non-MOVE action')
    return cmd

class World:
    def __init__(self, things=None, robot=None):
        from .vision import default_things
        self.things = {t.name: t for t in (things if things is not None else default_things())}
        self.robot = robot or Robot()
        self.steps = 0
        self.stopped = False

    def move(self, x, y, step=4.0):
        validate(Command('MOVE',x,y))
        if self.stopped: raise SafetyError('STOP latch is active')
        dx=x-self.robot.x; dy=y-self.robot.y
        distance=math.hypot(dx,dy)
        scale=min(1.0,step/max(distance,1e-12))
        self.robot.x+=dx*scale; self.robot.y+=dy*scale
        if self.robot.held:
            old=self.things[self.robot.held]
            self.things[self.robot.held]=Thing(old.name,old.color,round(self.robot.x),round(self.robot.y),old.radius,old.shape)
        self.steps+=1
        return distance <= step

    def close(self, name, grasp_radius=6.0):
        if self.stopped: raise SafetyError('STOP latch is active')
        t=self.things[name]
        if math.hypot(self.robot.x-t.x,self.robot.y-t.y)>grasp_radius:
            raise SafetyError('Target too far for grasp')
        self.robot.gripper_closed=True
        self.robot.held=name
        self.steps+=1

    def open(self):
        if self.stopped: raise SafetyError('STOP latch is active')
        self.robot.gripper_closed=False
        self.robot.held=None
        self.steps+=1

    def stop(self): self.stopped=True

    def move_until(self,x,y,max_steps=60):
        for _ in range(max_steps):
            if self.move(x,y): return True
        return math.hypot(self.robot.x-x,self.robot.y-y)<4.1

    def state(self):
        return {'robot_xy':[round(self.robot.x,2),round(self.robot.y,2)],
                'held':self.robot.held,'steps':self.steps,
                'objects':{name:[t.x,t.y] for name,t in self.things.items()}}
