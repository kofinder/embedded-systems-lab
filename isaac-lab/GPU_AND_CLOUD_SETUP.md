# RTX 3050 (6 GB VRAM): local versus cloud

Your reported system: Ubuntu 24.04.5, 30 GiB RAM, NVIDIA RTX 3050 Laptop GPU with 6 GB VRAM, NVIDIA driver 595.99.02, ROS 2 Jazzy, and MuJoCo 4.0.1. The Isaac Lab source checkout is at `robotics/third_party/IsaacLab`.

- Projects **01–20** require only Python 3.10+ and g++ for projects 19–20. They do **not** use the Isaac Lab runtime.
- Projects **21–29** use NVIDIA Isaac Lab 3.0's **kit-less Newton** backend, on your existing source checkout. GPU compatibility, available CUDA features, and project-specific memory usage must be verified on your machine. Begin with 2–16 environments.
- Project **30** uses **full Isaac Sim** and must be run on a suitable separate workstation/cloud GPU. NVIDIA lists an RTX 4080 / 16 GB GPU baseline for Isaac Sim 6.2. Your RTX 3050 6 GB does not meet it.

## First-time checks (Ubuntu laptop)

```bash
cd ~/workspaces/embedded-systems-lab/robotics/third_party/IsaacLab
uv run isaaclab list_envs --show_presets
uv run isaaclab zero_agent --task Isaac-Cartpole --num_envs 4 --max_steps 120 --viz none physics=newton_mjwarp
```

The first `uv run` may resolve and download substantial CUDA/PyTorch dependencies. `nvidia-smi` shows GPU memory utilization; it is not proof that CUDA Toolkit is installed.

## Using a cloud RTX workstation for Project 30

1. Provision a Linux GPU workstation that meets NVIDIA's published **Isaac Sim 6.2** system requirements, with sufficient CPU, RAM, SSD, supported NVIDIA driver, network and license permissions.
2. Install the matching Isaac Lab 3.0 source checkout, `uv`, and the Isaac Sim extra as documented by NVIDIA.
3. Copy the *course* into the remote machine's robotics directory (and set `ISAACLAB_ROOT` if Isaac Lab is elsewhere).
4. Run `ALLOW_FULL_ISAAC_SIM=1 ./run.sh 30` from the course root. It may download very large packages.
5. **Do not** enable cloud GPU spending blindly; GPU use and storage cost money.

Official references:
- https://docs.nvidia.com/isaaclab/3.0/isaac-lab/quickstart
- https://docs.nvidia.com/isaaclab/3.0/isaac-lab/installation
- https://docs.nvidia.com/isaaclab/3.0/developer-tools/build-your-own-project-or-task
- https://docs.isaacsim.omniverse.nvidia.com/latest/installation/requirements.html
