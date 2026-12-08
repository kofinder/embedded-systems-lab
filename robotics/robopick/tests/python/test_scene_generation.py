"""Standard-library-only tests for the generator, independent of physics."""
from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET

from robopick.mujoco.generate_scene import CUBES, generate

ROOT = Path(__file__).resolve().parents[2]
PANDA_FIXTURE = '''<mujoco model="synthetic panda">
<compiler meshdir="assets"/><option integrator="implicitfast"/>
<worldbody><body name="robot"/></worldbody>
<keyframe><key name="home" qpos="0 0 0 -1.57 0 1.57 -0.785 0.04 0.04" ctrl="0 0 0 -1.57 0 1.57 -0.785 255"/></keyframe>
</mujoco>'''


class SceneGeneratorTest(unittest.TestCase):
    def test_compose_and_regenerate(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            panda = folder / 'panda.xml'
            output = folder / 'robopick_scene.xml'
            panda.write_text(PANDA_FIXTURE)
            template = ROOT / 'assets/scenes/workcell.xml'
            generate(panda, template, output)
            scene = ET.parse(output).getroot()
            self.assertEqual(scene.find('compiler').get('meshdir'), 'assets')
            self.assertEqual(scene.find('option').get('integrator'), 'implicitfast')
            self.assertEqual(scene.find('option').get('timestep'), '0.002')
            key = scene.find('keyframe/key')
            qpos = [float(x) for x in key.get('qpos').split()]
            self.assertEqual(len(qpos), 30)
            self.assertEqual(len(key.get('ctrl').split()), 8)
            for index, name in enumerate(CUBES):
                body = scene.find(f'worldbody/body[@name="{name}"]')
                self.assertEqual(qpos[9+7*index:16+7*index],
                                 [float(x) for x in body.get('pos').split()] + [1, 0, 0, 0])
            self.assertIsNotNone(scene.find('worldbody/camera[@name="overview_rgb"]'))
            first = output.read_bytes()
            generate(panda, template, output)
            self.assertEqual(first, output.read_bytes())
            self.assertEqual(panda.read_text(), PANDA_FIXTURE)
            panda.write_text(PANDA_FIXTURE.replace('0.04 0.04', '0.04'))
            with self.assertRaises(ValueError):
                generate(panda, template, output)
            self.assertEqual(first, output.read_bytes())


if __name__ == '__main__':
    unittest.main()
