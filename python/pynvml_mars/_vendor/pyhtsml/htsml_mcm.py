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

from .htsml import *

_htSmlMcmTemperatureSensors_t = c_uint
_htSmlMcmPmbusUnit_t = c_uint
_htSmlMcmVersionUnit_t = c_uint
_htSmlClockIp_t = c_uint
_htSmlClockType_t = c_uint
_htSmlUsageIp_t = c_uint
_htSmlDpmIp_t = c_uint
_htSmlFwIpName_t = c_uint
_htSmlLoglevel_t = c_uint
_htSmlMarsLinkType_t = c_uint
_htSmlClockThrottleType = c_uint

MAX_DIE_NUM = 2     # Guaranteed maximum die count on one device

_htsmlMcmFunctionPointerCache = {}
def _htsmlMcmGetFunctionPointer(name):
    if name in _htsmlMcmFunctionPointerCache:
        return _htsmlMcmFunctionPointerCache[name]

    _htSmlLib = get_htSmlLib()
    if (_htSmlLib == None):
        raise HTSMLError(HTSML_ERROR_FAILURE)

    _htsmlMcmFunctionPointerCache[name] = getattr(_htSmlLib, name)
    return _htsmlMcmFunctionPointerCache[name]

def _htsmlMcmCheckReturn(ret):
    if (ret != HTSML_SUCCESS):
        raise HTSMLError(ret)
    return ret

def htSmlGetDeviceDieCount(device_id):
    die_count = c_uint()
    fn = _htsmlMcmGetFunctionPointer("htSmlGetDeviceDieCount")
    ret = fn(c_uint(device_id), byref(die_count))
    _htsmlMcmCheckReturn(ret)
    return die_count.value

def htSmlGetDieMemoryInfo(device_id, die_id):
    memory_info = c_htsmlMemoryInfo_t()
    fn = _htsmlMcmGetFunctionPointer("htSmlGetDieMemoryInfo")
    ret = fn(c_uint(device_id), c_uint(die_id), byref(memory_info))
    _htsmlMcmCheckReturn(ret)
    return memory_info

def htSmlGetDieTemperatureInfo(device_id, die_id, temperature_type):
    temperature = c_int()
    fn = _htsmlMcmGetFunctionPointer("htSmlGetDieTemperatureInfo")
    ret = fn(
        c_uint(device_id),
        c_uint(die_id),
        _htSmlMcmTemperatureSensors_t(temperature_type),
        byref(temperature)
    )
    _htsmlMcmCheckReturn(ret)
    return temperature.value

def htSmlGetDiePmbusInfo(device_id, die_id, pmbus_unit):
    pmbus_info = c_htSmlPmbusInfo_t()
    fn = _htsmlMcmGetFunctionPointer("htSmlGetDiePmbusInfo")
    ret = fn(c_uint(device_id), c_uint(die_id), _htSmlMcmPmbusUnit_t(pmbus_unit), byref(pmbus_info))
    _htsmlMcmCheckReturn(ret)
    return pmbus_info

@convertStrBytes
def htSmlGetDeviceDieVersion(device_id, dieId, version_unit):
    version = create_string_buffer(HTSML_VERSION_INFO_SIZE)
    fn = _htsmlMcmGetFunctionPointer("htSmlGetDeviceDieVersion")
    ret = fn(c_uint(device_id), c_uint(dieId), _htSmlMcmVersionUnit_t(version_unit),
             byref(version), byref(c_uint(HTSML_VERSION_INFO_SIZE)))
    _htsmlMcmCheckReturn(ret)
    return version.value

def htSmlGetDieClocks(device_id, die_id, clock_ip):
    fn = _htsmlMcmGetFunctionPointer("htSmlGetDieClocks")
    size = c_uint(1)
    clocks = (c_uint * 1)()
    ret = fn(c_uint(device_id), c_uint(die_id), _htSmlClockIp_t(clock_ip), byref(size), byref(clocks))

    if ret == HTSML_SUCCESS:
        return [clock for clock in clocks]

    elif ret == HTSML_ERROR_INSUFFICIENT_SIZE:
        clocks = (c_uint * size.value)()
        ret = fn(c_uint(device_id), c_uint(die_id), _htSmlClockIp_t(clock_ip), byref(size), byref(clocks))
        _htsmlMcmCheckReturn(ret)
        return [clock for clock in clocks]

    else:
        raise HTSMLError(ret)

def htSmlGetDieClockInfo(device_id, die_id, clock_type):
    fn = _htsmlMcmGetFunctionPointer("htSmlGetDieClockInfo")
    clock = c_uint()
    ret = fn(c_uint(device_id), c_uint(die_id), _htSmlClockType_t(clock_type), byref(clock))
    _htsmlMcmCheckReturn(ret)
    return clock.value

def htSmlGetDieChipSerial(device_id, die_id):
    serial = create_string_buffer(HTSML_CHIP_SERIAL_SIZE)
    fn = _htsmlMcmGetFunctionPointer("htSmlGetDieChipSerial")
    ret = fn(c_uint(device_id), c_uint(die_id), byref(serial), byref(c_uint(HTSML_CHIP_SERIAL_SIZE)))
    _htsmlMcmCheckReturn(ret)
    return serial.value

def htSmlGetDieCuUsageToggle(device_id, die_id):
    toggle = c_uint()
    fn = _htsmlMcmGetFunctionPointer("htSmlGetDieCuUsageToggle")
    ret = fn(c_uint(device_id), c_uint(die_id), byref(toggle))
    _htsmlMcmCheckReturn(ret)
    return toggle.value

def htSmlGetCurrentDieDpmIpPerfLevel(device_id, die_id, dpm_ip):
    level = c_uint()
    fn = _htsmlMcmGetFunctionPointer("htSmlGetCurrentDieDpmIpPerfLevel")
    ret = fn(c_uint(device_id), c_uint(die_id), _htSmlDpmIp_t(dpm_ip), byref(level))
    _htsmlMcmCheckReturn(ret)
    return level.value

def htSmlGetDieIpUsage(device_id, die_id, usage_ip):
    usage = c_int()
    fn = _htsmlMcmGetFunctionPointer("htSmlGetDieIpUsage")
    ret = fn(c_uint(device_id), c_uint(die_id), _htSmlUsageIp_t(usage_ip), byref(usage))
    _htsmlMcmCheckReturn(ret)
    return usage.value

def htSmlGetDieDpmIpMaxPerfLevel(device_id, die_id, dpm_ip):
    fn = _htsmlMcmGetFunctionPointer("htSmlGetDieDpmIpMaxPerfLevel")
    level = c_uint(0)
    ret = fn(c_uint(device_id), c_uint(die_id), _htSmlDpmIp_t(dpm_ip), byref(level))
    _htsmlMcmCheckReturn(ret)
    return level.value

def htSmlGetDieHTcoreCuUsage(device_id, die_id):
    fn = _htsmlMcmGetFunctionPointer("htSmlGetDieHTcoreCuUsage")
    size = c_uint(0)
    dpu_num = c_uint(0)
    ret = fn(c_uint(device_id), c_uint(die_id), (c_uint * 0)(), byref(size), byref(dpu_num))

    if ret == HTSML_ERROR_INSUFFICIENT_SIZE:
        usage_array = (c_uint * size.value)()
        ret = fn(c_uint(device_id), c_uint(die_id), byref(usage_array), byref(size), byref(dpu_num))
        _htsmlMcmCheckReturn(ret)
        idx_num = (size.value + dpu_num.value - 1) // dpu_num.value
        return [usage_array[i:i+idx_num] for i in range(0, size.value, idx_num)]
    else:
        raise HTSMLError(ret)

def htSmlGetDieCodecStatus(device_id, die_id):
    status = c_htSmlCodecStatus_t()
    fn = _htsmlMcmGetFunctionPointer("htSmlGetDieCodecStatus")
    ret = fn(c_uint(device_id), c_uint(die_id), byref(status))
    _htsmlMcmCheckReturn(ret)
    return status

def htSmlGetDieEepromInfo(device_id, die_id):
    eeprom_info = c_htSmlEepromInfo_t()
    fn = _htsmlMcmGetFunctionPointer("htSmlGetDieEepromInfo")
    ret = fn(c_uint(device_id), c_uint(die_id), byref(eeprom_info))
    _htsmlMcmCheckReturn(ret)
    return eeprom_info

def htSmlGetDieEccState(device_id, die_id):
    state = c_uint()
    fn = _htsmlMcmGetFunctionPointer("htSmlGetDieEccState")
    ret = fn(c_uint(device_id), c_uint(die_id), byref(state))
    _htsmlMcmCheckReturn(ret)
    return state.value

def htSmlGetDiePowerStateInfo(device_id, die_id, dpm_ip):
    fn = _htsmlMcmGetFunctionPointer("htSmlGetDiePowerStateInfo")
    size = c_uint(0)
    ret = fn(c_uint(device_id), c_uint(die_id), _htSmlDpmIp_t(dpm_ip), (c_int * 0)(), byref(size))

    if ret == HTSML_ERROR_INSUFFICIENT_SIZE:
        power_states = (c_int * size.value)()
        ret = fn(c_uint(device_id), c_uint(die_id), _htSmlDpmIp_t(dpm_ip), byref(power_states), byref(size))
        _htsmlMcmCheckReturn(ret)
        return [state for state in power_states]
    else:
        raise HTSMLError(ret)

def htSmlGetDieHbmBandWidth(device_id, die_id):
    bw = c_htSmlHbmBandWidth_t()
    fn = _htsmlMcmGetFunctionPointer("htSmlGetDieHbmBandWidth")
    ret = fn(c_uint(device_id), c_uint(die_id), byref(bw))
    _htsmlMcmCheckReturn(ret)
    return bw

@convertStrBytes
def htSmlGetDiePptableVersion(device_id, die_id):
    version = create_string_buffer(HTSML_VERSION_INFO_SIZE)
    fn = _htsmlMcmGetFunctionPointer("htSmlGetDiePptableVersion")
    ret = fn(c_uint(device_id), c_uint(die_id), c_uint(5), byref(version))
    _htsmlMcmCheckReturn(ret)
    return version.value

def htSmlGetDieRasStatusData(device_id, dieId):
    data = c_htSmlRasStatusData_t()
    fn = _htsmlMcmGetFunctionPointer("htSmlGetDieRasStatusData")
    ret = fn(c_uint(device_id), c_uint(dieId), byref(data))
    _htsmlMcmCheckReturn(ret)
    return data

def htSmlGetDieRasErrorData(device_id, dieId):
    data = c_htSmlRasErrorData_t()
    fn = _htsmlMcmGetFunctionPointer("htSmlGetDieRasErrorData")
    ret = fn(c_uint(device_id), c_uint(dieId), byref(data))
    _htsmlMcmCheckReturn(ret)
    return data

def htSmlGetDieMarsLinkRemoteInfo(device_id, die_id, link_id):
    link_remote_info = c_htSmlMcmMarsLinkRemoteInfo_t()
    fn = _htsmlMcmGetFunctionPointer("htSmlGetDieMarsLinkRemoteInfo")
    ret = fn(c_uint(device_id), c_uint(die_id), c_uint(link_id), byref(link_remote_info))
    _htsmlMcmCheckReturn(ret)
    return link_remote_info

def htSmlGetDieUnavailableReason(device_id, die_id):
    fn = _htsmlMcmGetFunctionPointer("htSmlGetDieUnavailableReason")
    reason = c_htSmlDeviceUnavailableReasonInfo_t()
    ret = fn(c_uint(device_id), c_uint(die_id), byref(reason))
    _htsmlMcmCheckReturn(ret)
    return reason

def htSmlGetDieTotalEccErrors(device_id, die_id):
    fn = _htsmlMcmGetFunctionPointer("htSmlGetDieTotalEccErrors")
    eccCounts = c_htSmlEccErrorCount_t(0)
    ret = fn(c_uint(device_id), c_uint(die_id), byref(eccCounts))
    _htsmlMcmCheckReturn(ret)
    return htsmlStructToFriendlyObject(eccCounts)

def htSmlGetDieClocksThrottleDuration(device_id, die_id, throttle_type):
    duration = c_ulong()
    fn = _htsmlMcmGetFunctionPointer("htSmlGetDieClocksThrottleDuration")
    ret = fn(c_uint(device_id), c_uint(die_id), _htSmlClockThrottleType(throttle_type), byref(duration))
    _htsmlMcmCheckReturn(ret)
    return duration.value
