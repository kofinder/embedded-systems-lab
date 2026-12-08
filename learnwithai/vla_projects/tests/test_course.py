import unittest
from vla_course.vision import default_things, render, detect, save_ppm, load_ppm, Thing
from vla_course.language import parse, InstructionError
from vla_course.grounding import ground, GroundingError
from vla_course.control import Command,validate,SafetyError,World
from vla_course.planning import make_plan,execute
from vla_course.dataset import generate,split,validate_record
from vla_course.ml import train,accuracy
from tempfile import TemporaryDirectory
from pathlib import Path

class CourseTests(unittest.TestCase):
  def test_camera_roundtrip(self):
    with TemporaryDirectory() as d:
      im=render(default_things());save_ppm(Path(d)/'frame.ppm',im)
      self.assertEqual(load_ppm(Path(d)/'frame.ppm'),im)
  def test_detector(self):
    d=detect(render(default_things()))
    self.assertEqual(len(d),3)
    self.assertEqual({x.color for x in d},{'red','green','blue'})
  def test_parser(self):
    self.assertEqual(parse('pick the red ball and place on right').intent,'pick_place')
    self.assertEqual(parse('stop').intent,'stop')
    with self.assertRaises(InstructionError):parse('do something dangerous')
  def test_grounding_rejects_ambiguity(self):
    d=detect(render([Thing('a','red',15,15),Thing('b','red',55,40)]))
    with self.assertRaises(GroundingError):ground(d,parse('pick the red ball'))
    self.assertLess(ground(d,parse('pick the leftmost red ball')).cx,20)
  def test_safety(self):
    for c in [Command('MOVE',100,3),Command('MOVE',float('nan'),3),Command('TELEPORT')]:
      with self.assertRaises(SafetyError):validate(c)
    self.assertEqual(validate(Command('OPEN')).type,'OPEN')
    w=World();w.stop()
    with self.assertRaises(SafetyError):w.move(20,20)
  def test_plan(self):
    w=World();inst=parse('pick the red ball and place right')
    t=ground(detect(render(w.things.values())),inst)
    execute(w,make_plan(inst,t),'red_ball')
    self.assertGreater(w.things['red_ball'].x,58)
    self.assertIsNone(w.robot.held)
  def test_dataset(self):
    records=generate(60)
    self.assertTrue(all(validate_record(r) is None for r in records))
    pieces=split(records)
    ids=[{r['episode_id'] for r in rs} for rs in pieces.values()]
    self.assertFalse(any(a & b for i,a in enumerate(ids) for b in ids[i+1:]))
  def test_training(self):
    r=generate(100)
    model=train(r,epochs=100)
    self.assertGreater(accuracy(model,r),.80)

if __name__=='__main__':unittest.main()
