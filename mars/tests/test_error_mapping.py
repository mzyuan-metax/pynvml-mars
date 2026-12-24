"""HTSML -> NVML error mapping tests (item-by-item table verification).

Verifies every entry of ``backend._HTSML_TO_NVML`` against the expected NVML
code, the translation path (HTSMLError -> BackendError), the throttle-reason
mask table and the NVML->HTSML clock-domain table. Pure Python (the mapping
tables are static); no libhtsml required.

Reproduce: bash mars/tests/run_all.sh
"""

import pytest

import pynvml
from pynvml_mars import backend
from pynvml_mars._vendor.pyhtsml import htsml as _htsml

# ---------------------------------------------------------------------------
# Expected HTSML -> NVML mapping (contract: documented in AGENTS.md §2)
# ---------------------------------------------------------------------------
EXPECTED_MAPPING = {
    _htsml.HTSML_SUCCESS: pynvml.NVML_SUCCESS,
    _htsml.HTSML_ERROR_FAILURE: pynvml.NVML_ERROR_UNKNOWN,
    _htsml.HTSML_ERROR_NO_DEVICE: pynvml.NVML_ERROR_GPU_NOT_FOUND,
    _htsml.HTSML_ERROR_OPERATION_NOT_SUPPORT: pynvml.NVML_ERROR_NOT_SUPPORTED,
    _htsml.HTSML_ERROR_INVALID_DEVICE_ID: pynvml.NVML_ERROR_INVALID_ARGUMENT,
    _htsml.HTSML_ERROR_INVALID_DID_ID: pynvml.NVML_ERROR_INVALID_ARGUMENT,
    _htsml.HTSML_ERROR_PERMISSION_DENIED: pynvml.NVML_ERROR_NO_PERMISSION,
    _htsml.HTSML_ERROR_INVALID_INPUT: pynvml.NVML_ERROR_INVALID_ARGUMENT,
    _htsml.HTSML_ERROR_INSUFFICIENT_SIZE: pynvml.NVML_ERROR_INSUFFICIENT_SIZE,
    _htsml.HTSML_ERROR_LOAD_DLL_FAILURE: pynvml.NVML_ERROR_LIBRARY_NOT_FOUND,
}


@pytest.mark.parametrize(
    "htsml_code,nvml_code",
    sorted(EXPECTED_MAPPING.items(), key=lambda kv: kv[0]),
)
def test_mapping_table_entries(htsml_code, nvml_code):
    assert backend._HTSML_TO_NVML[htsml_code] == nvml_code


def test_mapping_table_complete():
    # table covers exactly the documented entries (no silent extras)
    assert set(backend._HTSML_TO_NVML.keys()) == set(EXPECTED_MAPPING.keys())


def test_map_known_htsml_error():
    exc = _htsml.HTSMLError(_htsml.HTSML_ERROR_NO_DEVICE)
    mapped = backend._map_htsml_error(exc)
    assert isinstance(mapped, backend.BackendError)
    assert mapped.nvml_code == pynvml.NVML_ERROR_GPU_NOT_FOUND


def test_map_unknown_htsml_error_folds_to_unknown():
    # unmapped HTSML codes must not be silently dropped -> NVML_ERROR_UNKNOWN
    exc = _htsml.HTSMLError(246)  # exotic platform code
    mapped = backend._map_htsml_error(exc)
    assert mapped.nvml_code == pynvml.NVML_ERROR_UNKNOWN


def test_call_translates_htsml_error():
    def failing(*_args, **_kwargs):
        raise _htsml.HTSMLError(_htsml.HTSML_ERROR_OPERATION_NOT_SUPPORT)

    with pytest.raises(backend.BackendError) as excinfo:
        backend._call(failing)
    assert excinfo.value.nvml_code == pynvml.NVML_ERROR_NOT_SUPPORTED


def test_call_passes_through_success():
    assert backend._call(lambda x: x * 2, 21) == 42


def test_throttle_mask_table():
    # over-current / over-voltage fold into HwSlowdown; power brake is its
    # own NVML reason (semantic approximation documented in AGENTS.md §5)
    table = backend._HTSML_THROTTLE_TO_NVML_MASK
    assert table[0] == pynvml.nvmlClocksThrottleReasonHwSlowdown
    assert table[1] == pynvml.nvmlClocksThrottleReasonHwSlowdown
    assert table[2] == pynvml.nvmlClocksThrottleReasonHwPowerBrakeSlowdown


def test_nvml_clock_to_htsml_clock_domain():
    # SM->CORE, MEM->MEM, VIDEO->ENCODER (AGENTS.md §5.2)
    assert pynvml._NVML_CLOCK_TO_HTML[pynvml.NVML_CLOCK_SM] == \
        _htsml.HTSML_CLOCK_TYPE_CORE
    assert pynvml._NVML_CLOCK_TO_HTML[pynvml.NVML_CLOCK_MEM] == \
        _htsml.HTSML_CLOCK_TYPE_MEM
    assert pynvml._NVML_CLOCK_TO_HTML[pynvml.NVML_CLOCK_VIDEO] == \
        _htsml.HTSML_CLOCK_TYPE_ENCODER


def test_htsml_temperature_v1_sensor_constants():
    assert backend.HTSML_TEMPERATURE_V1_GPU == _htsml.HTSML_TEMPERATURE_V1_GPU
    assert backend.HTSML_TEMPERATURE_V1_HBM == _htsml.HTSML_TEMPERATURE_V1_HBM


def test_bdf_parsing_and_normalization():
    parsed = backend.parse_bdf("0000:8A:00.0")
    assert parsed["domain"] == 0x0000
    assert parsed["bus"] == 0x8A
    assert parsed["device"] == 0x00
    # normalization is case/zero-padding insensitive
    assert backend._normalize_bdf("0:8a:0.0") == backend._normalize_bdf("0000:8A:00.0")
    # malformed input degrades gracefully (no crash)
    assert backend._normalize_bdf("garbage") == "garbage"
