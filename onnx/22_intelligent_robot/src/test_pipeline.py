import unittest
import numpy as np
from pipeline import *
class Tests(unittest.TestCase):
    def test_rgb(self):
        a=perceive(frame(3,17));self.assertEqual(a.shape,(1,2,21));self.assertEqual(a[0,0,3],1);self.assertEqual(a[0,1,17],1)
    def test_missing(self):
        with self.assertRaises(ValueError):perceive(frame(3,17,True))
    def test_duplicate(self):
        a=frame(3,17);a[0,4]=[255,0,0]
        with self.assertRaises(ValueError):perceive(a)
    def test_language(self):
        for cmd,t in [('move to red',-.7),('move to blue',.7)]:self.assertAlmostEqual(observation(frame(3,17),cmd,0,0)[1],t,places=6)
        with self.assertRaises(ValueError):understand('unknown')
    def test_state(self):
        with self.assertRaises(ValueError):observation(frame(3,17),PROMPTS[0],float('nan'),0)
    def test_action(self):
        for a in [float('nan'),float('inf'),1.1]:
            with self.assertRaises(ValueError):decode(a)
    def test_episodes(self):
        for t in TASKS:
            p=ReferencePlant();s,_=episode(t,p,expert);self.assertEqual(s,t[-1]);self.assertEqual(p.ctrl,0)
    def test_policy_fault(self):
        p=ReferencePlant();s,rows=episode(TASKS[0],p,lambda x:float('nan'));self.assertEqual(s,'FAULT');self.assertEqual(len(rows),0);self.assertEqual(p.ctrl,0)
if __name__=='__main__':unittest.main()
