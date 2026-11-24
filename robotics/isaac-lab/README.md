# Isaac Lab — 30 robotics learning projects (C++ + Python)

A practical continuation of your **25 MuJoCo** + **30 VLA** + **30 Isaac Sim** course series. Written for the existing workspace:

```text
/home/kothein/workspaces/embedded-systems-lab/robotics/
    third_party/IsaacLab/            # existing checkout; NOT copied into this ZIP
    learning-30-isaac-lab-projects/   # this course
```

**Important honesty about what runs where:** Projects **01–18** are standalone Python implementations of robot learning concepts. Projects **19–20** are standalone native C++ policies/safety examples. They do **not** execute the Isaac Lab simulator, intentionally allowing you to learn/test algorithms on your RTX 3050 first. Projects **21–29** are actual Isaac Lab 3.0 command-line workflows with Newton physics or NVIDIA's external task generator. Project **30** requires full Isaac Sim on a compatible remote RTX GPU.

## Setup

```bash
cd ~/workspaces/embedded-systems-lab/robotics
unzip ~/Downloads/robotics_30_isaac_lab_projects.zip
cd learning-30-isaac-lab-projects
./list.sh
./run.sh 01
./run.sh 19
./verify.sh
```

No pip install is required for projects 01–20. Python 3.12 and `g++` are already present on your machine. Use `uv` and `third_party/IsaacLab` for projects 21–30 (the course script changes into that source directory automatically).

## Actual Isaac Lab examples

```bash
./run.sh 21    # list available tasks and physics presets
./run.sh 22    # zero-action Cartpole smoke test
./run.sh 23    # random-action Cartpole smoke test
./run.sh 24    # short PPO training on Newton
./run.sh 25    # load latest checkpoint, Newton visualizer
./run.sh 26    # runtime benchmark
./run.sh 27    # Newton camera task, if it is registered
./run.sh 28    # humanoid smoke test; validates task name
./run.sh 29    # generate your OWN external Isaac Lab project
# 30 ONLY on a compatible RTX cloud/workstation:
ALLOW_FULL_ISAAC_SIM=1 ./run.sh 30
```

Start 21–23 before beginning training. `./run.sh 24` is only a short training smoke test, not a guaranteed successful policy. If memory is insufficient, edit the script and lower `--num_envs`; view GPU use with `nvidia-smi`. Project 25 needs a checkpoint created by Project 24 or another training run.

## Project catalog

| Project | Description | Mode |
|---|---|---|
| 01 | Markov Decision Processes | Offline Python |
| 02 | Cartpole dynamics | Offline Python |
| 03 | PD joint controller | Offline Python |
| 04 | Reward engineering | Offline Python |
| 05 | Episode resets and termination | Offline Python |
| 06 | Gaussian action exploration | Offline Python |
| 07 | Monte Carlo returns | Offline Python |
| 08 | Tabular Q-learning | Offline Python |
| 09 | Online observation normalization | Offline Python |
| 10 | Domain randomization | Offline Python |
| 11 | Curriculum learning | Offline Python |
| 12 | Batched environment simulation | Offline Python |
| 13 | PPO clipping | Offline Python |
| 14 | Generalized Advantage Estimation | Offline Python |
| 15 | RL rollout collection | Offline Python |
| 16 | Behavior cloning | Offline Python |
| 17 | REINFORCE policy gradient | Offline Python |
| 18 | Policy evaluation and baselines | Offline Python |
| 19 | C++ action safety controller | Offline C++ |
| 20 | C++ linear policy inference | Offline C++ |
| 21 | Isaac Lab task registry | Isaac Lab 3.0 Newton |
| 22 | Cartpole zero-action baseline | Isaac Lab 3.0 Newton |
| 23 | Cartpole random-action baseline | Isaac Lab 3.0 Newton |
| 24 | PPO training via RSL-RL | Isaac Lab 3.0 Newton |
| 25 | Replay a learned policy | Isaac Lab 3.0 Newton |
| 26 | Runtime benchmarking | Isaac Lab 3.0 Newton |
| 27 | Newton camera observations | Isaac Lab 3.0 Newton |
| 28 | Humanoid dynamics smoke test | Isaac Lab 3.0 Newton |
| 29 | Generate an external Isaac Lab project | Isaac Lab 3.0 Newton |
| 30 | Isaac Lab with full Isaac Sim (cloud) | Isaac Sim remote |

## How to study each lesson

Each `projects/NN_name/README.md` has the objective, prerequisites, run command, observable output, and a specific exercise. Change one parameter at a time and save your observations. Projects 01–20 write reproducible results under `outputs/`; `verify.sh` runs all 20 locally.

## Command options and version compatibility

This pack targets **Isaac Lab 3.0 / `release/3.0.0`** with the **Newton MJWarp** backend. Check `./run.sh 21` first because actual task availability depends on your checkout. `--num_envs`, `--max_iterations`, `--viz`, `physics=newton_mjwarp`, and `renderer=newton_renderer` follow NVIDIA's Isaac Lab 3.0 CLI. On older Isaac Lab releases (2.x), the interface is substantially different. Do not copy the commands directly to 2.x.

`run.sh` assumes sibling folder `../third_party/IsaacLab`; override with `ISAACLAB_ROOT=/path/to/IsaacLab`. Run scripts do not modify your ROS 2 installation, ESP32 or STM32 projects. Project 29 generates its own task package under this course's `outputs/` directory.

## Learning outcomes

- Distinguish MDP, observation, action, reward, termination and truncation.
- Build safety limits and simple C++ controllers.
- Understand PPO clipping, advantage estimation, policy gradients, behavior cloning, domain randomization and curriculum learning.
- Find supported Isaac Lab tasks; train/play/benchmark Newton-based policies.
- Generate a clean external Isaac Lab task rather than modifying vendor source.
- Plan cloud GPU usage for Isaac Sim RTX.

## Testing claims

`verify.sh` checks manifest integrity and Python syntax, runs projects 01–20, compiles C++ projects 19–20, and checks shell syntax 21–30. It does **not** claim to have executed NVIDIA Isaac Lab or full Isaac Sim inside this package-building environment. Their runtime results must be validated on your Ubuntu laptop or supported remote workstation.

## Official references

- https://docs.nvidia.com/isaaclab/3.0/isaac-lab/quickstart
- https://docs.nvidia.com/isaaclab/3.0/isaac-lab/installation
- https://docs.nvidia.com/isaaclab/3.0/concepts/reinforcement-learning
- https://docs.nvidia.com/isaaclab/3.0/developer-tools/build-your-own-project-or-task
