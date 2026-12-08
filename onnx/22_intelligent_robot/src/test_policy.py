import unittest
import torch
from training import observe,decode,train
class Tests(unittest.TestCase):
    def test_encoding(self):
        image,lang,state=observe(3,17,'move to blue',0,0)
        self.assertEqual(image.sum(),2);self.assertEqual(lang.tolist(),[[0,1]])
    def test_invalid(self):
        with self.assertRaises(ValueError): observe(3,3,'move to red',0,0)
        with self.assertRaises(ValueError): decode(float('nan'))
    def test_training(self):
        m=train()
        for r,b in [(3,17),(17,3)]:
            for prompt,idx in [('move to red',r),('move to blue',b)]:
                a=m(*(torch.from_numpy(x) for x in observe(r,b,prompt,0,0))).item()
                self.assertAlmostEqual(a,max(-1,min(1,2*(idx/10-1))),places=2)
if __name__=='__main__': unittest.main()
