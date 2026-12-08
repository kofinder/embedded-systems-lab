# 30 Vision-Language-Action robotics projects

**For:** Ubuntu 24.04 • C++ developer who also uses Python • ROS 2 Jazzy • MuJoCo 4.0.1 • RTX 3050 6 GB.

This is a **hands-on VLA learning track**, not a pretrained humanoid VLA foundation model.
It covers camera observations, structured language, visual grounding, safe action representations,
closed-loop control, demonstration datasets, a small CPU-trained policy, ROS 2 messaging,
a C++ execution bridge, a real MuJoCo physics example, and a final simulated pick-and-place.

Projects 01–28 and 30 run with **Python's standard library and/or GCC**.
Project 29 needs your already-installed MuJoCo Python environment. Project 27 has an optional
real ROS 2 mode. Project 28 is an Isaac Lab **interface dry run**, not a claim of sim integration.
No RTX renderer, internet, pretrained model weights or cloud account are required for core lessons.

## Install into your existing robotics workspace

```bash
cd ~/workspaces/embedded-systems-lab/robotics
unzip ~/Downloads/robotics_30_vla_projects.zip
cd learning-30-vla-projects
./run.sh 01
./run.sh 17
./run.sh 20
./run.sh 25
./run.sh 29
./run.sh 30
```

`./run.sh 29` automatically looks for `../.venvs/mujoco/bin/python` where your robotics
workspace contains `.venvs/mujoco`. If the location differs, set:

```bash
export VLA_PYTHON=/path/to/your/python-with-mujoco
./run.sh 29
```

For project-specific instructions, open `projects/NN_name/README.md`. You can also run
`projects/NN_name/run.sh` from any working directory. **Outputs** are generated under
`learning-30-vla-projects/outputs/`; this folder is gitignored.

### Optional ROS 2 Jazzy exercise

```bash
source /opt/ros/jazzy/setup.bash
./run.sh 27 --ros
```

See `projects/27_ros2_topic_bridge/ROS2_RUN.md` for the separate C++ subscriber.

## What counts as a real VLA model?

A research VLA foundation policy typically consumes camera images, robot states and text
instructions, then predicts action chunks or trajectories. Training/serving models such as
GR00T or OpenVLA requires separate checkpoints, tokenizers, device runtimes and a robot
specific action representation. The projects here **build and verify the interfaces**;
Project 20 trains only a tiny softmax policy on synthetic features. It is not a
substitute for a pretrained image-text-action foundation model.

For real robot use, never allow arbitrary model text to drive hardware directly. Add
independent limits, watchdogs, collision checks, E-stop and human supervision.

## Quick start (all lesson IDs)

```bash
./run.sh 01
./run.sh 07
./run.sh 13
./run.sh 20
./run.sh 21
./run.sh 22
./run.sh 25
./run.sh 26
./run.sh 27
./run.sh 28
./run.sh 29
./run.sh 30 pick the red ball and place on the right
```

## Curriculum

| # | Project | Main skill | Runtime |
|---|---|---|---|
| 01 | [Build a simulated RGB camera frame](projects/01_camera_frame/README.md) | Construct a reproducible 80x60 synthetic RGB image with three colored objects, save it as PPM and store structured camera metadata | Python stdlib |
| 02 | [Color segmentation](projects/02_segmentation/README.md) | Compute a binary mask for red pixels | Python stdlib |
| 03 | [Connected-component object detection](projects/03_object_detection/README.md) | Convert pixel masks into separate objects and bounding boxes using connected components | Python stdlib |
| 04 | [Extract normalized visual features](projects/04_visual_features/README.md) | Compute object center, normalized coordinates, apparent area and simple geometry features | Python stdlib |
| 05 | [Parse robot instructions](projects/05_language_parser/README.md) | Parse a controlled subset of language into typed intent, attributes and destination | Python stdlib |
| 06 | [Define and validate safe robot actions](projects/06_action_schema/README.md) | Create an allowlisted action protocol and reject out-of-range, nonfinite or unexpected command values | Python stdlib |
| 07 | [Ground language in image detections](projects/07_visual_grounding/README.md) | Resolve a text instruction into one visible object, with attributes and object location | Python stdlib |
| 08 | [Fail safely when the instruction is ambiguous](projects/08_ambiguity_handling/README.md) | Demonstrate rejection when several detections match a non-specific request | Python stdlib |
| 09 | [Proportional visual servoing](projects/09_visual_servoing/README.md) | Iteratively move a virtual end effector toward a detected object center with bounded position updates | Python stdlib |
| 10 | [Workspace bounds and emergency stop](projects/10_safety_envelope/README.md) | Create a software stop latch and confirm it prevents further movement | Python stdlib |
| 11 | [Track robot and object state](projects/11_world_state/README.md) | Run a bounded virtual robot toward an object, log its state and record the sequence | Python stdlib |
| 12 | [Plan a pick-and-place instruction](projects/12_task_planning/README.md) | Convert a grounded target into an explicit sequence of approach, grasp, transport and release steps | Python stdlib |
| 13 | [Execute a pick-place state machine](projects/13_task_state_machine/README.md) | Execute the task plan against a 2D gripper simulation and verify that a red object moves to the drop zone | Python stdlib |
| 14 | [Smooth noisy object detections](projects/14_temporal_filter/README.md) | Use an exponential moving average on a noisy measured object center, compare mean absolute error | Python stdlib |
| 15 | [Estimate distance from known object size](projects/15_monocular_depth/README.md) | Apply the pinhole camera relationship to a known-size marker | Python stdlib |
| 16 | [Fuse two noisy camera measurements](projects/16_sensor_fusion/README.md) | Use inverse-variance weighting to combine independent noisy 2D object position estimates | Python stdlib |
| 17 | [Record multimodal demonstrations](projects/17_dataset_recorder/README.md) | Generate reproducible records that pair images-derived object detections, language commands, robot state and expert actions | Python stdlib |
| 18 | [Validate dataset schemas and labels](projects/18_dataset_validator/README.md) | Detect missing fields, invalid labels and incorrect feature sizes before using data for training | Python stdlib |
| 19 | [Split data without episode leakage](projects/19_episode_split/README.md) | Perform a deterministic train/validation/test split by episode ID, not by individual frame | Python stdlib |
| 20 | [Train a tiny behavior-cloning policy](projects/20_behavior_cloning/README.md) | Use pure Python SGD to train a five-action softmax classifier from visual target coordinates and grounded text color | Python stdlib |
| 21 | [Evaluate held-out policy predictions](projects/21_policy_metrics/README.md) | Compute held-out accuracy, confidence and a confusion matrix for a toy learned policy | Python stdlib |
| 22 | [Use a learned policy in a feedback loop](projects/22_closed_loop_policy/README.md) | Feed repeated observations to the trained softmax policy; update simulated end-effector position and stop at the target | Python stdlib |
| 23 | [DAgger-style expert correction](projects/23_dataset_aggregation/README.md) | Add an expert-labeled set of challenging states, retrain and compare its held-out behavior | Python stdlib |
| 24 | [Validate externally generated VLA actions](projects/24_model_output_guard/README.md) | Wrap prospective LLM/VLA action outputs with strict JSON schema checks and rejection of unsafe/unrecognized commands | Python stdlib |
| 25 | [Native C++17 action validator and executor](projects/25_cpp_action_controller/README.md) | Compile a bounded C++ action executor that interprets typed MOVE, GRIP and STOP instructions from stdin | C++17 |
| 26 | [Bridge Python policy to a C++ controller](projects/26_cpp_python_bridge/README.md) | Use a subprocess and explicit line protocol to send bounded planned actions to the native C++ controller | Python stdlib |
| 27 | [Publish VLA actions over ROS 2](projects/27_ros2_topic_bridge/README.md) | Demonstrate transport of a validated robot action over std_msgs/String; dry-run is available without sourcing ROS 2 | ROS 2 optional |
| 28 | [Define an Isaac Lab action adapter](projects/28_isaac_lab_adapter/README.md) | Convert a high-level requested pose into fixed-size clamped joint position targets | Python stdlib |
| 29 | [MuJoCo MJCF closed-loop reaching](projects/29_mujoco_reaching/README.md) | Run a real 2-axis sliding robot in the installed MuJoCo physics engine using position actuators, grounding a red target from synthetic camera pixels | MuJoCo Python |
| 30 | [End-to-end visual-language-action capstone](projects/30_capstone_pick_place/README.md) | Execute a bounded synthetic pick-and-place episode: RGB image → color detector → language grounding → planner → gripper simulator → evaluation/logging | Python stdlib |

## Project layout

```text
learning-30-vla-projects/
├── run.sh                 # single CLI entry point: ./run.sh NN
├── README.md              # curriculum and setup
├── vla_course/            # shared, tested educational vision/language/action code
├── projects/01_.../       # main.py, run.sh, README.md
├── projects/25_.../       # native C++17 main.cpp, actions.txt
├── projects/27_.../       # optional ROS 2 C++ subscriber
├── projects/29_.../       # MuJoCo main.py and MJCF model.xml
├── projects/30_.../       # end-to-end capstone
├── tests/                 # dependency-free automated checks
└── outputs/               # generated image frames, policies, traces (created by runs)
```

## Debugging with VS Code

Open this `learning-30-vla-projects` directory in VS Code. Place breakpoints in `main.py`
or `vla_course/` and run `python3 projects/01_camera_frame/main.py` with `PYTHONPATH=.`.
For C++, compile `projects/25_cpp_action_controller/main.cpp` with `g++ -g -O0` and use GDB.
For MuJoCo, select the `robotics/.venvs/mujoco/bin/python` interpreter.

## Running tests

```bash
python3 -m unittest discover -s tests -v
bash test_all.sh
```

The `test_all.sh` script runs every core lesson; it reports `SKIP` for MuJoCo if the
Python module is not installed. ROS 2 live transport and Isaac Lab simulation require
separate external system installations and are not assumed by this test suite.

## Sources for the optional real integrations

- MuJoCo 4.0.1 Python: https://mujoco.readthedocs.io/en/4.0.1/python.html
- ROS 2 Jazzy C++: https://docs.ros.org/en/jazzy/Tutorials/Beginner-Client-Libraries/Writing-A-Simple-Cpp-Publisher-And-Subscriber.html
- Isaac Lab 3.0 controllers: https://docs.nvidia.com/isaaclab/3.0/concepts/controllers

**License:** MIT. All course code and synthetic datasets are original educational examples.

## Continuing beyond the course

Read [`REAL_VLA_NEXT_STEPS.md`](REAL_VLA_NEXT_STEPS.md) for how to attach a genuine
pretrained model, use a remote GPU for photorealism and put an independent C++ safety
controller between model actions and a real robot.
