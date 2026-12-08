import unittest
import numpy as np
from reference import *
class TestReference(unittest.TestCase):
    def test_shape(self):
        for n in BATCHES: self.assertEqual(reference(sample(n)).shape,(n,D))
    def test_zero(self): self.assertFalse(reference(np.zeros((1,D),np.float32)).any())
    def test_one_hot(self):
        x=np.zeros((1,D),np.float32);x[0,7]=1
        np.testing.assert_array_equal(reference(x)[0],np.maximum(weights()[7],0))
    def test_exact_grid(self): self.assertTrue(np.all(weights()*128==np.rint(weights()*128)))
if __name__=='__main__': unittest.main()
