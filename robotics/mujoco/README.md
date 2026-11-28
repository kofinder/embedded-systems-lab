# MuJoCo with C++

A learning roadmap and quick reference for robot simulation, control, and C++ development.

**New: [COURSE.md](COURSE.md)** — twelve hands-on lessons numbered 01–12, each with a local README, C++ application, model and telemetry validation.

## Quick start — integrated lesson workspace (Ubuntu)

The root Makefile is shared by every lesson. Existing lessons: `pendulum`, `joint_control`, `free_fall`. From the workspace root:

```bash
make list
make studio LESSON=pendulum
make record LESSON=pendulum
make plot LESSON=pendulum
make analyze LESSON=pendulum
```

Or `cd pendulum` and omit `LESSON=pendulum`. `make run` prints the numeric CSV; `make record` saves it under the selected lesson's `results/` directory; `make analyze` runs the shared standard-library Python validator. The original pendulum CSV is preserved in `pendulum/results/pd.csv`. The PD target-accuracy test is expected to fail for the original data because gravity causes a nonzero error. This is an intentional test failure, not a build problem.

### Dependencies and tool configuration

```bash
sudo apt install build-essential cmake python3
# Optional: use your extracted native MuJoCo installation (instead of Python wheel)
export MUJOCO_HOME="$HOME/.local/opt/mujoco"
# Optional explicit paths for GUI tools
export MUJOCO_STUDIO="$MUJOCO_HOME/bin/mujoco_studio"
# export PLOTJUGGLER=/absolute/path/to/PlotJuggler.AppImage
```

The build supports the native MuJoCo release (`include/` and `lib/`) or the original Python wheel at `../.venvs/mujoco/bin/python`. Override with `MUJOCO_PKG=/path/to/wheel-or-release` or `MUJOCO_PYTHON=/path/to/python`. `MUJOCO_PKG` takes priority over `MUJOCO_HOME`; unset `MUJOCO_HOME` for wheel discovery. Run `make clean` before switching SDKs. Studio and PlotJuggler are separately installed GUI programs; the launcher detects common binary names and the previously used AppImage path. PlotJuggler must support `-d` (PJ3 or PJ4.1+); older versions can open the CSV manually. Studio is launched from its executable directory using an absolute model path. Keep the previously configured asset symlink if your Studio installation requires it. Studio runs the MJCF in a separate process: it does not replay the C++ controller or share its `mjData`.

### Experiments

```bash
cd pendulum
make record MODE=pd
make record MODE=pid
make record MODE=pd_gravity
make plot MODE=pid
make analyze MODE=pid
make plot MODE=pd OUTPUT=pd.csv
```

`MODE` selects the actual pendulum controller and default filename. `OUTPUT=experiment.csv` changes only the output filename. Each pendulum experiment uses the same 16-second duration and logs every physics step. The validator checks the selected controller equation, torque bounds and expected equilibrium for the original XML and gains. It does not prove transient or real-hardware accuracy. Joint-control validation checks the existing moving-reference formula; free-fall validation checks the pre-contact trajectory. Modify the profile when changing the model or gains (`PROFILE=generic` checks data integrity only). PID validation requires uniform full-rate logging beginning at zero.

### Create a new lesson

```bash
# From the mujoco workspace root
make new LESSON=my_robot TEMPLATE=pendulum
cd my_robot
make check
make studio
make build
make record
make plot
make analyze
```

`TEMPLATE` can also be `free_fall` or `joint_control`. The new lesson copies source, XML and build configuration but not recorded data, and refuses to overwrite an existing directory. Edit `models/robot.xml`, `src/main.cpp` and `lesson.mk` as needed. All lessons share `include/simulator/`, `analysis/validate.py`, and the root Makefile. New custom telemetry should print one CSV header beginning `time` or `time_s` and numeric rows in strictly increasing time order. Use `make analyze PROFILE=generic` for a custom model until its independent validation is implemented. `make check` checks XML structure, not MJCF semantic correctness. `make clean` removes only the selected build folder, not source or CSV results.

## On this page

- [Learning roadmap](#learning-roadmap)
- [Simulation essentials](#simulation-essentials)
- [Core reference](#core-reference)
- [Physics and model APIs](#physics-and-model-apis)
- [Visualization and UI](#visualization-and-ui)
- [Extensions and analysis](#extensions-and-analysis)
- [Math utilities](#math-utilities)
- [Model editing and diagnostics](#model-editing-and-diagnostics)

## Learning roadmap

### Physics simulation

- Install MuJoCo and CMake
- Learn `mjModel` and `mjData`
- Understand MJCF and URDF
- Implement a simulation loop

### Robot control

- PID and PD controllers
- Motor torque control
- Position and velocity control
- Sensor feedback

### Robotics mathematics

- Forward and inverse kinematics
- Jacobians
- Forward and inverse dynamics
- Eigen linear algebra

### Advanced robotics

- Trajectory planning
- Model predictive control (MPC)
- Whole-body control
- Collision avoidance

### Artificial intelligence

- Reinforcement learning
- Neural network inference in C++
- ONNX Runtime
- Sim-to-real transfer

### Professional development

- ROS 2 integration
- Multithreaded simulation
- Robot hardware interfaces
- Real-world controller deployment

## Simulation essentials

![MuJoCo API architecture from robot definition through physics, C++ control, visualization, and application output](architecture.png)

### Model, data, and time stepping

- `mjModel` — Robot configuration and physical properties
- `mjData` — Runtime simulation state and computation workspace
- `mj_step()` — Advance the physics simulation by one time step

### Common functions

- `mj_loadXML()` — Load a robot model
- `mj_makeData()` — Allocate simulation data
- `mj_forward()` — Calculate forward dynamics without advancing time
- `mj_resetData()` — Reset simulation
- `mj_jacSite()` — Calculate a site Jacobian
- `mj_inverse()` — Calculate inverse dynamics
- `mj_deleteModel()` — Release model memory
- `mj_deleteData()` — Release simulation memory

### Runtime variables

- data->qpos        Generalized positions
- data->qvel        Generalized velocities
- data->qacc        Generalized accelerations
- data->ctrl        Actuator control inputs
- data->sensordata  Sensor measurements
- data->time        Simulation time

### Model fields

- `m->nq` — Number of position coordinates
- `m->nv` — Number of velocity degrees of freedom
- `m->nu` — Number of control inputs
- `m->na` — Number of actuator activation states
- `m->nbody` — Number of bodies
- `m->njnt` — Number of joints
- `m->ngeom` — Number of geometries
- `m->nsensor` — Number of sensors
- `m->body_mass` — Body masses
- `m->body_inertia` — Body inertia
- `m->jnt_type` — Joint types
- `m->jnt_range` — Joint limits
- `m->jnt_qposadr` — Joint position array addresses
- `m->jnt_dofadr` — Joint velocity array addresses
- `m->geom_friction` — Friction parameters
- `m->actuator_gear` — Actuator transmission parameters
- `m->opt` — Physics configuration

### Physics options

- `timestep` — Simulation step duration · Accuracy and control frequency
- `gravity` — Gravity vector · Space, Earth or custom environment
- `integrator` — State integration method · Numerical stability
- `solver` — Constraint solver · Contact and constraint behavior
- `iterations` — Maximum solver iterations · Accuracy versus performance
- `tolerance` — Solver termination tolerance · Numerical convergence
- `disableflags` — Disable physics features · Testing and debugging
- `enableflags` — Enable optional physics features · Specialized simulation

### Runtime data fields

- `d->time` — Simulation time · Scheduling
- `d->qpos` — Generalized positions · Joint feedback
- `d->qvel` — Generalized velocities · Velocity feedback
- `d->qacc` — Generalized accelerations · Dynamics analysis
- `d->ctrl` — Actuator commands · Robot control
- `d->act` — Actuator activation state · Actuator dynamics
- `d->sensordata` — Sensor readings · Perception and feedback
- `d->xpos` — Body world positions · Tracking
- `d->xquat` — Body world orientations · Orientation control
- `d->site_xpos` — Site world positions · End-effector tracking
- `d->qfrc_actuator` — Generalized actuator forces · Torque analysis
- `d->qfrc_applied` — User-applied generalized forces · External disturbance
- `d->xfrc_applied` — User-applied Cartesian body forces and torques · Push testing
- `d->qfrc_bias` — Bias forces · Dynamics compensation
- `d->contact` — Contact information · Collision analysis
- `d->ncon` — Number of detected contacts · Contact monitoring

## Core reference

### Numeric constants

- `mjPI` — Mathematical constant π
- `mjMINVAL` — Small numerical threshold
- `mjMAXVAL` — Large numerical threshold
- `mjNGROUP` — Number of geometry groups
- `mjMAXCONPAIR` — Contact limit for a geometry pair
- `mjVERSION_HEADER` — Header version identifier

### Other structures

- **Auxiliary** — `mjContact`, `mjVFS` · Contact information and virtual files
- **Logging** — `mjLogMessage` · Diagnostic and logging integration
- **Sim statistics** — `mjWarningStat`, `mjTimerStat`, `mjSolverStat` · Performance monitoring and numerical debugging
- **Visualization** — `mjvCamera`, `mjvScene`, `mjvOption`, `mjvPerturb` · Preparing a 3D scene
- **Rendering** — `mjrContext`, `mjrRect` · Drawing with OpenGL
- **Filament Rendering** — `mjrfContext`, `mjrfRenderRequest` · Modern graphics rendering
- **User Interface** — `mjUI`, `mjuiState`, `mjuiDef` · GUI controls and events
- **Model Editing** — `mjSpec`, `mjsBody`, `mjsJoint`, `mjsGeom` · Creating and modifying robot models
- **Plugins** — `mjpPlugin`, `mjpResourceProvider` · Custom engine extensions
- **Batched simulation          mjBatch, mjBatchConfig** — Running many simulation instances

### Naming conventions

- `mjt` — Primitive or enum type · `mjtNum`
- `mj` — Core types and physics API · `mj_step()`
- `mjf` — Function pointer type · `mjfGeneric`
- `mjcb` — Physics callback · `mjcb_control`
- `mju` — Utility and math functions · `mju_dot()`
- `mjv` — Abstract visualization · `mjv_updateScene()`
- `mjr` — Classic OpenGL rendering · `mjr_render()`
- `mjrf` — Filament rendering · `mjrf_render()`
- `mjui` — User interface functions · `mjui_event()`
- `mjs` — Model specification and editing · `mjs_addBody()`
- `mjp` — Plugin and resource provider API · `mjp_registerPlugin()`
- `mjb` — Batched simulation · `mjb_step()`

## Physics and model APIs

### Model loading and compilation

- `mj_loadXML()` — Parse and compile XML directly
- `mj_parseXML()` — Parse XML into an editable specification
- `mj_parseXMLString()` — Parse XML from a string
- `mj_compile()` — Compile an `mjSpec`
- `mj_recompile()` — Recompile an edited specification
- `mj_loadModel()` — Load a compiled binary model
- `mj_saveModel()` — Save a compiled binary model

### Simulation steps and dynamics

- `mj_step()` — Advances simulation time
- `mj_step1()` — Executes the first portion of a simulation step
- `mj_step2()` — Executes the remaining portion
- `mj_forward()` — Recomputes forward dynamics without advancing time
- `mj_inverse()` — Computes inverse dynamics
- `mj_forwardSkip()` — Forward dynamics while skipping selected stages
- `mj_inverseSkip()` — Inverse dynamics while skipping selected stages

### State, Jacobians, and forces

- `mj_name2id()` — Find an object by name
- `mj_id2name()` — Find an object's name
- `mj_jac()` — Calculate a point Jacobian
- `mj_jacBody()` — Calculate a body Jacobian
- `mj_jacSite()` — Calculate a site Jacobian
- `mj_fullM()` — Expand the generalized inertia matrix
- `mj_mulM()` — Multiply by the inertia matrix
- `mj_contactForce()` — Retrieve contact forces
- `mj_objectVelocity()` — Retrieve spatial velocity
- `mj_objectAcceleration()` — Retrieve spatial acceleration
- `mj_getState()` — Save simulation state
- `mj_setState()` — Restore simulation state
- `mj_integratePos()` — Integrate generalized positions
- `mj_differentiatePos()` — Compute position differences in velocity coordinates
- `mj_geomDistance()` — Calculate distance between geometries
- `mj_applyFT()` — Apply Cartesian forces and torques through generalized forces

### Forward dynamics stages

- `mj_fwdPosition()` — Position-dependent computations
- `mj_fwdVelocity()` — Velocity-dependent computations
- `mj_fwdActuation()` — Actuator force calculations
- `mj_fwdAcceleration()` — Unconstrained acceleration calculations
- `mj_fwdConstraint()` — Constraint forces and constrained acceleration
- `mj_Euler()` — Euler-family integration

### Kinematics, constraints, and sensors

- `mj_kinematics()` — Calculate body and geometry transformations
- `mj_comPos()` — Center-of-mass-related computations
- `mj_crb()` — Composite rigid-body inertia calculation
- `mj_collision()` — Collision detection
- `mj_passive()` — Passive forces, such as damping
- `mj_makeConstraint()` — Construct constraints
- `mj_rne()` — Recursive Newton-Euler dynamics
- `mj_sensorPos()` — Position-dependent sensors
- `mj_sensorVel()` — Velocity-dependent sensors
- `mj_sensorAcc()` — Acceleration-dependent sensors

### Ray casting

- `mj_ray()` — Cast a single ray
- `mj_multiRay()` — Cast many rays
- `mj_rayMesh()` — Intersect a mesh
- `mj_rayHfield()` — Intersect a height field

## Visualization and UI

### Camera and object interaction

- `mjv_moveCamera()` — Rotate, pan or zoom the camera
- `mjv_movePerturb()` — Move a selected object
- `mjv_select()` — Select an object using screen coordinates
- `mjv_initPerturb()` — Initialize object interaction
- `mjv_applyPerturbForce()` — Apply interactive forces

### Visualization

- `mjv_defaultCamera()` — Initialize a camera
- `mjv_defaultOption()` — Initialize visualization settings
- `mjv_defaultScene()` — Initialize scene structure
- `mjv_makeScene()` — Allocate scene memory
- `mjv_updateScene()` — Update graphical scene
- `mjv_initGeom()` — Initialize a visual geometry
- `mjv_freeScene()` — Release scene resources

### OpenGL rendering

- `mjr_defaultContext()` — Initialize rendering context structure
- `mjr_makeContext()` — Allocate GPU rendering resources
- `mjr_render()` — Draw the scene
- `mjr_readPixels()` — Retrieve image and depth buffers
- `mjr_setBuffer()` — Choose rendering framebuffer
- `mjr_overlay()` — Draw text overlays
- `mjr_freeContext()` — Release rendering resources

### UI framework

- `mjui_add()` — Add UI elements
- `mjui_event()` — Process user input
- `mjui_update()` — Update UI
- `mjui_resize()` — Resize UI
- `mjui_render()` — Draw UI

## Extensions and analysis

### Derivatives

- `mjd_transitionFD()` — Calculate discrete-time transition derivatives
- `mjd_inverseFD()` — Calculate inverse-dynamics derivatives
- `mjd_subQuat()` — Quaternion difference derivatives
- `mjd_quatIntegrate()` — Quaternion integration derivatives

### Signed Distance Functions (SDF)

- `mjc_getSDF()` — Retrieve SDF plugin information
- `mjc_distance()` — Evaluate signed distance
- `mjc_gradient()` — Evaluate distance gradient

### Callback categories

- **Physics callbacks** — Custom controllers, forces, sensors and actuator behavior
- **Log callbacks** — Route engine messages to your logging system
- **UI callbacks** — Enable or disable GUI controls dynamically
- **Resource provider callbacks** — Load assets from custom storage or resource systems
- **Batch callbacks** — Run custom processing on multiple simulations

### Physics callbacks

- `mjcb_control` — Custom control algorithm
- `mjcb_passive` — Custom passive forces
- `mjcb_contactfilter` — Custom collision filtering
- `mjcb_sensor` — Custom sensor calculations
- `mjcb_time` — Timing source
- `mjcb_act_dyn` — Custom actuator dynamics
- `mjcb_act_gain` — Custom actuator gain
- `mjcb_act_bias` — Custom actuator bias

### Plugins

- `mjp_defaultPlugin()` — Initialize plugin definition
- `mjp_registerPlugin()` — Register a plugin
- `mjp_getPlugin()` — Retrieve a registered plugin
- `mjp_registerProvider()` — Register a resource provider
- `mj_loadPluginLibrary()` — Load a plugin library

### Batched simulation

- `mjb_defaultConfig()` — Initialize batch configuration
- `mjb_makeBatch()` — Create simulations
- `mjb_state()` — Access batch state storage
- `mjb_stateComponent()` — Access a selected state component
- `mjb_step()` — Advance selected simulations
- `mjb_apply()` — Run custom functions on simulations
- `mjb_deleteBatch()` — Release batch resources

## Math utilities

### Standard math

- `mju_sqrt()` — Square root
- `mju_sin()` — Sine
- `mju_cos()` — Cosine
- `mju_atan2()` — Two-argument arctangent
- `mju_abs()` — Absolute value
- `mju_exp()` — Exponential
- `mju_min()` — Minimum
- `mju_max()` — Maximum

### Vector math

- `mju_zero()` — Set vector to zero
- `mju_copy()` — Copy vector
- `mju_add()` — Vector addition
- `mju_sub()` — Vector subtraction
- `mju_dot()` — Dot product
- `mju_cross()` — 3D cross product
- `mju_norm()` — Vector magnitude
- `mju_normalize()` — Normalize vector
- `mju_mulMatVec()` — Matrix-vector multiplication
- `mju_mulMatMat()` — Matrix-matrix multiplication
- `mju_transpose()` — Matrix transpose

### Sparse math

- `mju_dense2sparse()` — Convert dense data to sparse storage
- `mju_sparse2dense()` — Convert sparse data to dense storage
- `mju_mulMatVecSparse()` — Sparse matrix-vector multiplication

### Quaternions

- `mju_axisAngle2Quat()` — Convert axis-angle to quaternion
- `mju_quat2Mat()` — Convert quaternion to rotation matrix
- `mju_mat2Quat()` — Convert rotation matrix to quaternion
- `mju_mulQuat()` — Compose rotations
- `mju_subQuat()` — Calculate rotational difference
- `mju_rotVecQuat()` — Rotate a vector
- `mju_quatIntegrate()` — Integrate orientation

### Poses

- `mju_mulPose()` — Compose transformations
- `mju_negPose()` — Invert a transformation
- `mju_trnVecPose()` — Transform a point
- `mju_transformSpatial()` — Transform spatial motion or force vectors

### Decompositions and solvers

- `mju_cholFactor()` — Cholesky factorization
- `mju_cholSolve()` — Solve using Cholesky factors
- `mju_eig3()` — Eigenvalue decomposition for a 3×3 matrix
- `mju_boxQP()` — Solve a box-constrained quadratic program

## Model editing and diagnostics

### Tree elements

- `mjs_addBody()` — Add a child body
- `mjs_addJoint()` — Add a joint
- `mjs_addFreeJoint()` — Add a free joint
- `mjs_addGeom()` — Add a geometric shape
- `mjs_addSite()` — Add a reference point
- `mjs_addCamera()` — Add a camera
- `mjs_addLight()` — Add a light
- `mjs_addFrame()` — Add a coordinate frame

### Non-tree elements

- `mjs_addActuator()` — Create motor or actuator
- `mjs_addSensor()` — Create a sensor
- `mjs_addTendon()` — Create tendon transmission
- `mjs_addEquality()` — Create an equality constraint
- `mjs_addPair()` — Define contact pairs
- `mjs_addExclude()` — Exclude body collision pairs
- `mjs_addKey()` — Add keyframes

### Set actuator parameters

- `mjs_setToMotor()` — Direct motor force
- `mjs_setToPosition()` — Position servo
- `mjs_setToVelocity()` — Velocity servo
- `mjs_setToIntVelocity()` — Integrated velocity actuator
- `mjs_setToDamper()` — Damping behavior

### Assets

- `mjs_addMesh()` — Add mesh asset
- `mjs_addTexture()` — Add texture
- `mjs_addMaterial()` — Add material
- `mjs_addHField()` — Add terrain height field

### Spec utilities, element initialization and casting

- **Spec utilities** — `mjs_setDefault()` · Assign default element configuration
- **Spec utilities** — `mjs_resolveOrientation()` · Resolve orientation representations
- **Element initialization** — `mjs_defaultBody()` · Initialize body attributes
- **Element initialization** — `mjs_defaultJoint()` · Initialize joint attributes
- **Element initialization** — `mjs_defaultGeom()` · Initialize geometry attributes
- **Element casting** — `mjs_asBody()` · Convert a generic element to a body
- **Element casting** — `mjs_asJoint()` · Convert a generic element to a joint
- **Element casting** — `mjs_asGeom()` · Convert a generic element to a geometry

### Diagnostics, storage, and assets

- **Printing** — `mj_printModel()`, `mj_printData()` · Debug model and runtime information
- **Virtual file system** — `mj_defaultVFS()`, `mj_addBufferVFS()`, `mj_deleteVFS()` · Load models and assets from memory
- **Asset cache** — `mj_getCache()`, `mj_clearCache()` · Reduce repeated model compilation cost
- **Resources** — `mju_openResource()`, `mju_readResource()` · Access assets through resource providers
- **Initialization** — `mj_makeData()`, `mj_resetData()`, `mj_copyData()` · Allocate, reset and copy simulation objects
- **Error and memory** — `mju_error()`, `mju_warning()`, `mju_malloc()` · Diagnostics and memory management
- **Miscellaneous** — `mj_version()`, `mj_versionString()` · Version and utility operations
### Workspace smoke test

Run `python3 scripts/smoke_test.py` from the root. It tests command integration with mock GUI/build executables and checks the supplied PD CSV; it does not run MuJoCo or render graphics.
