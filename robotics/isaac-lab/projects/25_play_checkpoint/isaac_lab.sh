#!/usr/bin/env bash
set -euo pipefail
uv run isaaclab play --rl_library rsl_rl --task Isaac-Cartpole --checkpoint latest --num_envs 4 --viz newton_gl physics=newton_mjwarp
