"""Optional RGB capture from the named camera. Writes a dependency-free PPM."""
import argparse
from pathlib import Path

import mujoco
import numpy as np


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    model = mujoco.MjModel.from_xml_path(str(args.model.resolve()))
    data = mujoco.MjData(model)
    home = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_KEY, 'home')
    if home < 0:
        raise RuntimeError('Missing home keyframe')
    mujoco.mj_resetDataKeyframe(model, data, home)
    mujoco.mj_forward(model, data)
    # Renderer requires a supported GL context (GLFW, EGL or OSMesa).
    with mujoco.Renderer(model, height=480, width=640) as renderer:
        renderer.update_scene(data, camera='overview_rgb')
        rgb = renderer.render()
        if rgb.shape != (480, 640, 3) or rgb.dtype != np.uint8:
            raise RuntimeError(f'Unexpected RGB array: {rgb.shape}, {rgb.dtype}')
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_bytes(b'P6\n640 480\n255\n' + rgb.tobytes())
    print(f'RGB capture: {args.output} (480, 640, 3), uint8')


if __name__ == '__main__':
    main()
