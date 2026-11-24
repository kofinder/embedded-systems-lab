# GPU / Cloud Setup — Isaac Sim 6.2

## Your laptop
Ubuntu 24.04 + Ryzen 7 + 30 GiB RAM + GeForce RTX 3050 Laptop (6 GB VRAM):
- Local: 01–10 lessons, URDF/MJCF authoring, C++, ROS 2 Jazzy, lightweight MuJoCo.
- Not supported by published minimum: full Isaac Sim 6.2 RTX application (11–30).

## Remote GPU specification to request
Use a Linux x86_64 machine with a supported NVIDIA RTX GPU meeting the 6.2 requirements (RTX 4080 16 GB minimum listed, or appropriate workstation GPU), 32+ GiB RAM, free disk capacity for Isaac Sim, assets, caches and datasets. More VRAM may be necessary for dense camera/lidar and VLA workloads.

## Install instructions
Follow the official guide for **6.2.0**: https://docs.isaacsim.omniverse.nvidia.com/6.2.0/installation/quick-install.html
Do not mix with the local Isaac Lab Newton backend or system ROS 2 Python environment.

## Sync the course
Copy `learning-30-isaac-sim-projects/` to your remote host using your preferred secure file-transfer method. Nothing in the course requires a fixed username or directory.

## Configure run
```bash
cd learning-30-isaac-sim-projects
export ISAACSIM_PYTHON=/absolute/path/to/isaacsim/python.sh
export ISAACSIM_HEADLESS=1
./run.sh 11
./run.sh 29
```

## Export stage, retrieve results
Each simulated project exports `outputs/<project>/scene.usda` and other dataset files. These are inspectable independently on the remote host, and results can be copied back to your local machine.

## Notes about versions
All simulation imports target Isaac Sim 6.2's standalone Python and NVIDIA USD/PhysX API. Check the release's docs if an API changes. Project 26 uses NVIDIA's published Franka asset path; asset versions and online availability can change.
