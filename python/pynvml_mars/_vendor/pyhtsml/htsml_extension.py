"""
Copyright © 2024 Mars Integrated Circuits (Shanghai) Co., Ltd. All Rights Reserved.

This software and associated documentation files (hereinafter collectively referred to as
"Software") is a proprietary commercial software developed by Mars Integrated Circuits
(Shanghai) Co., Ltd. and/or its affiliates (hereinafter collectively referred to as “Mars”).
The information presented in the Software belongs to Mars. Without prior written permission
from Mars, no entity or individual has the right to obtain a copy of the Software to deal in
the Software, including but not limited to use, copy, modify, merge, disclose, publish,
distribute, sublicense, and/or sell copies of the Software or substantial portions of the Software.

The Software is provided for reference only, without warranty of any kind, either express or
implied, including but not limited to the warranty of merchantability, fitness for any purpose
and/or noninfringement. In no case shall Mars be liable for any claim, damage or other liability
arising from, out of or in connection with the Software.

If the Software need to be used in conjunction with any third-party software or open source
software, the rights to the third-party software or open source software still belong to the
copyright owners. For details, please refer to the respective notices or licenses. Please comply
with the provisions of the relevant notices or licenses. If the open source software licenses
additionally require the disposal of rights related to this Software, please contact Mars
immediately and obtain Mars 's written consent.

Mars reserves the right, at its sole discretion, to change, modify, add or remove portions of the
Software, at any time. Mars reserves all the right for the final explanation.
"""

# Python bindings for the HTSML library
from ctypes import *
import sys
import string
from .htsml import convertStrBytes, _searchHtsmlLibrary
from .htsml import _HtsmlBaseStructure as _HtsmlExBaseStructure
from .htsml import htsmlFriendlyObject as htSmlExFriendlyOnject
from .htsml import htsmlStructToFriendlyObject as htSmlExStructToFriendlyObject
from .htsml import htsmlFriendlyObjectToStruct as htSmlExFriendlyObjectToStruct

# C Type mappings
# Enums
_htSmlExEnableState_t = c_uint
HTSMLEX_FEATURE_DISABLED    = 0
HTSMLEX_FEATURE_ENABLED     = 1

_htSmlExTemperatureSensors_t = c_uint
HTSMLEX_TEMPERATURE_GPU   = 0
HTSMLEX_TEMPERATURE_COUNT = 1

_htSmlExPcieUtilCounter_t = c_uint
HTSMLEX_PCIE_UTIL_TX_BYTES = 0
HTSMLEX_PCIE_UTIL_RX_BYTES = 1
HTSMLEX_PCIE_UTIL_COUNT    = 2

_htSmlExTemperatureThresholds_t = c_uint
HTSMLEX_TEMPERATURE_THRESHOLD_SHUTDOWN      = 0
HTSMLEX_TEMPERATURE_THRESHOLD_SLOWDOWN      = 1
HTSMLEX_TEMPERATURE_THRESHOLD_MEM_MAX       = 2
HTSMLEX_TEMPERATURE_THRESHOLD_GPU_MAX       = 3
HTSMLEX_TEMPERATURE_THRESHOLD_ACOUSTIC_MIN  = 4
HTSMLEX_TEMPERATURE_THRESHOLD_ACOUSTIC_CURR = 5
HTSMLEX_TEMPERATURE_THRESHOLD_ACOUSTIC_MAX  = 6
HTSMLEX_TEMPERATURE_THRESHOLD_COUNT         = 7

_htSmlExClockType_t = c_uint
HTSMLEX_CLOCK_GRAPHICS = 0
HTSMLEX_CLOCK_SM       = 1
HTSMLEX_CLOCK_MEM      = 2
HTSMLEX_CLOCK_VIDEO    = 3
HTSMLEX_CLOCK_COUNT    = 4

_htSmlExGpuP2PStatus_t = c_uint
HTSMLEX_P2P_STATUS_OK                         = 0
HTSMLEX_P2P_STATUS_CHIPSET_NOT_SUPPORTED      = 1
HTSMLEX_P2P_STATUS_GPU_NOT_SUPPORTED          = 2
HTSMLEX_P2P_STATUS_IOH_TOPOLOGY_NOT_SUPPORTED = 3
HTSMLEX_P2P_STATUS_DISABLED_BY_REGKEY         = 4
HTSMLEX_P2P_STATUS_NOT_SUPPORTED              = 5
HTSMLEX_P2P_STATUS_UNKNOWN                    = 6

_htSmlExGpuP2PCapsIndex_t = c_uint
HTSMLEX_P2P_CAPS_INDEX_READ    = 0
HTSMLEX_P2P_CAPS_INDEX_WRITE   = 1
HTSMLEX_P2P_CAPS_INDEX_HTLINK  = 2
HTSMLEX_P2P_CAPS_INDEX_ATOMICS = 3
HTSMLEX_P2P_CAPS_INDEX_PROP    = 4
HTSMLEX_P2P_CAPS_INDEX_UNKNOWN = 5

_htSmlExPstates_t = c_uint
HTSMLEX_PSTATE_0       = 0   # Performance state 0 -- Maximum Performance.
HTSMLEX_PSTATE_1       = 1
HTSMLEX_PSTATE_2       = 2
HTSMLEX_PSTATE_3       = 3
HTSMLEX_PSTATE_4       = 4
HTSMLEX_PSTATE_5       = 5
HTSMLEX_PSTATE_6       = 6
HTSMLEX_PSTATE_7       = 7
HTSMLEX_PSTATE_8       = 8
HTSMLEX_PSTATE_9       = 9
HTSMLEX_PSTATE_10      = 10
HTSMLEX_PSTATE_11      = 11
HTSMLEX_PSTATE_12      = 12
HTSMLEX_PSTATE_13      = 13
HTSMLEX_PSTATE_14      = 14
HTSMLEX_PSTATE_15      = 15  # Performance state 15 -- Minimum Performance.
HTSMLEX_PSTATE_UNKNOWN = 32  # Unknown performance state.

_htSmlExGpuTopologyLevel_t = c_uint
HTSMLEX_TOPOLOGY_INTERNAL   = 0
HTSMLEX_TOPOLOGY_SINGLE     = 10
HTSMLEX_TOPOLOGY_MULTIPLE   = 20
HTSMLEX_TOPOLOGY_HOSTBRIDGE = 30
HTSMLEX_TOPOLOGY_NODE       = 40
HTSMLEX_TOPOLOGY_SYSTEM     = 50

_htSmlExMarsLinkDeviceType_t = c_uint
HTSMLEX_MARSLINK_DEVICE_TYPE_GPU     = 0x00
HTSMLEX_MARSLINK_DEVICE_TYPE_NPU     = 0x01
HTSMLEX_MARSLINK_DEVICE_TYPE_SWITCH  = 0x02
HTSMLEX_MARSLINK_DEVICE_TYPE_UNKNOWN = 0xFF

_htSmlExValueType_t = c_uint
HTSMLEX_VALUE_TYPE_DOUBLE             = 0
HTSMLEX_VALUE_TYPE_UNSIGNED_INT       = 1
HTSMLEX_VALUE_TYPE_UNSIGNED_LONG      = 2
HTSMLEX_VALUE_TYPE_UNSIGNED_LONG_LONG = 3
HTSMLEX_VALUE_TYPE_SIGNED_LONG_LONG   = 4
HTSMLEX_VALUE_TYPE_SIGNED_INT         = 5
HTSMLEX_VALUE_TYPE_COUNT              = 6

_htSmlExReturn_t = c_uint
HTSMLEX_SUCCESS                         = 0
HTSMLEX_ERROR_UNINITIALIZED             = 1
HTSMLEX_ERROR_INVALID_ARGUMENT          = 2
HTSMLEX_ERROR_NOT_SUPPORTED             = 3
HTSMLEX_ERROR_NO_PERMISSION             = 4
HTSMLEX_ERROR_ALREADY_INITIALIZED       = 5
HTSMLEX_ERROR_NOT_FOUND                 = 6
HTSMLEX_ERROR_INSUFFICIENT_SIZE         = 7
HTSMLEX_ERROR_INSUFFICIENT_POWER        = 8
HTSMLEX_ERROR_DRIVER_NOT_LOADED         = 9
HTSMLEX_ERROR_TIMEOUT                   = 10
HTSMLEX_ERROR_IRQ_ISSUE                 = 11
HTSMLEX_ERROR_LIBRARY_NOT_FOUND         = 12
HTSMLEX_ERROR_FUNCTION_NOT_FOUND        = 13
HTSMLEX_ERROR_CORRUPTED_INFOROM         = 14
HTSMLEX_ERROR_GPU_IS_LOST               = 15
HTSMLEX_ERROR_RESET_REQUIRED            = 16
HTSMLEX_ERROR_OPERATING_SYSTEM          = 17
HTSMLEX_ERROR_LIB_RM_VERSION_MISMATCH   = 18
HTSMLEX_ERROR_IN_USE                    = 19
HTSMLEX_ERROR_MEMORY                    = 20
HTSMLEX_ERROR_NO_DATA                   = 21
HTSMLEX_ERROR_VGPU_ECC_NOT_SUPPORTED    = 22
HTSMLEX_ERROR_INSUFFICIENT_RESOURCES    = 23
HTSMLEX_ERROR_FREQ_NOT_SUPPORTED        = 24
HTSMLEX_ERROR_ARGUMENT_VERSION_MISMATCH = 25
HTSMLEX_ERROR_DEPRECATED                = 26
HTSMLEX_ERROR_UNKNOWN                   = 999

_htSmlExGpuFabricState_t = c_ubyte

# buffer size
HTSMLEX_DEVICE_UUID_BUFFER_SIZE            = 80  # Guaranteed maximum possible size for device UUID
HTSMLEX_DEVICE_UUID_V2_BUFFER_SIZE         = 96
HTSMLEX_NAME_V2_BUFFER_SIZE                = 96
HTSMLEX_DRIVER_VERSION_BUFFER_SIZE         = 80  # Guaranteed maximum possible size for driver version
HTSMLEX_SYSTEM_HTSMLEX_VERSION_BUFFER_SIZE = 80
HTSMLEX_DBDF_ID_BUFFER_V2_SIZE             = 16  # Guaranteed maximum possible size for BDF ID legacy
HTSMLEX_DBDF_ID_BUFFER_SIZE                = 32  # Guaranteed maximum possible size for BDF ID

HTSMLEX_FI_DEV_MARSLINK_LINK_COUNT = 91  # Field value enums used to query MarsLink number

## Error Checking ##
class HTSMLEXError(Exception):
    _valClassMapping = dict()
    _errcode_to_string = {
        HTSMLEX_ERROR_UNINITIALIZED:           "Uninitialized",
        HTSMLEX_ERROR_INVALID_ARGUMENT:        "Invalid Argument",
        HTSMLEX_ERROR_NOT_SUPPORTED:           "Not Supported",
        HTSMLEX_ERROR_NO_PERMISSION:           "Insufficient Permissions",
        HTSMLEX_ERROR_ALREADY_INITIALIZED:     "Already Initialized",
        HTSMLEX_ERROR_NOT_FOUND:               "Not Found",
        HTSMLEX_ERROR_INSUFFICIENT_SIZE:       "Insufficient Size",
        HTSMLEX_ERROR_INSUFFICIENT_POWER:      "Insufficient External Power",
        HTSMLEX_ERROR_DRIVER_NOT_LOADED:       "Driver Not Loaded",
        HTSMLEX_ERROR_TIMEOUT:                 "Timeout",
        HTSMLEX_ERROR_IRQ_ISSUE:               "Interrupt Request Issue",
        HTSMLEX_ERROR_LIBRARY_NOT_FOUND:       "HTSML Shared Library Not Found",
        HTSMLEX_ERROR_FUNCTION_NOT_FOUND:      "Function Not Found",
        HTSMLEX_ERROR_CORRUPTED_INFOROM:       "Corrupted infoROM",
        HTSMLEX_ERROR_GPU_IS_LOST:             "GPU is lost",
        HTSMLEX_ERROR_RESET_REQUIRED:          "GPU requires restart",
        HTSMLEX_ERROR_OPERATING_SYSTEM:        "The operating system has blocked the request.",
        HTSMLEX_ERROR_LIB_RM_VERSION_MISMATCH: "RM has detected an HTSML/RM version mismatch.",
        HTSMLEX_ERROR_MEMORY:                  "Insufficient Memory",
        HTSMLEX_ERROR_UNKNOWN:                 "Unknown Error",
    }
    def __new__(typ, value):
        if typ == HTSMLEXError:
            typ = HTSMLEXError._valClassMapping.get(value, typ)
        obj = Exception.__new__(typ)
        obj.value = value
        return obj
    def __str__(self):
        try:
            if self.value not in HTSMLEXError._errcode_to_string:
                HTSMLEXError._errcode_to_string[self.value] = str(htSmlExErrorString(self.value))
            return HTSMLEXError._errcode_to_string[self.value]
        except HTSMLEXError:
            return "HTSMLEX Error with code %d" % self.value
    def __eq__(self, other):
        return self.value == other.value

def _generateErrorSubclass():
    # Create execption subclass for each HTSMLEX Error
    def generate_new_func(val):
        def new(typ):
            obj = HTSMLEXError.__new__(typ, val)
            return obj
        return new

    this_module = sys.modules[__name__]
    htsmlErrorsNames = [x for x in dir(this_module) if x.startswith("HTSMLEXError_")]
    for err_name in htsmlErrorsNames:
        class_name = "HTSMLEXError_" + string.capwords(err_name.replace("HTSMLEXError_", ""), "_").replace("_", "")
        err_val = getattr(this_module, err_name)
        new_error_class = type(class_name, (HTSMLEXError,), {"__new__": generate_new_func(err_val)})
        new_error_class.__module__ = __name__
        setattr(this_module, class_name, new_error_class)
        HTSMLEXError._valClassMapping[err_val] = new_error_class
_generateErrorSubclass()

## Device structures
class struct_c_htSmlExDevice_t(Structure):
    pass # opaque handle
c_htSmlExDevice_t = POINTER(struct_c_htSmlExDevice_t)

class c_htSmlExMemory_t(_HtsmlExBaseStructure):
    _fields_ = [
        ("free", c_ulonglong),
        ("total", c_ulonglong),
        ("used", c_ulonglong),
    ]
    _default_format_ = "%d B"

class c_htSmlExPciInfo_t(_HtsmlExBaseStructure):
    _fields_ = [
        ("busIdLegacy", c_char * HTSMLEX_DBDF_ID_BUFFER_V2_SIZE),  # The legacy tuple domain:bus:device.function PCI identifier
        ("domain", c_uint),                                        # The PCI domain on which the device's bus resides, 0 to 0xffffffff
        ("bus", c_uint),                                           # The bus on which the device resides, 0 to 0xff
        ("device", c_uint),                                        # The device's id on the bus, 0 to 31
        ("pciDeviceId", c_uint),                                   # The combined 16-bit device id and 16-bit vendor id
        ("pciSubSystemId", c_uint),                                # The 32-bit Sub System Device ID
        ("busId", c_char * HTSMLEX_DBDF_ID_BUFFER_SIZE),           # The tuple domain:bus:device.function PCI identifier
    ]
    _format_ = {
        "domain"         : "0x%08X",
        "bus"            : "0x%02X",
        "device"         : "0x%02X",
        "pciDeviceId"    : "0x%08X",
        "pciSubSystemId" : "0x%08X",
    }

class c_htSmlExUtilization_t(_HtsmlExBaseStructure):
    _fields_ = [
        ("gpu", c_uint),
        ("memory", c_uint),
    ]

class c_htsmlExProcessInfo_t(_HtsmlExBaseStructure):
    _fields_ = [
        ("computeInstanceId", c_uint),
        ("gpuInstanceId", c_uint),
        ("pid", c_uint),
        ("usedGpuMemory", c_ulonglong),
    ]
    _default_format_ = "%dxxx"

class c_htSmlExExcludedDeviceInfo_t(_HtsmlExBaseStructure):
    _fields_ = [
        ("pciInfo", c_htSmlExPciInfo_t),
        ("uuid", c_char * HTSMLEX_DEVICE_UUID_BUFFER_SIZE),
    ]

class c_htSmlExValue_t(Union):
    _fields_ = [
        ("dVal", c_double),
        ("siVal", c_int),
        ("sllVal", c_longlong),
        ("uiVal", c_uint),
        ("ulVal", c_ulong),
        ("ullVal", c_ulonglong)
    ]

class c_htSmlExFieldValue_t(_HtsmlExBaseStructure):
    _fields_ = [
        ("fieldId", c_uint),
        ("latencyUsec", c_longlong),
        ("htSmlExReturn", _htSmlExReturn_t),
        ("scopeId", c_uint),
        ("timestamp", c_longlong),
        ("value", c_htSmlExValue_t),
        ("valueType", _htSmlExValueType_t),
    ]

class c_htSmlExSample_t(_HtsmlExBaseStructure):
    _fields_ = [
        ("timeStamp", c_ulonglong),
        ("sampleValue", c_htSmlExValue_t)
    ]

class c_htSmlExGpuFabricInfoV_t(_HtsmlExBaseStructure):
    _fields_ = [
        ("cliqueId", c_uint),
        ("clusterUuid", c_char),
        ("healthMask", c_int),
        ("healthASummary", c_char),
        ("state", _htSmlExGpuFabricState_t),
        ("status", _htSmlExReturn_t),
        ("version", c_uint),
    ]

htSmlExClocksThrottleReasonAll                       = 0x00000000000001ff
htSmlExClocksThrottleReasonApplicationsClocksSetting = 0x0000000000000002
htSmlExClocksThrottleReasonDisplayClockSetting       = 0x0000000000000100
htSmlExClocksThrottleReasonGpuIdle                   = 0x0000000000000001
htSmlExClocksThrottleReasonHwPowerBrakeSlowdown      = 0x0000000000000080
htSmlExClocksThrottleReasonHwSlowdown                = 0x0000000000000008
htSmlExClocksThrottleReasonHwThermalSlowdown         = 0x0000000000000040
htSmlExClocksThrottleReasonNone                      = 0x0000000000000000
htSmlExClocksThrottleReasonSwPowerCap                = 0x0000000000000004
htSmlExClocksThrottleReasonSwThermalSlowdown         = 0x0000000000000020
htSmlExClocksThrottleReasonSyncBoost                 = 0x0000000000000010

## Lib loading ##
htSmlExLib = None

def _htsmlExCheckReturn(ret):
    if (ret != HTSMLEX_SUCCESS):
        raise HTSMLEXError(ret)
    return ret

## Function access ##
_htsmlExFunctionPointerCache = dict() # function pointers are cached to prevent unnecessary libLoadLock locking
def _htsmlExGetFunctionPointer(name):
    if name in _htsmlExFunctionPointerCache:
        return _htsmlExFunctionPointerCache[name]

    global htSmlExLib
    if (htSmlExLib == None):
        raise HTSMLEXError(HTSMLEX_ERROR_UNINITIALIZED)
    try:
        _htsmlExFunctionPointerCache[name] = getattr(htSmlExLib, name)
        return _htsmlExFunctionPointerCache[name]
    except AttributeError:
        raise HTSMLEXError(HTSMLEX_ERROR_FUNCTION_NOT_FOUND)

def _loadHtsmlLibrary():
    global htSmlExLib
    if (htSmlExLib != None):
        return

    try:
        if (sys.platform[:3] == "win"):
            _htsmlExCheckReturn(HTSMLEX_ERROR_NOT_SUPPORTED)
        else:
            path_libhtsml = _searchHtsmlLibrary()
            if not path_libhtsml:
                _htsmlExCheckReturn(HTSMLEX_ERROR_LIBRARY_NOT_FOUND)
            else:
                htSmlExLib = CDLL(path_libhtsml)
    except OSError as ose:
        _htsmlExCheckReturn(HTSMLEX_ERROR_LIBRARY_NOT_FOUND)
    if (htSmlExLib == None):
        _htsmlExCheckReturn(HTSMLEX_ERROR_LIBRARY_NOT_FOUND)

## C function wrappers ##
def htSmlExInit():
    _loadHtsmlLibrary()
    fn = _htsmlExGetFunctionPointer("htSmlExInit")
    ret = fn()
    _htsmlExCheckReturn(ret)
    return None

def htSmlExShutdown():
    fn = _htsmlExGetFunctionPointer("htSmlExShutdown")
    ret = fn()
    _htsmlExCheckReturn(ret)
    return None

@convertStrBytes
def htSmlExErrorString(result):
    fn = _htsmlExGetFunctionPointer("htSmlExErrorString")
    fn.restype = c_char_p # otherwise return is an int
    ret = fn(_htSmlExReturn_t(result))
    return ret

## System get functions
@convertStrBytes
def htSmlExSystemGetDriverVersion():
    version = create_string_buffer(HTSMLEX_DRIVER_VERSION_BUFFER_SIZE)
    fn = _htsmlExGetFunctionPointer("htSmlExSystemGetDriverVersion")
    ret = fn(version, c_uint(HTSMLEX_DRIVER_VERSION_BUFFER_SIZE))
    _htsmlExCheckReturn(ret)
    return version.value

@convertStrBytes
def htSmlExSystemGetHTSMLEXVersion():
    version = create_string_buffer(HTSMLEX_SYSTEM_HTSMLEX_VERSION_BUFFER_SIZE)
    fn = _htsmlExGetFunctionPointer("htSmlExSystemGetHtsmlVersion")
    ret = fn(version, c_uint(HTSMLEX_SYSTEM_HTSMLEX_VERSION_BUFFER_SIZE))
    _htsmlExCheckReturn(ret)
    return version.value

## Device get functions
def htSmlExDeviceGetCount():
    device_count = c_uint()
    fn = _htsmlExGetFunctionPointer("htSmlExDeviceGetCount")
    ret = fn(byref(device_count))
    _htsmlExCheckReturn(ret)
    return device_count.value

def htSmlExHpccDeviceGetCount():
    device_count = c_uint()
    fn = _htsmlExGetFunctionPointer("htSmlExHpccDeviceGetCount")
    ret = fn(byref(device_count))
    _htsmlExCheckReturn(ret)
    return device_count.value

def htSmlExDeviceGetHandleByIndex(index):
    device_index = c_uint(index)
    device = c_htSmlExDevice_t()
    fn = _htsmlExGetFunctionPointer("htSmlExGetDeviceHandleByIndex")
    ret = fn(device_index, byref(device))
    _htsmlExCheckReturn(ret)
    return device

@convertStrBytes
def htSmlExDeviceGetHandleByUUID(uuid):
    handle = c_htSmlExDevice_t()
    fn = _htsmlExGetFunctionPointer("htSmlExDeviceGetHandleByUUID")
    ret = fn(uuid, byref(handle))
    _htsmlExCheckReturn(ret)
    return handle

@convertStrBytes
def htSmlExDeviceGetHandleByPciBusId(pci_bus_id):
    busId = c_char_p(pci_bus_id)
    device = c_htSmlExDevice_t()
    fn = _htsmlExGetFunctionPointer("htSmlExGetDeviceHandleByPciBusId")
    ret = fn(busId, byref(device))
    _htsmlExCheckReturn(ret)
    return device

@convertStrBytes
def htSmlExDeviceGetName(handle):
    device_name = create_string_buffer(HTSMLEX_NAME_V2_BUFFER_SIZE)
    fn = _htsmlExGetFunctionPointer("htSmlExDeviceGetName")
    ret = fn(handle, device_name, c_uint(HTSMLEX_NAME_V2_BUFFER_SIZE))
    _htsmlExCheckReturn(ret)
    return device_name.value

@convertStrBytes
def htSmlExDeviceGetUUID(handle):
    uuid = create_string_buffer(HTSMLEX_DEVICE_UUID_V2_BUFFER_SIZE)
    fn = _htsmlExGetFunctionPointer("htSmlExDeviceGetUUID")
    ret = fn(handle, uuid, c_uint(HTSMLEX_DEVICE_UUID_V2_BUFFER_SIZE))
    _htsmlExCheckReturn(ret)
    return uuid.value

def htSmlExDeviceGetPciInfo(handle):
    pci_info = c_htSmlExPciInfo_t()
    fn = _htsmlExGetFunctionPointer("htSmlExDeviceGetPciInfo")
    ret = fn(handle, byref(pci_info))
    _htsmlExCheckReturn(ret)
    return pci_info

def htSmlExDeviceGetMemoryInfo(handle, version=None):
    memory_info = c_htSmlExMemory_t()
    fn = _htsmlExGetFunctionPointer("htSmlExDeviceGetMemoryInfo")
    ret = fn(handle, byref(memory_info))
    _htsmlExCheckReturn(ret)
    return memory_info

def htSmlExDeviceGetFanSpeed(handle):
    fan_speed = c_uint()
    fn = _htsmlExGetFunctionPointer("htSmlExDeviceGetFanSpeed")
    ret = fn(handle, byref(fan_speed))
    _htsmlExCheckReturn(ret)
    return fan_speed.value

def htSmlExDeviceGetFanSpeed_v2(handle, fan):
    fan_speed = c_uint()
    fn = _htsmlExGetFunctionPointer("htSmlExDeviceGetFanSpeed_v2")
    ret = fn(handle, c_uint(fan), byref(fan_speed))
    _htsmlExCheckReturn(ret)
    return fan_speed.value

def htSmlExDeviceGetUtilizationRates(handle):
    util = c_htSmlExUtilization_t()
    fn = _htsmlExGetFunctionPointer("htSmlExDeviceGetUtilization")
    ret = fn(handle, byref(util))
    _htsmlExCheckReturn(ret)
    return util

def htSmlExDeviceGetMinorNumber(handle):
    minor_number = c_uint()
    fn = _htsmlExGetFunctionPointer("htSmlExDeviceGetMinorNumber")
    ret = fn(handle, byref(minor_number))
    _htsmlExCheckReturn(ret)
    return minor_number.value

def htSmlExDeviceGetMarsLinkState(handle, link):
    is_active = _htSmlExEnableState_t()
    fn = _htsmlExGetFunctionPointer("htSmlExDeviceGetMarsLinkState")
    ret = fn(handle, link, byref(is_active))
    _htsmlExCheckReturn(ret)
    return is_active.value

def htSmlExDeviceGetMarsLinkRemotePciInfo(device, link):
    pci_info = c_htSmlExPciInfo_t()
    fn = _htsmlExGetFunctionPointer("htSmlExDeviceGetMarsLinkRemotePciInfo_v2")
    ret = fn(device, link, byref(pci_info))
    _htsmlExCheckReturn(ret)
    return pci_info

def htSmlExDeviceGetTemperature(handle, sensor):
    temp = c_uint()
    fn = _htsmlExGetFunctionPointer("htSmlExDeviceGetTemperature")
    ret = fn(handle, _htSmlExTemperatureSensors_t(sensor), byref(temp))
    _htsmlExCheckReturn(ret)
    return temp.value

def htSmlExDeviceGetCurrPcieLinkWidth(handle):
    width = c_uint()
    fn = _htsmlExGetFunctionPointer("htSmlExDeviceGetCurrPcieLinkWidth")
    ret = fn(handle, byref(width))
    _htsmlExCheckReturn(ret)
    return width.value

def htSmlExDeviceGetComputeRunningProcesses(handle):
    count = c_uint(0)
    fn = _htsmlExGetFunctionPointer("htSmlExDeviceGetComputeRunningProcesses")
    ret = fn(handle, byref(count), (c_htsmlExProcessInfo_t * 1)())

    if ret == HTSMLEX_SUCCESS:
        return []
    elif ret == HTSMLEX_ERROR_INSUFFICIENT_SIZE:
        # oversize the array incase more processes are created
        count.value = count.value * 2 + 5
        processes = (c_htsmlExProcessInfo_t * count.value)()
        ret = fn(handle, byref(count), byref(processes))
        _htsmlExCheckReturn(ret)

        process_array = []
        for i in range(count.value):
            process_array.append(htSmlExStructToFriendlyObject(processes[i]))
        return process_array
    else:
        # error case
        raise HTSMLEXError(ret)

def htSmlExDeviceGetComputeCapability(handle):
    major = c_int()
    minor = c_int()
    fn = _htsmlExGetFunctionPointer("htSmlExDeviceGetComputeCapability")
    ret = fn(handle, byref(major), byref(minor))
    _htsmlExCheckReturn(ret)
    return (major.value, minor.value)

def htSmlExDeviceGetPowerUsage(handle):
    watts = c_uint()
    fn = _htsmlExGetFunctionPointer("htSmlExGetPowerUsage")
    ret = fn(handle, byref(watts))
    _htsmlExCheckReturn(ret)
    return watts.value

def htSmlExDeviceGetPowerManagementLimit(handle):
    limit = c_uint()
    fn = _htsmlExGetFunctionPointer("htSmlExGetPowerManagementLimit")
    ret = fn(handle, byref(limit))
    _htsmlExCheckReturn(ret)
    return limit.value

def htSmlExDeviceGetMaxPcieLinkWidth(handle):
    width = c_uint()
    fn = _htsmlExGetFunctionPointer("htSmlExGetMaxPcieLinkWidth")
    ret = fn(handle, byref(width))
    _htsmlExCheckReturn(ret)
    return width.value

def htSmlExGetPcieThroughput(handle, counter):
    throughput = c_uint()
    fn = _htsmlExGetFunctionPointer("htSmlExGetPcieThroughput")
    ret = fn(handle, _htSmlExPcieUtilCounter_t(counter), byref(throughput))
    _htsmlExCheckReturn(ret)
    return throughput.value

def htSmlExDeviceGetTemperatureThreshold(handle, threshold):
    temp = c_uint()
    fn = _htsmlExGetFunctionPointer("htSmlExDeviceGetTemperatureThreshold")
    ret = fn(handle, _htSmlExTemperatureThresholds_t(threshold), byref(temp))
    _htsmlExCheckReturn(ret)
    return temp.value

def htSmlExDeviceGetClockInfo(handle, clock_type):
    clock = c_uint()
    fn = _htsmlExGetFunctionPointer("htSmlExDeviceGetClockInfo")
    ret = fn(handle, _htSmlExClockType_t(clock_type), byref(clock))
    _htsmlExCheckReturn(ret)
    return clock.value

def htSmlExDeviceGetCurrentClocksThrottleReasons(handle):
    reasons= c_ulonglong()
    fn = _htsmlExGetFunctionPointer("htSmlExDeviceGetCurrentClocksThrottleReasons")
    ret = fn(handle, byref(reasons))
    _htsmlExCheckReturn(ret)
    return reasons.value

def htSmlExDeviceGetSupportedClocksThrottleReasons(handle):
    reasons= c_ulonglong()
    fn = _htsmlExGetFunctionPointer("htSmlExDeviceGetSupportedClocksThrottleReasons")
    ret = fn(handle, byref(reasons))
    _htsmlExCheckReturn(ret)
    return reasons.value

def htSmlExDeviceGetCpuAffinity(handle, cpu_set_size):
    affinity_array = c_ulonglong * cpu_set_size
    affinity = affinity_array()
    fn = _htsmlExGetFunctionPointer("htSmlExDeviceGetCpuAffinity")
    ret = fn(handle, c_uint(cpu_set_size), byref(affinity))
    _htsmlExCheckReturn(ret)
    return affinity

def htSmlExDeviceGetSupportedMemoryClocks(handle):
    count = c_uint(0)
    fn = _htsmlExGetFunctionPointer("htSmlExDeviceGetSupportedMemoryClocks")
    # Get count
    ret = fn(handle, byref(count), (c_uint * 1)())

    if ret == HTSMLEX_SUCCESS:
        return []
    elif ret == HTSMLEX_ERROR_INSUFFICIENT_SIZE:
        clocks = (c_uint * count.value)()
        ret = fn(handle, byref(count), clocks)
        _htsmlExCheckReturn(ret)
        return [clk for clk in clocks]
    else:
        raise HTSMLEXError(ret)

def htSmlExDeviceGetSupportedGraphicsClocks(handle, clock_MHz):
    count = c_uint(0)
    fn = _htsmlExGetFunctionPointer("htSmlExDeviceGetSupportedGraphicsClocks_v2")
    # Get count
    ret = fn(handle, clock_MHz, byref(count), (c_uint * 1)())

    if ret == HTSMLEX_SUCCESS:
        return []
    elif ret == HTSMLEX_ERROR_INSUFFICIENT_SIZE:
        clocks = (c_uint * count.value)()
        ret = fn(handle, clock_MHz, byref(count), clocks)
        _htsmlExCheckReturn(ret)
        return [clk for clk in clocks]
    else:
        raise HTSMLEXError(ret)

def htSmlExDeviceSetApplicationsClocks(handle, mem_clock, graphics_clock):
    fn = _htsmlExGetFunctionPointer("htSmlExDeviceSetApplicationsClocks")
    ret = fn(handle, c_uint(mem_clock), c_uint(graphics_clock))
    _htsmlExCheckReturn(ret)
    return

def htSmlExDeviceResetApplicationsClocks(handle):
    fn = _htsmlExGetFunctionPointer("htSmlExDeviceResetApplicationsClocks")
    ret = fn(handle)
    _htsmlExCheckReturn(ret)
    return

def htSmlExDeviceGetApplicationsClock(handle, clock_type):
    clock = c_uint()
    fn = _htsmlExGetFunctionPointer("htSmlExDeviceGetApplicationsClock")
    ret = fn(handle, _htSmlExClockType_t(clock_type), byref(clock))
    _htsmlExCheckReturn(ret)
    return clock.value

def htSmlExDeviceGetP2PStatus(handle1, handle2, p2p_index):
    status = _htSmlExGpuP2PStatus_t()
    fn = _htsmlExGetFunctionPointer("htSmlExDeviceGetP2PStatus")
    ret = fn(handle1, handle2, _htSmlExGpuP2PCapsIndex_t(p2p_index), byref(status))
    _htsmlExCheckReturn(ret)
    return status.value

def htSmlExDeviceGetPerformanceState(handle):
    state = _htSmlExPstates_t()
    fn = _htsmlExGetFunctionPointer("htSmlExDeviceGetPerformanceState")
    ret = fn(handle, byref(state))
    _htsmlExCheckReturn(ret)
    return state.value

def htSmlExDeviceSetAutoBoostedClocksEnabled(handle, enabled):
    fn = _htsmlExGetFunctionPointer("htSmlExDeviceSetAutoBoostedClocksEnabled")
    ret = fn(handle, _htSmlExEnableState_t(enabled))
    _htsmlExCheckReturn(ret)
    return

def htSmlExDeviceGetAutoBoostedClocksEnabled(handle):
    is_enabled = _htSmlExEnableState_t()
    is_enabled_default = _htSmlExEnableState_t()
    fn = _htsmlExGetFunctionPointer("htSmlExDeviceGetAutoBoostedClocksEnabled")
    ret = fn(handle, byref(is_enabled), byref(is_enabled_default))
    _htsmlExCheckReturn(ret)
    return [is_enabled.value, is_enabled_default.value]

def htSmlExDeviceGetTopologyCommonAncestor(handle1, handle2):
    level = _htSmlExGpuTopologyLevel_t()
    fn = _htsmlExGetFunctionPointer("htSmlExDeviceGetTopologyCommonAncestor")
    ret = fn(handle1, handle2, byref(level))
    _htsmlExCheckReturn(ret)
    return level.value

def htSmlExDeviceGetMarsLinkRemoteDeviceType(handle, link):
    htlk_type = _htSmlExMarsLinkDeviceType_t()
    fn = _htsmlExGetFunctionPointer("htSmlExDeviceGetMarsLinkRemoteDeviceType")
    ret = fn(handle, c_uint(link), byref(htlk_type))
    _htsmlExCheckReturn(ret)
    return htlk_type.value

def htSmlExDeviceGetFieldValues(handle, field_ids):
    values = (c_htSmlExFieldValue_t * len(field_ids))()
    fn = _htsmlExGetFunctionPointer("htSmlExDeviceGetFieldValues")

    for i, field_id in enumerate(field_ids):
        try:
            (values[i].fieldId, values[i].scopeId) = field_id
        except TypeError:
            values[i].fieldId = field_id

    ret = fn(handle, c_int(len(field_ids)), byref(values))
    _htsmlExCheckReturn(ret)
    return values

def htSmlExDeviceGetEnforcedPowerLimit(handle):
    limit = c_uint(0)
    fn = _htsmlExGetFunctionPointer("htSmlExDeviceGetEnforcedPowerLimit")
    ret = fn(handle, byref(limit))
    _htsmlExCheckReturn(ret)
    return limit.value

def htSmlExDeviceSetCpuAffinity(handle):
    fn = _htsmlExGetFunctionPointer("htSmlExDeviceSetCpuAffinity")
    ret = fn(handle)
    _htsmlExCheckReturn(ret)
    return ret

def htSmlExSystemGetHpccDriverVersion():
    version = c_int(0)
    fn = _htsmlExGetFunctionPointer("htSmlExSystemGetHpccDriverVersion")
    ret = fn(byref(version))
    _htsmlExCheckReturn(ret)
    return version.value

def htSmlExDeviceGetGpuFabricInfoV(handle):
    fabric_info = c_htSmlExGpuFabricInfoV_t()
    fn = _htsmlExGetFunctionPointer("htSmlExDeviceGetGpuFabricInfoV")
    ret = fn(handle, byref(fabric_info))
    _htsmlExCheckReturn(ret)
    return fabric_info

def htSmlExDeviceGetBoardPowerLimit(handle):
    limit = c_uint(0)
    fn = _htsmlExGetFunctionPointer("htSmlExDeviceGetBoardPowerLimit")
    ret = fn(handle, byref(limit))
    _htsmlExCheckReturn(ret)
    return limit.value

def htSmlExDeviceSetBoardPowerLimit(handle, limit):
    fn = _htsmlExGetFunctionPointer("htSmlExDeviceSetBoardPowerLimit")
    ret = fn(handle, c_uint(limit))
    _htsmlExCheckReturn(ret)
    return ret

def htSmlExDeviceGetBoardPowerDefaultLimit(handle):
    limit = c_uint(0)
    fn = _htsmlExGetFunctionPointer("htSmlExDeviceGetBoardPowerDefaultLimit")
    ret = fn(handle, byref(limit))
    _htsmlExCheckReturn(ret)
    return limit.value

def htSmlExDeviceGetBoardPowerLimitConstraints(handle):
    min_limit = c_uint(0)
    max_limit = c_uint(0)
    fn = _htsmlExGetFunctionPointer("htSmlExDeviceGetBoardPowerLimitConstraints")
    ret = fn(handle, byref(min_limit), byref(max_limit))
    _htsmlExCheckReturn(ret)
    return [min_limit.value, max_limit.value]
