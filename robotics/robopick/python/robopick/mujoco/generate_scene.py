"""Compose the local Panda snapshot and versioned workcell into one MJCF.

The output stays beside panda.xml, so its relative mesh paths are unchanged.
No upstream asset or source template is modified.
"""
import argparse
import os
from pathlib import Path
import tempfile
import xml.etree.ElementTree as ET

CUBES = ('red_cube', 'green_cube', 'blue_cube')


def compose(panda: Path, workcell: Path) -> ET.Element:
    robot = ET.parse(panda).getroot()
    scene = ET.parse(workcell).getroot()
    if robot.tag != 'mujoco' or scene.tag != 'mujoco':
        raise ValueError('Expected two MJCF roots')
    robot.set('model', 'robopick workcell')
    # Merge singleton sections; append world bodies in document order so
    # existing Panda qpos/control addresses do not move.
    for section in scene:
        if section.tag not in {'option', 'statistic', 'visual', 'asset', 'worldbody'}:
            raise ValueError(f'Unsupported workcell section: {section.tag}')
        existing = robot.find(section.tag)
        if existing is None:
            robot.append(section)
        else:
            existing.attrib.update(section.attrib)
            for child in section:
                if section.tag == 'visual':
                    old = existing.find(child.tag)
                    if old is not None:
                        old.attrib.update(child.attrib)
                        continue
                existing.append(child)
    # Panda has 9 position coordinates, then each free cube adds xyz+wxyz.
    # Refuse an upstream layout change rather than guessing keyframe offsets.
    world = robot.find('worldbody')
    if world is None:
        raise ValueError('Missing worldbody')
    free_bodies = [body for body in world.findall('body') if body.find('freejoint') is not None]
    if tuple(body.get('name') for body in free_bodies) != CUBES:
        raise ValueError('Unexpected free-body order; review the scene contract')
    suffix = []
    for body in free_bodies:
        pos = body.get('pos', '').split()
        if len(pos) != 3 or body.get('quat') is not None:
            raise ValueError('Expected xyz position and identity orientation')
        suffix.extend(pos + ['1', '0', '0', '0'])
    keys = robot.findall('keyframe/key')
    if not keys or not any(key.get('name') == 'home' for key in keys):
        raise ValueError('Panda home keyframe missing')
    for key in keys:
        qpos = key.get('qpos', '').split()
        ctrl = key.get('ctrl', '').split()
        if len(qpos) != 9 or len(ctrl) != 8:
            raise ValueError('Upstream Panda dimensions changed; review keyframe mapping')
        key.set('qpos', ' '.join(qpos + suffix))
        if 'qvel' in key.attrib:
            qvel = key.get('qvel', '').split()
            if len(qvel) != 9:
                raise ValueError('Unexpected Panda qvel length')
            key.set('qvel', ' '.join(qvel + ['0'] * 18))
    return robot


def generate(panda: Path, workcell: Path, output: Path) -> None:
    if output.resolve().parent != panda.resolve().parent or output.resolve() == panda.resolve():
        raise ValueError('Output must be a different file beside panda.xml')
    root = compose(panda, workcell)
    ET.indent(root, space='  ')
    temp = None
    try:
        with tempfile.NamedTemporaryFile(dir=output.parent, prefix='.scene-', suffix='.xml', delete=False) as f:
            temp = Path(f.name)
            ET.ElementTree(root).write(f, encoding='utf-8', xml_declaration=True)
        os.chmod(temp, 0o644)
        os.replace(temp, output)
    finally:
        if temp is not None and temp.exists():
            temp.unlink()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('panda', 'workcell', 'output'):
        parser.add_argument(f'--{name}', required=True, type=Path)
    args = parser.parse_args()
    generate(args.panda, args.workcell, args.output)
    print(f'Generated workcell: {args.output}')


if __name__ == '__main__':
    main()
