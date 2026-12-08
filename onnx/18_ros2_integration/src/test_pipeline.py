import unittest
import numpy as np
from pipeline import preprocess,verify
class Tests(unittest.TestCase):
 def test_bgr(self): np.testing.assert_allclose(preprocess(bytes([0,128,255])*1024,32,32,96,'bgr8').mean((2,3)),[[1,128/255,0]],atol=1e-6)
 def test_rgb(self): np.testing.assert_allclose(preprocess(bytes([255,128,0])*1024,32,32,96,'rgb8').mean((2,3)),[[1,128/255,0]],atol=1e-6)
 def test_padding(self): np.testing.assert_allclose(preprocess((bytes([255,0,0])*32+b'xx')*32,32,32,98,'rgb8').mean((2,3)),[[1,0,0]])
 def test_invalid(self):
  with self.assertRaises(ValueError): preprocess(b'',32,32,96,'bgr8')
 def test_output(self):
  with self.assertRaises(ValueError): verify([[float('nan'),0,0]])
if __name__=='__main__':unittest.main()
