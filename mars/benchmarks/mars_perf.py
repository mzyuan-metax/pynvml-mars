#!/usr/bin/env python3
"""pynvml-mars perf baseline (CPU-only contract surface).

pynvml-mars is a pure-Python NVML-contract binding over libhtsml; its perf
surface is API call latency (init / device enumeration / per-device queries),
not kernel throughput. Measures median latency over repeated calls plus
import/init one-time costs.

Usage (real machine):
  python mars/benchmarks/mars_perf.py
"""
import statistics
import time

t0 = time.perf_counter()
import pynvml
t_import = time.perf_counter() - t0

t0 = time.perf_counter()
pynvml.nvmlInit()
t_init = time.perf_counter() - t0

t0 = time.perf_counter()
n = pynvml.nvmlDeviceGetCount()
t_count = time.perf_counter() - t0

def med(fn, iters=100):
    ts = []
    for _ in range(iters):
        t0 = time.perf_counter()
        fn()
        ts.append(time.perf_counter() - t0)
    return statistics.median(ts)

t_name = med(lambda: pynvml.nvmlDeviceGetName(pynvml.nvmlDeviceGetHandleByIndex(0)))
t_util = med(lambda: pynvml.nvmlDeviceGetUtilizationRates(pynvml.nvmlDeviceGetHandleByIndex(0)))
t_mem = med(lambda: pynvml.nvmlDeviceGetMemoryInfo(pynvml.nvmlDeviceGetHandleByIndex(0)))

print(f"import_s={t_import:.4f} init_s={t_init:.4f} count_s={t_count:.6f}")
print(f"device_count={n}")
print(f"name_ms={t_name*1000:.4f} util_ms={t_util*1000:.4f} mem_ms={t_mem*1000:.4f}")
pynvml.nvmlShutdown()
print("PYNVML_PERF_OK")
