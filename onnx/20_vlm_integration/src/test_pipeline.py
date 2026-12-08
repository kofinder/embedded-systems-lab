import unittest,numpy as np
from pipeline import scores
class Test(unittest.TestCase):
    def test_scores(self):
        a=np.zeros((1,512));a[0,0]=1;b=np.vstack([a,-a,np.roll(a,1),2*a]);c,p=scores(a,b,2);np.testing.assert_allclose(c,[1,-1,0,1]);self.assertAlmostEqual(p.sum(),1);self.assertEqual(p[0],p[3])
    def test_zero(self):
        with self.assertRaises(ValueError):scores(np.zeros((1,512)),np.ones((4,512)),1)
    def test_invalid(self):
        with self.assertRaises(ValueError):scores(np.ones((1,512)),np.ones((4,512)),float('nan'))
if __name__=='__main__':unittest.main()
