#!/usr/bin/env bash
# pynvml-mars functional test suite — one-click runner.
#
# Conditions:
#   main suite : real machine, libhtsml in place (CPU/management path only,
#                no GPU compute occupancy); libhtsml-missing hosts skip the
#                device tests automatically.
#   --load     : opt-in dynamic load suite — torch required, runs on GPU1
#                (CUDA_VISIBLE_DEVICES=1) under the /home/test/.gpu-test.lock
#                queue (GPU discipline; see workspace AGENTS.md). If torch
#                lives in another venv, prepend its site-packages to
#                PYTHONPATH (it is preserved, not overwritten, here).
#
# Usage:
#   bash mars/tests/run_all.sh          # main suite
#   bash mars/tests/run_all.sh --load   # main + load suite
#
# Interpreter: PYTHON=/path/to/python (default python3); pytest is installed
# offline from the wheelhouse (see mars/scripts/install_deps.sh).

set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PY="${PYTHON:-python3}"
MODE="${1:-main}"

if ! "$PY" -c "import pytest" 2>/dev/null; then
    echo "ERROR: pytest not available in $PY — run mars/scripts/install_deps.sh first" >&2
    exit 1
fi

if [ "$MODE" = "--load" ]; then
    LOCK=/home/test/.gpu-test.lock
    if [ ! -e "$LOCK" ]; then
        echo "ERROR: GPU lock file $LOCK missing (real machine only)" >&2
        exit 1
    fi
    exec flock -w 7200 "$LOCK" \
        env CUDA_VISIBLE_DEVICES=1 PYNVML_MARS_LOAD_TEST=1 \
        PYTHONPATH="${PYTHONPATH:+$PYTHONPATH:}$HERE" \
        "$PY" -m pytest -v "$HERE"
fi

exec env PYTHONPATH="${PYTHONPATH:+$PYTHONPATH:}$HERE" "$PY" -m pytest -v "$HERE"
