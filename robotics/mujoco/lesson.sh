#!/usr/bin/env bash
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
action=${1:-run}
lesson=${2:-$(basename "$PWD")}
model=${3:-models/robot.xml}
mode=${4:-}
csv=${5:-}
if [[ ! "$lesson" =~ ^[a-zA-Z0-9_-]+$ || ! -f "$root/$lesson/CMakeLists.txt" ]]; then
    echo "Unknown lesson: $lesson (run make list)" >&2; exit 2
fi
project="$root/$lesson"
build="$root/build/$lesson"
case "$model" in /*) ;; *) model="$project/$model" ;; esac
case "$action" in
    clean) rm -rf -- "$build"; exit ;;
    plot)
        [[ -f "$csv" ]] || { echo "Missing CSV: $csv (run make record first)" >&2; exit 1; }
        pj=${PLOTJUGGLER:-}
        if [[ -z "$pj" ]]; then
            pj=$(command -v plotjuggler4 || command -v PlotJuggler4 || command -v plotjuggler || true)
            if [[ -z "$pj" && -x "$HOME/.local/opt/plotjuggler/PlotJuggler.AppImage" ]]; then
                pj="$HOME/.local/opt/plotjuggler/PlotJuggler.AppImage"
            fi
        fi
        [[ -n "$pj" ]] || { echo 'PlotJuggler not found. Set PLOTJUGGLER=/absolute/path/to/executable.' >&2; exit 1; }
        exec "$pj" -d "$csv" ;;
    build|run|studio|check) ;;
    *) echo "Unknown action: $action" >&2; exit 2 ;;
esac
if [[ "$action" != build && ! -f "$model" ]]; then
    echo "Missing model: $model" >&2; exit 1
fi
case "$action" in
    studio)
        studio=${MUJOCO_STUDIO:-}
        if [[ -z "$studio" ]]; then
            for candidate in "${MUJOCO_HOME:-$HOME/.local/opt/mujoco}/bin/mujoco_studio" "$HOME/.local/opt/mujoco/bin/mujoco_studio"; do
                if [[ -x "$candidate" ]]; then studio=$candidate; break; fi
            done
            if [[ -z "$studio" ]]; then studio=$(command -v mujoco_studio || true); fi
        fi
        [[ -n "$studio" ]] || { echo 'MuJoCo Studio not found. Set MUJOCO_STUDIO=/absolute/path/to/mujoco_studio.' >&2; exit 1; }
        studio=$(command -v "$studio")
        studio=$(realpath "$studio")
        # Run from the installation bin directory to support relative assets.
        cd -- "$(dirname "$studio")"
        exec "$studio" "$model" ;;
    check) exec python3 "$root/scripts/validate_xml.py" "$model" ;;
esac
# Preserve the existing wheel-based build; explicit native install is supported.
python=${MUJOCO_PYTHON:-"$root/../.venvs/mujoco/bin/python"}
if [[ ! -x "$python" && -z "${MUJOCO_PYTHON:-}" ]]; then python=$(command -v python3); fi
args=(-DPython3_EXECUTABLE="$python")
if [[ -n "${MUJOCO_PKG:-}" ]]; then
    args+=(-DMUJOCO_PKG="$MUJOCO_PKG")
elif [[ -n "${MUJOCO_HOME:-}" ]]; then
    args+=(-DMUJOCO_PKG="$MUJOCO_HOME")
fi
if [[ ! -f "$build/CMakeCache.txt" || ( ! -f "$build/Makefile" && ! -f "$build/build.ninja" ) || -n "${MUJOCO_PKG:-}${MUJOCO_HOME:-}${MUJOCO_PYTHON:-}" ]]; then
    cmake -S "$project" -B "$build" "${args[@]}" >&2
fi
cmake --build "$build" --parallel >&2
if [[ "$action" == run ]]; then
    cd "$project"
    if [[ -n "$mode" ]]; then exec "$build/robot_sim" "$model" "$mode"; fi
    exec "$build/robot_sim" "$model"
fi
