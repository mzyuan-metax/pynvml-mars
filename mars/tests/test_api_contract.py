"""Full API-contract verification on the real machine (libhtsml path).

Exercises every function of the pynvml adaptation surface against the live
management library: lifecycle, enumeration/handles, device info, monitoring,
explicit NOT_SUPPORTED stubs, error cases, and the ``nvml`` alias module.

Conditions: real machine with libhtsml in place and at least one Mars GPU
visible. Management-path only — no GPU compute occupancy.

Reproduce: bash mars/tests/run_all.sh
"""

import os
import re

import pytest

import pynvml
import nvml as nvml_alias
from pynvml_mars import backend


@pytest.fixture(autouse=True)
def _initialized():
    """Guarantee initialized state before each test (self-healing)."""
    if not backend.is_initialized():
        pynvml.nvmlInit()
    yield


# ---------------------------------------------------------------------------
# Lifecycle
# ---------------------------------------------------------------------------

def test_lifecycle_init_idempotent_shutdown_reinit():
    pynvml.nvmlShutdown()
    assert not backend.is_initialized()
    pynvml.nvmlInit()
    assert backend.is_initialized()
    # idempotent re-init (no ALREADY_INITIALIZED error on this platform)
    pynvml.nvmlInit()
    pynvml.nvmlInitWithFlags(0)
    pynvml.nvmlShutdown()
    pynvml.nvmlInit()  # leave initialized for subsequent tests


def test_driver_version():
    v = pynvml.nvmlSystemGetDriverVersion()
    assert isinstance(v, str) and v.strip() != ""


def test_cuda_driver_version_not_supported():
    # platform has no CUDA driver version concept (AGENTS.md §5.7)
    for fn in (pynvml.nvmlSystemGetCudaDriverVersion,
               pynvml.nvmlSystemGetCudaDriverVersion_v2):
        with pytest.raises(pynvml.NVMLError_NotSupported) as excinfo:
            fn()
        assert excinfo.value.value == pynvml.NVML_ERROR_NOT_SUPPORTED


# ---------------------------------------------------------------------------
# Enumeration / handles
# ---------------------------------------------------------------------------

def test_device_count(device_handles):
    count = pynvml.nvmlDeviceGetCount()
    assert count >= 1
    assert count == len(device_handles)


def test_handle_by_index(device_handles):
    for i, h in enumerate(device_handles):
        assert pynvml.nvmlDeviceGetIndex(h) == i
        again = pynvml.nvmlDeviceGetHandleByIndex(i)
        assert pynvml.nvmlDeviceGetIndex(again) == i


def test_handle_index_bounds(device_handles):
    count = pynvml.nvmlDeviceGetCount()
    for bad in (-1, count, count + 5):
        with pytest.raises(pynvml.NVMLError_InvalidArgument):
            pynvml.nvmlDeviceGetHandleByIndex(bad)


def test_handle_uuid_roundtrip(device_handles):
    for h in device_handles:
        uuid = pynvml.nvmlDeviceGetUUID(h)
        assert isinstance(uuid, str) and uuid != ""
        h2 = pynvml.nvmlDeviceGetHandleByUUID(uuid)
        assert pynvml.nvmlDeviceGetUUID(h2) == uuid
        # bytes form accepted as well
        h3 = pynvml.nvmlDeviceGetHandleByUUID(uuid.encode())
        assert pynvml.nvmlDeviceGetUUID(h3) == uuid


def test_handle_uuid_not_found(device_handles):
    with pytest.raises(pynvml.NVMLError_NotFound):
        pynvml.nvmlDeviceGetHandleByUUID("GPU-00000000-0000-0000-0000-000000000000")


def test_handle_by_pci_bus_id(device_handles):
    for h in device_handles:
        pci = pynvml.nvmlDeviceGetPciInfo(h)
        h2 = pynvml.nvmlDeviceGetHandleByPciBusId(pci.busId)
        assert pynvml.nvmlDeviceGetUUID(h2) == pynvml.nvmlDeviceGetUUID(h)
        # legacy form accepted too
        h3 = pynvml.nvmlDeviceGetHandleByPciBusId(pci.busIdLegacy)
        assert pynvml.nvmlDeviceGetUUID(h3) == pynvml.nvmlDeviceGetUUID(h)


def test_handle_by_pci_bus_id_not_found(device_handles):
    with pytest.raises(pynvml.NVMLError_NotFound):
        pynvml.nvmlDeviceGetHandleByPciBusId("0000:FF:00.0")


def test_invalid_handle_type(device_handles):
    for bad in (None, 0, "handle", object()):
        with pytest.raises(pynvml.NVMLError_InvalidArgument):
            pynvml.nvmlDeviceGetName(bad)


# ---------------------------------------------------------------------------
# Device info
# ---------------------------------------------------------------------------

def test_device_name(device_handles):
    for h in device_handles:
        name = pynvml.nvmlDeviceGetName(h)
        assert isinstance(name, str) and name.strip() != ""
        assert len(name) <= 96  # NVML_DEVICE_NAME_V2_BUFFER_SIZE contract


def test_device_serial(device_handles):
    for h in device_handles:
        serial = pynvml.nvmlDeviceGetSerial(h)
        assert isinstance(serial, str) and serial.strip() != ""


def test_device_brand_always_unknown(device_handles):
    # platform brand field has no NVML enum equivalent -> UNKNOWN (AGENTS.md §5.6)
    for h in device_handles:
        assert pynvml.nvmlDeviceGetBrand(h) == pynvml.NVML_BRAND_UNKNOWN


def test_pci_info_fields(device_handles):
    for h in device_handles:
        pci = pynvml.nvmlDeviceGetPciInfo(h)
        assert pci.busId == "%08X:%02X:%02X.0" % (pci.domain, pci.bus, pci.device)
        assert pci.busIdLegacy == "%04X:%02X:%02X.0" % (pci.domain, pci.bus, pci.device)
        assert pci.busType == 0  # NVML_BUS_TYPE_PCI
        # device id cross-check against sysfs when readable
        sysfs = f"/sys/bus/pci/devices/{pci.domain:04x}:{pci.bus:02x}:{pci.device:02x}.0/device"
        if os.access(sysfs, os.R_OK):
            with open(sysfs) as f:
                assert pci.pciDeviceId == int(f.read().strip(), 16)


def test_pci_info_v3_same_as_v1(device_handles):
    for h in device_handles:
        a = pynvml.nvmlDeviceGetPciInfo(h)
        b = pynvml.nvmlDeviceGetPciInfo_v3(h)
        assert (a.busId, a.busIdLegacy, a.pciDeviceId) == \
               (b.busId, b.busIdLegacy, b.pciDeviceId)


def test_pci_info_ext_not_supported(device_handles):
    for h in device_handles:
        with pytest.raises(pynvml.NVMLError_NotSupported):
            pynvml.nvmlDeviceGetPciInfoExt(h, None)


def test_board_part_number_not_supported(device_handles):
    for h in device_handles:
        with pytest.raises(pynvml.NVMLError_NotSupported):
            pynvml.nvmlDeviceGetBoardPartNumber(h)


def test_cuda_compute_capability_not_supported(device_handles):
    # present in the contract API surface; platform has no CUDA capability
    for h in device_handles:
        with pytest.raises(pynvml.NVMLError_NotSupported):
            pynvml.nvmlDeviceGetCudaComputeCapability(h)


# ---------------------------------------------------------------------------
# Monitoring
# ---------------------------------------------------------------------------

def test_memory_info(device_handles):
    for h in device_handles:
        m = pynvml.nvmlDeviceGetMemoryInfo(h)
        assert m.total > 0
        assert m.total % 1024 == 0          # KB->bytes conversion (AGENTS.md §5.1)
        assert 0 <= m.used <= m.total
        assert m.free == m.total - m.used
        # 64 GiB class platform memory (sanity, not hard equality)
        assert m.total > 8 * 1024 ** 3


def test_memory_info_version_arg(device_handles):
    h = device_handles[0]
    m = pynvml.nvmlDeviceGetMemoryInfo(h, version=None)
    assert m.total > 0


def test_utilization_rates(device_handles):
    for h in device_handles:
        u = pynvml.nvmlDeviceGetUtilizationRates(h)
        assert 0 <= u.gpu <= 100
        assert u.memory == 0  # no memory-controller utilization on platform


def test_temperature_gpu_sensor(device_handles):
    for h in device_handles:
        t = pynvml.nvmlDeviceGetTemperature(h, pynvml.NVML_TEMPERATURE_GPU)
        assert 0 < t < 120
        t1 = pynvml.nvmlDeviceGetTemperatureV1(h, pynvml.NVML_TEMPERATURE_GPU)
        assert 0 < t1 < 120
        # live sensor: consecutive readings may drift by 1-2 degrees
        assert abs(t1 - t) <= 2


def test_temperature_invalid_sensor(device_handles):
    h = device_handles[0]
    for sensor in (pynvml.NVML_TEMPERATURE_GPU_MAX, pynvml.NVML_TEMPERATURE_MEMORY, 7):
        with pytest.raises(pynvml.NVMLError_InvalidArgument):
            pynvml.nvmlDeviceGetTemperature(h, sensor)


def test_clock_info(device_handles):
    for h in device_handles:
        sm = pynvml.nvmlDeviceGetClockInfo(h, pynvml.NVML_CLOCK_SM)
        mem = pynvml.nvmlDeviceGetClockInfo(h, pynvml.NVML_CLOCK_MEM)
        video = pynvml.nvmlDeviceGetClockInfo(h, pynvml.NVML_CLOCK_VIDEO)
        assert sm > 0 and mem > 0 and video > 0


def test_clock_info_invalid_type(device_handles):
    h = device_handles[0]
    for bad in (0, 4, 99):  # only SM=1/MEM=2/VIDEO=3 map to platform domains
        with pytest.raises(pynvml.NVMLError_InvalidArgument):
            pynvml.nvmlDeviceGetClockInfo(h, bad)


def test_throttle_reasons_idle(device_handles):
    for h in device_handles:
        r = pynvml.nvmlDeviceGetCurrentClocksThrottleReasons(h)
        assert isinstance(r, int) and r >= 0
        # idle machines report no throttling (management path only)


def test_compute_running_processes_shape(device_handles):
    for h in device_handles:
        procs = pynvml.nvmlDeviceGetComputeRunningProcesses(h)
        assert isinstance(procs, list)
        for p in procs:
            assert p.pid > 0
            assert p.usedGpuMemory >= 0
            assert p.gpuInstanceId == 0
            assert p.computeInstanceId == 0


def test_graphics_processes_same_as_compute(device_handles):
    # platform does not distinguish graphics vs compute process sets
    for h in device_handles:
        c = pynvml.nvmlDeviceGetComputeRunningProcesses(h)
        g = pynvml.nvmlDeviceGetGraphicsRunningProcesses(h)
        assert [(p.pid, p.usedGpuMemory) for p in c] == \
               [(p.pid, p.usedGpuMemory) for p in g]


def test_power_usage(device_handles):
    for h in device_handles:
        mw = pynvml.nvmlDeviceGetPowerUsage(h)
        assert mw > 0  # milliwatts; idle board power is non-zero


def test_pcie_throughput_not_supported(device_handles):
    h = device_handles[0]
    for t in (0, 1):
        with pytest.raises(pynvml.NVMLError_NotSupported):
            pynvml.nvmlDeviceGetPcieThroughput(h, t)


# ---------------------------------------------------------------------------
# Management write surface: explicit NOT_SUPPORTED stubs
# ---------------------------------------------------------------------------

WRITE_STUBS = [
    "nvmlDeviceGetFanSpeed",
    "nvmlDeviceGetFanSpeedRPM",
    "nvmlDeviceGetPersistenceMode",
    "nvmlDeviceSetPersistenceMode",
    "nvmlDeviceSetFanSpeed_v2",
    "nvmlDeviceSetFanControlPolicy",
]


@pytest.mark.parametrize("name", WRITE_STUBS)
def test_write_stub_not_supported(name, device_handles):
    fn = getattr(pynvml, name)
    with pytest.raises(pynvml.NVMLError_NotSupported) as excinfo:
        fn(device_handles[0])
    assert excinfo.value.value == pynvml.NVML_ERROR_NOT_SUPPORTED


# ---------------------------------------------------------------------------
# Alias module + exports
# ---------------------------------------------------------------------------

def test_nvml_alias_module():
    # nvml re-exports the full pynvml surface
    assert nvml_alias.nvmlInit is pynvml.nvmlInit
    assert nvml_alias.NVMLError is pynvml.NVMLError
    assert nvml_alias.NVML_ERROR_NOT_SUPPORTED == pynvml.NVML_ERROR_NOT_SUPPORTED
    assert nvml_alias.__version__ == pynvml.__version__
    assert nvml_alias.nvmlDeviceGetCount is pynvml.nvmlDeviceGetCount


def test_star_import_surface():
    # `from pynvml import *` must carry the public surface
    ns = {}
    exec("from pynvml import *", ns)
    for name in ("nvmlInit", "nvmlShutdown", "nvmlDeviceGetCount",
                 "nvmlDeviceGetHandleByIndex", "nvmlDeviceGetMemoryInfo",
                 "NVMLError", "NVMLError_Uninitialized", "NVML_ERROR_UNKNOWN",
                 "nvmlExceptionClass", "NVMLLibraryMismatchError"):
        assert name in ns, f"missing from star import: {name}"
    # underscore names stay private
    assert not any(n.startswith("_") for n in pynvml.__all__)


def test_all_functions_callable_present():
    # every documented surface function exists and is callable
    fns = [
        "nvmlInit", "nvmlInitWithFlags", "nvmlShutdown",
        "nvmlSystemGetDriverVersion", "nvmlSystemGetCudaDriverVersion",
        "nvmlSystemGetCudaDriverVersion_v2", "nvmlErrorString",
        "nvmlDeviceGetCount", "nvmlDeviceGetHandleByIndex",
        "nvmlDeviceGetHandleByUUID", "nvmlDeviceGetHandleByPciBusId",
        "nvmlDeviceGetName", "nvmlDeviceGetUUID", "nvmlDeviceGetIndex",
        "nvmlDeviceGetBrand", "nvmlDeviceGetSerial",
        "nvmlDeviceGetCudaComputeCapability", "nvmlDeviceGetBoardPartNumber",
        "nvmlDeviceGetPciInfo", "nvmlDeviceGetPciInfo_v3",
        "nvmlDeviceGetPciInfoExt", "nvmlDeviceGetMemoryInfo",
        "nvmlDeviceGetUtilizationRates", "nvmlDeviceGetTemperature",
        "nvmlDeviceGetTemperatureV1", "nvmlDeviceGetClockInfo",
        "nvmlDeviceGetCurrentClocksThrottleReasons",
        "nvmlDeviceGetComputeRunningProcesses",
        "nvmlDeviceGetGraphicsRunningProcesses", "nvmlDeviceGetPowerUsage",
        "nvmlDeviceGetPcieThroughput", "nvmlExceptionClass",
    ] + WRITE_STUBS
    for name in fns:
        assert callable(getattr(pynvml, name)), name
    assert len(fns) == 38  # matrix size guard (see mars/reports/api-coverage.md)
