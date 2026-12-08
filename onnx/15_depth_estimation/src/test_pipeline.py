import unittest
import numpy as np
from pipeline import *
class Tests(unittest.TestCase):
    def test_shape(self):
        x=preprocess(read_image(ROOT/'data/sample.png')); self.assertEqual(x.shape,(1,3,518,518)); self.assertTrue(x.flags.c_contiguous)
    def test_color(self):
        x=preprocess(np.full((2,3,3),[0,0,255],np.uint8)); np.testing.assert_allclose(x[0,:,0,0],(np.array([1,0,0])-MEAN)/STD,atol=1e-6)
    def test_invalid_image(self):
        with self.assertRaises(ValueError): preprocess(None)
    def test_invalid_depth(self):
        with self.assertRaises(ValueError): validate_depth(np.full((1,518,518),np.nan,np.float32))
    def test_constant_map(self):
        img=visualize(np.ones((1,518,518),np.float32),12,8); self.assertEqual(img.shape,(8,12,3)); self.assertTrue((img==img[0,0]).all())
    def test_projection(self):
        np.testing.assert_allclose(project_metric(420,290,2,500,500,320,240),[.4,.2,2])
    def test_invalid_metric(self):
        with self.assertRaises(ValueError): project_metric(0,0,0,500,500,0,0)
if __name__=='__main__': unittest.main()
