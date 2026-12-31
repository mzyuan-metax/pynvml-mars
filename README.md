# pynvml-mars

[中文版](README_CN.md)

## 1. Overview

1. **Upstream**: `pynvml` is the Python binding of the NVIDIA Management
   Library (upstream project nvidia-ml-py, distributed via PyPI, BSD-3-Clause).
   It exposes GPU discovery, monitoring, and telemetry APIs that frameworks
   (inference engines, benchmark tools, cluster managers) use for GPU-aware
   operation.
2. **This repository**: an adaptation of the pynvml API contract to the Mars
   HTHPCC platform, backed by the Mars management library **libhtsml** (via
   the pyhtsml binding from the SDK `htsml-devel` package, vendored in this
   repo). Frameworks that depend on NVML for GPU discovery/monitoring/
   telemetry work unchanged on Mars GPUs.
3. **Clean-room adaptation**: only the public API contract (function
   signatures, return structures, error-code tables, constant values) is
   aligned with upstream nvidia-ml-py 13.620.70; no upstream source code is
   copied.

> Upstream: nvidia-ml-py (BSD-3-Clause, API contract reference, distributed
> via PyPI — no upstream source repository).
> Foundation: libhtsml (Mars management library, provided by the driver
> package) + pyhtsml 2.3.4 (vendored at `python/pynvml_mars/_vendor/`).

### Versions

| Branch | Version | Notes |
|---|---|---|
| `main` (default) | nvidia-ml-py 13.620.70 (API contract) | Current version line: device discovery / monitoring / read-only surface adaptation; HTSML→NVML error mapping; `nvml` alias module; pure-Python wheel; carries post-release contract fixes and the latency baseline |
| `13.620.70` | 13.620.70 | Version branch carrying the 13.620.70 baseline (tag `v13.620.70`) |

> The version line and release identifiers (incl. SDK version) live in
> [AGENTS.md](AGENTS.md) and the tags; this section records upstream versions
> only, and no SDK version numbers appear anywhere in this README.

## 2. Features

**Supported** (device discovery / monitoring / read-only surface):

1. Lifecycle: `nvmlInit` / `nvmlInitWithFlags` / `nvmlShutdown` /
   `nvmlSystemGetDriverVersion`
2. Enumeration and handles: `nvmlDeviceGetCount` / `HandleByIndex` /
   `HandleByUUID` / `HandleByPciBusId`
3. Device info: `GetName` / `GetUUID` / `GetIndex` / `GetSerial` / `GetBrand`
   / `GetPciInfo(_v3)` (incl. `busId`/`busIdLegacy`)
4. Monitoring: `GetMemoryInfo` (bytes) / `GetUtilizationRates` /
   `GetTemperature` / `GetClockInfo` (SM/MEM/VIDEO) /
   `GetCurrentClocksThrottleReasons` / `GetComputeRunningProcesses`
   (pid+name+memory bytes) / `GetPowerUsage` (mW)
5. Error contract: `NVMLError` (upstream error-code table + per-code exception
   subclasses) / `nvmlErrorString` / `nvmlExceptionClass`; uninitialized
   state, invalid handles, and unsupported surfaces all raise explicit errors
6. Alias module: `nvml` (full re-export via `from pynvml import *`)

**Unsupported** (no platform counterpart; report
`NVML_ERROR_NOT_SUPPORTED`/`INVALID_ARGUMENT` explicitly):

1. Management write interfaces (fan / persistence mode / application clocks,
   etc.) — the Mars management plane goes through ht-smi and similar tools,
   not this API
2. `nvmlSystemGetCudaDriverVersion(_v2)` — the platform has no CUDA driver
   version concept (consumers should fall back to `nvmlSystemGetDriverVersion`
   or torch)
3. `nvmlDeviceGetCudaComputeCapability` — present in the contract version,
   but the platform has no CUDA compute capability concept (consumers fall
   back to torch)
4. `GetPcieThroughput` / `GetBoardPartNumber` / `GetPciInfoExt` / fan speed —
   libhtsml has no clean corresponding fields

**Known semantic mappings** (calibrated on real hardware; details in
[AGENTS.md](AGENTS.md) §5/§6): `GetUtilizationRates().memory` is always 0 (no
platform counterpart for memory-controller utilization); `GetBrand` is always
`NVML_BRAND_UNKNOWN`; throttle reasons are mapped by semantic approximation
(over-current/over-voltage folded into HwSlowdown).

## 3. Functionality

Core capability: GPU-aware frameworks connect to the Mars GPU management
plane with zero changes.

1. **Device discovery**: enumeration / name / UUID / serial / PCI topology
   (incl. sysfs device-ID cross-check) for device selection in inference
   engines and benchmark tools
2. **Monitoring telemetry**: memory (byte-accurate) / utilization /
   temperature / clocks / throttle reasons / power / per-process memory, for
   dashboards and schedulers
3. **Error contract**: uninitialized / invalid-argument / unsupported surfaces
   all raise `NVMLError` carrying the upstream error code, with per-code
   subclass precise capture (`except NVMLError_Uninitialized`, etc.)

**Test coverage** (itemized listings in
[mars/reports/api-coverage.md](mars/reports/api-coverage.md); test code in
[mars/tests/](mars/tests/)):

| Category | Result | Report |
|---|---|---|
| Function API | 26/38 (68.4%) effective against libhtsml; all 12 unsupported items are platform-absent or intentionally trimmed (reasons itemized); upstream full surface is 433 functions, this adaptation covers the device discovery / monitoring / read-only subset | [api-coverage.md](mars/reports/api-coverage.md) |
| Error contract | 30 error-code values, per-code exception subclasses, 10 HTSML→NVML mapping entries — all checked and pass | mars/tests/test_error_contract.py, test_error_mapping.py |
| Dynamic load | utilization / core clock / power / memory / per-process memory respond consistently under a matmul load — pass | mars/tests/test_load_dynamic.py |

## 4. Prompt

Copy the prompt below to an AI agent (full version and constraints in
[mars/PROMPT.md](mars/PROMPT.md)):

```text
Deploy pynvml-mars on a Mars HTHPCC real machine:
1. Check /opt/htdriver/lib/libhtsml.so is present and GPUs are idle (ht-smi);
2. git clone https://github.com/mzyuan-metax/pynvml-mars.git, then
   MARS_SDK_VERSION=<SDK version> python3 setup.py bdist_wheel to build the
   pure-Python wheel;
3. bash mars/scripts/install_deps.sh <wheelhouse> for offline dependencies,
   pip uninstall -y nvidia-ml-py, then pip install dist/pynvml_mars-*.whl;
4. Run the demo: nvmlInit -> nvmlDeviceGetCount -> per-GPU
   GetName/GetMemoryInfo/GetUUID -> nvmlShutdown;
5. Functional tests: bash mars/tests/run_all.sh (main suite); add --load for
   the dynamic-load suite (GPU1 + flock queueing).
```

## 5. Build

Pure Python — no compilation. Build the wheel:

```bash
MARS_SDK_VERSION=<SDK version> python3 setup.py bdist_wheel
```

Prerequisites: Python >= 3.8; the run host needs the Mars driver
(`/opt/htdriver/lib/libhtsml.so` — present wherever ht-smi works).
Environment details and full commands: [AGENTS.md](AGENTS.md) §4.

## 6. Verification

```bash
bash mars/scripts/install_deps.sh <wheelhouse>   # offline install of build/test deps
bash mars/tests/run_all.sh                       # main suite (error contract / mapping / API contract)
bash mars/tests/run_all.sh --load                # + dynamic-load suite (GPU1 + flock queueing)
```

Conditions: Mars driver present + at least 1 Mars GPU visible; the main suite
only exercises CPU/libhtsml management paths (no GPU compute occupancy) and
auto-skips device tests when libhtsml is missing; the load suite needs torch
and follows shared-machine queueing discipline. Per-item measured data and
methods: [AGENTS.md](AGENTS.md) §6.

## 7. Run (Demo)

```bash
# Install (uninstall a conflicting nvidia-ml-py first)
pip uninstall -y nvidia-ml-py
pip install pynvml_mars-*.whl

# Use
import pynvml
pynvml.nvmlInit()
print(pynvml.nvmlDeviceGetCount())
h = pynvml.nvmlDeviceGetHandleByIndex(0)
print(pynvml.nvmlDeviceGetName(h), pynvml.nvmlDeviceGetMemoryInfo(h).total)
pynvml.nvmlShutdown()
```

More usage (handle round-trips / per-process memory / load monitoring):
`mars/PROMPT.md` and the root probe scripts (`probe_pynvml_mars.py` /
`probe_active_load.py`); contract-call latency baseline:
[mars/PERF.md](mars/PERF.md).

## 8. Requirements

1. **Hardware**: Mars GPU (the management library libhtsml is provided by the
   driver package)
2. **Software floor**: HTHPCC SDK ≥ 3.10.2.6 (pyhtsml 2.3.4 calibrated
   against it; SDK upgrades require syncing the vendored binding and
   re-running the verification gate); Mars driver present
   (`/opt/htdriver/lib/libhtsml.so`)
3. **Python**: >= 3.8

| Dependency | Version | Notes |
|---|---|---|
| pyhtsml | 2.3.4 | vendored at `python/pynvml_mars/_vendor/` (SDK `htsml-devel` binding, shipped with the wheel) |
| libhtsml | 2.x (driver package) | not a pip dependency; provided by the Mars driver |
| pytest | >= 8 | test-only dependency (offline wheelhouse install) |

Runtime dependencies: none (pure Python stdlib). Dependency file:
[mars/requirements.txt](mars/requirements.txt); installer:
[mars/scripts/install_deps.sh](mars/scripts/install_deps.sh) (offline-aware).

## 9. Releases

1. Each version is released as a tag with a prebuilt wheel attachment
   (py3-none-any, includes the vendored pyhtsml); see the
   [Releases](https://github.com/mzyuan-metax/pynvml-mars/releases) page
2. License: this adaptation layer per the repo LICENSE; upstream nvidia-ml-py
   is BSD-3-Clause; the vendored pyhtsml is the official Python binding of the
   Mars management library (distributed in the SDK `htsml-devel` package)

## Disclaimer / 免责声明

本仓库代码基于上游开源项目适配修改，仅供研究测试使用。运行产生的任何系统异常、GPU 硬件损坏、数据丢失等风险，均由使用者自行承担，仓库维护者不承担相关责任。使用即表示同意本声明。联系邮箱：labelnet@foxmail.com。

The code in this repository is adapted from upstream open-source projects for research and testing only. Users shall bear all risks including system exceptions, GPU hardware damage, data loss, etc. The maintainers are not liable for any damages. By using this code, you agree to this disclaimer. Contact: labelnet@foxmail.com.