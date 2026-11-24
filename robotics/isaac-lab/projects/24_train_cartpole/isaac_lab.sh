#!/usr/bin/env bash
set -euo pipefail
uv run isaaclab train --rl_library rsl_rl --task Isaac-Cartpole --num_envs 16 --max_iterations 5 --viz none physics=newton_mjwarp
