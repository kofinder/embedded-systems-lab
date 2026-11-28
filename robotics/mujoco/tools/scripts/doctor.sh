#!/usr/bin/env bash
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd -P)
status=0
for cmd in make cmake c++ python3; do
    if command -v "$cmd"; then :; else echo "Missing required tool: $cmd"; status=1; fi
done
pkg=${MUJOCO_PKG:-${MUJOCO_HOME:-}}
if [[ -z "$pkg" ]]; then
    py=${MUJOCO_PYTHON:-"$root/../.venvs/mujoco/bin/python"}
    if [[ ! -x "$py" && -z "${MUJOCO_PYTHON:-}" ]]; then py=$(command -v python3 || true); fi
    if [[ -n "$py" ]]; then pkg=$("$py" -c 'import importlib.util,pathlib; s=importlib.util.find_spec("mujoco"); print(pathlib.Path(s.origin).parent if s else "")' 2>/dev/null || true); fi
fi
if [[ -n "$pkg" && -f "$pkg/include/mujoco/mujoco.h" ]] && { compgen -G "$pkg/lib/libmujoco.so*" >/dev/null || compgen -G "$pkg/libmujoco.so*" >/dev/null; }; then
    echo "MuJoCo SDK files detected: $pkg"
else
    echo 'MuJoCo SDK not detected; set MUJOCO_HOME or MUJOCO_PYTHON.'; status=1
fi
studio=${MUJOCO_STUDIO:-${MUJOCO_HOME:-$HOME/.local/opt/mujoco}/bin/mujoco_studio}
if command -v "$studio" >/dev/null || command -v mujoco_studio >/dev/null; then echo 'Studio: detected'; else echo 'Studio: not detected (optional)'; fi
if command -v "${PLOTJUGGLER:-plotjuggler4}" >/dev/null || command -v PlotJuggler4 >/dev/null || command -v plotjuggler >/dev/null || [[ -x "$HOME/.local/opt/plotjuggler/PlotJuggler.AppImage" ]]; then echo 'PlotJuggler: detected'; else echo 'PlotJuggler: not detected (optional)'; fi
exit "$status"
