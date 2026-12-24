"""Dynamic load test: monitoring surface under a known GPU workload.

Opt-in suite: runs only with PYNVML_MARS_LOAD_TEST=1 (set by
``mars/tests/run_all.sh --load``), which also enforces the GPU discipline —
GPU1 via CUDA_VISIBLE_DEVICES=1 under the ``/home/test/.gpu-test.lock``
queue. A background torch process (bf16 matmul loop) provides the load; the
test verifies utilization / SM clock / power / memory / per-process memory
respond consistently (calibration basis: AGENTS.md §5/§6).

Conditions: torch available in the running interpreter; one idle Mars GPU.

Reproduce: bash mars/tests/run_all.sh --load
"""

import os
import subprocess
import sys
import time

import pytest

pytestmark = pytest.mark.skipif(
    os.environ.get("PYNVML_MARS_LOAD_TEST") != "1",
    reason="load suite is opt-in (PYNVML_MARS_LOAD_TEST=1 via run_all.sh --load)",
)

# Child workload: two bf16 matrices (~1 GiB total) + matmul loop.
LOAD_CHILD = r"""
import time
import torch
assert torch.cuda.is_available(), "cuda unavailable in child"
x = torch.randn(16384, 16384, device="cuda", dtype=torch.bfloat16)
y = torch.randn(16384, 16384, device="cuda", dtype=torch.bfloat16)
torch.cuda.synchronize()
print("ALLOC_DONE", flush=True)
t0 = time.time()
while time.time() - t0 < 120:
    x @ y
    torch.cuda.synchronize()
"""


def _snapshot(handle):
    import pynvml
    u = pynvml.nvmlDeviceGetUtilizationRates(handle)
    m = pynvml.nvmlDeviceGetMemoryInfo(handle)
    return {
        "util_gpu": u.gpu,
        "clock_sm": pynvml.nvmlDeviceGetClockInfo(handle, pynvml.NVML_CLOCK_SM),
        "power_mw": pynvml.nvmlDeviceGetPowerUsage(handle),
        "mem_used": m.used,
        "procs": pynvml.nvmlDeviceGetComputeRunningProcesses(handle),
    }


def test_dynamic_monitoring_under_load():
    import pynvml

    pynvml.nvmlInit()
    count = pynvml.nvmlDeviceGetCount()
    assert count >= 1
    handles = [pynvml.nvmlDeviceGetHandleByIndex(i) for i in range(count)]

    baseline = [_snapshot(h) for h in handles]

    child = subprocess.Popen(
        [sys.executable, "-c", LOAD_CHILD],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
        env=dict(os.environ),  # CUDA_VISIBLE_DEVICES inherited from run_all.sh
    )
    try:
        # wait for the allocation to complete (bounded)
        deadline = time.time() + 180
        alloc_done = False
        while time.time() < deadline:
            line = child.stdout.readline()
            if not line:
                break
            if "ALLOC_DONE" in line:
                alloc_done = True
                break
        assert alloc_done, "child workload did not reach ALLOC_DONE"

        # sample the monitoring surface while the load runs
        during = [dict(b) for b in baseline]  # running max per metric
        proc_seen = {i: None for i in range(count)}
        for _ in range(5):
            time.sleep(3)
            for i, h in enumerate(handles):
                s = _snapshot(h)
                for key in ("util_gpu", "clock_sm", "power_mw", "mem_used"):
                    during[i][key] = max(during[i][key], s[key])
                for p in s["procs"]:
                    if p.pid == child.pid:
                        proc_seen[i] = p
    finally:
        child.terminate()
        try:
            child.wait(timeout=30)
        except subprocess.TimeoutExpired:
            child.kill()
            child.wait(timeout=30)
        pynvml.nvmlShutdown()

    # the loaded device shows the largest response
    loaded = max(range(count), key=lambda i: during[i]["util_gpu"] - baseline[i]["util_gpu"])
    d_util = during[loaded]["util_gpu"] - baseline[loaded]["util_gpu"]
    d_clock = during[loaded]["clock_sm"] - baseline[loaded]["clock_sm"]
    d_power = during[loaded]["power_mw"] - baseline[loaded]["power_mw"]
    d_mem = during[loaded]["mem_used"] - baseline[loaded]["mem_used"]

    assert d_util > 30, f"utilization rise too small: {d_util}%"
    assert d_clock > 50, f"SM clock rise too small: {d_clock} MHz"
    assert d_power > 10_000, f"power rise too small: {d_power} mW"
    assert d_mem > 500 * 1024 * 1024, f"memory rise too small: {d_mem} bytes"

    # per-process memory: the child appears on the loaded device with a
    # plausible footprint (cross-check basis: AGENTS.md §5.3)
    seen = proc_seen[loaded]
    assert seen is not None, "child pid not found in compute process list"
    assert seen.usedGpuMemory > 0
    assert seen.usedGpuMemory >= 0.5 * d_mem, (
        f"per-process memory {seen.usedGpuMemory} implausibly below device "
        f"delta {d_mem}")
