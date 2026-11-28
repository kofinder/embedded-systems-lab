#!/usr/bin/env python3
"""Scaffold a lesson or project from an existing entry; never overwrite."""
import re
import shutil
import sys
from menagerie import CATALOG, create
from pathlib import Path

root, kind, name, template = Path(sys.argv[1]), *sys.argv[2:]
valid = r'[A-Za-z0-9][A-Za-z0-9_-]*'
if kind not in ('lessons', 'projects') or not all(re.fullmatch(valid, v) for v in (name, template)):
    sys.exit('Use names beginning with a letter or digit, followed by letters, digits, _ or -')
if kind == 'projects' and name in CATALOG:
    try:
        create(name, name, template)
    except (OSError, ValueError) as exc:
        sys.exit(str(exc))
    sys.exit(0)
choices = [root / group / template for group in ('lessons', 'projects')]
choices = [p for p in choices if (p / 'lesson.mk').is_file()]
if len(choices) != 1:
    sys.exit(f'Template missing or ambiguous: {template}')
src, dst = choices[0], root / kind / name
if (src/'menagerie.json').exists():
    sys.exit('Use make new PROJECT=... MODEL_ID=... to scaffold another Menagerie project')
if dst.exists():
    sys.exit(f'Refusing to overwrite existing directory: {dst}')
shutil.copytree(src, dst, ignore=shutil.ignore_patterns('results', 'output', 'build', '__pycache__', '.git'))
(dst / 'results').mkdir()
cmake = dst / 'CMakeLists.txt'
cmake.write_text(re.sub(r'project\([^\s)]+', f'project({name}', cmake.read_text(), count=1))
model = dst / 'models/robot.xml'
model.write_text(re.sub(r'(<mujoco\s+model=")[^"]+"', rf'\g<1>{name}"', model.read_text(), count=1))
# Do not claim copied physics-specific tests apply to a modified robot.
config = dst / 'lesson.mk'
config.write_text(re.sub(r'^PROFILE\s*=.*$', 'PROFILE = generic', config.read_text(), flags=re.M))
(dst / 'README.md').write_text(f'# {name}\n\nScaffold copied from `{src.name}`. Edit `models/robot.xml` and `src/main.cpp`.\n\nRun `make studio`, `make record`, `make plot`, and `make analyze`.\nThe default generic profile checks data integrity only. Add model-specific tests before trusting the physics.\nSee [the source lesson](../../{src.parent.name}/{src.name}/README.md) if available.\n')
print(f'Created {dst} from {src.name}; validation profile is generic.')
