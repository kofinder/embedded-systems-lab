#!/usr/bin/env bash
set -euo pipefail
uv run isaaclab benchmark runtime --task Isaac-Cartpole --num_envs 8 --num_steps 200 physics=newton_mjwarp
