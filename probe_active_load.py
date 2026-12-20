"""Active-load probe for pynvml-mars: verifies utilization, process list,
memory.used growth, and dynamic clocks under a known GPU workload.

Launches a background torch process allocating a known size (2 GiB), then
probes the shim. Prints RAW gpuMemoryUsage for unit calibration.
"""
import subprocess
import sys
import time

LOAD_SCRIPT = r"""
import torch, time
x = torch.randn(16384, 16384, device="cuda", dtype=torch.bfloat16)  # ~0.5 GiB
y = torch.randn(16384, 16384, device="cuda", dtype=torch.bfloat16)  # ~0.5 GiB
z = torch.empty(12288, 16384, device="cuda", dtype=torch.bfloat16)  # ~0.375 GiB
# total allocations ~1.4 GiB + context; keep ~2 GiB footprint with a loop
torch.cuda.synchronize()
print("ALLOC_DONE", flush=True)
t0 = time.time()
while time.time() - t0 < 60:
    x @ y
    torch.cuda.synchronize()
"""

import pynvml
from pynvml_mars import backend as bk
from pynvml_mars._vendor.pyhtsml import htsml as _h

pynvml.nvmlInit()
h = pynvml.nvmlDeviceGetHandleByIndex(0)
print("idle mem used:", pynvml.nvmlDeviceGetMemoryInfo(h).used)
print("idle util:", pynvml.nvmlDeviceGetUtilizationRates(h).gpu)
print("idle clock SM:", pynvml.nvmlDeviceGetClockInfo(h, pynvml.NVML_CLOCK_SM))

# launch load
with open("/tmp/_load_probe.py", "w") as f:
    f.write(LOAD_SCRIPT)
proc = subprocess.Popen(
    [sys.executable, "/tmp/_load_probe.py"],
    stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
line = proc.stdout.readline()
print("load proc:", line.strip(), "pid:", proc.pid)
time.sleep(8)  # let clocks/util settle

print("\n== UNDER LOAD ==")
mi = pynvml.nvmlDeviceGetMemoryInfo(h)
print("mem used:", mi.used, f"({mi.used / 1024**2:.0f} MiB)")
ur = pynvml.nvmlDeviceGetUtilizationRates(h)
print("utilization gpu/memory:", ur.gpu, ur.memory)
print("clock SM:", pynvml.nvmlDeviceGetClockInfo(h, pynvml.NVML_CLOCK_SM),
      "MEM:", pynvml.nvmlDeviceGetClockInfo(h, pynvml.NVML_CLOCK_MEM))
procs = pynvml.nvmlDeviceGetComputeRunningProcesses(h)
print("processes:", [(p.pid, p.usedGpuMemory) for p in procs])
print("power(mW):", pynvml.nvmlDeviceGetPowerUsage(h))
print("throttle:", hex(pynvml.nvmlDeviceGetCurrentClocksThrottleReasons(h)))

# raw gpuMemoryUsage dump for unit calibration
idx = 0
raw = _h.htSmlGetSingleGpuProcess_v3(idx)
for p in raw or []:
    if int(getattr(p, "processId", 0) or 0) == proc.pid:
        print("RAW proc:", p.processId, p.processName, "gpuNumber=", getattr(p, "gpuNumber", "?"))
        gis = list(getattr(p, "processGpuInfo", None) or [])[:max(int(getattr(p, "gpuNumber", 0) or 0), 3)]
        for g in gis:
            print("RAW gpuInfo: bdf=", g.bdfId, "gpuId=", g.gpuId, "gpuMemoryUsage(raw)=", g.gpuMemoryUsage)

proc.terminate()
proc.wait()
print("\nDONE")
