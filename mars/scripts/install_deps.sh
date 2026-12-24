#!/usr/bin/env bash
# pynvml-mars dependency installer (offline-aware).
#
# Runtime deps: none (pure Python stdlib + vendored pyhtsml; libhtsml.so comes
# from the Mars driver package, not pip).
# Build deps: setuptools + wheel. Test dep: pytest.
#
# Usage:
#   bash mars/scripts/install_deps.sh [WHEELHOUSE_DIR]
#
# On the air-gapped real machine, pass the local wheelhouse directory
# (default: /home/test/mars-build/pip_deps); installation then runs fully
# offline (--no-index). Elsewhere it falls back to the configured index.

set -euo pipefail

PY="${PYTHON:-python3}"
WHEELHOUSE="${1:-/home/test/mars-build/pip_deps}"
PKGS=(setuptools wheel pytest)

if [ -d "$WHEELHOUSE" ]; then
    echo "[install_deps] offline mode: wheelhouse=$WHEELHOUSE"
    "$PY" -m pip install --no-index --find-links "$WHEELHOUSE" "${PKGS[@]}"
else
    echo "[install_deps] wheelhouse not found; using configured index"
    "$PY" -m pip install "${PKGS[@]}"
fi

echo "[install_deps] done"
