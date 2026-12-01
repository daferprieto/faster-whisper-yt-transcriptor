#!/bin/sh
# Prints the project interpreter, creating the environment with --create.
set -eu

NAME=ytvtrans
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
PYTHON_VERSION=$(cat "$ROOT/.python-version")

find_conda() {
    if command -v conda >/dev/null 2>&1; then
        command -v conda
        return 0
    fi
    for prefix in "$HOME/miniforge3" "$HOME/miniconda3" /opt/conda; do
        if [ -x "$prefix/bin/conda" ]; then
            printf '%s\n' "$prefix/bin/conda"
            return 0
        fi
    done
    return 1
}

resolve() {
    if conda=$(find_conda); then
        for prefix in "$("$conda" info --base)/envs/$NAME" "$HOME/.conda/envs/$NAME"; do
            if [ -x "$prefix/bin/python" ]; then
                printf '%s\n' "$prefix/bin/python"
                return 0
            fi
        done
        return 1
    fi
    if [ -x "$ROOT/.venv/bin/python" ]; then
        printf '%s\n' "$ROOT/.venv/bin/python"
        return 0
    fi
    return 1
}

create() {
    if python=$(resolve); then
        "$python" -m pip install --quiet --editable "${ROOT}[dev]" >&2
        printf '%s\n' "$python"
        return 0
    fi
    if conda=$(find_conda); then
        printf 'env.sh: creating conda env %s\n' "$NAME" >&2
        "$conda" create -y -q -n "$NAME" "python=$PYTHON_VERSION" >&2
        python=$("$conda" info --base)/envs/$NAME/bin/python
    else
        printf 'env.sh: no conda found, creating %s/.venv\n' "$ROOT" >&2
        python3 -m venv "$ROOT/.venv"
        python=$ROOT/.venv/bin/python
    fi
    "$python" -m pip install --quiet --editable "${ROOT}[dev]" >&2
    printf '%s\n' "$python"
}

case "${1:-}" in
    --create) create ;;
    "") resolve || {
        printf 'env.sh: no environment yet, run: make env\n' >&2
        exit 1
    } ;;
    *)
        printf 'env.sh: unknown argument %s\n' "$1" >&2
        exit 2
        ;;
esac
