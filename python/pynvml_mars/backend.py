"""pynvml_mars.backend — bridge from the pynvml API surface to the Mars
management library (libhtsml).

The Mars management library exposes GPU device info / monitoring / management
through the pyhtsml bindings (vendored here: pyhtsml 2.3.4, shipped with the
HPCC SDK ``htsml-devel`` package). This module wraps those calls:

- maps HTSML error codes onto NVML error codes,
- normalizes ctypes struct results into plain Python values,
- keeps process-wide init state.

All functions raise :class:`BackendError` (carrying ``.nvml_code``) on
failure. Unit conventions are documented per function; values marked
``EMPIRICAL`` were calibrated against ``ht-smi`` on SDK 3.10.2.6.
"""

from pynvml_mars._vendor.pyhtsml import htsml as _htsml

# ---------------------------------------------------------------------------
# NVML error codes (values identical to nvidia-ml-py 13.620.70)
# ---------------------------------------------------------------------------
NVML_SUCCESS = 0
NVML_ERROR_UNINITIALIZED = 1
NVML_ERROR_INVALID_ARGUMENT = 2
NVML_ERROR_NOT_SUPPORTED = 3
NVML_ERROR_NO_PERMISSION = 4
NVML_ERROR_ALREADY_INITIALIZED = 5
NVML_ERROR_NOT_FOUND = 6
NVML_ERROR_INSUFFICIENT_SIZE = 7
NVML_ERROR_INSUFFICIENT_POWER = 8
NVML_ERROR_DRIVER_NOT_LOADED = 9
NVML_ERROR_TIMEOUT = 10
NVML_ERROR_IRQ_ISSUE = 11
NVML_ERROR_LIBRARY_NOT_FOUND = 12
NVML_ERROR_FUNCTION_NOT_FOUND = 13
NVML_ERROR_CORRUPTED_INFOROM = 14
NVML_ERROR_GPU_IS_LOST = 15
NVML_ERROR_RESET_REQUIRED = 16
NVML_ERROR_OPERATING_SYSTEM = 17
NVML_ERROR_LIB_RM_VERSION_MISMATCH = 18
NVML_ERROR_IN_USE = 19
NVML_ERROR_MEMORY = 20
NVML_ERROR_NO_DATA = 21
NVML_ERROR_VGPU_ECC_NOT_SUPPORTED = 22
NVML_ERROR_INSUFFICIENT_RESOURCES = 23
NVML_ERROR_FREQ_NOT_SUPPORTED = 24
NVML_ERROR_ARGUMENT_VERSION_MISMATCH = 25
NVML_ERROR_DEPRECATED = 26
NVML_ERROR_NOT_READY = 27
NVML_ERROR_GPU_NOT_FOUND = 28
NVML_ERROR_INVALID_STATE = 29
NVML_ERROR_UNKNOWN = 999

# ---------------------------------------------------------------------------
# HTSML -> NVML error code mapping
# ---------------------------------------------------------------------------
_HTSML_TO_NVML = {
    _htsml.HTSML_SUCCESS: NVML_SUCCESS,
    _htsml.HTSML_ERROR_FAILURE: NVML_ERROR_UNKNOWN,
    _htsml.HTSML_ERROR_NO_DEVICE: NVML_ERROR_GPU_NOT_FOUND,
    _htsml.HTSML_ERROR_OPERATION_NOT_SUPPORT: NVML_ERROR_NOT_SUPPORTED,
    _htsml.HTSML_ERROR_INVALID_DEVICE_ID: NVML_ERROR_INVALID_ARGUMENT,
    _htsml.HTSML_ERROR_INVALID_DID_ID: NVML_ERROR_INVALID_ARGUMENT,
    _htsml.HTSML_ERROR_PERMISSION_DENIED: NVML_ERROR_NO_PERMISSION,
    _htsml.HTSML_ERROR_INVALID_INPUT: NVML_ERROR_INVALID_ARGUMENT,
    _htsml.HTSML_ERROR_INSUFFICIENT_SIZE: NVML_ERROR_INSUFFICIENT_SIZE,
    _htsml.HTSML_ERROR_LOAD_DLL_FAILURE: NVML_ERROR_LIBRARY_NOT_FOUND,
}

# HTSML temperature sensor (v1) constants
HTSML_TEMPERATURE_V1_GPU = 0
HTSML_TEMPERATURE_V1_DRMOS_SOC = 1
HTSML_TEMPERATURE_V1_DRMOS_CORE = 2
HTSML_TEMPERATURE_V1_BOARD_EDGE1 = 3
HTSML_TEMPERATURE_V1_BOARD_EDGE2 = 4
HTSML_TEMPERATURE_V1_HBM = 5

# HTSML clock types for htSmlGetClockInfo (values from htsml.py; the
# HTSML_CLOCK_* enum is a different family used by the DpmIp clock APIs).
HTSML_CLOCK_TYPE_GRAPHICS = 0
HTSML_CLOCK_TYPE_CORE = 1      # compute / "GPU CORE" clock
HTSML_CLOCK_TYPE_MEM = 2       # HBM memory clock
HTSML_CLOCK_TYPE_ENCODER = 3
HTSML_CLOCK_TYPE_DECODER = 4

# HTSML clock throttle types -> NVML throttle-reason bitmask (best-effort
# semantic mapping; NVML has no over-current/over-voltage reason, they fold
# into HwSlowdown).
_HTSML_THROTTLE_TO_NVML_MASK = {
    0: 0x0000000000000008,  # OVER_CURRENT  -> HwSlowdown
    1: 0x0000000000000008,  # OVER_VOLTAGE  -> HwSlowdown
    2: 0x0000000000000080,  # POWER_BRAKE   -> HwPowerBrakeSlowdown
}


class BackendError(Exception):
    """Error carrying an NVML-mapped error code."""

    def __init__(self, nvml_code, message):
        super().__init__(message)
        self.nvml_code = nvml_code


def _map_htsml_error(exc):
    code = _HTSML_TO_NVML.get(getattr(exc, "value", None), NVML_ERROR_UNKNOWN)
    return BackendError(code, str(exc))


def _call(fn, *args, **kwargs):
    """Call an htSml* binding, translating HTSMLError to BackendError."""
    try:
        return fn(*args, **kwargs)
    except _htsml.HTSMLError as e:
        raise _map_htsml_error(e) from e


def _to_str(value):
    """Normalize ctypes char buffers / friendly-object attrs to str."""
    if value is None:
        return ""
    if isinstance(value, bytes):
        return value.split(b"\x00", 1)[0].decode("utf-8", "replace")
    if isinstance(value, str):
        return value.split("\x00", 1)[0]
    return str(value)


# ---------------------------------------------------------------------------
# lifecycle
# ---------------------------------------------------------------------------
_state = {"initialized": False}


def is_initialized():
    return _state["initialized"]


def require_init():
    if not _state["initialized"]:
        raise BackendError(
            NVML_ERROR_UNINITIALIZED,
            "must be initialized before this call",
        )


def init():
    """Initialize the management library (idempotent)."""
    if _state["initialized"]:
        return
    _call(_htsml.htSmlInit)
    _state["initialized"] = True


def shutdown():
    """libhtsml exposes no shutdown entry point; the library stays loaded.

    The init flag is cleared so a subsequent init() re-initializes, matching
    the NVML init/shutdown lifecycle contract as closely as the platform
    allows.
    """
    _state["initialized"] = False


def system_get_driver_version():
    """Platform stack version (NVML driver-version analog)."""
    require_init()
    v = _call(_htsml.htSmlGetHpccVersion)
    if isinstance(v, (tuple, list)):
        return ".".join(str(x) for x in v)
    return _to_str(v)


# ---------------------------------------------------------------------------
# enumeration / device info
# ---------------------------------------------------------------------------
def device_count():
    require_init()
    return int(_call(_htsml.htSmlGetDeviceCount))


def device_info(index):
    """Normalized device info dict (name/uuid/bdf/brand/gpu_id/node_id)."""
    require_init()
    info = _call(_htsml.htSmlGetDeviceInfo, index)

    def get(attr, default=""):
        # htSml bindings may return ctypes structs (attribute access) or
        # friendly mapping objects (item access); support both.
        if isinstance(info, dict):
            return info.get(attr, default)
        return getattr(info, attr, default)

    return {
        "index": int(index),
        "name": _to_str(get("deviceName")),
        "uuid": _to_str(get("uuid")),
        "bdf": _to_str(get("bdfId")),
        "brand": int(get("brand", 0) or 0),
        "gpu_id": int(get("gpuId", 0) or 0),
        "node_id": int(get("nodeId", 0) or 0),
    }


def find_index_by_uuid(uuid):
    uuid = _to_str(uuid)
    for i in range(device_count()):
        if device_info(i)["uuid"] == uuid:
            return i
    raise BackendError(NVML_ERROR_NOT_FOUND, f"UUID not found: {uuid}")


def find_index_by_bdf(bdf):
    bdf = _to_str(bdf).strip().lower()
    for i in range(device_count()):
        cur = device_info(i)["bdf"].strip().lower()
        if cur == bdf or _normalize_bdf(cur) == _normalize_bdf(bdf):
            return i
    raise BackendError(NVML_ERROR_NOT_FOUND, f"PCI bus id not found: {bdf}")


def _normalize_bdf(bdf):
    """Lower-case, zero-pad a 'DDDD:BB:DD.F' string for comparison."""
    try:
        domain, rest = bdf.split(":", 1)
        bus, dev = rest.split(":")
        busid, func = dev.split(".")
        return f"{int(domain, 16):04X}:{int(bus, 16):02X}:{int(busid, 16):02X}.{func}"
    except Exception:
        return bdf


def parse_bdf(bdf):
    """Parse 'DDDD:BB:DD.F' into NVML nvmlPciInfo_t-style fields."""
    domain_s, rest = _to_str(bdf).split(":", 1)
    bus_s, dev_s = rest.split(":", 1)
    busid_s, func_s = dev_s.split(".")
    return {
        "domain": int(domain_s, 16),
        "bus": int(bus_s, 16),
        "device": int(busid_s, 16),
        "pci_device_id": _pci_device_id(bdf),
        "bus_id_legacy": f"{domain_s}:{bus_s}:{busid_s}.{func_s}",
    }


def _pci_device_id(bdf):
    """Read the device id from sysfs when available; 0 otherwise."""
    try:
        import os
        import re

        m = re.match(r"([0-9a-fA-F]{4}):([0-9a-fA-F]{2}):([0-9a-fA-F]{2})\.(\d)", _to_str(bdf))
        if not m:
            return 0
        dom, bus, dev, func = m.groups()
        path = f"/sys/bus/pci/devices/{int(dom, 16):04x}:{int(bus, 16):02x}:{int(dev, 16):02x}.{func}/device"
        with open(path) as f:
            return int(f.read().strip(), 16)
    except Exception:
        return 0


# ---------------------------------------------------------------------------
# monitoring
# ---------------------------------------------------------------------------
def memory_info(index):
    """VRAM memory info in bytes (NVML convention).

    pyhtsml reports vramTotal/vramUse in KB (EMPIRICAL: calibrated against
    ht-smi on SDK 3.10.2.6); converted to bytes here.
    """
    require_init()
    m = _call(_htsml.htSmlGetMemoryInfo, index)
    total_kb = int(getattr(m, "vramTotal", 0) or 0)
    used_kb = int(getattr(m, "vramUse", 0) or 0)
    total = total_kb * 1024
    used = used_kb * 1024
    return {"total": total, "used": used, "free": max(total - used, 0)}


def temperature(index, sensor_v1=HTSML_TEMPERATURE_V1_GPU):
    """Temperature in degrees Celsius for the given HTSML v1 sensor."""
    require_init()
    t = _htsml.c_htSmlTemperature_v1_t()
    t.version = 1 << 24 | 12
    t.tempSensor = sensor_v1
    ret = _call(_htsml.htSmlGetTemperatureV, index, t)
    if isinstance(ret, (int, float)):
        return int(ret)
    val = getattr(t, "temperature", 0)
    return int(val or 0)


def clock_info(index, htsml_clock_type):
    """Clock frequency (MHz) for an HTSML clock domain."""
    require_init()
    return int(_call(_htsml.htSmlGetClockInfo, index, htsml_clock_type))


def utilization(index):
    """CU utilization as a percentage (NVML ``gpu`` field).

    Mars exposes compute-unit usage (htSmlGetHTcoreCuUsage); there is no
    memory-controller utilization counterpart, so ``memory`` is 0.
    """
    require_init()
    usages = _call(_htsml.htSmlGetHTcoreCuUsage, index)
    flat = []
    for grp in usages or []:
        try:
            flat.extend(int(u) for u in grp)
        except TypeError:
            flat.append(int(grp))
    if not flat:
        gpu = 0
    else:
        gpu = sum(flat) // len(flat)
    return {"gpu": int(gpu), "memory": 0}


def throttle_reasons(index):
    """Current clock throttle reasons as an NVML-style bitmask."""
    require_init()
    raw = int(_call(_htsml.htSmlGetCurrentClocksThrottleReason, index) or 0)
    if raw == 0:
        return 0
    # The htSml call may return a bitmask of HTSML throttle types or a
    # single type index; handle both.
    mask = 0
    handled = False
    for bit, nvml_mask in _HTSML_THROTTLE_TO_NVML_MASK.items():
        if raw & (1 << bit):
            mask |= nvml_mask
            handled = True
    if not handled:
        # Unknown encoding: fold any nonzero value into HwSlowdown rather
        # than silently reporting "no throttling".
        mask = 0x0000000000000008
    return mask


def compute_running_processes(index):
    """Processes using the given device (NVML ComputeRunningProcesses analog).

    Returns a list of dicts: pid, name, used_gpu_memory (bytes).
    """
    require_init()
    procs = _call(_htsml.htSmlGetSingleGpuProcess_v3, index)
    bdf = device_info(index)["bdf"].strip().lower()
    out = []
    for p in procs or []:
        pid = int(getattr(p, "processId", 0) or 0)
        if pid <= 0:
            continue
        # processGpuInfo is a fixed-capacity array: only the first gpuNumber
        # slots are valid; later slots are uninitialized (EMPIRICAL).
        n_gpu = int(getattr(p, "gpuNumber", 0) or 0)
        mem_bytes = 0
        gpu_infos = getattr(p, "processGpuInfo", None) or []
        for g in list(gpu_infos)[:n_gpu]:
            g_bdf = _to_str(getattr(g, "bdfId", "")).strip().lower()
            if bdf and g_bdf and g_bdf != bdf and _normalize_bdf(g_bdf) != _normalize_bdf(bdf):
                continue
            usage = int(getattr(g, "gpuMemoryUsage", 0) or 0)
            # EMPIRICAL: gpuMemoryUsage is already in bytes — cross-checked
            # against the device-level memory delta under a known workload
            # (SDK 3.10.2.6; see AGENTS.md).
            mem_bytes += usage
        out.append({
            "pid": pid,
            "name": _to_str(getattr(p, "processName", "")),
            "used_gpu_memory": mem_bytes,
        })
    return out


def power_usage(index):
    """Board power in milliwatts (sum of power rails)."""
    require_init()
    infos = _call(_htsml.htSmlGetBoardPowerInfo, index)
    return int(sum(int(getattr(i, "power", 0) or 0) for i in infos or []))


def board_serial(index):
    require_init()
    return _to_str(_call(_htsml.htSmlGetBoardSerial, index))
