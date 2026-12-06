import unittest
from pathlib import Path
import numpy as np
from pipeline import Frame, load_frames, preprocess, reference, postprocess

class PipelineTests(unittest.TestCase):
    def test_fixture(self):
        frames = load_frames(Path(__file__).resolve().parents[1]/'data'/'sensor_frames.csv')
        expected = [(0,0,'NOMINAL'), (.325,.5,'NOMINAL'), (.5,1.5,'WARNING'), (1,1,'WARNING')]
        for frame, result in zip(frames[:4],expected):
            x = preprocess(frame)
            self.assertEqual(x.shape,(1,3))
            self.assertEqual(x.dtype,np.float32)
            self.assertTrue(x.flags.c_contiguous)
            s,p,status = postprocess(reference(x))
            np.testing.assert_allclose([s,p], result[:2], atol=1e-6)
            self.assertEqual(status,result[2])
        for f in frames[4:]:
            with self.assertRaises(ValueError): preprocess(f)
    def test_nonfinite_target(self):
        with self.assertRaises(ValueError): preprocess(Frame(0,(0,0,0),(0,float('inf'),0)))
    def test_invalid_output(self):
        for bad in [np.array([[np.nan]],np.float32),np.array([1],np.float32),np.array([[1]],np.float64),np.array([[-1]],np.float32)]:
            with self.assertRaises(RuntimeError): postprocess([bad,np.array([[1]],np.float32)])
    def test_boundary(self):
        x=preprocess(Frame(0,(180,0,0),(-180,0,0)))
        self.assertEqual(postprocess(reference(x)),(9.,36.,'WARNING'))

if __name__ == '__main__': unittest.main()
