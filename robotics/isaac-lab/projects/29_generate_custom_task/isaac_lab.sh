#!/usr/bin/env bash
set -euo pipefail
TARGET="$COURSE_ROOT/outputs/29_generate_custom_task"
mkdir -p "$TARGET"
if [ -e "$TARGET/robot_rl_custom" ]; then
  echo "Project already generated: $TARGET/robot_rl_custom"
  echo "Inspect its files or delete that generated folder explicitly if you want to start over."
  exit 0
fi
uv run isaaclab --new --non_interactive   --project_path "$TARGET"   --name robot_rl_custom   --author "Robotics Learner"   --initial_content cartpole   --workflow direct:single-agent   --rl_library rsl_rl
printf '\nGenerated external project at: %s\n' "$TARGET/robot_rl_custom"
echo 'Next: cd to generated project; uv sync; uv run isaaclab list_envs --show_presets'
