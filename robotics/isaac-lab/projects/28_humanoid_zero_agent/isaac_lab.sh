#!/usr/bin/env bash
set -euo pipefail
TASK="${ISAACLAB_HUMANOID_TASK:-Isaac-Humanoid}"
# Task names can change between releases. Verify before running.
if ! uv run isaaclab list_envs --show_presets | grep -Fq "$TASK"; then
  echo "Task '$TASK' was not registered. Inspect: uv run isaaclab list_envs --show_presets" >&2
  exit 2
fi
uv run isaaclab zero_agent --task "$TASK" --num_envs 2 --max_steps 80 --viz none physics=newton_mjwarp
