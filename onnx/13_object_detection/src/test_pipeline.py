import unittest
import numpy as np
from pipeline import *

class TestPipeline(unittest.TestCase):
    def test_letterbox(self):
        x,g=preprocess(np.zeros((320,640,3),np.uint8)); self.assertEqual(x.shape,INPUT_SHAPE);self.assertEqual(g.top,160);self.assertEqual(g.left,0)
        self.assertAlmostEqual(float(x[0,0,0,0]),114/255,6);self.assertEqual(x[0,0,160,0],0)
    def test_rgb(self):
        x,_=preprocess(np.full((640,640,3),(10,20,30),np.uint8));np.testing.assert_allclose(x[0,:,0,0],[30/255,20/255,10/255],atol=1e-7)
    def test_iou(self):
        self.assertAlmostEqual(iou((0,0,100,100),(20,20,120,120)),6400/13600)
        self.assertEqual(iou((0,0,1,1),(2,2,3,3)),0)
    def test_decode(self):
        raw=np.zeros(OUTPUT_SHAPE,np.float32)
        for j,c,s,box in [(0,0,.9,[100,200,100,100]),(1,0,.8,[105,205,100,100]),(2,1,.7,[100,200,100,100]),(3,0,.2,[400,400,100,100]),(4,0,.95,[200,30,20,20])]:
            raw[0,:4,j]=box;raw[0,4+c,j]=s
        g=Geometry(640,320,1,1,0,160);ds=decode(raw,g)
        self.assertEqual([d.candidate for d in ds],[0,2]);self.assertEqual(ds[0].box,(50,0,150,90));self.assertEqual(len(decode(raw,g,.85)),1)
    def test_invalid(self):
        g=Geometry(640,640,1,1,0,0)
        with self.assertRaises(ValueError):decode(np.zeros((1,8400,84),np.float32),g)
        raw=np.zeros(OUTPUT_SHAPE,np.float32);raw[0,0,0]=np.nan
        with self.assertRaises(ValueError):decode(raw,g)
    def test_sample(self):
        image=read_image(Path(__file__).resolve().parents[1]/'data'/'sample.png');x,_=preprocess(image)
        self.assertEqual(x.shape,INPUT_SHAPE);self.assertEqual(x.dtype,np.float32);self.assertTrue(x.flags.c_contiguous);self.assertGreaterEqual(x.min(),0);self.assertLessEqual(x.max(),1)

if __name__=='__main__':unittest.main()
