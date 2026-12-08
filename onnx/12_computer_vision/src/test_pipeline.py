import tempfile
import unittest
from pathlib import Path
import cv2
import numpy as np
from pipeline import preprocess, probabilities, top5, annotate, SAMPLE, SHAPE, MEAN, STD

class PipelineTest(unittest.TestCase):
    def test_sample(self):
        original,crop,x=preprocess(SAMPLE)
        self.assertEqual(original.shape,(512,512,3))
        self.assertEqual(crop.shape,(224,224,3))
        self.assertEqual(x.shape,SHAPE)
        self.assertEqual(x.dtype,np.float32)
        self.assertTrue(x.flags.c_contiguous)
        self.assertTrue(np.isfinite(x).all())
        self.assertEqual(x.nbytes,602112)
    def test_rgb_and_aspect(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'color.png'; a=np.zeros((300,500,3),np.uint8);a[:]=(10,50,250)
            self.assertTrue(cv2.imwrite(str(p),a))
            _,crop,x=preprocess(p)
            np.testing.assert_array_equal(crop[0,0],[250,50,10])
            np.testing.assert_allclose(x[0,:,0,0],(np.array([250,50,10],np.float32)/255-MEAN)/STD,atol=1e-6)
    def test_softmax_and_top5(self):
        logits=np.zeros((1,1000)); logits[0,7]=1000;logits[0,4]=999
        p=probabilities(logits)
        self.assertAlmostEqual(float(p.sum()),1)
        self.assertEqual([i for i,_ in top5(logits)],[7,4,0,1,2])
    def test_bad_logits(self):
        for v in [np.zeros((1000,)),np.full((1,1000),np.nan)]:
            with self.assertRaises(ValueError):probabilities(v)
    def test_missing_file(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):preprocess(Path(d)/'missing.png')
    def test_annotation(self):
        _,crop,_=preprocess(SAMPLE)
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'output.png';annotate(crop,top5(np.zeros((1,1000))),[str(i) for i in range(1000)],p)
            self.assertEqual(cv2.imread(str(p)).shape,(598,688,3))
if __name__=='__main__':unittest.main()
