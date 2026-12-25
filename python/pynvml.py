from ctypes import Structure, c_uint, c_int, c_char, c_uint32, c_uint64, c_void_p  # noqa: E402
"""pynvml — Mars HTHPCC adaptation (pynvml-mars).

Drop-in replacement for the nvidia-ml-py ``pynvml`` module on Mars HTHPCC
platforms. Backed by the Mars management library (libhtsml) through the
vendored pyhtsml bindings (see ``pynvml_mars.backend``).

Scope
-----
- Implements the device enumeration / monitoring / read surface used by
  GPU-aware frameworks (device info, memory, utilization, temperature,
  clocks, throttle reasons, running processes, power, PCIe info, driver
  version, error handling).
- Management write APIs (power-limit set, reset, vBIOS, ECC set, ...) and
  NVIDIA-specific features are not part of the platform; they raise
  ``NVMLError(NVML_ERROR_NOT_SUPPORTED)``.

API contract: nvidia-ml-py 13.620.70 (BSD-licensed upstream; this is a
clean-room adaptation, not a derivative of its source). Verified on HPCC
SDK 3.10.2.6.
"""

from pynvml_mars import backend as _backend
from pynvml_mars.backend import BackendError as _BackendError

__version__ = "13.620.70"          # API contract version (nvidia-ml-py)
__pynvml_mars_backend_version__ = "pyhtsml-2.3.4"

# ---------------------------------------------------------------------------
# Error codes (values identical to nvidia-ml-py)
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


class NVMLLibraryMismatchError(Exception):
    """Management library version mismatch (nvidia-ml-py contract analog)."""


class NVMLError(Exception):
    """Error raised for failed NVML-analog calls (nvidia-ml-py contract)."""

# Mars contract alignment (2026-12-25): subclasses referenced by upstream
# consumers (e.g. sglang 1.0 memory utils); upstream nvidia-ml-py provides the
# family; the Mars adaptation previously exposed only the base class.
class NVMLError_AlreadyInitialized(NVMLError):
    pass


class NVMLError_FunctionNotFound(NVMLError):
    pass


class NVMLError_NotSupported(NVMLError):
    pass


    # value -> exception subclass mapping, populated by
    # _extract_error_classes() below (nvidia-ml-py contract: NVMLError(value)
    # instantiates the per-code subclass, e.g. NVMLError_Uninitialized).
    _valClassMapping = {}

    _errcode_to_string = {
        NVML_ERROR_UNINITIALIZED:       "Uninitialized",
        NVML_ERROR_INVALID_ARGUMENT:    "Invalid Argument",
        NVML_ERROR_NOT_SUPPORTED:       "Not Supported",
        NVML_ERROR_NO_PERMISSION:       "Insufficient Permissions",
        NVML_ERROR_ALREADY_INITIALIZED: "Already Initialized",
        NVML_ERROR_NOT_FOUND:           "Not Found",
        NVML_ERROR_INSUFFICIENT_SIZE:   "Insufficient Size",
        NVML_ERROR_INSUFFICIENT_POWER:  "Insufficient External Power",
        NVML_ERROR_DRIVER_NOT_LOADED:   "Driver Not Loaded",
        NVML_ERROR_TIMEOUT:             "Timeout",
        NVML_ERROR_IRQ_ISSUE:           "Interrupt Request Issue",
        NVML_ERROR_LIBRARY_NOT_FOUND:   "NVML Shared Library Not Found",
        NVML_ERROR_FUNCTION_NOT_FOUND:  "Function Not Found",
        NVML_ERROR_CORRUPTED_INFOROM:   "Corrupted infoROM",
        NVML_ERROR_GPU_IS_LOST:         "GPU is lost",
        NVML_ERROR_RESET_REQUIRED:      "GPU requires restart",
        NVML_ERROR_OPERATING_SYSTEM:    "Generic operating system error",
        NVML_ERROR_LIB_RM_VERSION_MISMATCH: "RM has detected an NVML/RM version mismatch.",
        NVML_ERROR_MEMORY:              "Insufficient Memory",
        NVML_ERROR_NO_DATA:             "No Data",
        NVML_ERROR_GPU_NOT_FOUND:       "GPU not found",
        NVML_ERROR_INVALID_STATE:       "Invalid State",
        NVML_ERROR_UNKNOWN:             "Unknown Error",
    }

    def __new__(typ, value):
        # nvidia-ml-py contract: NVMLError(value) maps the code to its
        # dedicated subclass (NVMLError_<CamelName>) when constructed via
        # the base class, so `except NVMLError_Uninitialized` catches it.
        if typ is NVMLError:
            typ = NVMLError._valClassMapping.get(value, typ)
        obj = Exception.__new__(typ)
        obj.value = value
        return obj

    def __str__(self):
        return self._errcode_to_string.get(self.value, f"NVML error {self.value}")

    def __eq__(self, other):
        return isinstance(other, NVMLError) and self.value == other.value


def nvmlExceptionClass(nvmlErrorCode):
    """Exception class registered for an NVML error code (contract analog)."""
    if nvmlErrorCode not in NVMLError._valClassMapping:
        raise ValueError(f"nvmlErrorCode {nvmlErrorCode} is not valid")
    return NVMLError._valClassMapping[nvmlErrorCode]


def _error_class_name(err_name):
    """NVML_ERROR_ALREADY_INITIALIZED -> NVMLError_AlreadyInitialized."""
    parts = err_name[len("NVML_ERROR_"):].lower().split("_")
    return "NVMLError_" + "".join(p.capitalize() for p in parts if p)


def _extract_error_classes():
    """Generate one NVMLError subclass per NVML_ERROR_* constant.

    Contract analog of the upstream per-code exception hierarchy: each
    NVML_ERROR_* gets an ``NVMLError_<CamelName>`` subclass whose instances
    always carry their own code, enabling precise `except` filtering.
    """
    for err_name, err_val in list(globals().items()):
        if not err_name.startswith("NVML_ERROR_") or not isinstance(err_val, int):
            continue
        class_name = _error_class_name(err_name)

        def _new(typ, *args, _val=err_val):
            return NVMLError.__new__(typ, _val)

        new_error_class = type(class_name, (NVMLError,), {"__new__": _new})
        new_error_class.__module__ = __name__
        globals()[class_name] = new_error_class
        NVMLError._valClassMapping[err_val] = new_error_class


_extract_error_classes()


def _raise_backend_error(exc):
    """Convert a BackendError into the NVMLError contract."""
    raise NVMLError(exc.nvml_code) from exc


def _wrap(fn):
    """Decorator translating backend errors to NVMLError."""
    def wrapper(*args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except _BackendError as e:
            raise _raise_backend_error(e)
    wrapper.__name__ = fn.__name__
    wrapper.__doc__ = fn.__doc__
    return wrapper


def nvmlErrorString(result):
    """Human-readable string for an NVML error code."""
    return NVMLError._errcode_to_string.get(result, f"NVML error {result}")


# ---------------------------------------------------------------------------
# Constants (values identical to nvidia-ml-py 13.620.70)
# ---------------------------------------------------------------------------
# Clock types
NVML_CLOCK_SM = 1
NVML_CLOCK_MEM = 2
NVML_CLOCK_VIDEO = 3

# Temperature sensors
NVML_TEMPERATURE_GPU = 0
NVML_TEMPERATURE_GPU_MAX = 1
NVML_TEMPERATURE_MEMORY = 2

# Throttle reasons (bitmask)
nvmlClocksThrottleReasonGpuIdle = 0x0000000000000001
nvmlClocksThrottleReasonApplicationsClocksSetting = 0x0000000000000002
nvmlClocksThrottleReasonSwPowerCap = 0x0000000000000004
nvmlClocksThrottleReasonHwSlowdown = 0x0000000000000008
nvmlClocksThrottleReasonSyncBoost = 0x0000000000000010
nvmlClocksThrottleReasonSwThermalSlowdown = 0x0000000000000020
nvmlClocksThrottleReasonHwThermalSlowdown = 0x0000000000000040
nvmlClocksThrottleReasonHwPowerBrakeSlowdown = 0x0000000000000080
nvmlClocksThrottleReasonDisplayClockSetting = 0x0000000000000100
nvmlClocksThrottleReasonBoardLimit = 0x0000000000000200
nvmlClocksThrottleReasonReliability = 0x0000000000000400

# Brands
NVML_BRAND_UNKNOWN = 0
NVML_BRAND_QUADRO = 1
NVML_BRAND_TESLA = 2
NVML_BRAND_NVS = 3

# Buffer sizes
NVML_DEVICE_UUID_BUFFER_SIZE = 80
NVML_SYSTEM_DRIVER_VERSION_BUFFER_SIZE = 80
NVML_DEVICE_NAME_BUFFER_SIZE = 64
NVML_DEVICE_NAME_V2_BUFFER_SIZE = 96
NVML_DEVICE_SERIAL_BUFFER_SIZE = 30
NVML_DEVICE_PCI_BUS_ID_BUFFER_SIZE = 32
NVML_DEVICE_PCI_BUS_ID_BUFFER_V2_SIZE = 16
NVML_DEVICE_PCI_BUS_ID_LEGACY_FMT = "%04X:%02X:%02X.0"
NVML_DEVICE_PCI_BUS_ID_FMT = "%08X:%02X:%02X.0"

# ---------------------------------------------------------------------------
# HTSML <-> NVML mapping tables (platform semantics)
# ---------------------------------------------------------------------------
# NVML clock type -> HTSML clock domain (EMPIRICAL: calibrated on SDK
# 3.10.2.6; see AGENTS.md).
_NVML_CLOCK_TO_HTML = {
    NVML_CLOCK_SM: _backend.HTSML_CLOCK_TYPE_CORE,
    NVML_CLOCK_MEM: _backend.HTSML_CLOCK_TYPE_MEM,
    NVML_CLOCK_VIDEO: _backend.HTSML_CLOCK_TYPE_ENCODER,
}


# ---------------------------------------------------------------------------
# Result objects (attribute access, mirroring ctypes struct conventions)
# ---------------------------------------------------------------------------
class _Obj:
    __slots__ = ()

    def _fmt(self):
        return ", ".join(f"{k}={getattr(self, k)!r}" for k in self.__slots__)

    def __repr__(self):
        return f"{type(self).__name__}({self._fmt()})"


class nvmlMemory_t(_Obj):
    __slots__ = ("total", "free", "used")

    def __init__(self, total, free, used):
        self.total, self.free, self.used = total, free, used


class nvmlUtilization_t(_Obj):
    __slots__ = ("gpu", "memory")

    def __init__(self, gpu, memory):
        self.gpu, self.memory = gpu, memory


class nvmlProcessInfo_t(_Obj):
    __slots__ = ("pid", "usedGpuMemory", "gpuInstanceId", "computeInstanceId")

    def __init__(self, pid, used_gpu_memory, gpu_instance_id=0, compute_instance_id=0):
        self.pid = pid
        self.usedGpuMemory = used_gpu_memory
        self.gpuInstanceId = gpu_instance_id
        self.computeInstanceId = compute_instance_id


class nvmlPciInfo_t(_Obj):
    __slots__ = ("domain", "bus", "device", "pciDeviceId", "pciSubSystemId",
                 "busIdLegacy", "busId", "busType")

    def __init__(self, parsed):
        self.domain = parsed["domain"]
        self.bus = parsed["bus"]
        self.device = parsed["device"]
        self.pciDeviceId = parsed.get("pci_device_id", 0)
        self.pciSubSystemId = parsed.get("pci_subsystem_id", 0)
        # NVML format conventions (uppercase hex): legacy 4-digit domain,
        # new busId 8-digit domain (NVML_DEVICE_PCI_BUS_ID_LEGACY_FMT /
        # NVML_DEVICE_PCI_BUS_ID_FMT).
        self.busIdLegacy = "%04X:%02X:%02X.0" % (self.domain, self.bus, self.device)
        self.busId = "%08X:%02X:%02X.0" % (self.domain, self.bus, self.device)
        self.busType = parsed.get("bus_type", 0)  # NVML_BUS_TYPE_PCI = 0


# ---------------------------------------------------------------------------
# Device handle
# ---------------------------------------------------------------------------
class nvmlDevice_t:
    """Opaque device handle (index-based), nvidia-ml-py analog.

    nvidia-ml-py handles are opaque ctypes pointers; consumer code passes
    them back into the API. This handle carries the device index and a lazy
    info cache.
    """

    __slots__ = ("_index", "_info")

    def __init__(self, index):
        self._index = index
        self._info = None

    @property
    def index(self):
        return self._index

    def info(self):
        if self._info is None:
            self._info = _backend.device_info(self._index)
        return self._info

    def __repr__(self):
        return f"nvmlDevice_t(index={self._index})"


# ---------------------------------------------------------------------------
# Lifecycle
# ---------------------------------------------------------------------------
@_wrap
def nvmlInit():
    """Initialize the management library."""
    _backend.init()


@_wrap
def nvmlInitWithFlags(flags):
    """Initialize with flags (flags accepted and ignored on this platform)."""
    _backend.init()


@_wrap
def nvmlShutdown():
    """Shutdown (no-op on this platform; see backend.shutdown)."""
    _backend.shutdown()


@_wrap
def nvmlSystemGetDriverVersion():
    """Platform stack version string (NVML driver-version analog)."""
    return _backend.system_get_driver_version()


@_wrap
def nvmlSystemGetCudaDriverVersion():
    """Not applicable: the platform has no CUDA driver version.

    NVML returns an integer-encoded CUDA driver version (e.g. "12020");
    Mars HTHPCC has no CUDA driver to report. Callers should fall back to
    ``nvmlSystemGetDriverVersion`` (platform stack version) or torch.
    """
    raise NVMLError(NVML_ERROR_NOT_SUPPORTED)


@_wrap
def nvmlSystemGetCudaDriverVersion_v2():
    """Not applicable: see :func:`nvmlSystemGetCudaDriverVersion`."""
    raise NVMLError(NVML_ERROR_NOT_SUPPORTED)


# ---------------------------------------------------------------------------
# Enumeration
# ---------------------------------------------------------------------------
@_wrap
def nvmlDeviceGetCount():
    return _backend.device_count()


@_wrap
def nvmlDeviceGetHandleByIndex(index):
    index = int(index)
    if index < 0 or index >= _backend.device_count():
        raise NVMLError(NVML_ERROR_INVALID_ARGUMENT)
    return nvmlDevice_t(index)


@_wrap
def nvmlDeviceGetHandleByUUID(uuid):
    if isinstance(uuid, bytes):
        uuid = uuid.decode("utf-8", "replace")
    return nvmlDevice_t(_backend.find_index_by_uuid(uuid))


@_wrap
def nvmlDeviceGetHandleByPciBusId(pciBusId):
    if isinstance(pciBusId, bytes):
        pciBusId = pciBusId.decode("utf-8", "replace")
    return nvmlDevice_t(_backend.find_index_by_bdf(pciBusId))


def _check_handle(handle):
    if not isinstance(handle, nvmlDevice_t):
        raise NVMLError(NVML_ERROR_INVALID_ARGUMENT)
    return handle._index


# ---------------------------------------------------------------------------
# Device info
# ---------------------------------------------------------------------------
@_wrap
def nvmlDeviceGetName(handle):
    return _backend.device_info(_check_handle(handle))["name"]


@_wrap
def nvmlDeviceGetUUID(handle):
    return _backend.device_info(_check_handle(handle))["uuid"]


@_wrap
def nvmlDeviceGetIndex(handle):
    return _check_handle(handle)


@_wrap
def nvmlDeviceGetBrand(handle):
    # The Mars management library reports a brand field with no NVML brand
    # enum equivalent; report UNKNOWN rather than mislabeling.
    _check_handle(handle)
    return NVML_BRAND_UNKNOWN


@_wrap
def nvmlDeviceGetCudaComputeCapability(handle):
    """Not applicable: the platform has no CUDA compute capability concept.

    Upstream returns an (major, minor) CUDA capability tuple; Mars HTHPCC has
    no CUDA compute capability to report (present in the contract API surface,
    reported as NOT_SUPPORTED so callers get a clean error instead of an
    AttributeError). Callers should fall back to torch.
    """
    _check_handle(handle)
    raise NVMLError(NVML_ERROR_NOT_SUPPORTED)


@_wrap
def nvmlDeviceGetSerial(handle):
    return _backend.board_serial(_check_handle(handle))


@_wrap
def nvmlDeviceGetBoardPartNumber(handle):
    # No clean part-number field exposed by libhtsml on this platform.
    raise NVMLError(NVML_ERROR_NOT_SUPPORTED)


@_wrap
def nvmlDeviceGetPciInfo(handle):
    info = _backend.device_info(_check_handle(handle))
    parsed = _backend.parse_bdf(info["bdf"])
    return nvmlPciInfo_t(parsed)


@_wrap
def nvmlDeviceGetPciInfo_v3(handle):
    return nvmlDeviceGetPciInfo(handle)


@_wrap
def nvmlDeviceGetPciInfoExt(handle, c_info):
    raise NVMLError(NVML_ERROR_NOT_SUPPORTED)


# ---------------------------------------------------------------------------
# Monitoring
# ---------------------------------------------------------------------------
@_wrap
def nvmlDeviceGetMemoryInfo(handle, version=None):
    m = _backend.memory_info(_check_handle(handle))
    return nvmlMemory_t(m["total"], m["free"], m["used"])


@_wrap
def nvmlDeviceGetUtilizationRates(handle):
    u = _backend.utilization(_check_handle(handle))
    return nvmlUtilization_t(u["gpu"], u["memory"])


@_wrap
def nvmlDeviceGetTemperature(handle, sensor):
    sensor = int(sensor)
    if sensor != NVML_TEMPERATURE_GPU:
        # Only the GPU (chip hotspot) sensor maps to an NVML sensor type;
        # other HTSML sensors (DrMOS/board/HBM) have no NVML analog here.
        raise NVMLError(NVML_ERROR_INVALID_ARGUMENT)
    return _backend.temperature(_check_handle(handle),
                                _backend.HTSML_TEMPERATURE_V1_GPU)


@_wrap
def nvmlDeviceGetTemperatureV1(handle, sensor):
    return nvmlDeviceGetTemperature(handle, sensor)


@_wrap
def nvmlDeviceGetClockInfo(handle, type):
    type = int(type)
    htsml_type = _NVML_CLOCK_TO_HTML.get(type)
    if htsml_type is None:
        raise NVMLError(NVML_ERROR_INVALID_ARGUMENT)
    return _backend.clock_info(_check_handle(handle), htsml_type)


@_wrap
def nvmlDeviceGetCurrentClocksThrottleReasons(handle):
    return _backend.throttle_reasons(_check_handle(handle))


@_wrap
def nvmlDeviceGetComputeRunningProcesses(handle):
    procs = _backend.compute_running_processes(_check_handle(handle))
    return [nvmlProcessInfo_t(p["pid"], p["used_gpu_memory"]) for p in procs]


@_wrap
def nvmlDeviceGetGraphicsRunningProcesses(handle):
    # Mars does not distinguish graphics vs compute process sets.
    return nvmlDeviceGetComputeRunningProcesses(handle)


@_wrap
def nvmlDeviceGetPowerUsage(handle):
    return _backend.power_usage(_check_handle(handle))


@_wrap
def nvmlDeviceGetPcieThroughput(handle, throughputType):
    raise NVMLError(NVML_ERROR_NOT_SUPPORTED)


# ---------------------------------------------------------------------------
# Not-part-of-platform surface: explicit NOT_SUPPORTED stubs for the most
# commonly probed APIs, so callers get a clean error instead of AttributeError.
# ---------------------------------------------------------------------------
def _not_supported(name):
    def _stub(*args, **kwargs):
        raise NVMLError(NVML_ERROR_NOT_SUPPORTED)
    _stub.__name__ = name
    _stub.__doc__ = f"Not supported on Mars HTHPCC (NVML-analog stub: {name})."
    return _stub


_nvml_device_write_fns = [
    "nvmlDeviceGetFanSpeed", "nvmlDeviceGetFanSpeedRPM", "nvmlDeviceGetPersistenceMode",
    "nvmlDeviceSetPersistenceMode", "nvmlDeviceSetFanSpeed_v2", "nvmlDeviceSetFanControlPolicy",
]
for _name in _nvml_device_write_fns:
    globals()[_name] = _not_supported(_name)

# Keep module attribute list stable for `from pynvml import *`.
__all__ = [n for n in list(globals()) if not n.startswith("_") and n not in (
    "annotations",)]


# --- Mars contract alignment (2026-12-25): ctypes struct surface referenced
# --- by upstream consumers (sglang 1.0 scheduler); layouts per upstream nvidia-ml-py.

nvmlSystemConfComputeSettings_v1 = 0x1000014


class c_nvmlSystemConfComputeSettings_v1_t(Structure):
    _fields_ = [
        ("version", c_uint),
        ("environment", c_uint),
        ("ccFeature", c_uint),
        ("devToolsMode", c_uint),
        ("multiGpuMode", c_uint),
    ]

    def __init__(self):
        super(c_nvmlSystemConfComputeSettings_v1_t, self).__init__(
            version=nvmlSystemConfComputeSettings_v1
        )
