import unittest
import numpy as np
from policy import observation, reference, validate_action
class Tests(unittest.TestCase):
    def test_saturation(self): self.assertEqual(reference(observation(0,0,.7)),2)
    def test_equilibrium(self): self.assertEqual(reference(observation(.5,0,.5)),0)
    def test_damping(self): self.assertEqual(reference(observation(.5,1,.5)),-1)
    def test_invalid(self):
        for x in [np.nan,np.inf]:
            with self.assertRaises(ValueError): validate_action(x)
        with self.assertRaises(ValueError): observation(0,0,2)
    def test_shape(self): self.assertEqual(observation(0,0,0).shape,(1,3))
if __name__=='__main__': unittest.main()
