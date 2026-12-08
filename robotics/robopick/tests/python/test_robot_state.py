"""Validate named robot state extraction without a rendering context."""
import argparse
import math
import mujoco
from robopick.robot.state import read_state


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--model', required=True)
    args = parser.parse_args()
    model = mujoco.MjModel.from_xml_path(args.model)
    data = mujoco.MjData(model)
    home = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_KEY, 'home')
    require(home >= 0, "Missing home keyframe")
    mujoco.mj_resetDataKeyframe(model, data, home)
    state = read_state(model, data)
    require(len(state.position_rad) == len(state.velocity_rad_s) == 7, "Arm state dimensions")
    require(len(state.finger_position_m) == 2, "Finger state dimensions")
    require(math.isclose(state.gripper_width_m, 0.08, abs_tol=1e-8), "Home gripper width")
    j = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_JOINT, 'joint3')
    require(j >= 0, "Missing joint3")
    data.qpos[model.jnt_qposadr[j]] = 0.123
    data.qvel[model.jnt_dofadr[j]] = 0.456
    updated = read_state(model, data)
    require(updated.position_rad[2] == 0.123 and updated.velocity_rad_s[2] == 0.456, "Named joint state")
    cube = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_BODY, 'red_cube')
    require(cube >= 0 and model.body_jntadr[cube] >= 0, "Missing cube joint")
    data.qpos[model.jnt_qposadr[model.body_jntadr[cube]]] += 0.1
    require(read_state(model, data) == updated, 'Object coordinates leaked into robot state')
    print('[PASS] Python robot state, named addresses and object isolation')


if __name__ == '__main__':
    main()
