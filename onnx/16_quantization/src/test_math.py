import unittest
import numpy as np
from math_utils import quantize,dequantize,pack4,unpack4
class Tests(unittest.TestCase):
    def test_round(self): np.testing.assert_array_equal(quantize([.5,1.5,-.5,-1.5],1),[0,2,0,-2])
    def test_clip(self): np.testing.assert_array_equal(quantize([-200,200],1),[-128,127])
    def test_zero(self): np.testing.assert_array_equal(dequantize(quantize([0,1],.5,3),.5,3),[0,1])
    def test_pack(self):
        x=np.arange(-8,8,dtype=np.int8); np.testing.assert_array_equal(unpack4(pack4(x),len(x)),x)
    def test_odd(self): np.testing.assert_array_equal(unpack4(pack4([-8,7,-1]),3),[-8,7,-1])
    def test_invalid(self):
        with self.assertRaises(ValueError): quantize([1],0)
    def test_error(self):
        x=np.linspace(-1,1,1001); s=1/127; self.assertLessEqual(np.max(abs(dequantize(quantize(x,s),s)-x)),s/2+1e-12)
if __name__=='__main__': unittest.main()
