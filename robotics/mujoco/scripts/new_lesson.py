#!/usr/bin/env python3
"""Copy a lesson's source/configuration without copying generated results."""
import re
import shutil
import sys
from pathlib import Path

root, name, template = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
if not all(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]*', v) for v in (name, template)):
    sys.exit('Use a lesson name beginning with a letter or digit, followed by letters, digits, _ or -')
src, dst = root / template, root / name
if not (src / 'lesson.mk').is_file():
    sys.exit(f'Unknown template: {template}')
if dst.exists():
    sys.exit(f'Refusing to overwrite existing directory: {dst}')
shutil.copytree(src, dst, ignore=shutil.ignore_patterns('results', 'output', 'build', '__pycache__', '.git'))
(dst / 'results').mkdir()
cmake = dst / 'CMakeLists.txt'
cmake.write_text(re.sub(r'project\([^\s)]+', f'project({name}', cmake.read_text(), count=1))
model = dst / 'models/robot.xml'
model.write_text(re.sub(r'(<mujoco\s+model=")[^"]+"', rf'\g<1>{name}"', model.read_text(), count=1))
print(f'Created {dst} from {template}. Edit model/controller and update lesson.mk validation profile if needed.')
