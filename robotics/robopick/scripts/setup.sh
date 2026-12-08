#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
WORKSPACE="$(cd -- "$ROOT/../.." && pwd)"
SDK="${1:?Pass the shared SDK path via make setup}"
VERSION="${2:?Pass the MuJoCo version via make setup}"
VENV="${3:-$WORKSPACE/.venvs/mujoco}"
PYTHON_BIN="${4:-$VENV/bin/python}"
# A custom interpreter must already exist; never modify an unrelated environment.
if [[ "$PYTHON_BIN" != "$VENV/bin/python" && ! -x "$PYTHON_BIN" ]]; then
    echo "Custom Python interpreter is not executable: $PYTHON_BIN" >&2
    exit 1
fi

sdk_ready() {
    [[ -f "$1/include/mujoco/mujoco.h" ]] &&
        [[ -f "$1/lib/libmujoco.so" || -f "$1/lib64/libmujoco.so" || -f "$1/bin/libmujoco.so" ]]
}
[[ "$VERSION" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] || { echo "Unsupported SDK release version: $VERSION" >&2; exit 1; }

if [[ "$(uname -s)" != Linux ]]; then
    echo 'Automatic setup targets Ubuntu Linux. Install the SDK and GLFW manually on other platforms.' >&2
    exit 1
fi

case "$(uname -m)" in
    x86_64) ARCH=x86_64 ;;
    aarch64) ARCH=aarch64 ;;
    *) echo 'Unsupported architecture for this setup script.' >&2; exit 1 ;;
esac

packages=(python3 python3-venv build-essential cmake git curl ca-certificates)
if [[ "${VIEWER:-ON}" == ON ]]; then
    packages+=(libglfw3-dev libgl1-mesa-dev)
fi
missing=()
for package in "${packages[@]}"; do
    if ! dpkg-query -W -f='${Status}' "$package" 2>/dev/null | grep -qx 'install ok installed'; then
        missing+=("$package")
    fi
done
if ((${#missing[@]})); then
    echo 'Installing required Ubuntu packages (may request sudo password)...'
    sudo_cmd=()
    if (( EUID != 0 )); then sudo_cmd=(sudo); fi
    "${sudo_cmd[@]}" apt-get update
    "${sudo_cmd[@]}" apt-get install -y "${missing[@]}"
fi

# Do not upgrade or recreate an existing shared environment.
if [[ "$PYTHON_BIN" != "$VENV/bin/python" ]]; then
    echo "Reusing custom Python interpreter: $PYTHON_BIN"
elif [[ ! -e "$VENV" ]]; then
    mkdir -p "$(dirname -- "$VENV")"
    python3 -m venv "$VENV"
    "$VENV/bin/python" -m pip install -r "$ROOT/requirements/mujoco.txt" "mujoco==$VERSION"
else
    echo "Reusing shared Python environment: $VENV"
fi
if [[ ! -x "$PYTHON_BIN" ]]; then
    echo "Invalid Python interpreter: $PYTHON_BIN" >&2
    exit 1
fi
"$PYTHON_BIN" - "$VERSION" <<'PYTHON'
import sys
import mujoco
import numpy
if mujoco.__version__ != sys.argv[1]:
    raise SystemExit(f"MuJoCo version mismatch: Python {mujoco.__version__}, SDK requested {sys.argv[1]}")
print(f"Python MuJoCo {mujoco.__version__}; NumPy {numpy.__version__}")
PYTHON

if sdk_ready "$SDK"; then
    echo "MuJoCo SDK already available: $SDK"
    exit 0
fi
if [[ -e "$SDK" ]]; then
    echo "Incomplete SDK at $SDK. Move it aside and rerun make setup." >&2
    exit 1
fi
mkdir -p "$(dirname -- "$SDK")"
TMP="$(mktemp -d "$(dirname -- "$SDK")/.mujoco-download.XXXXXX")"
trap 'rm -rf -- "$TMP"' EXIT
URL="https://github.com/google-deepmind/mujoco/releases/download/$VERSION/mujoco-$VERSION-linux-$ARCH.tar.gz"
curl --fail --location --retry 3 --output "$TMP/mujoco.tar.gz" "$URL"
mkdir "$TMP/sdk"
tar -xzf "$TMP/mujoco.tar.gz" -C "$TMP/sdk" --strip-components=1
sdk_ready "$TMP/sdk" || { echo "Downloaded archive does not contain a complete SDK" >&2; exit 1; }
mv -- "$TMP/sdk" "$SDK"
echo "MuJoCo $VERSION installed: $SDK"
