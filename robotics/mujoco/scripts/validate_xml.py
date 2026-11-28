#!/usr/bin/env python3
"""Check XML syntax and root element; MuJoCo performs semantic compilation."""
import sys
from pathlib import Path
from xml.etree import ElementTree as ET
for name in sys.argv[1:]:
    path = Path(name)
    try:
        if ET.parse(path).getroot().tag != 'mujoco':
            raise ValueError('root must be <mujoco>')
    except (OSError, ET.ParseError, ValueError) as exc:
        sys.exit(f'{path}: {exc}')
    print(f'XML structure OK: {path}')
