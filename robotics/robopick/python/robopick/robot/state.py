"""Read-only Panda state adapter for the Python MuJoCo workflow."""
from dataclasses import dataclass
import mujoco


@dataclass(frozen=True)
class RobotState:
    time_s: float
    position_rad: tuple[float, ...]
    velocity_rad_s: tuple[float, ...]
    finger_position_m: tuple[float, ...]
    finger_velocity_m_s: tuple[float, ...]
    gripper_width_m: float


def read_state(model: mujoco.MjModel, data: mujoco.MjData) -> RobotState:
    """Use named addresses, excluding free-body object coordinates."""
    def joint(name: str, kind: int) -> tuple[float, float]:
        index = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_JOINT, name)
        if index < 0 or model.jnt_type[index] != kind:
            raise ValueError(f'Missing or incompatible Panda joint: {name}')
        return float(data.qpos[model.jnt_qposadr[index]]), float(data.qvel[model.jnt_dofadr[index]])

    arm = [joint(f'joint{i}', mujoco.mjtJoint.mjJNT_HINGE) for i in range(1, 8)]
    fingers = [joint(f'finger_joint{i}', mujoco.mjtJoint.mjJNT_SLIDE) for i in range(1, 3)]
    positions = tuple(p for p, _ in fingers)
    return RobotState(float(data.time), tuple(p for p, _ in arm), tuple(v for _, v in arm),
                      positions, tuple(v for _, v in fingers), sum(positions))
