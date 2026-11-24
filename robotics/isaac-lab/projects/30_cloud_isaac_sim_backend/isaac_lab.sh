#!/usr/bin/env bash
set -euo pipefail
if [ "${ALLOW_FULL_ISAAC_SIM:-0}" != '1' ]; then
  echo 'This example is ONLY for a compatible remote RTX workstation (>=16 GB VRAM minimum baseline).'
  echo 'Your RTX 3050 6 GB laptop is below Isaac Sim requirements.'
  echo 'On the remote machine, set ALLOW_FULL_ISAAC_SIM=1 after reading GPU_AND_CLOUD_SETUP.md.'
  exit 2
fi
uv run --extra isaacsim isaaclab zero_agent --task Isaac-Cartpole --num_envs 4 --max_steps 100 --viz none physics=isaacsim_physx
