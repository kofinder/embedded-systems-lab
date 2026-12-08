#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
WORKSPACE="$(cd -- "$ROOT/../.." && pwd)"
REPO="${1:-$WORKSPACE/third_party/mujoco_menagerie}"
DEST="$ROOT/assets/generated/franka_emika_panda"
if [[ -e "$DEST" ]]; then
    [[ -f "$DEST/scene.xml" && -f "$DEST/panda.xml" ]] || { echo "Incomplete local asset snapshot: $DEST" >&2; exit 1; }
    echo "Reusing local robot asset snapshot: $DEST"
else
    URL=https://github.com/google-deepmind/mujoco_menagerie.git
    mkdir -p "$(dirname -- "$REPO")"
    if [[ ! -e "$REPO" ]]; then
        git clone --depth 1 --filter=blob:none --sparse "$URL" "$REPO"
        git -C "$REPO" sparse-checkout set franka_emika_panda
    elif [[ ! -f "$REPO/franka_emika_panda/scene.xml" || ! -f "$REPO/franka_emika_panda/panda.xml" ]]; then
        if [[ -e "$REPO/.git" ]] && [[ "$(git -C "$REPO" config --bool core.sparseCheckout || true)" == true ]]; then
            # Preserve other projects' existing sparse-checkout selections.
            git -C "$REPO" sparse-checkout add franka_emika_panda
        else
            echo "Panda assets missing from existing shared directory: $REPO" >&2
            echo 'Restore the assets manually; no existing checkout will be replaced.' >&2
            exit 1
        fi
    fi
    [[ -f "$REPO/franka_emika_panda/scene.xml" ]]
    [[ -f "$REPO/franka_emika_panda/panda.xml" ]]
    echo "Robot assets ready: $REPO/franka_emika_panda"
    if [[ -e "$REPO/.git" ]]; then
        echo "Menagerie revision: $(git -C "$REPO" rev-parse HEAD)"
    fi

    mkdir -p "$ROOT/assets/generated"
    TMP="$(mktemp -d "$ROOT/assets/generated/.panda.XXXXXX")"
    trap 'rm -rf -- "$TMP"' EXIT
    cp -a "$REPO/franka_emika_panda/." "$TMP/"
    if [[ -e "$REPO/.git" ]]; then
        git -C "$REPO" rev-parse HEAD > "$TMP/UPSTREAM_REVISION"
    else
        printf 'Unversioned local source\n' > "$TMP/UPSTREAM_REVISION"
    fi
    # Retain upstream notices alongside generated models.
    for notice in LICENSE LICENSE.txt NOTICE; do
        if [[ -f "$REPO/$notice" ]]; then cp -p "$REPO/$notice" "$TMP/MENAGERIE_$notice"; fi
    done
    mv -- "$TMP" "$DEST"
    echo "Project-local robot assets ready: $DEST"

fi
# Always regenerate the task scene from our editable template and local snapshot.
"${PYTHON:-python3}" "$ROOT/python/robopick/mujoco/generate_scene.py" \
    --panda "$DEST/panda.xml" --workcell "$ROOT/assets/scenes/workcell.xml" \
    --output "$DEST/robopick_scene.xml"
