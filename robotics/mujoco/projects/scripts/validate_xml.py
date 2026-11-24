#!/usr/bin/env python3
"""Offline structural XML checks; MuJoCo itself does semantic validation on launch."""
from pathlib import Path
from xml.etree import ElementTree as ET
root = Path(__file__).resolve().parents[1]
models = sorted((root/'projects').glob('*/model.xml'))
assert len(models) == 25, f'Expected 25 models, found {len(models)}'
for path in models:
    tree = ET.parse(path)
    assert tree.getroot().tag == 'mujoco', path
    print('XML OK', path.parent.name)
