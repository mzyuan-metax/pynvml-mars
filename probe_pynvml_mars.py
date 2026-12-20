"""Empirical probe for pynvml-mars on the real machine.

Prints RAW backend values (for unit/enum calibration vs ht-smi) and the
full pynvml shim surface. Run with the Mars env sourced; GPU should be idle
for ht-smi cross-checks.
"""
import sys

# --- pre-init error contract -------------------------------------------------
import pynvml

try:
    pynvml.nvmlDeviceGetCount()
    print("PRE-INIT: no error (unexpected)")
except pynvml.NVMLError as e:
    print(f"PRE-INIT: NVMLError value={e.value} str={e}")

pynvml.nvmlInit()
print("INIT: ok")

# --- raw backend values -------------------------------------------------------
from pynvml_mars import backend as bk

print("\n== RAW BACKEND ==")
print("driver_version raw:", repr(bk.system_get_driver_version()))
n = bk.device_count()
print("device_count:", n)
for i in range(n):
    info = bk.device_info(i)
    print(f"dev{i} info:", info)
    m = bk.memory_info(i)
    print(f"dev{i} memory(bytes):", m)
    try:
        t = bk.temperature(i, bk.HTSML_TEMPERATURE_V1_GPU)
        print(f"dev{i} temperature(GPU):", t)
    except Exception as e:
        print(f"dev{i} temperature FAIL:", type(e).__name__, str(e)[:100])
    for ct in range(10):
        try:
            c = bk.clock_info(i, ct)
            print(f"dev{i} clock type{ct}: {c}")
        except Exception as e:
            pass  # silent: unsupported domains expected
    try:
        u = bk.utilization(i)
        print(f"dev{i} utilization:", u)
    except Exception as e:
        print(f"dev{i} utilization FAIL:", type(e).__name__, str(e)[:100])
    try:
        th = bk.throttle_reasons(i)
        print(f"dev{i} throttle mask:", hex(th))
    except Exception as e:
        print(f"dev{i} throttle FAIL:", type(e).__name__, str(e)[:100])
    try:
        pr = bk.compute_running_processes(i)
        print(f"dev{i} processes:", [(p['pid'], p['name'], p['used_gpu_memory']) for p in pr][:5])
    except Exception as e:
        print(f"dev{i} processes FAIL:", type(e).__name__, str(e)[:100])
    try:
        pw = bk.power_usage(i)
        print(f"dev{i} power(mW):", pw)
    except Exception as e:
        print(f"dev{i} power FAIL:", type(e).__name__, str(e)[:100])
    try:
        print(f"dev{i} serial:", bk.board_serial(i))
    except Exception as e:
        print(f"dev{i} serial FAIL:", type(e).__name__, str(e)[:100])

# --- pynvml shim surface ------------------------------------------------------
print("\n== PYNVML SHIM ==")
print("count:", pynvml.nvmlDeviceGetCount())
h = pynvml.nvmlDeviceGetHandleByIndex(0)
print("name:", pynvml.nvmlDeviceGetName(h))
print("uuid:", pynvml.nvmlDeviceGetUUID(h))
print("index:", pynvml.nvmlDeviceGetIndex(h))
mi = pynvml.nvmlDeviceGetMemoryInfo(h)
print("memory total/free/used:", mi.total, mi.free, mi.used)
ur = pynvml.nvmlDeviceGetUtilizationRates(h)
print("utilization gpu/memory:", ur.gpu, ur.memory)
print("temperature(GPU):", pynvml.nvmlDeviceGetTemperature(h, pynvml.NVML_TEMPERATURE_GPU))
for ct_name in ("NVML_CLOCK_SM", "NVML_CLOCK_MEM", "NVML_CLOCK_VIDEO"):
    ct = getattr(pynvml, ct_name)
    try:
        print(f"clock {ct_name}:", pynvml.nvmlDeviceGetClockInfo(h, ct))
    except pynvml.NVMLError as e:
        print(f"clock {ct_name}: NVMLError {e.value} ({e})")
print("throttle:", hex(pynvml.nvmlDeviceGetCurrentClocksThrottleReasons(h)))
print("compute procs:", [(p.pid, p.usedGpuMemory) for p in pynvml.nvmlDeviceGetComputeRunningProcesses(h)][:5])
print("power(mW):", pynvml.nvmlDeviceGetPowerUsage(h))
pci = pynvml.nvmlDeviceGetPciInfo(h)
print("pci:", pci.busIdLegacy, hex(pci.pciDeviceId), "domain/bus/device:", pci.domain, pci.bus, pci.device)
print("brand:", pynvml.nvmlDeviceGetBrand(h))
print("driver version:", pynvml.nvmlSystemGetDriverVersion())
# handle by uuid round-trip
h2 = pynvml.nvmlDeviceGetHandleByUUID(pynvml.nvmlDeviceGetUUID(h))
print("handleByUUID roundtrip index:", pynvml.nvmlDeviceGetIndex(h2))
# error cases
try:
    pynvml.nvmlDeviceGetHandleByIndex(99)
except pynvml.NVMLError as e:
    print("bad index -> NVMLError", e.value)
try:
    pynvml.nvmlDeviceGetFanSpeed(h)
except pynvml.NVMLError as e:
    print("fan speed -> NVMLError", e.value)
print("ErrorString(6):", pynvml.nvmlErrorString(6))
pynvml.nvmlShutdown()
print("SHUTDOWN: ok")
# re-init after shutdown
pynvml.nvmlInit()
print("RE-INIT: ok")
