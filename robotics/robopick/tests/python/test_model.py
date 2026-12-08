"""Headless physics and scene contract checks using the Python MuJoCo API."""
import argparse
from pathlib import Path

import mujoco
import numpy as np

CUBES = ('red_cube', 'green_cube', 'blue_cube')


def require(ok, message):
    if not ok:
        raise RuntimeError(message)
    print(f'[PASS] {message}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model', required=True, type=Path)
    args = parser.parse_args()
    model = mujoco.MjModel.from_xml_path(str(args.model.resolve()))
    data = mujoco.MjData(model)
    require((model.nq, model.nv, model.nu) == (30, 27, 8), 'Workcell dimensions')
    home = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_KEY, 'home')
    require(home >= 0, 'Home keyframe exists')
    require(mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_CAMERA, 'overview_rgb') >= 0, 'Named RGB camera')
    mujoco.mj_resetDataKeyframe(model, data, home)
    mujoco.mj_forward(model, data)
    initial = data.qpos.copy()
    ids = [mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_BODY, name) for name in CUBES]
    require(all(i >= 0 for i in ids), 'Three task objects')
    require(np.allclose(data.xpos[ids, 2], 0.023), 'Initial cube positions')
    start = data.time
    for _ in range(1000):
        mujoco.mj_step(model, data)
        if not (np.isfinite(data.qpos).all() and np.isfinite(data.qvel).all()):
            raise RuntimeError('Nonfinite physics state')
    require(np.isclose(data.time - start, 1000 * model.opt.timestep), 'Simulation time')
    require(np.allclose(data.xpos[ids, 2], 0.022, atol=0.008), 'Cubes settle on workbench')
    mujoco.mj_resetDataKeyframe(model, data, home)
    mujoco.mj_forward(model, data)
    require(np.allclose(data.qpos, initial), 'Reset restores robot and cubes')


if __name__ == '__main__':
    main()
