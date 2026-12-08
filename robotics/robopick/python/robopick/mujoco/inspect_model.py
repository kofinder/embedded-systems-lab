"""Inspect the same MJCF model used by the native C++ application."""
import argparse
from pathlib import Path

import mujoco
from robopick.robot.state import read_state


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model', required=True, type=Path)
    args = parser.parse_args()
    model = mujoco.MjModel.from_xml_path(str(args.model.resolve()))
    data = mujoco.MjData(model)
    home = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_KEY, 'home')
    if home >= 0:
        mujoco.mj_resetDataKeyframe(model, data, home)
    mujoco.mj_forward(model, data)
    state = read_state(model, data)
    print('=== RoboPick Python model inspection ===')
    print(f'Arm positions (rad): {state.position_rad}')
    print(f'Gripper width (m): {state.gripper_width_m:.6f}')
    print(f'MuJoCo: {mujoco.__version__}')
    print(f'nq={model.nq}, nv={model.nv}, nu={model.nu}, cameras={model.ncam}')
    for label, obj, count in (
        ('Joint', mujoco.mjtObj.mjOBJ_JOINT, model.njnt),
        ('Actuator', mujoco.mjtObj.mjOBJ_ACTUATOR, model.nu),
        ('Camera', mujoco.mjtObj.mjOBJ_CAMERA, model.ncam),
    ):
        for index in range(count):
            print(f'{label} {index}: {mujoco.mj_id2name(model, obj, index)}')


if __name__ == '__main__':
    main()
