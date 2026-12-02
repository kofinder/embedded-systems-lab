from pathlib import Path
import subprocess
import sys
import unittest
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from vla_core import scene, observe, fuse, teacher, sample_dataset, validate_action, advance, COMMANDS

class PolicyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.params = np.loadtxt(ROOT / 'model/tiny_vla.csv', delimiter=',', dtype=np.float32)

    def test_observation(self):
        obs = observe(scene(), 'pick red', [0, 0])
        self.assertEqual(obs.shape, (8,))
        np.testing.assert_allclose(fuse(obs), [6/7, 5/7, 0, 0])
        with self.assertRaises(ValueError): observe(scene(), 'unknown', [0, 0])
        with self.assertRaises(ValueError): validate_action([np.nan, 0])
        with self.assertRaises(ValueError): observe(scene(), 'pick red', [-1, 0])

    def test_held_out(self):
        x, y = sample_dataset(256, seed=99)
        a = fuse(x) @ self.params[:, :4].T + self.params[:, 4]
        self.assertLess(np.mean((a-y)**2), 1e-4)

    def test_cpp_parity(self):
        for command in COMMANDS:
            for state in ([0,0], [.3,.8], [1,1]):
                obs = observe(scene(), command, state)
                py = self.params[:, :4] @ fuse(obs) + self.params[:, 4]
                cmd = [str(ROOT/'build/tiny_vla_demo'), str(ROOT/'model/tiny_vla.csv'), command, *map(str,state)]
                cpp = np.fromstring(subprocess.check_output(cmd, text=True), sep=' ')
                np.testing.assert_allclose(cpp, py, atol=1e-6, rtol=1e-6)

    def test_rollout(self):
        for command in COMMANDS:
            state = np.zeros(2, dtype=np.float32)
            for _ in range(20):
                obs = observe(scene(), command, state)
                if np.max(np.abs(teacher(obs))) < .01: break
                state = advance(state, self.params[:, :4] @ fuse(obs) + self.params[:,4])
            self.assertLess(np.max(np.abs(teacher(observe(scene(), command, state)))), .01)

if __name__ == '__main__': unittest.main(verbosity=2)
