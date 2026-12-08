import unittest
from lab import scene,observe
class ActionTests(unittest.TestCase):
    def test_blue(self):
        x=observe(scene(),'pick blue',[0,0]); self.assertEqual([x[i]*x[4]+x[i+2]*x[5]-x[i+6] for i in range(2)],[1/7,2/7])
    def test_invalid(self):
        with self.assertRaises(ValueError): observe(scene(),'pick green',[0,0])
if __name__=='__main__': unittest.main()
