#!/usr/bin/env bash
# Run scripts/check.py inside WSL, from the repository on Windows:
#
#     wsl -e bash scripts/check.sh
#
# Python 3.13 and 3.11 run in parallel, each on its own copy of the project in the Linux
# file system and with its own virtual environment. The repository is only read.

set -euo pipefail

if [ "$(uname -s)" != Linux ]; then
    echo "this script runs inside WSL: wsl -e bash scripts/check.sh" >&2
    exit 1
fi

versions=(3.13 3.11)
source_dir=$(cd "$(dirname "$0")/.." && pwd)
base="$HOME/rtosmsg"

for tool in "${versions[@]/#/python}" rsync git gcc g++; do
    if ! command -v "$tool" > /dev/null; then
        echo "$tool is missing in WSL" >&2
        exit 1
    fi
done

# The pip of Python 3.11 does not read the certificates of the system by itself.
export PIP_CERT=/etc/ssl/certs/ca-certificates.crt
export PIP_DISABLE_PIP_VERSION_CHECK=1

check() {
    local work="$base/$1/work" venv="$base/$1/venv" status=0

    mkdir -p "$work"
    # What the tools produce is neither copied nor deleted from the copy.
    rsync --recursive --times --delete \
        --exclude=/.git/ --exclude=/.venv/ --exclude=/build/ --exclude=.coverage \
        --exclude=__pycache__/ --exclude=.pytest_cache/ --exclude=.ruff_cache/ \
        --exclude='*.egg-info/' \
        "$source_dir/" "$work/"
    # Ruff would check the modules left here by the last installation.
    rm -rf "$work/build"
    cd "$work"

    # pip keeps an installed package that declares the same version, even if it comes from
    # another commit: when the dependencies change, the environment is created again.
    # The copy of the two files is written last, so an interrupted creation is repeated.
    if ! cat requirements-dev.txt pyproject.toml | cmp --silent - "$venv/dependencies"; then
        echo "--- new virtual environment"
        "python$1" -m venv --clear "$venv"
        "$venv/bin/python" -m pip install --quiet --requirement requirements-dev.txt
        cat requirements-dev.txt pyproject.toml > "$venv/dependencies"
    fi

    "$venv/bin/python" scripts/check.py || status=$?
    "$venv/bin/python" -m pip freeze | grep '^pycframe' || echo "pycframe is not installed"
    return "$status"
}

# Stop the checks in the background too.
trap 'trap - TERM; kill 0' INT TERM

pids=()
for version in "${versions[@]}"; do
    mkdir -p "$base/$version"
    check "$version" > "$base/$version/check.log" 2>&1 &
    pids+=("$!")
done

failed=()
for i in "${!versions[@]}"; do
    wait "${pids[i]}" || failed+=("${versions[i]}")
    echo "=== Python ${versions[i]}"
    cat "$base/${versions[i]}/check.log"
done

if [ "${#failed[@]}" -gt 0 ]; then
    echo "=== FAILED with Python: ${failed[*]}" >&2
    exit 1
fi
echo "=== Passed with Python: ${versions[*]}"
