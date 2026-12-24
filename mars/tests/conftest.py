"""Shared fixtures for the pynvml-mars functional test suite.

Conditions
----------
- Main suite (error contract / error mapping / API contract): runs on the
  real machine; needs only the CPU/libhtsml management path (no GPU compute
  occupancy). Tests that require libhtsml skip automatically when it is
  unavailable.
- Load suite (test_load_dynamic.py): opt-in via PYNVML_MARS_LOAD_TEST=1;
  requires torch and runs on GPU1 under the flock queue — use
  ``mars/tests/run_all.sh --load``.

Reproduce
---------
    bash mars/tests/run_all.sh          # main suite
    bash mars/tests/run_all.sh --load   # + dynamic load suite (GPU1)
"""

import pytest

import pynvml
from pynvml_mars import backend


def force_uninitialized():
    """Force the process into the uninitialized state.

    nvmlShutdown is a soft implementation on this platform (libhtsml has no
    shutdown entry point; the flag is cleared so calls fail with
    NVML_ERROR_UNINITIALIZED until the next init).
    """
    if backend.is_initialized():
        pynvml.nvmlShutdown()


@pytest.fixture
def uninit_state():
    """Run the test with the library guaranteed uninitialized."""
    force_uninitialized()
    yield
    force_uninitialized()


@pytest.fixture(scope="session")
def device_handles():
    """Init once per session; skip the whole API suite if libhtsml is absent."""
    force_uninitialized()
    try:
        pynvml.nvmlInit()
    except pynvml.NVMLError as exc:
        pytest.skip(f"libhtsml unavailable on this host: {exc}")
    count = pynvml.nvmlDeviceGetCount()
    if count < 1:
        pytest.skip("no GPU devices visible to the management library")
    handles = [pynvml.nvmlDeviceGetHandleByIndex(i) for i in range(count)]
    yield handles
    try:
        pynvml.nvmlShutdown()
    except Exception:
        pass
