# API 覆盖率清单 — pynvml-mars

**覆盖率：26/38（68.4%）** —— 分母 = 本适配实现的公开函数面（38 个：32 个模块函数 +
6 个写接口 stub）；分子 = 对 libhtsml 真实生效的函数（26 个）。不支持项 12 个全部为
平台无对应物或有意裁剪（逐条原因见下），无「未知」项。

验证环境：离线真卡机（2× Mars GPU，libhtsml 2.3.4 / SDK 3.10.2.6 / py3.12）。
复现：`bash mars/tests/run_all.sh`（主套件）+ `bash mars/tests/run_all.sh --load`（负载套件）。
测试代码：`mars/tests/`（test_error_contract / test_error_mapping / test_api_contract /
test_load_dynamic）。

## 背景：上游函数面

上游 nvidia-ml-py 13.620.70（PyPI sdist，无 GitHub 源码仓库）含 **433 个 `nvml*` 函数**。
本适配为清洁室实现，只覆盖 GPU 发现/监控/只读面（38 个，占上游面 8.8%）；其余为管理类
写接口、vGPU/MIG/NVLink/单元级/事件/ fabric 等族系，平台无对应物或不在消费侧关键路径
（有意裁剪）。

## 支持清单（26/38，真机验证）

| # | 函数 | 说明 | 验证方式/结果 |
|---|---|---|---|
| 1 | `nvmlInit` | 初始化（幂等） | test_api_contract：init/重 init 无 ALREADY_INITIALIZED |
| 2 | `nvmlInitWithFlags` | flags 接受并忽略 | 同上 |
| 3 | `nvmlShutdown` | 软实现（libhtsml 无 shutdown 入口，清标志位） | 同上 + shutdown 后调用报 UNINITIALIZED |
| 4 | `nvmlSystemGetDriverVersion` | 平台栈版本（NVML 驱动版本类比） | 返回非空字符串 |
| 5 | `nvmlErrorString` | 错误码→字符串表 | test_error_contract 逐项 |
| 6 | `nvmlExceptionClass` | 错误码→异常子类（契约辅助） | test_error_contract |
| 7 | `nvmlDeviceGetCount` | 设备枚举 | 真机 = 2 |
| 8 | `nvmlDeviceGetHandleByIndex` | 索引句柄（含越界 INVALID_ARGUMENT） | test_api_contract |
| 9 | `nvmlDeviceGetHandleByUUID` | UUID 句柄（str/bytes，未找到 NOT_FOUND） | UUID 往返一致 |
| 10 | `nvmlDeviceGetHandleByPciBusId` | PCI 句柄（busId/busIdLegacy，未找到 NOT_FOUND） | 往返一致 |
| 11 | `nvmlDeviceGetName` | 设备名（≤96 字节契约） | 非空 |
| 12 | `nvmlDeviceGetUUID` | 设备 UUID | 非空、往返一致 |
| 13 | `nvmlDeviceGetIndex` | 句柄索引 | 与枚举一致 |
| 14 | `nvmlDeviceGetBrand` | 恒 NVML_BRAND_UNKNOWN（平台 brand 无 NVML 枚举对应，AGENTS.md §5.6） | 语义映射验证 |
| 15 | `nvmlDeviceGetSerial` | 板卡序列号 | 非空 |
| 16 | `nvmlDeviceGetPciInfo` | PCI 信息（domain/bus/device/busId/busIdLegacy/pciDeviceId，sysfs 对拍设备 ID） | 字段一致 |
| 17 | `nvmlDeviceGetPciInfo_v3` | 与 v1 同面 | 与 v1 逐字段一致 |
| 18 | `nvmlDeviceGetMemoryInfo` | 显存（KB→字节换算，AGENTS.md §5.1；free=total-used） | total>0、%1024==0、与 ht-smi 基线对拍 |
| 19 | `nvmlDeviceGetUtilizationRates` | CU 利用率（memory 字段恒 0，平台无显存控制器利用率） | 负载下 gpu 0→96%（test_load_dynamic） |
| 20 | `nvmlDeviceGetTemperature` | GPU 传感器温度（°C；其余传感器 INVALID_ARGUMENT） | 0<t<120，与 ht-smi 一致 |
| 21 | `nvmlDeviceGetTemperatureV1` | v1 温度入口 | 与 v0 一致 |
| 22 | `nvmlDeviceGetClockInfo` | 时钟（SM→CORE / MEM→MEM / VIDEO→ENCODER，AGENTS.md §5.2；非法类型 INVALID_ARGUMENT） | idle 三域 >0；负载下 SM 437→1134 MHz |
| 23 | `nvmlDeviceGetCurrentClocksThrottleReasons` | 节流原因位掩码（过流/过压折入 HwSlowdown） | idle = 0 |
| 24 | `nvmlDeviceGetComputeRunningProcesses` | 逐进程显存（定容数组按 gpuNumber 截断 + bdf 过滤，字节单位，AGENTS.md §5.3） | 负载下 pid+显存与设备级增量吻合 |
| 25 | `nvmlDeviceGetGraphicsRunningProcesses` | 同计算进程集（平台不区分图形/计算） | 与 #24 一致 |
| 26 | `nvmlDeviceGetPowerUsage` | 整板功耗（mW，功率轨求和） | idle 42 W，负载 303 W |

非函数契约面（同样入测试）：`NVMLError`（含 30 个 `NVMLError_<CamelName>` 子类、
value 相等语义、`nvmlExceptionClass` 映射）、`NVMLLibraryMismatchError`、结果对象
（nvmlMemory_t / nvmlUtilization_t / nvmlProcessInfo_t / nvmlPciInfo_t）、`nvmlDevice_t`
句柄、全部错误码/时钟/温度/节流常量值、`nvml` 别名模块（全量再导出）、`from pynvml
import *` 导出面 —— test_error_contract.py / test_api_contract.py 逐项覆盖。

## 不支持清单（12/38，逐条原因）

| # | 函数 | 原因 | 错误契约 |
|---|---|---|---|
| 1 | `nvmlSystemGetCudaDriverVersion` | 平台无 CUDA 驱动版本概念（消费方回退 nvmlSystemGetDriverVersion 或 torch） | NOT_SUPPORTED |
| 2 | `nvmlSystemGetCudaDriverVersion_v2` | 同上 | NOT_SUPPORTED |
| 3 | `nvmlDeviceGetCudaComputeCapability` | 契约版本 13.620.70 存在此函数（上游 sdist 实证），但平台无 CUDA 计算能力概念（消费方回退 torch）；本轮测试新增显式 stub（此前缺失会 AttributeError） | NOT_SUPPORTED |
| 4 | `nvmlDeviceGetBoardPartNumber` | libhtsml 无干净 part-number 字段 | NOT_SUPPORTED |
| 5 | `nvmlDeviceGetPciInfoExt` | libhtsml 无扩展 PCI 信息字段 | NOT_SUPPORTED |
| 6 | `nvmlDeviceGetPcieThroughput` | libhtsml 无 PCIe 吞吐量对应字段 | NOT_SUPPORTED |
| 7 | `nvmlDeviceGetFanSpeed` | 管理类面不在平台 API（Mars 管理面经 ht-smi 等工具） | NOT_SUPPORTED |
| 8 | `nvmlDeviceGetFanSpeedRPM` | 同上 | NOT_SUPPORTED |
| 9 | `nvmlDeviceGetPersistenceMode` | 同上（读类裁剪） | NOT_SUPPORTED |
| 10 | `nvmlDeviceSetPersistenceMode` | 同上（写类裁剪） | NOT_SUPPORTED |
| 11 | `nvmlDeviceSetFanSpeed_v2` | 同上（写类裁剪） | NOT_SUPPORTED |
| 12 | `nvmlDeviceSetFanControlPolicy` | 同上（写类裁剪） | NOT_SUPPORTED |

未实现面（上游 433 − 本面 38 = 395 个函数）：管理类写接口全集（功耗/时钟/ECC/vBIOS/
复位设置等）、vGPU/MIG/GPU Instance、NVLink、单元级（Unit）、事件/注册回调、fabric、
Confidential Computing 等族系——平台无对应物或不在 GPU 发现/监控消费侧关键路径，
属有意裁剪（上游函数亦多依赖 NVIDIA 专有硬件语义）。

## 上游测试套件可跑面评估

上游 nvidia-ml-py 13.620.70 **无正式测试套件**（sdist 仅 setup.py / pynvml.py /
example.py / README.txt，无 tests/ 目录、无 pytest 文件）。最接近的可运行面：

| 上游面 | Mars 侧可跑性 | 原因 |
|---|---|---|
| README.txt doctest（19 行 `>>>`，PyPI 描述自注 system-dependent） | 不可跑 | 需真实 NVIDIA GPU + libnvidia-ml；且示例输出（如 Tesla K40c 设备名）与平台不符 |
| example.py 演示脚本（170 行） | 不可跑（原样） | 使用 NVML_GPU_VIRTUALIZATION_MODE_* 等本面未实现常量与 vGPU/ECC/vBIOS 族函数；设计目标为 NVIDIA GPU |
| 正式单元测试 | 不存在 | 上游未提供 |

替代口径：本仓库 `mars/tests/` 按契约面逐函数验证（支持面真机调用 + 不支持面错误
契约断言），覆盖等价于上游「API 契约测试」在 Mars 平台的可运行部分。

## 已知语义限制（支持面内的诚实缺口）

- `GetUtilizationRates().memory` 恒 0（平台无显存控制器利用率对应物）。
- `GetBrand` 恒 UNKNOWN（平台 brand 原始值与 NVML 枚举不可通约）。
- 时钟 VIDEO→ENCODER 为最近似映射（NVML VIDEO 语义=视频引擎，平台分 ENCODER/DECODER 两域）。
- `nvmlShutdown` 为软实现（库保持加载；重 init 可再初始化）。
- 逐进程显存单位（字节）为本 SDK 实测校准；SDK 升级需复校准（AGENTS.md §7）。
