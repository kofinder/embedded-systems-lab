import unittest
from pipeline import *


def fixture():
    raw=np.zeros(OUTPUT_SHAPE,np.float32); proto=np.zeros(PROTO_SHAPE,np.float32)
    g=Geometry(8,4,80,80,0,160)
    for j,cls,score in [(0,0,.9),(1,0,.8),(2,1,.7)]:
        raw[0,:4,j]=[320,320,640,320]; raw[0,4+cls,j]=score
    raw[0,84,0]=1; raw[0,84,2]=-1
    proto[0,0,:,:80]=-1;proto[0,0,:,80:]=1
    return raw,proto,g

class TestPipeline(unittest.TestCase):
    def test_real_image(self):
        x,g=preprocess(read_image(Path(__file__).resolve().parents[1]/'data/sample.png'))
        self.assertEqual(x.shape,INPUT_SHAPE); self.assertEqual(x.dtype,np.float32); self.assertTrue(x.flags.c_contiguous)
    def test_letterbox(self):
        im=np.zeros((4,8,3),np.uint8); im[:,:,2]=255
        x,g=preprocess(im);self.assertEqual((g.left,g.top),(0,160));self.assertEqual(x[0,0,320,320],1);self.assertEqual(x[0,2,320,320],0)
        self.assertAlmostEqual(float(x[0,0,0,0]),114/255,6)
    def test_nms_and_mapping(self):
        raw,p,g=fixture();d=decode(raw,g)
        self.assertEqual([v.candidate for v in d],[0,2]); self.assertEqual(d[0].box,(0,0,8,4))
    def test_masks(self):
        raw,p,g=fixture();d=decode(raw,g);validate_proto(p)
        a,b=[reconstruct(raw,p,v,g) for v in d]
        self.assertTrue(np.all(a[:,:4]==0));self.assertTrue(np.all(a[:,4:]==255));self.assertTrue(np.all(b[:,:4]==255));self.assertTrue(np.all(b[:,4:]==0));self.assertEqual(mask_iou(a,b),0)
    def test_crop(self):
        raw,p,g=fixture();p[0,0]=1
        d=Detection(0,.9,(2,1,6,3),0);m=reconstruct(raw,p,d,g)
        self.assertEqual(np.count_nonzero(m),8);self.assertTrue(np.all(m[1:3,2:6]==255))
    def test_zero_and_negative(self):
        raw,p,g=fixture();p.fill(0);d=decode(raw,g)[0]
        self.assertEqual(np.count_nonzero(reconstruct(raw,p,d,g)),0)
        p[0,0]=-1;self.assertEqual(np.count_nonzero(reconstruct(raw,p,d,g)),0)
    def test_validation(self):
        raw,p,g=fixture();raw[0,0,0]=np.nan
        with self.assertRaises(ValueError): decode(raw,g)
        p[0,0,0,0]=np.inf
        with self.assertRaises(ValueError): validate_proto(p)
        with self.assertRaises(ValueError): validate_proto(np.zeros((1,32,80,80),np.float32))
    def test_coefficients_are_not_scores(self):
        raw,p,g=fixture();raw[0,85,0]=-12
        self.assertEqual(decode(raw,g)[0].cls,0)

if __name__=='__main__': unittest.main(verbosity=2)
