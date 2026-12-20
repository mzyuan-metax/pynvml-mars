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

from ctypes import *
from functools import wraps
import sys
import os
import string


is_py3 = (sys.version_info[0] == 3)


## enums ##
_htSmlDeviceBrand_t = c_uint
HTSML_BRAND_UNKNOWN = 0
HTSML_BRAND_N       = 1
HTSML_BRAND_C       = 2
HTSML_BRAND_G       = 3

_htSmlDeviceVirtualizationMode_t = c_uint
HTSML_VIRTUALIZATION_MODE_NONE = 0  # Represents bare metal
HTSML_VIRTUALIZATION_MODE_PF   = 1  # Physical function after virtualization
HTSML_VIRTUALIZATION_MODE_VF   = 2  # Virtualized device

_htSmlVersionUnit_t = c_uint
HTSML_VERSION_BIOS   = 0
HTSML_VERSION_DRIVER = 1
HTSML_VERSION_SMP0   = 2
HTSML_VERSION_SMP1   = 3
HTSML_VERSION_CCX0   = 4
HTSML_VERSION_CCX1   = 5
HTSML_VERSION_CCX2   = 6
HTSML_VERSION_CCX3   = 7  # Only valid for N-class device

_htSmlPmbusUnit_t = c_uint
HTSML_PMBUS_SOC  = 0
HTSML_PMBUS_CORE = 1
HTSML_PMBUS_HBM  = 2
HTSML_PMBUS_PCIE = 3
HTSML_PMBUS_HBM2  = 4

_htSmlTemperatureSensors_t = c_uint
HTSML_TEMPERATURE_HOTSPOT           = 0   # Chip max temperature
HTSML_TEMPERATURE_HOTLIMIT          = 1   # Chip temperature limit
HTSML_TEMPERATURE_SOC               = 2   # Power DrMOS soc
HTSML_TEMPERATURE_CORE              = 3   # Power DrMOS core
HTSML_TEMPERATURE_CCX_DNOC          = 4   # Deprecated. Do not use
HTSML_TEMPERATURE_CSC_FUSE          = 5   # Deprecated. Do not use
HTSML_TEMPERATURE_CCX_DLA_VPUE1_ATH = 6   # Deprecated. Do not use
HTSML_TEMPERATURE_VPUE1             = 7   # Deprecated. Do not use
HTSML_TEMPERATURE_VPUE0             = 8   # Deprecated. Do not use
HTSML_TEMPERATURE_ATUL2             = 9   # Deprecated. Do not use
HTSML_TEMPERATURE_DLA1              = 10  # Chip, Valid for N-class device
HTSML_TEMPERATURE_DLA0              = 11  # Chip, Valid for N-class device
HTSML_TEMPERATURE_EMC0              = 12  # Air inlet, Valid for C-class device
HTSML_TEMPERATURE_EMC1              = 13  # Tdiode, Valid for C-class device
HTSML_TEMPERATURE_SGM               = 14  # Air outlet, Valid for C-class device

_htSmlTemperatureSensors_v1_t = c_uint
HTSML_TEMPERATURE_V1_GPU            = 0
HTSML_TEMPERATURE_V1_DRMOS_SOC      = 1
HTSML_TEMPERATURE_V1_DRMOS_CORE     = 2
HTSML_TEMPERATURE_V1_BOARD_EDGE1    = 3
HTSML_TEMPERATURE_V1_BOARD_EDGE2    = 4
HTSML_TEMPERATURE_V1_HBM            = 5
HTSML_TEMPERATURE_V1_COUNT          = 6

_htSmlRasIp_t = c_uint
HTSML_RAS_MC     = 0
HTSML_RAS_PCIE   = 1
HTSML_RAS_FUSE   = 2
HTSML_RAS_G2D    = 3
HTSML_RAS_INT    = 4
HTSML_RAS_HAG    = 5
HTSML_RAS_MARSLK = 6
HTSML_RAS_SMP0   = 7
HTSML_RAS_SMP1   = 8
HTSML_RAS_CCX0   = 9
HTSML_RAS_CCX1   = 10
HTSML_RAS_CCX2   = 11
HTSML_RAS_CCX3   = 12
HTSML_RAS_DLA0   = 13
HTSML_RAS_DLA1   = 14
HTSML_RAS_VPUE0  = 15
HTSML_RAS_VPUE1  = 16
HTSML_RAS_VPUD0  = 17
HTSML_RAS_VPUD1  = 18
HTSML_RAS_VPUD2  = 19
HTSML_RAS_VPUD3  = 20
HTSML_RAS_VPUD4  = 21
HTSML_RAS_VPUD5  = 22
HTSML_RAS_VPUD6  = 23
HTSML_RAS_VPUD7  = 24
HTSML_RAS_DMA0   = 25
HTSML_RAS_DMA2   = 26
HTSML_RAS_DMA2   = 27
HTSML_RAS_DMA3   = 28
HTSML_RAS_DMA4   = 29
HTSML_RAS_HCCTL0 = 30
HTSML_RAS_HCCTL1 = 31
HTSML_RAS_HCCTL2 = 32
HTSML_RAS_HCCTL3 = 33
HTSML_RAS_DHUB1  = 34
HTSML_RAS_DHUB2  = 35
HTSML_RAS_DHUB3  = 36
HTSML_RAS_DHUB4  = 37
HTSML_RAS_DHUB5  = 38
HTSML_RAS_DHUB6  = 39
HTSML_RAS_DHUB7  = 40
HTSML_RAS_ATH    = 41
HTSML_RAS_ATUL20 = 42
HTSML_RAS_ATUL21 = 43
HTSML_RAS_XSC    = 44
HTSML_RAS_CE     = 45

_htSmlRasIp_v2_t = c_uint
HTSML_Ras_htlk = 0
HTSML_Ras_vpue = 1
HTSML_Ras_vpud = 2
HTSML_Ras_hc_v2 = 3
HTSML_Ras_pcie_v2 = 4
HTSML_Ras_eth_v2 = 5
HTSML_Ras_unknown = 100

_htSmlDpmIp_t = c_uint
HTSML_DPM_DLA       = 0   # Valid for N-class device
HTSML_DPM_HTCORE     = 1   # Valid for C-class device
HTSML_DPM_MC        = 2
HTSML_DPM_SOC       = 3
HTSML_DPM_DNOC      = 4
HTSML_DPM_VPUE      = 5
HTSML_DPM_VPUD      = 6
HTSML_DPM_HBM       = 7
HTSML_DPM_G2D       = 8   # Valid for N-class device
HTSML_DPM_HBM_POWER = 9
HTSML_DPM_CCX       = 10
HTSML_DPM_IP_GROUP  = 11  # Valid for N-class device, group of soc, dnoc, vpue, vpud, ccx, g2d
HTSML_DPM_DMA       = 12
HTSML_DPM_CSC       = 13
HTSML_DPM_ETH       = 14
HTSML_DPM_RESERVED  = 15

_htSmlPciPowerState_t = c_uint
HTSML_POWER_PCI_STATE_D0     = 0
HTSML_POWER_PCI_STATE_D3HOT  = 1
HTSML_POWER_PCI_STATE_D3COLD = 2

_htSmlClockIp_t = c_uint
HTSML_CLOCK_CSC   = 0
HTSML_CLOCK_DLA   = 1   # Valid for N-class device
HTSML_CLOCK_MC    = 2   # Valid for N-class device
HTSML_CLOCK_MC0   = 3   # Valid for C-class device
HTSML_CLOCK_MC1   = 4   # Valid for C-class device
HTSML_CLOCK_VPUE  = 5
HTSML_CLOCK_VPUD  = 6
HTSML_CLOCK_SOC   = 7
HTSML_CLOCK_DNOC  = 8
HTSML_CLOCK_G2D   = 9   # Valid for N-class device
HTSML_CLOCK_CCX   = 10
HTSML_CLOCK_HTCORE = 11  # Valid for C-class device

_htSmlClockType_t = c_uint
HTSML_CLOCK_TYPE_GRAPHICS = 0
HTSML_CLOCK_TYPE_CORE     = 1
HTSML_CLOCK_TYPE_MEM      = 2
HTSML_CLOCK_TYPE_ENCODER  = 3
HTSML_CLOCK_TYPE_DECODER  = 4

_htSmlMarsLinkType_t = c_uint
HTSML_MARSLINK_INPUT  = 0
HTSML_MARSLINK_TARGET = 1

_htSmlGpuTopologyLevel_t = c_uint
HTSML_TOPOLOGY_INTERNAL   = 0
HTSML_TOPOLOGY_SINGLE     = 1  # All devices that only need traverse a single PCIe switch
HTSML_TOPOLOGY_MULTIPLE   = 2  # All devices that need not traverse a host bridge
HTSML_TOPOLOGY_HOSTBRIDGE = 3  # All devices that are connected to the same host bridge
HTSML_TOPOLOGY_NODE       = 4  # All devices that are connected to the same NUMA node but possibly multiple host bridges
HTSML_TOPOLOGY_MARSLINK  = 5  # All devices that are connected to the same MarsLink
HTSML_TOPOLOGY_SYSTEM     = 6  # All devices in the system
HTSML_TOPOLOGY_UNDEFINED  = 7

_htSmlUsageIp_t = c_uint
HTSML_USAGE_DLA   = 0
HTSML_USAGE_VPUE  = 1
HTSML_USAGE_VPUD  = 2
HTSML_USAGE_G2D   = 3
HTSML_USAGE_HTCORE = 4
HTSML_USAGE_MMA   = 5
HTSML_USAGE_HBM   = 6

_htSmlFwIpName_t = c_uint
HTSML_FW_IPNAME_SMP0 = 0
HTSML_FW_IPNAME_SMP1 = 1
HTSML_FW_IPNAME_CCX0 = 2
HTSML_FW_IPNAME_CCX1 = 3
HTSML_FW_IPNAME_CCX2 = 4
HTSML_FW_IPNAME_CCX3 = 5
HTSML_FW_IPNAME_ALL  = 6

_htSmlLoglevel_t = c_uint
HTSML_LOGLEVEL_NONE    = 0
HTSML_LOGLEVEL_FATAL   = 1
HTSML_LOGLEVEL_ERROR   = 2
HTSML_LOGLEVEL_WARN    = 3
HTSML_LOGLEVEL_INFO    = 4
HTSML_LOGLEVEL_DEBUG   = 5
HTSML_LOGLEVEL_VERBOSE = 6
HTSML_LOGLEVEL_UNKNOWN = 7

_htSmlPciGen_t = c_uint
HTSML_PCI_GEN_1 = 1
HTSML_PCI_GEN_2 = 2
HTSML_PCI_GEN_3 = 3
HTSML_PCI_GEN_4 = 4
HTSML_PCI_GEN_5 = 5

_htsmlReturn_t = c_uint
HTSML_SUCCESS                           = 0
HTSML_ERROR_FAILURE                     = 1
HTSML_ERROR_NO_DEVICE                   = 2
HTSML_ERROR_OPERATION_NOT_SUPPORT       = 3
HTSML_ERROR_SYSFS_ERROR                 = 4
HTSML_ERROR_SYSFS_WRITE_ERROR           = 5
HTSML_ERROR_INVALID_DEVICE_ID           = 6
HTSML_ERROR_INVALID_DID_ID              = 7
HTSML_ERROR_PERMISSION_DENIED           = 8
HTSML_ERROR_INVALID_INPUT               = 9
HTSML_ERROR_INSUFFICIENT_SIZE           = 10
HTSML_ERROR_RESERVED3                   = 11
HTSML_ERROR_IO_CONTROL_FAILURE          = 12
HTSML_ERROR_MMAP_FAILURE                = 13
HTSML_ERROR_UN_MMAP_FAILURE             = 14
HTSML_ERROR_INVALID_INPUT_FOR_MMAP      = 15
HTSML_ERROR_RESERVED1                   = 16
HTSML_ERROR_RESERVED2                   = 17
HTSML_ERROR_TARGET_VF_NOT_FOUND         = 18
HTSML_ERROR_INVALID_FREQUENCY           = 19
HTSML_ERROR_FLR_NOT_READY               = 20
HTSML_ERROR_OPEN_DEVICE_FILE_FAILURE    = 21
HTSML_ERROR_CLOSE_DEVICE_FILE_FAILURE   = 22
HTSML_ERROR_BUSY_DEVICE                 = 23
HTSML_ERROR_MMIO_NOT_ENOUGH             = 24
HTSML_ERROR_GET_PCI_BRIDGE_FAILURE      = 25
HTSML_ERROR_LOAD_DLL_FAILURE            = 26

_htSmlMarsLinkState_t = c_uint
HTSML_MarsLink_State_Enabled           = 0
HTSML_MarsLink_State_Smi_Disabled      = 1
HTSML_MarsLink_State_Vf_Disabled       = 2
HTSML_MarsLink_State_GpuNum_Disabled   = 3
HTSML_MarsLink_State_Training_Disabled = 4

_htSmlHtlkPortState_t = c_uint
HTSML_Htlk_Port_State_NoTraining            = 0
HTSML_Htlk_Port_State_Up                    = 1
HTSML_Htlk_Port_State_Down_Optical_InPlace  = 2
HTSML_Htlk_Port_State_Down_Optical_OutPlace = 3
HTSML_Htlk_Port_State_Down_Optical_NoUse    = 4
HTSML_Htlk_Port_State_NoUse                 = 5

_htSmlPciEventType_t = c_uint
HTSML_Pci_Event_AER_UE = 0
HTSML_Pci_Event_AER_CE = 1
HTSML_Pci_Event_SYNFLD = 2
HTSML_Pci_Event_DBE    = 3
HTSML_Pci_Event_MMIO   = 4

_htSmlClockThrottleType = c_uint
HTSML_CLK_THROTTLE_OVER_CURRENT = 0
HTSML_CLK_THROTTLE_OVER_VOLTAGE = 1
HTSML_CLK_THROTTLE_POWER_BRAKE = 2


# buffer size
HTSML_DEVICE_BDF_ID_SIZE       = 32    # Guaranteed maximum possible size for BDF ID
HTSML_EEPROM_INFO_SIZE         = 1024  # Guaranteed maximum possible size for Eeprom info
HTSML_VERSION_INFO_SIZE        = 64    # Guaranteed maximum possible size for Version info
HTSML_VIRTUAL_DEVICE_SIZE      = 128   # Guaranteed maximum possible size for virtual device ids
HTSML_DEVICE_UUID_SIZE         = 96    # Guaranteed maximum possible size for UUID
HTSML_DEVICE_NAME_SIZE         = 32    # Guaranteed maximum possible size for Device name
HTSML_CHIP_SERIAL_SIZE         = 32    # Guaranteed maximum possible size for chip serial
HTSML_BOARD_SERIAL_SIZE        = 32    # Guaranteed maximum possible size for board serial
HTSML_OPTICAL_MODULE_INFO_SIZE = 32    # Guaranteed maximum possible size for optical module info
HTSML_OPTICAL_POWER_RX_NUM     = 8     # Guaranteed maximum possible number for rx optical power
HTSML_DEVICE_REAL_PATH_SIZE    = 1024  # Guaranteed maximum possible size for device real path
HTSML_VBIOS_BIN_PATH_SIZE      = 150   # Guaranteed maximum possible size for file path
DEVICE_UNAVAILABLE_REASON_SIZE = 64    # Guaranteed maximum possible size for device unavailable reason
EVENT_DATA_SIZE                = 1024  # Guaranteed maximum possible size for event data

HTSML_RAS_ERROR_REG_NUM  = 128  # Number of RAS error counter register
HTSML_RAS_STATUS_REG_NUM = 128  # Number of RAS status register

HTSML_MARS_LINK_NUM = 7  # Number of C-class device MarsLink

HTSML_PROCESS_NAME_SIZE           = 64  # Maximum length showed process name
HTSML_MAX_GPU_NUM_USED_BY_PROCESS = 64  # Maximum stored GPU information used by a process

HTSML_MAX_SMP_NUM = 2  # The max num of smp
HTSML_MAX_CCX_NUM = 4  # The max num of ccx

HTSML_MIN_PCI_DELAY = 1      # Minimum pci delay, unit: ms
HTSML_MAX_PCI_DELAY = 10000  # Maximum pci delay, unit: ms

# Used for htSmlInitWithFlags
HTSML_INIT_FLAG_NORMAL = 0 # the behavior is the same as htsmlInit
HTSML_INIT_FLAG_REINIT = 1 # repeated initialization will reinit resources

## HTSML Structure ##
class htsmlFriendlyObject(object):
    def __init__(self, dictionary):
        for x in dictionary:
            setattr(self, x, dictionary[x])

    def __str__(self):
        return self.__dict__.__str__()

    def __repr__(self):
        return self.__str__()

def htsmlStructToFriendlyObject(struct):
    dictionary = {}
    for field in struct._fields_:
        key = field[0]
        value = getattr(struct, key)
        dictionary[key] = value.decode() if is_py3 and isinstance(value, bytes) else value
    return htsmlFriendlyObject(dictionary)

# pack the object so it can be passed to the HTSML library
def htsmlFriendlyObjectToStruct(obj, model):
    for field in model._fields_:
        key = field[0]
        value = obj.__dict__[key]
        setattr(model, key, value.encode())
    return model

class _HtsmlBaseStructure(Structure):
    _format_ = {}
    _default_format_ = "%s"
    def __str__(self):
        attrs = []
        for field in self._fields_:
            attr_name = field[0]
            attr_value = getattr(self, attr_name)
            fmt = self._default_format_
            if attr_name in self._format_:
                fmt = self._format_[attr_name]
            attrs.append(("%s: " + fmt) % (attr_name, attr_value))
        return self.__class__.__name__ + "(" +  ", ".join(attrs) + ")"

    def __repr__(self):
        return self.__str__()

    def __getattribute__(self, name):
        res = super(_HtsmlBaseStructure, self).__getattribute__(name)
        if is_py3 and isinstance(res, bytes):
            return res.decode()
        return res

    def __setattr__(self, name, value):
        if is_py3 and isinstance(value, str):
            value = value.encode()
        super(_HtsmlBaseStructure, self).__setattr__(name, value)

class c_htsmlDeviceInfo_t(_HtsmlBaseStructure):
    _fields_ = [
        ("deviceId", c_uint),
        ("type", c_uint),  # Do not use
        ("bdfId", c_char * HTSML_DEVICE_BDF_ID_SIZE),
        ("gpuId", c_uint),
        ("nodeId", c_uint),
        ("uuid", c_char * HTSML_DEVICE_UUID_SIZE),
        ("brand", _htSmlDeviceBrand_t),
        ("mode", _htSmlDeviceVirtualizationMode_t),
        ("deviceName", c_char * HTSML_DEVICE_NAME_SIZE),
    ]

class c_htSmlVirtualDeviceIds_t(_HtsmlBaseStructure):
    _fields_ = [
        ("number", c_int),
        ("deviceId", c_int * HTSML_VIRTUAL_DEVICE_SIZE),
    ]

class c_htSmlLimitedDeviceIds_t(c_htSmlVirtualDeviceIds_t):
    pass

class c_htsmlMemoryInfo_t(_HtsmlBaseStructure):
    _fields_ = [
        ("visVramTotal", c_long),
        ("visVramUse", c_long),
        ("vramTotal", c_long),
        ("vramUse", c_long),
        ("xttTotal", c_long),
        ("xttUse", c_long),
    ]
    _default_format_ = "%d KB"

class c_htSmlPmbusInfo_t(_HtsmlBaseStructure):
    _fields_ = [
        ("voltage", c_uint),
        ("current", c_uint),
        ("power", c_uint),
    ]
    _format_ = {'voltage': "%d mV", 'current': "%d mA", 'power': "%d mW"}

class c_htSmlBoardWayElectricInfo_t(_HtsmlBaseStructure):
    _fields_ = [
        ("voltage", c_uint),
        ("current", c_uint),
        ("power", c_uint),
    ]
    _format_ = {'voltage': "%d mV", 'current': "%d mA", 'power': "%d mW"}

class c_htSmlHtcDpmPerfLevel_t(_HtsmlBaseStructure):
    _fields_ = [
        ("htcore", c_uint),
        ("hc", c_uint),
        ("soc", c_uint),
        ("dnoc", c_uint),
        ("vpue", c_uint),
        ("vpud", c_uint),
        ("ccx", c_uint),
    ]

class c_htSmlEepromInfo_t(_HtsmlBaseStructure):
    _fields_ = [
        ("content", c_char * HTSML_EEPROM_INFO_SIZE),
    ]

class c_htSmlRasErrorRegister_t(_HtsmlBaseStructure):
    _fields_ = [
        ("rasIp", _htSmlRasIp_t),
        ("registerIndex", c_uint),
        ("rasErrorUe", c_int),
        ("rasErrorCe", c_int),
    ]

class c_htSmlRasErrorData_t(_HtsmlBaseStructure):
    _fields_ = [
        ("rasErrorRegister", c_htSmlRasErrorRegister_t * HTSML_RAS_ERROR_REG_NUM),
        ("showRasErrorSize", c_uint),
    ]


class c_htSmlRasErrorRegister_v2_t(_HtsmlBaseStructure):
    _fields_ = [
        ("rasIp", _htSmlRasIp_v2_t),
        ("rasErrorUe", c_int),
        ("rasErrorCe", c_int),
    ]

class c_htSmlRasErrorData_v2_t(_HtsmlBaseStructure):
    _fields_ = [
        ("rasErrorRegister", c_htSmlRasErrorRegister_v2_t * HTSML_RAS_ERROR_REG_NUM),
        ("showRasErrorSize", c_uint),
    ]

class c_htSmlRasRegister_t(_HtsmlBaseStructure):
    _fields_ = [
        ("rasIp", _htSmlRasIp_t),
        ("registerIndex", c_uint),
        ("registerData", c_int),
    ]

class c_htSmlRasStatusData_t(_HtsmlBaseStructure):
    _fields_ = [
        ("rasStatusRegister", c_htSmlRasRegister_t * HTSML_RAS_STATUS_REG_NUM),
        ("showRasStatusSize", c_uint),
    ]

class c_htSmlPcieInfo_t(_HtsmlBaseStructure):
    _fields_ = [
        ("speed", c_float),
        ("width", c_uint),
    ]
    _format_ = {'speed': "%.1f GT/s", 'width': "x%d"}

class c_htSmlCodecStatus_t(_HtsmlBaseStructure):
    _fields_ = [
        ("encoder", c_int),
        ("decoder", c_int),
    ]

class c_htSmlHbmBandWidth_t(_HtsmlBaseStructure):
    _fields_ = [
        ("hbmBandwidthReqTotal", c_int),
        ("hbmBandwidthRespTotal", c_int),
    ]
    _default_format_ = "%d MBytes/s"

class c_htSmlPcieThroughput_t(_HtsmlBaseStructure):
    _fields_ = [
        ("rx", c_int),
        ("tx", c_int),
    ]
    _default_format_ = "%d MBytes/s"

class c_htSmlDmaEngineBandwidth_t(_HtsmlBaseStructure):
    _fields_ = [
        ("readReqBandwidth", c_int),
        ("readRespBandwidth", c_int),
        ("writeReqBandwidth", c_int),
        ("writeRespBandwidth", c_int),
    ]
    _default_format_ = "%d MBytes/s"

class c_htSmlMarsLinkBandwidth_t(_HtsmlBaseStructure):
    _fields_ = [
        ("requestBandwidth", c_int),
        ("responseBandwidth", c_int),
    ]
    _default_format_ = "%d MBytes/s"

class c_htSmlMarsLinkTrafficStat_t(_HtsmlBaseStructure):
    _fields_ = [
        ("requestTrafficStat", c_long),
        ("responseTrafficStat", c_long),
    ]

class c_htSmlMarsLinkAer_t(_HtsmlBaseStructure):
    _fields_ = [
        ("ceAer", c_int),
        ("ueAer", c_int),
    ]

class c_htSmlMarsLinkRemoteInfo_t(_HtsmlBaseStructure):
    _fields_ = [
        ("deviceId", c_int),
        ("bdfId", c_char * HTSML_DEVICE_BDF_ID_SIZE),
    ]

class c_htSmlMcmMarsLinkRemoteInfo_t(_HtsmlBaseStructure):
    _fields_ = [
        ("deviceId", c_int),
        ("bdfId", c_char * HTSML_DEVICE_BDF_ID_SIZE),
        ("dieId", c_uint)
    ]

class c_htSmlProcessGpuInfo_t(_HtsmlBaseStructure):
    _fields_ = [
        ("bdfId", c_char * HTSML_DEVICE_BDF_ID_SIZE),
        ("gpuId", c_uint),
        ("gpuMemoryUsage", c_ulong),
    ]

class c_htSmlProcessInfo_t(_HtsmlBaseStructure):
    _fields_ = [
        ("processId", c_uint),
        ("processName", c_char * HTSML_PROCESS_NAME_SIZE),
        ("gpuNumber", c_uint),
        ("processGpuInfo", c_htSmlProcessGpuInfo_t * HTSML_MAX_GPU_NUM_USED_BY_PROCESS),
    ]

class c_htSmlProcessGpuInfo_v2_t(_HtsmlBaseStructure):
    _fields_ = [
        ("bdfId", c_char * HTSML_DEVICE_BDF_ID_SIZE),
        ("gpuId", c_uint),
        ("gpuMemoryUsage", c_ulong),
        ("dieId", c_uint),
    ]

class c_htSmlProcessInfo_v2_t(_HtsmlBaseStructure):
    _fields_ = [
        ("processId", c_uint),
        ("processName", c_char * HTSML_PROCESS_NAME_SIZE),
        ("gpuNumber", c_uint),
        ("processGpuInfo", c_htSmlProcessGpuInfo_v2_t * HTSML_MAX_GPU_NUM_USED_BY_PROCESS),
    ]

class c_htSmlProcessGpuInfo_v3_t(_HtsmlBaseStructure):
    _fields_ = [
        ("bdfId", c_char * HTSML_DEVICE_BDF_ID_SIZE),
        ("gpuId", c_uint),
        ("gpuMemoryUsage", c_ulong),
        ("dieId", c_uint),
        ("sgpuId", c_int)
    ]

class c_htSmlProcessInfo_v3_t(_HtsmlBaseStructure):
    _fields_ = [
        ("processId", c_uint),
        ("processName", c_char * HTSML_PROCESS_NAME_SIZE),
        ("gpuNumber", c_uint),
        ("processGpuInfo", c_htSmlProcessGpuInfo_v3_t * HTSML_MAX_GPU_NUM_USED_BY_PROCESS),
    ]

class c_htSmlFwLoglevel_t(_HtsmlBaseStructure):
    _fields_ = [
        ("smpCount", c_uint),
        ("smp", _htSmlLoglevel_t * HTSML_MAX_SMP_NUM),
        ("ccxCount", c_uint),
        ("ccx", _htSmlLoglevel_t * HTSML_MAX_CCX_NUM),
    ]

class c_htSmlMarsLinkInfo_t(_HtsmlBaseStructure):
    _fields_ = [
        ("speed", c_float * HTSML_MARS_LINK_NUM),
        ("width", c_uint * HTSML_MARS_LINK_NUM),
    ]

class c_htSmlSingleHtlkInfo_t(_HtsmlBaseStructure):
    _fields_ = [
        ("speed", c_float),
        ("width", c_uint),
    ]

class c_htSmlOpticalModuleStatus_t(_HtsmlBaseStructure):
    _fields_ = [
        ("temperature", c_int),   # unit: degress 0.01C
        ("voltage", c_uint),      # unit: mV
        ("moduleState", c_uint),
        ("dataPathState", c_uint),
        ("rxState", c_uint * 2),  # 6 bytes total
        ("version", c_uint * 2),  # version[0]: major, version[1]: minor
    ]
    _format_ = {'voltage': "%d mV", "dataPathState": "0x%x"}

class c_htSmlOpticalModuleInfo_t(_HtsmlBaseStructure):
    _fields_ = [
        ("name", c_char * HTSML_OPTICAL_MODULE_INFO_SIZE),
        ("oui", c_uint * 3),
        ("pn", c_char * HTSML_OPTICAL_MODULE_INFO_SIZE),
        ("rev", c_char * HTSML_OPTICAL_MODULE_INFO_SIZE),
        ("sn", c_char * HTSML_OPTICAL_MODULE_INFO_SIZE),
    ]

class c_htSmlOpticalModulePower_t(_HtsmlBaseStructure):
    _fields_ = [
        ("value", c_uint * HTSML_OPTICAL_POWER_RX_NUM),
    ]

class c_htSmlVbiosUpgradeArg_t(_HtsmlBaseStructure):
    _fields_ = [
        ("timeLimit", c_uint),
        ("vbiosBinPath", c_char * (HTSML_VBIOS_BIN_PATH_SIZE + 1)),
        ("forceUpgrade", c_int),
        ("ret", c_uint),
        ("pfBar0Size", c_int),
        ("vfBar0Size", c_int),
    ]

class c_htSmlPciEventInfo_t(_HtsmlBaseStructure):
    _fields_ = [
        ("bitNumber", c_int),
        ("count", c_int),
        ("firstTime", c_char * 20),
        ("name", c_char * 64)
    ]

class c_htSmlDeviceUnavailableReasonInfo_t(_HtsmlBaseStructure):
    _fields_ = [
        ("unavailableCode", c_int),
        ("unavailableReason", c_char * DEVICE_UNAVAILABLE_REASON_SIZE)
    ]

class c_htSmlEccErrorCount_t(_HtsmlBaseStructure):
    _fields_ = [
        ("sramCE", c_uint),
        ("sramUE", c_uint),
        ("dramCE", c_uint),
        ("dramUE", c_uint),
        ("retiredPage", c_uint)
    ]

class c_htSmlMarsLinkTopo_t(_HtsmlBaseStructure):
    _fields_ = [
        ("topologyId", c_uint),
        ("socketId", c_uint),
        ("dieId", c_uint),
    ]

class c_htSmlEthThroughput_t(_HtsmlBaseStructure):
    _fields_ = [
        ("rx", c_int),
        ("tx", c_int),
    ]

class c_htSmlTemperature_v1_t(_HtsmlBaseStructure):
    _fields_ = [
        ("version", c_uint),
        ("tempSensor", c_uint),
        ("temperature", c_uint),
    ]

c_htSmlEventSet_t = c_void_p
htSmlEventTypeEid = 1
class c_htSmlEvent_t(_HtsmlBaseStructure):
    _fields_ = [
        ("deviceId", c_int),
        ("type", c_int),
        ("eventData", c_char * EVENT_DATA_SIZE)
    ]

## HTSML Error ##
class HTSMLError(Exception):
    _valClassMapping = dict()
    def __new__(typ, value):
        '''
        Maps value to a proper subclass of HTSMLError.
        See _generateErrorSubclass function for more details
        '''
        if typ == HTSMLError:
            typ = HTSMLError._valClassMapping.get(value, typ)
        obj = Exception.__new__(typ)
        obj.value = value
        return obj

    def __str__(self):
        try:
            return str(htSmlGetErrorString(self.value))
        except HTSMLError:
            return "HTSML Error with code: " + str(self.value)

    def __eq__(self, other):
        return self.value == other.value

def _generateErrorSubclass():
    # Create execption subclass for each HTSML Error
    def generate_new_func(val):
        def new(typ):
            obj = HTSMLError.__new__(typ, val)
            return obj
        return new

    this_module = sys.modules[__name__]
    htsmlErrorsNames = [x for x in dir(this_module) if x.startswith("HTSML_ERROR_")]
    for err_name in htsmlErrorsNames:
        class_name = "HTSMLError_" + string.capwords(err_name.replace("HTSML_ERROR_", ""), "_").replace("_", "")
        err_val = getattr(this_module, err_name)
        new_error_class = type(class_name, (HTSMLError,), {'__new__': generate_new_func(err_val)})
        new_error_class.__module__ = __name__
        setattr(this_module, class_name, new_error_class)
        HTSMLError._valClassMapping[err_val] = new_error_class
_generateErrorSubclass()

## Lib loading ##
htSmlLib = None

def get_htSmlLib():
    return htSmlLib

def _htsmlCheckReturn(ret):
    if (ret != HTSML_SUCCESS):
        raise HTSMLError(ret)
    return ret

## Function access ##
_htsmlFunctionPointerCache = {}
def _htsmlGetFunctionPointer(name):
    if name in _htsmlFunctionPointerCache:
        return _htsmlFunctionPointerCache[name]

    global htSmlLib
    if (htSmlLib == None):
        raise HTSMLError(HTSML_ERROR_FAILURE)

    _htsmlFunctionPointerCache[name] = getattr(htSmlLib, name)
    return _htsmlFunctionPointerCache[name]

## string/bytes conversion for ease of use
def convertStrBytes(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        # encoding a str returns bytes for python3
        if is_py3:
            args = [arg.encode() if isinstance(arg, str) else arg for arg in args]
        res = func(*args, **kwargs)
        if is_py3 and isinstance(res, bytes):
            return res.decode()
        return res

    return wrapper

def _searchHtsmlLibrary():
    for lib in ["/opt/htdriver/lib/libhtsml.so", "/opt/hpcc/lib/libhtsml.so", "/opt/htm205/lib/libhtsml.so"]:
        if os.path.isfile(lib):
            return lib

    libhtsml = "libhtsml.so"
    for root, __, files in os.walk("/opt", followlinks=True):
        if libhtsml in files:
            return os.path.join(os.path.realpath(root), libhtsml)
    return None

def _loadHtsmlLibrary():
    "Load the library if it isn't loaded already"
    global htSmlLib
    if (htSmlLib != None):
        return

    try:
        path_libhtsml = _searchHtsmlLibrary()
        if not path_libhtsml:
            _htsmlCheckReturn(HTSML_ERROR_LOAD_DLL_FAILURE)
        else:
            htSmlLib = CDLL(path_libhtsml)
    except OSError as ose:
        _htsmlCheckReturn(HTSML_ERROR_LOAD_DLL_FAILURE)
    if (htSmlLib == None):
        _htsmlCheckReturn(HTSML_ERROR_LOAD_DLL_FAILURE)

## function wrappers ##
def htSmlInit():
    _loadHtsmlLibrary()
    fn = _htsmlGetFunctionPointer("htSmlInit")
    ret = fn()
    _htsmlCheckReturn(ret)
    return None

def htSmlInitWithFlags(flags):
    _loadHtsmlLibrary()
    fn = _htsmlGetFunctionPointer("htSmlInitWithFlags")
    ret = fn(flags)
    _htsmlCheckReturn(ret)
    return None

@convertStrBytes
def htSmlGetHpccVersion():
    version = create_string_buffer(HTSML_VERSION_INFO_SIZE)
    fn = _htsmlGetFunctionPointer("htSmlGetHpccVersion")
    ret = fn(byref(version), byref(c_uint(HTSML_VERSION_INFO_SIZE)))
    _htsmlCheckReturn(ret)
    return version.value

def htSmlGetDeviceCount():
    fn = _htsmlGetFunctionPointer("htSmlGetDeviceCount")
    return fn()

def htSmlGetPfDeviceCount():
    fn = _htsmlGetFunctionPointer("htSmlGetPfDeviceCount")
    return fn()

def htSmlGetPfDeviceCount_v2():
    fn = _htsmlGetFunctionPointer("htSmlGetPfDeviceCount_v2")
    pf_count = c_uint(0)
    pf_start_index = c_uint()
    ret = fn(byref(pf_count), byref(pf_start_index))
    _htsmlCheckReturn(ret)
    return (pf_count.value, pf_start_index.value)

def htSmlGetDeviceInfo(device_id):
    device_info = c_htsmlDeviceInfo_t()
    fn = _htsmlGetFunctionPointer("htSmlGetDeviceInfo")
    ret = fn(c_uint(device_id), byref(device_info))
    _htsmlCheckReturn(ret)
    return device_info

def htSmlGetVirtualDevicesByPhysicalId(device_id):
    devices = c_htSmlVirtualDeviceIds_t()
    fn = _htsmlGetFunctionPointer("htSmlGetVirtualDevicesByPhysicalId")
    ret = fn(c_uint(device_id), byref(devices))
    _htsmlCheckReturn(ret)
    return devices

def htSmlGetAllLimitedDevices():
    devices = c_htSmlLimitedDeviceIds_t()
    fn = _htsmlGetFunctionPointer("htSmlGetAllLimitedDevices")
    ret = fn(byref(devices))
    _htsmlCheckReturn(ret)
    return devices

def htSmlGetLimitedDeviceInfo(device_id):
    device_info = c_htsmlDeviceInfo_t()
    fn = _htsmlGetFunctionPointer("htSmlGetLimitedDeviceInfo")
    ret = fn(c_uint(device_id), byref(device_info))
    _htsmlCheckReturn(ret)
    return device_info

@convertStrBytes
def htSmlGetDeviceVersion(device_id, version_unit):
    version = create_string_buffer(HTSML_VERSION_INFO_SIZE)
    fn = _htsmlGetFunctionPointer("htSmlGetDeviceVersion")
    ret = fn(c_uint(device_id), _htSmlVersionUnit_t(version_unit),
             byref(version), byref(c_uint(HTSML_VERSION_INFO_SIZE)))
    _htsmlCheckReturn(ret)
    return version.value

@convertStrBytes
def htSmlGetChipSerial(device_id):
    serial = create_string_buffer(HTSML_CHIP_SERIAL_SIZE)
    fn = _htsmlGetFunctionPointer("htSmlGetChipSerial")
    ret = fn(c_uint(device_id), byref(serial), byref(c_uint(HTSML_CHIP_SERIAL_SIZE)))
    _htsmlCheckReturn(ret)
    return serial.value

def htSmlGetMemoryInfo(device_id):
    memory_info = c_htsmlMemoryInfo_t()
    fn = _htsmlGetFunctionPointer("htSmlGetMemoryInfo")
    ret = fn(c_uint(device_id), byref(memory_info))
    _htsmlCheckReturn(ret)
    return memory_info

def htSmlGetPmbusInfo(device_id, pmbus_unit):
    pmbus_info = c_htSmlPmbusInfo_t()
    fn = _htsmlGetFunctionPointer("htSmlGetPmbusInfo")
    ret = fn(c_uint(device_id), _htSmlPmbusUnit_t(pmbus_unit), byref(pmbus_info))
    _htsmlCheckReturn(ret)
    return pmbus_info

def htSmlGetTemperatureV(device_id, temperature: c_htSmlTemperature_v1_t):
    fn = _htsmlGetFunctionPointer("htSmlGetTemperatureV")
    ret = fn(c_uint(device_id), byref(temperature))
    _htsmlCheckReturn(ret)
    return temperature.temperature

def htSmlGetBoardPowerInfo(device_id):
    fn = _htsmlGetFunctionPointer("htSmlGetBoardPowerInfo")
    size = c_uint(0)
    ret = fn(c_uint(device_id), byref(size), (c_htSmlBoardWayElectricInfo_t * 0)())

    if ret == HTSML_ERROR_INSUFFICIENT_SIZE:
        power_infos = (c_htSmlBoardWayElectricInfo_t * size.value)()
        ret = fn(c_uint(device_id), byref(size), byref(power_infos))
        _htsmlCheckReturn(ret)
        return [info for info in power_infos]
    else:
        raise HTSMLError(ret)

def htSmlGetDpmMaxPerfLevel(device_id):
    dpm_level = c_htSmlHtcDpmPerfLevel_t()
    fn = _htsmlGetFunctionPointer("htSmlGetDpmMaxPerfLevel")
    ret = fn(c_uint(device_id), byref(dpm_level))
    _htsmlCheckReturn(ret)
    return dpm_level

def htSmlGetDpmIpMaxPerfLevel(device_id, dpm_ip):
    fn = _htsmlGetFunctionPointer("htSmlGetDpmIpMaxPerfLevel")
    level = c_uint(0)
    ret = fn(c_uint(device_id), _htSmlDpmIp_t(dpm_ip), byref(level))
    _htsmlCheckReturn(ret)
    return level.value

def htSmlGetEepromInfo(device_id):
    eeprom_info = c_htSmlEepromInfo_t()
    fn = _htsmlGetFunctionPointer("htSmlGetEepromInfo")
    ret = fn(c_uint(device_id), byref(eeprom_info))
    _htsmlCheckReturn(ret)
    return eeprom_info

@convertStrBytes
def htSmlGetBoardSerial(device_id):
    serial = create_string_buffer(HTSML_BOARD_SERIAL_SIZE)
    fn = _htsmlGetFunctionPointer("htSmlGetBoardSerial")
    ret = fn(c_uint(device_id), byref(serial), byref(c_uint(HTSML_BOARD_SERIAL_SIZE)))
    _htsmlCheckReturn(ret)
    return serial.value

@convertStrBytes
def htSmlGetPptableVersion(device_id):
    version = create_string_buffer(HTSML_VERSION_INFO_SIZE)
    fn = _htsmlGetFunctionPointer("htSmlGetPptableVersion")
    ret = fn(c_uint(device_id), c_uint(5), byref(version))
    _htsmlCheckReturn(ret)
    return version.value

def htSmlEventSetCreate():
    event_set = c_htSmlEventSet_t()
    fn = _htsmlGetFunctionPointer("htSmlEventSetCreate")
    ret = fn(byref(event_set))
    _htsmlCheckReturn(ret)
    return event_set

def htSmlDeviceRegisterEvents(device_id, event_types, event_set):
    fn = _htsmlGetFunctionPointer("htSmlDeviceRegisterEvents")
    ret = fn(device_id, event_types, event_set)
    _htsmlCheckReturn(ret)
    return event_set

def htSmlEventSetWait(event_set):
    event_data = c_htSmlEvent_t()
    fn = _htsmlGetFunctionPointer("htSmlEventSetWait")
    ret = fn(event_set, byref(event_data))
    _htsmlCheckReturn(ret)
    return event_data

def htSmlEventSetFree(event_set):
    fn = _htsmlGetFunctionPointer("htSmlEventSetFree")
    ret = fn(event_set)
    _htsmlCheckReturn(ret)
    return ret

def htSmlGetRasErrorData_v2(device_id):
    ras = c_htSmlRasErrorData_v2_t()
    fn = _htsmlGetFunctionPointer("htSmlGetRasErrorData_v2")
    ret = fn(c_uint(device_id), byref(ras))
    _htsmlCheckReturn(ret)
    return ras

def htSmlGetRasStatusData(device_id):
    ras = c_htSmlRasStatusData_t()
    fn = _htsmlGetFunctionPointer("htSmlGetRasStatusData")
    ret = fn(c_uint(device_id), byref(ras))
    _htsmlCheckReturn(ret)
    return ras

def htSmlGetPcieInfo(device_id):
    pcie_info = c_htSmlPcieInfo_t()
    fn = _htsmlGetFunctionPointer("htSmlGetPcieInfo")
    ret = fn(c_uint(device_id), byref(pcie_info))
    _htsmlCheckReturn(ret)
    return pcie_info

def htSmlGetPcieMaxLinkInfo(device_id):
    pcie_info = c_htSmlPcieInfo_t()
    fn = _htsmlGetFunctionPointer("htSmlGetPcieMaxLinkInfo")
    ret = fn(c_uint(device_id), byref(pcie_info))
    _htsmlCheckReturn(ret)
    return pcie_info

def htSmlGetPowerStateInfo(device_id, dpm_ip):
    fn = _htsmlGetFunctionPointer("htSmlGetPowerStateInfo")
    size = c_uint(0)
    ret = fn(c_uint(device_id), _htSmlDpmIp_t(dpm_ip), (c_int * 0)(), byref(size))

    if ret == HTSML_ERROR_INSUFFICIENT_SIZE:
        power_states = (c_int * size.value)()
        ret = fn(c_uint(device_id), _htSmlDpmIp_t(dpm_ip), byref(power_states), byref(size))
        _htsmlCheckReturn(ret)
        return [state for state in power_states]
    else:
        raise HTSMLError(ret)

def htSmlGetPciPowerState(device_id):
    state = _htSmlPciPowerState_t()
    fn = _htsmlGetFunctionPointer("htSmlGetPciPowerState")
    ret = fn(c_uint(device_id), byref(state))
    _htsmlCheckReturn(ret)
    return state.value

def htSmlGetCodecStatus(device_id):
    status = c_htSmlCodecStatus_t()
    fn = _htsmlGetFunctionPointer("htSmlGetCodecStatus")
    ret = fn(c_uint(device_id), byref(status))
    _htsmlCheckReturn(ret)
    return status

def htSmlGetClockInfo(device_id, clock_type):
    fn = _htsmlGetFunctionPointer("htSmlGetClockInfo")
    clock = c_uint()
    ret = fn(c_uint(device_id), _htSmlClockType_t(clock_type), byref(clock))
    _htsmlCheckReturn(ret)
    return clock.value

def htSmlGetHbmBandWidth(device_id):
    bw = c_htSmlHbmBandWidth_t()
    fn = _htsmlGetFunctionPointer("htSmlGetHbmBandWidth")
    ret = fn(c_uint(device_id), byref(bw))
    _htsmlCheckReturn(ret)
    return bw

def htSmlGetPcieThroughput(device_id):
    through_put = c_htSmlPcieThroughput_t()
    fn = _htsmlGetFunctionPointer("htSmlGetPcieThroughput")
    ret = fn(c_uint(device_id), byref(through_put))
    _htsmlCheckReturn(ret)
    return through_put

def htSmlGetDmaBandwidth(device_id):
    fn = _htsmlGetFunctionPointer("htSmlGetDmaBandwidth")
    size = c_uint(10)
    ret = fn(c_uint(device_id), (c_htSmlDmaEngineBandwidth_t * 10)(), byref(size))

    if ret == HTSML_SUCCESS:
        bandwidths = (c_htSmlDmaEngineBandwidth_t * size.value)()
        ret = fn(c_uint(device_id), byref(bandwidths), byref(size))
        _htsmlCheckReturn(ret)
        return [bw for bw in bandwidths]
    else:
        raise HTSMLError(ret)

def htSmlGetMarsLinkBandwidth(device_id, htlk_type):
    size = c_uint(HTSML_MARS_LINK_NUM)
    entry = []
    bw_list = (c_htSmlMarsLinkBandwidth_t* HTSML_MARS_LINK_NUM)(*entry)
    fn = _htsmlGetFunctionPointer("htSmlGetMarsLinkBandwidth")
    ret = fn(c_uint(device_id), _htSmlMarsLinkType_t(htlk_type), byref(size), byref(bw_list))
    _htsmlCheckReturn(ret)
    return [bw for bw in bw_list[:size.value]]

def htSmlGetMarsLinkTrafficStat(device_id, htlk_type):
    size = c_uint(HTSML_MARS_LINK_NUM)
    entry = []
    trafficStats = (c_htSmlMarsLinkTrafficStat_t* HTSML_MARS_LINK_NUM)(*entry)
    fn = _htsmlGetFunctionPointer("htSmlGetMarsLinkTrafficStat")
    ret = fn(c_uint(device_id), _htSmlMarsLinkType_t(htlk_type), byref(size), byref(trafficStats))
    _htsmlCheckReturn(ret)
    return [stat for stat in trafficStats[:size.value]]

def htSmlGetMarsLinkAer(device_id):
    size = c_uint(HTSML_MARS_LINK_NUM)
    entry = []
    aer_list = (c_htSmlMarsLinkAer_t* HTSML_MARS_LINK_NUM)(*entry)
    fn = _htsmlGetFunctionPointer("htSmlGetMarsLinkAer")
    ret = fn(c_uint(device_id), byref(size), byref(aer_list))
    _htsmlCheckReturn(ret)
    return [aer for aer in aer_list[:size.value]]

def htSmlGetMarsLinkRemoteInfo(device_id, link_id):
    remote = c_htSmlMarsLinkRemoteInfo_t()
    fn = _htsmlGetFunctionPointer("htSmlGetMarsLinkRemoteInfo")
    ret = fn(c_uint(device_id), c_uint(link_id), byref(remote))
    _htsmlCheckReturn(ret)
    return remote

def htSmlGetNumberOfProcess():
    proc_number = c_uint()
    fn = _htsmlGetFunctionPointer("htSmlGetNumberOfProcess")
    ret = fn(byref(proc_number))
    _htsmlCheckReturn(ret)
    return proc_number.value

def htSmlGetProcessInfo_v3(process_number):
    entry = []
    processes = (c_htSmlProcessInfo_v3_t* process_number)(*entry)
    fn = _htsmlGetFunctionPointer("htSmlGetProcessInfo_v3")
    ret = fn(process_number, byref(processes))
    _htsmlCheckReturn(ret)
    return [htsmlStructToFriendlyObject(proc) for proc in processes if proc.gpuNumber > 0]

def htSmlGetSingleGpuProcess(device_id):
    number = c_uint(0)
    fn = _htsmlGetFunctionPointer("htSmlGetSingleGpuProcess")
    ret = fn(c_uint(device_id), byref(number), (c_htSmlProcessInfo_t * 1)())

    if ret == HTSML_SUCCESS:
        # oversize the array incase more processes are created
        number.value = number.value * 2 + 5
        processes = (c_htSmlProcessInfo_t * number.value)()
        ret = fn(c_uint(device_id), byref(number), byref(processes))
        _htsmlCheckReturn(ret)

        process_array = []
        for i in range(number.value):
            process_array.append(htsmlStructToFriendlyObject(processes[i]))
        return process_array
    else:
        # error case
        raise HTSMLError(ret)

def htSmlGetSingleGpuProcess_v2(device_id):
    number = c_uint(0)
    fn = _htsmlGetFunctionPointer("htSmlGetSingleGpuProcess_v2")
    ret = fn(c_uint(device_id), byref(number), (c_htSmlProcessInfo_v2_t * 1)())

    if ret == HTSML_SUCCESS:
        # oversize the array incase more processes are created
        number.value = number.value * 2 + 5
        processes = (c_htSmlProcessInfo_v2_t * number.value)()
        ret = fn(c_uint(device_id), byref(number), byref(processes))
        _htsmlCheckReturn(ret)

        process_array = []
        for i in range(number.value):
            process_array.append(htsmlStructToFriendlyObject(processes[i]))
        return process_array
    else:
        # error case
        raise HTSMLError(ret)

def htSmlGetSingleGpuProcess_v3(device_id):
    number = c_uint(0)
    fn = _htsmlGetFunctionPointer("htSmlGetSingleGpuProcess_v3")
    ret = fn(c_uint(device_id), byref(number), (c_htSmlProcessInfo_v3_t * 1)())

    if ret == HTSML_SUCCESS:
        # oversize the array incase more processes are created
        number.value = number.value * 2 + 5
        processes = (c_htSmlProcessInfo_v3_t * number.value)()
        ret = fn(c_uint(device_id), byref(number), byref(processes))
        _htsmlCheckReturn(ret)

        process_array = []
        for i in range(number.value):
            process_array.append(htsmlStructToFriendlyObject(processes[i]))
        return process_array
    else:
        # error case
        raise HTSMLError(ret)

def htSmlGetDeviceTopology(device_src, device_dst):
    topo = _htSmlGpuTopologyLevel_t()
    fn = _htsmlGetFunctionPointer("htSmlGetDeviceTopology")
    ret = fn(c_uint(device_src), c_uint(device_dst), byref(topo))
    _htsmlCheckReturn(ret)
    return topo.value

def htSmlGetDeviceDistance(device_src, device_dst):
    distance = c_uint()
    fn = _htsmlGetFunctionPointer("htSmlGetDeviceDistance")
    ret = fn(c_uint(device_src), c_uint(device_dst), byref(distance))
    _htsmlCheckReturn(ret)
    return distance.value

def htSmlGetCpuAffinity(device_id, cpu_set_size):
    entry = []
    cpu_set = (c_uint * cpu_set_size)(*entry)
    fn = _htsmlGetFunctionPointer("htSmlGetCpuAffinity")
    ret = fn(c_uint(device_id), c_uint(cpu_set_size), byref(cpu_set))
    _htsmlCheckReturn(ret)
    return cpu_set

def htSmlGetNodeAffinity(device_id, node_set_size):
    entry = []
    node_set = (c_uint * node_set_size)(*entry)
    fn = _htsmlGetFunctionPointer("htSmlGetNodeAffinity")
    ret = fn(c_uint(device_id), c_uint(node_set_size), byref(node_set))
    _htsmlCheckReturn(ret)
    return node_set

def htSmlGetPciDelay(device_id):
    delay = c_uint()
    fn = _htsmlGetFunctionPointer("htSmlGetPciDelay")
    ret = fn(c_uint(device_id), byref(delay))
    _htsmlCheckReturn(ret)
    return delay.value

def htSmlGetDpmIpClockInfo(device_id, dpm_ip):
    fn = _htsmlGetFunctionPointer("htSmlGetDpmIpClockInfo")
    size = c_uint(0)
    ret = fn(c_uint(device_id), _htSmlDpmIp_t(dpm_ip), (c_uint * 1)(), byref(size))

    if ret == HTSML_ERROR_INSUFFICIENT_SIZE:
        clocks = (c_uint * size.value)()
        ret = fn(c_uint(device_id), _htSmlDpmIp_t(dpm_ip), byref(clocks), byref(size))
        _htsmlCheckReturn(ret)
        return [clk for clk in clocks]
    else:
        raise HTSMLError(ret)

def htSmlGetDpmIpVddInfo(device_id, dpm_ip):
    fn = _htsmlGetFunctionPointer("htSmlGetDpmIpVddInfo")
    size = c_uint(0)
    ret = fn(c_uint(device_id), _htSmlDpmIp_t(dpm_ip), (c_uint * 1)(), byref(size))

    if ret == HTSML_ERROR_INSUFFICIENT_SIZE:
        vdds = (c_uint * size.value)()
        ret = fn(c_uint(device_id), _htSmlDpmIp_t(dpm_ip), byref(vdds), byref(size))
        _htsmlCheckReturn(ret)
        return [vdd for vdd in vdds]
    else:
        raise HTSMLError(ret)

def htSmlGetCurrentDpmIpPerfLevel(device_id, dpm_ip):
    level = c_uint()
    fn = _htsmlGetFunctionPointer("htSmlGetCurrentDpmIpPerfLevel")
    ret = fn(c_uint(device_id), _htSmlDpmIp_t(dpm_ip), byref(level))
    _htsmlCheckReturn(ret)
    return level.value

def htSmlGetDeviceIpUsage(device_id, usage_ip):
    usage = c_int()
    fn = _htsmlGetFunctionPointer("htSmlGetDeviceIpUsage")
    ret = fn(c_uint(device_id), _htSmlUsageIp_t(usage_ip), byref(usage))
    _htsmlCheckReturn(ret)
    return usage.value

def htSmlGetHTcoreCuUsage(device_id):
    fn = _htsmlGetFunctionPointer("htSmlGetHTcoreCuUsage")
    size = c_uint(0)
    dpu_num = c_uint(0)
    ret = fn(c_uint(device_id), (c_uint * 0)(), byref(size), byref(dpu_num))

    if ret == HTSML_ERROR_INSUFFICIENT_SIZE:
        usage_array = (c_uint * size.value)()
        ret = fn(c_uint(device_id), byref(usage_array), byref(size), byref(dpu_num))
        _htsmlCheckReturn(ret)
        idx_num = (size.value + dpu_num.value - 1) // dpu_num.value
        return [usage_array[i:i+idx_num] for i in range(0, size.value, idx_num)]
    else:
        raise HTSMLError(ret)

def htSmlGetCuUsageToggle(device_id):
    toggle = c_uint()
    fn = _htsmlGetFunctionPointer("htSmlGetCuUsageToggle")
    ret = fn(c_uint(device_id), byref(toggle))
    _htsmlCheckReturn(ret)
    return toggle.value

def htSmlGetFwIpLoglevel(device_id, fw_ip):
    level = _htSmlLoglevel_t()
    fn = _htsmlGetFunctionPointer("htSmlGetFwIpLoglevel")
    ret = fn(c_uint(device_id), _htSmlFwIpName_t(fw_ip), byref(level))
    _htsmlCheckReturn(ret)
    return level.value

def htSmlGetFwLoglevel(device_id):
    log_level = c_htSmlFwLoglevel_t()
    fn = _htsmlGetFunctionPointer("htSmlGetFwLoglevel")
    ret = fn(c_uint(device_id), byref(log_level))
    _htsmlCheckReturn(ret)
    return log_level

def htSmlGetEccState(device_id):
    state = c_uint()
    fn = _htsmlGetFunctionPointer("htSmlGetEccState")
    ret = fn(c_uint(device_id), byref(state))
    _htsmlCheckReturn(ret)
    return state.value

def htSmlGetMarsLinkInfo(device_id):    # deprecated
    htlk_info = c_htSmlMarsLinkInfo_t()
    fn = _htsmlGetFunctionPointer("htSmlGetMarsLinkInfo")
    ret = fn(c_uint(device_id), byref(htlk_info))
    _htsmlCheckReturn(ret)
    return htlk_info

def htSmlGetMarsLinkInfo_v2(device_id):
    size = c_uint(HTSML_MARS_LINK_NUM)
    entry = []
    htlk_info = (c_htSmlSingleHtlkInfo_t* HTSML_MARS_LINK_NUM)(*entry)
    fn = _htsmlGetFunctionPointer("htSmlGetMarsLinkInfo_v2")
    ret = fn(c_uint(device_id), byref(size), byref(htlk_info))
    _htsmlCheckReturn(ret)
    return htlk_info[:size.value]

def htSmlGetSriovState(device_id):
    state = c_uint()
    fn = _htsmlGetFunctionPointer("htSmlGetSriovState")
    ret = fn(c_uint(device_id), byref(state))
    _htsmlCheckReturn(ret)
    return state.value

def htSmlGetDeviceSlot(device_id):
    slot = c_uint()
    fn = _htsmlGetFunctionPointer("htSmlGetDeviceSlot")
    ret = fn(c_uint(device_id), byref(slot))
    _htsmlCheckReturn(ret)
    return slot.value

def htSmlGetOpticalModuleStatus(device_id):
    fn = _htsmlGetFunctionPointer("htSmlGetOpticalModuleStatus")
    size = c_uint(0)
    ret = fn(c_uint(device_id), (c_htSmlOpticalModuleStatus_t * 0)(), byref(size))

    if ret == HTSML_ERROR_INSUFFICIENT_SIZE:
        status_array = (c_htSmlOpticalModuleStatus_t * size.value)()
        ret = fn(c_uint(device_id), byref(status_array), byref(size))
        _htsmlCheckReturn(ret)
        return [status for status in status_array]
    else:
        raise HTSMLError(ret)

def htSmlGetOpticalModuleInfo(device_id):
    fn = _htsmlGetFunctionPointer("htSmlGetOpticalModuleInfo")
    size = c_uint(0)
    ret = fn(c_uint(device_id), (c_htSmlOpticalModuleInfo_t * 0)(), byref(size))

    if ret == HTSML_ERROR_INSUFFICIENT_SIZE:
        infos = (c_htSmlOpticalModuleInfo_t * size.value)()
        ret = fn(c_uint(device_id), byref(infos), byref(size))
        _htsmlCheckReturn(ret)
        return [info for info in infos]
    else:
        raise HTSMLError(ret)

def htSmlGetOpticalModulePower(device_id):
    fn = _htsmlGetFunctionPointer("htSmlGetOpticalModulePower")
    size = c_uint(3)
    infos = (c_htSmlOpticalModulePower_t * 3)()
    ret = fn(c_uint(device_id), byref(infos), byref(size))
    _htsmlCheckReturn(ret)
    return [info for info in infos[:size.value]]

@convertStrBytes
def htSmlGetDeviceRealPath(device_id):
    real_path = create_string_buffer(HTSML_DEVICE_REAL_PATH_SIZE)
    fn = _htsmlGetFunctionPointer("htSmlGetDeviceRealPath")
    ret = fn(c_uint(device_id), byref(real_path), byref(c_uint(HTSML_DEVICE_REAL_PATH_SIZE)))
    _htsmlCheckReturn(ret)
    return real_path.value

def htSmlGetDeviceState(device_id):
    state = c_int()
    fn = _htsmlGetFunctionPointer("htSmlGetDeviceState")
    ret = fn(c_uint(device_id), byref(state))
    _htsmlCheckReturn(ret)
    return state.value

def htSmlGetCurrentClocksThrottleReason(device_id):
    reason = c_ulonglong()
    fn = _htsmlGetFunctionPointer("htSmlGetCurrentClocksThrottleReason")
    ret = fn(c_uint(device_id), byref(reason))
    _htsmlCheckReturn(ret)
    return reason.value

def htSmlGetBoardPowerLimit(device_id):
    limit = c_uint()
    fn = _htsmlGetFunctionPointer("htSmlGetBoardPowerLimit")
    ret = fn(c_uint(device_id), byref(limit))
    _htsmlCheckReturn(ret)
    return limit.value

def htSmlGetBoardPowerDefaultLimit(device_id):
    limit = c_uint()
    fn = _htsmlGetFunctionPointer("htSmlGetBoardPowerDefaultLimit")
    ret = fn(c_uint(device_id), byref(limit))
    _htsmlCheckReturn(ret)
    return limit.value

def htSmlGetBoardPowerLimitConstraints(device_id):
    min_limit = c_uint()
    max_limit = c_uint()
    fn = _htsmlGetFunctionPointer("htSmlGetBoardPowerLimitConstraints")
    ret = fn(c_uint(device_id), byref(min_limit), byref(max_limit))
    _htsmlCheckReturn(ret)
    return (min_limit.value, max_limit.value)

def htSmlSetBoardPowerLimit(device_id, limit):
    fn = _htsmlGetFunctionPointer("htSmlSetBoardPowerLimit")
    ret = fn(c_uint(device_id), c_uint(limit))
    _htsmlCheckReturn(ret)
    return ret

def htSmlSetDpmIpMaxPerfLevel(device_id, dpm_ip, level):
    fn = _htsmlGetFunctionPointer("htSmlSetDpmIpMaxPerfLevel")
    ret = fn(c_uint(device_id), _htSmlDpmIp_t(dpm_ip), c_uint(level))
    _htsmlCheckReturn(ret)
    return ret

@convertStrBytes
def htSmlDumpVbios(device_id, time_limit, bin_path):
    fn = _htsmlGetFunctionPointer("htSmlDumpVbios")
    fw_ret = c_uint()
    b_bin_path = c_char_p(bin_path)
    ret = fn(c_uint(device_id), c_uint(time_limit), b_bin_path, byref(fw_ret))
    _htsmlCheckReturn(ret)
    return ret

@convertStrBytes
def htSmlVbiosUpgrade(device_id, time_limit, bin_path):
    # Will take effect after reboot
    upgrade_arg = c_htSmlVbiosUpgradeArg_t()
    upgrade_arg.timeLimit = c_uint(time_limit)
    upgrade_arg.vbiosBinPath = bin_path
    upgrade_arg.forceUpgrade = c_int(0)
    fn = _htsmlGetFunctionPointer("htSmlVbiosUpgrade")
    ret = fn(c_uint(device_id), byref(upgrade_arg))
    _htsmlCheckReturn(ret)
    return ret

def htSmlFunctionLevelReset(device_id):
    fn = _htsmlGetFunctionPointer("htSmlFunctionLevelReset")
    ret = fn(c_uint(device_id))
    _htsmlCheckReturn(ret)
    return ret

def htSmlFunctionLevelResetVfFromPf(device_id):
    fn = _htsmlGetFunctionPointer("htSmlFunctionLevelResetVfFromPf")
    ret = fn(c_uint(device_id))
    _htsmlCheckReturn(ret)
    return ret

def htSmlSetUnlockKey(device_id, key):
    b_key = c_char_p(key.encode("utf-8"))
    fn = _htsmlGetFunctionPointer("htSmlSetUnlockKey")
    ret = fn(c_uint(device_id), b_key)
    _htsmlCheckReturn(ret)
    return ret

def htSmlSetCpuAffinity(device_id):
    fn = _htsmlGetFunctionPointer("htSmlSetCpuAffinity")
    ret = fn(c_uint(device_id))
    _htsmlCheckReturn(ret)
    return ret

def htSmlClearCpuAffinity(device_id):
    fn = _htsmlGetFunctionPointer("htSmlClearCpuAffinity")
    ret = fn(c_uint(device_id))
    _htsmlCheckReturn(ret)
    return ret

def htSmlReset(device_id):
    fn = _htsmlGetFunctionPointer("htSmlReset")
    ret = fn(c_uint(device_id))
    _htsmlCheckReturn(ret)
    return ret

def htSmlForceReset(device_id):
    fn = _htsmlGetFunctionPointer("htSmlForceReset")
    ret = fn(c_uint(device_id))
    _htsmlCheckReturn(ret)
    return ret

def htSmlSetPciSpeed(device_id, pci_gen):
    # Will take effect after reboot
    fn = _htsmlGetFunctionPointer("htSmlSetPciSpeed")
    ret = fn(c_uint(device_id), _htSmlPciGen_t(pci_gen))
    _htsmlCheckReturn(ret)
    return ret

def htSmlSetPciDelay(device_id, delay):
    fn = _htsmlGetFunctionPointer("htSmlSetPciDelay")
    ret = fn(c_uint(device_id), c_uint(delay))
    _htsmlCheckReturn(ret)
    return ret

def htSmlSetFwLoglevel(device_id, fw_ip, level):
    fn = _htsmlGetFunctionPointer("htSmlSetFwLoglevel")
    ret = fn(c_uint(device_id), _htSmlFwIpName_t(fw_ip), _htSmlLoglevel_t(level))
    _htsmlCheckReturn(ret)
    return ret

def htSmlSetCuUsageToggle(device_id, toggle):
    fn = _htsmlGetFunctionPointer("htSmlSetCuUsageToggle")
    ret = fn(c_uint(device_id), c_uint(toggle))
    _htsmlCheckReturn(ret)
    return ret

def htSmlSetEccState(device_id, state):
    # Will take effect after reboot
    fn = _htsmlGetFunctionPointer("htSmlSetEccState")
    ret = fn(c_uint(device_id), c_uint(state))
    _htsmlCheckReturn(ret)
    return ret

def htSmlGetMarsLinkState(device_id):
    fn = _htsmlGetFunctionPointer("htSmlGetMarsLinkState")
    htlkStateCode = _htSmlMarsLinkState_t()
    entry = []
    htlk_state = (c_char * 128)(*entry)
    size = c_uint(128)
    ret = fn(c_uint(device_id), byref(htlkStateCode), byref(htlk_state), byref(size))
    _htsmlCheckReturn(ret)
    return htlkStateCode.value

def htSmlGetMarsLinkPortState(device_id):
    fn = _htsmlGetFunctionPointer("htSmlGetMarsLinkPortState")
    entry = []
    htlk_port_states = (_htSmlHtlkPortState_t * HTSML_MARS_LINK_NUM)(*entry)
    size = c_uint(HTSML_MARS_LINK_NUM)
    ret = fn(c_uint(device_id), byref(htlk_port_states), byref(size))
    _htsmlCheckReturn(ret)
    return [state for state in htlk_port_states]

def htSmlSetMarsLinkState(device_id, state):
    fn = _htsmlGetFunctionPointer("htSmlSetMarsLinkState")
    ret = fn(c_uint(device_id, c_uint(state)))
    _htsmlCheckReturn(ret)
    return ret

def htSmlGetPciMmioState(device_id):
    fn = _htsmlGetFunctionPointer("htSmlGetPciMmioState")
    state = c_uint()
    ret = fn(c_uint(device_id), byref(state))
    _htsmlCheckReturn(ret)
    return state.value

def htSmlGetPciEventInfo(device_id, event_type):
    fn = _htsmlGetFunctionPointer("htSmlGetPciEventInfo")
    entry = []
    event_infos = (c_htSmlPciEventInfo_t * 2)(*entry)
    size = c_uint(2)
    ret = fn(c_uint(device_id), _htSmlPciEventType_t(event_type), byref(event_infos), byref(size))
    _htsmlCheckReturn(ret)
    return event_infos

def htSmlGetDeviceIsaVersion(device_id):
    fn = _htsmlGetFunctionPointer("htSmlGetDeviceIsaVersion")
    isaVersion = c_int(0)
    ret = fn(c_uint(device_id), byref(isaVersion))
    _htsmlCheckReturn(ret)
    return isaVersion.value

def htSmlGetDeviceUnavailableReason(device_id):
    fn = _htsmlGetFunctionPointer("htSmlGetDeviceUnavailableReason")
    reason = c_htSmlDeviceUnavailableReasonInfo_t()
    ret = fn(c_uint(device_id), byref(reason))
    _htsmlCheckReturn(ret)
    return reason

def htSmlGetTotalEccErrors(device_id):
    fn = _htsmlGetFunctionPointer("htSmlGetTotalEccErrors")
    eccCounts = c_htSmlEccErrorCount_t()
    ret = fn(c_uint(device_id), byref(eccCounts))
    _htsmlCheckReturn(ret)
    return htsmlStructToFriendlyObject(eccCounts)

def htSmlGetMarsLinkTopo(device_id):
    fn = _htsmlGetFunctionPointer("htSmlGetMarsLinkTopo")
    topoInfo = c_htSmlMarsLinkTopo_t()
    ret = fn(c_uint(device_id), byref(topoInfo))
    _htsmlCheckReturn(ret)
    return htsmlStructToFriendlyObject(topoInfo)

def htSmlGetOpMode():
    fn = _htsmlGetFunctionPointer("htSmlGetOpMode")
    op_mode = c_int(0)
    ret = fn(byref(op_mode))
    _htsmlCheckReturn(ret)
    return op_mode.value

def htSmlSetOpMode(op_mode):
    fn = _htsmlGetFunctionPointer("htSmlSetOpMode")
    ret = fn(c_uint(op_mode))
    _htsmlCheckReturn(ret)
    return ret

def htSmlGetLocalAndRemoteUuid():
    entry = []
    local = (c_char * 64)(*entry)
    remote = (c_char * 64)(*entry)
    size = c_uint(64)
    fn = _htsmlGetFunctionPointer("htSmlGetLocalAndRemoteUuid")
    ret = fn(byref(local), byref(remote), byref(size))
    _htsmlCheckReturn(ret)
    return (local.value.decode("utf-8"), remote.value.decode("utf-8"))

def htSmlGetLocalAndMultipleRemoteUuid():
    entry = []
    local = (c_char * 64)(*entry)
    remotes = (c_char_p * 10)(*entry)
    for i in range(10):
        remotes[i] = b' '
    uuid_size = c_uint(64)
    remote_size = c_uint(10)
    fn = _htsmlGetFunctionPointer("htSmlGetLocalAndMultipleRemoteUuid")
    ret = fn(byref(local), byref(remotes), byref(remote_size), byref(uuid_size))
    _htsmlCheckReturn(ret)
    return (local.value.decode("utf-8"), [remote.decode("utf-8") for remote in remotes[:remote_size.value]])

def htSmlGetFanSpeedInfo(device_id):
    rpm = c_uint(0)
    pwm = c_uint(0)
    fn = _htsmlGetFunctionPointer("htSmlGetFanSpeedInfo")
    ret = fn(c_uint(device_id), byref(rpm), byref(pwm))
    _htsmlCheckReturn(ret)
    return (rpm.value, pwm.value)

def htSmlGetDeviceBoardId(device_id):
    board_id = c_int(0)
    fn = _htsmlGetFunctionPointer("htSmlGetDeviceBoardId")
    return fn(c_uint(device_id))

def htSmlGetEthThroughput(device_id):
    throughput = c_htSmlEthThroughput_t()
    fn = _htsmlGetFunctionPointer("htSmlGetEthThroughput")
    ret = fn(c_uint(device_id), byref(throughput))
    _htsmlCheckReturn(ret)
    return throughput

def htSmlGetClocksThrottleDuration(device_id, throttle_type):
    duration = c_ulong()
    fn = _htsmlGetFunctionPointer("htSmlGetClocksThrottleDuration")
    ret = fn(c_uint(device_id), _htSmlClockThrottleType(throttle_type), byref(duration))
    _htsmlCheckReturn(ret)
    return duration.value

def htSmlGetTotalEnergyConsumption(device_id):
    energy = c_ulonglong()
    fn = _htsmlGetFunctionPointer("htSmlGetTotalEnergyConsumption")
    ret = fn(c_uint(device_id), byref(energy))
    _htsmlCheckReturn(ret)
    return energy.value

@convertStrBytes
def htSmlGetErrorString(result):
    fn = _htsmlGetFunctionPointer("htSmlGetErrorString")
    fn.restype = c_char_p # otherwise return is an int
    ret = fn(_htsmlReturn_t(result))
    return ret
