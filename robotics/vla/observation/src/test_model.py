import unittest
from lab import scene, vision, language, observe
class ObservationTests(unittest.TestCase):
    def test_image(self):
        im=scene(); self.assertEqual((len(im),len(im[0]),len(im[0][0])),(8,8,3)); self.assertEqual(im[5][6],[1,0,0])
    def test_blue_state(self):
        self.assertEqual(observe(scene(), 'pick blue',[.25,.5]), [6/7,5/7,1/7,2/7,0,1,.25,.5])
    def test_moved_object(self):
        self.assertEqual(vision(scene((3,4)))[:2],[3/7,4/7])
    def test_invalid(self):
        with self.assertRaises(ValueError): language('pick green')
        with self.assertRaises(ValueError): observe(scene(),'pick red',[-1,0])
        with self.assertRaises(ValueError): vision([])
if __name__ == '__main__': unittest.main(verbosity=2)
