"""NVML error-contract tests (nvidia-ml-py 13.620.70 contract surface).

Pure-Python contract checks: error code values, NVMLError semantics, the
per-code exception subclass hierarchy (NVMLError_<CamelName>),
nvmlExceptionClass(), nvmlErrorString(), and the uninitialized-call
contract. Runs without libhtsml (the uninitialized contract is enforced
before any library call).

Reproduce: bash mars/tests/run_all.sh
"""

import pytest

import pynvml
from pynvml_mars import backend

# ---------------------------------------------------------------------------
# Contract error-code table (values identical to nvidia-ml-py 13.620.70)
# ---------------------------------------------------------------------------
EXPECTED_ERROR_CODES = {
    "NVML_SUCCESS": 0,
    "NVML_ERROR_UNINITIALIZED": 1,
    "NVML_ERROR_INVALID_ARGUMENT": 2,
    "NVML_ERROR_NOT_SUPPORTED": 3,
    "NVML_ERROR_NO_PERMISSION": 4,
    "NVML_ERROR_ALREADY_INITIALIZED": 5,
    "NVML_ERROR_NOT_FOUND": 6,
    "NVML_ERROR_INSUFFICIENT_SIZE": 7,
    "NVML_ERROR_INSUFFICIENT_POWER": 8,
    "NVML_ERROR_DRIVER_NOT_LOADED": 9,
    "NVML_ERROR_TIMEOUT": 10,
    "NVML_ERROR_IRQ_ISSUE": 11,
    "NVML_ERROR_LIBRARY_NOT_FOUND": 12,
    "NVML_ERROR_FUNCTION_NOT_FOUND": 13,
    "NVML_ERROR_CORRUPTED_INFOROM": 14,
    "NVML_ERROR_GPU_IS_LOST": 15,
    "NVML_ERROR_RESET_REQUIRED": 16,
    "NVML_ERROR_OPERATING_SYSTEM": 17,
    "NVML_ERROR_LIB_RM_VERSION_MISMATCH": 18,
    "NVML_ERROR_IN_USE": 19,
    "NVML_ERROR_MEMORY": 20,
    "NVML_ERROR_NO_DATA": 21,
    "NVML_ERROR_VGPU_ECC_NOT_SUPPORTED": 22,
    "NVML_ERROR_INSUFFICIENT_RESOURCES": 23,
    "NVML_ERROR_FREQ_NOT_SUPPORTED": 24,
    "NVML_ERROR_ARGUMENT_VERSION_MISMATCH": 25,
    "NVML_ERROR_DEPRECATED": 26,
    "NVML_ERROR_NOT_READY": 27,
    "NVML_ERROR_GPU_NOT_FOUND": 28,
    "NVML_ERROR_INVALID_STATE": 29,
    "NVML_ERROR_UNKNOWN": 999,
}


@pytest.mark.parametrize("name,value", sorted(EXPECTED_ERROR_CODES.items()))
def test_error_code_values(name, value):
    assert getattr(pynvml, name) == value
    # backend mirrors the same contract table
    assert getattr(backend, name) == value


def test_error_string_table():
    # SUCCESS is not part of the error-string table (contract behavior)
    assert 0 not in pynvml.NVMLError._errcode_to_string
    assert pynvml.nvmlErrorString(0) == "NVML error 0"
    assert pynvml.nvmlErrorString(1) == "Uninitialized"
    assert pynvml.nvmlErrorString(2) == "Invalid Argument"
    assert pynvml.nvmlErrorString(3) == "Not Supported"
    assert pynvml.nvmlErrorString(12) == "NVML Shared Library Not Found"
    assert pynvml.nvmlErrorString(28) == "GPU not found"
    # unknown code falls back to the generic form
    assert pynvml.nvmlErrorString(12345) == "NVML error 12345"


def test_nvmerror_value_and_str():
    err = pynvml.NVMLError(pynvml.NVML_ERROR_INVALID_ARGUMENT)
    assert err.value == pynvml.NVML_ERROR_INVALID_ARGUMENT
    assert str(err) == "Invalid Argument"
    # unknown code str fallback
    assert str(pynvml.NVMLError(12345)) == "NVML error 12345"


def test_nvmerror_value_equality():
    assert pynvml.NVMLError(3) == pynvml.NVMLError(3)
    assert not (pynvml.NVMLError(3) == pynvml.NVMLError(4))


def test_error_subclass_hierarchy():
    # every NVML_ERROR_* constant has a dedicated subclass
    for name in EXPECTED_ERROR_CODES:
        if name == "NVML_SUCCESS":
            continue
        camel = "".join(p.capitalize() for p in name[len("NVML_ERROR_"):].lower().split("_"))
        cls_name = "NVMLError_" + camel
        cls = getattr(pynvml, cls_name)
        assert issubclass(cls, pynvml.NVMLError)
        # base-class construction with the code instantiates the subclass
        err = pynvml.NVMLError(getattr(pynvml, name))
        assert type(err) is cls
        # subclass instances always carry their own code
        assert cls(0).value == getattr(pynvml, name)
        assert pynvml.NVMLError._valClassMapping[getattr(pynvml, name)] is cls


def test_exception_class_spot_checks():
    assert pynvml.nvmlExceptionClass(1) is pynvml.NVMLError_Uninitialized
    assert pynvml.nvmlExceptionClass(2) is pynvml.NVMLError_InvalidArgument
    assert pynvml.nvmlExceptionClass(3) is pynvml.NVMLError_NotSupported
    assert pynvml.nvmlExceptionClass(12) is pynvml.NVMLError_LibraryNotFound
    assert pynvml.nvmlExceptionClass(28) is pynvml.NVMLError_GpuNotFound
    assert pynvml.nvmlExceptionClass(999) is pynvml.NVMLError_Unknown
    with pytest.raises(ValueError):
        pynvml.nvmlExceptionClass(12345)


def test_precise_except_catches_base_raise(uninit_state):
    # contract pattern from the upstream README: except NVMLError_<Name>
    with pytest.raises(pynvml.NVMLError_Uninitialized):
        pynvml.nvmlDeviceGetCount()


def test_uninitialized_contract(uninit_state):
    # every backend-backed call fails with NVML_ERROR_UNINITIALIZED (1)
    for fn, args in [
        (pynvml.nvmlDeviceGetCount, ()),
        (pynvml.nvmlSystemGetDriverVersion, ()),
        (pynvml.nvmlDeviceGetHandleByIndex, (0,)),
    ]:
        with pytest.raises(pynvml.NVMLError) as excinfo:
            fn(*args)
        assert excinfo.value.value == pynvml.NVML_ERROR_UNINITIALIZED
        assert str(excinfo.value) == "Uninitialized"


def test_library_mismatch_error_class():
    assert issubclass(pynvml.NVMLLibraryMismatchError, Exception)


def test_module_metadata():
    assert pynvml.__version__ == "13.620.70"
    assert pynvml.__pynvml_mars_backend_version__ == "pyhtsml-2.3.4"
