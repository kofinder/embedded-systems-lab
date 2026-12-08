import unittest, math
from inference import compute
from numeric_lab import read
from pathlib import Path
class LessonTests(unittest.TestCase):
    def test_reference(self):
        got=compute(read(__file__))
        expected=[float(x) for x in (Path(__file__).resolve().parents[1]/"expected.txt").read_text().split()]
        self.assertEqual(len(got),len(expected))
        for x,y in zip(got,expected): self.assertAlmostEqual(x,y,places=6)
    def test_invalid(self):
        with self.assertRaises(ValueError): compute([float("nan")]*1)
        with self.assertRaises(ValueError): compute([])
    def test_experiment(self):
        with self.assertRaises(ValueError): compute([1,0,0,.2])
        self.assertEqual(compute([1,2,1,4]), [.5,2,0])
if __name__=="__main__": unittest.main(verbosity=2)
