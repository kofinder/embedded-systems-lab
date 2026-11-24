#!/usr/bin/env bash
set -euo pipefail
# Confirm that this specific task and rgb preset are available in Project 21.
uv run isaaclab random_agent --task Isaac-Cartpole-Camera --num_envs 2 --max_steps 50 --viz none physics=newton_mjwarp renderer=newton_renderer presets=rgb
