#!/usr/bin/env bash
set -euo pipefail
uv run isaaclab random_agent --task Isaac-Cartpole --num_envs 4 --max_steps 120 --viz none physics=newton_mjwarp
