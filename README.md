# pynvml-mars

## 概述

`pynvml`（NVIDIA Management Library 的 Python 绑定，上游 [nvidia-ml-py](https://github.com/NVIDIA/nvidia-ml-py)，BSD-3-Clause）在 **Mars HTHPCC 平台**的适配实现：以与上游一致的模块级 API（`import pynvml` 即用）对接 Mars 管理库 **libhtsml**（经 SDK `htsml-devel` 包的 pyhtsml 绑定，已随本仓库 vendor），让依赖 NVML 做 GPU 发现/监控/遥测的框架（推理引擎、基准工具、集群管理）在 Mars GPU 上无需改动即可工作。

本仓库为**清洁室适配**（clean-room）：仅对齐上游公开 API 契约（nvidia-ml-py 13.620.70），不复制其源码。

- 上游：nvidia-ml-py（BSD-3-Clause，API 契约参照）
- 底座：Mars 管理库 libhtsml + pyhtsml 2.3.4（vendor 于 `python/pynvml_mars/_vendor/`）
- mars 版本标识：`pynvml13.620.70-hpcc3.10.2.6`

## 特性

**支持（设备发现 / 监控 / 只读面）**：

| 面 | API |
|---|---|
| 生命周期 | `nvmlInit` / `nvmlInitWithFlags` / `nvmlShutdown` / `nvmlSystemGetDriverVersion` |
| 枚举与句柄 | `nvmlDeviceGetCount` / `HandleByIndex` / `HandleByUUID` / `HandleByPciBusId` |
| 设备信息 | `GetName` / `GetUUID` / `GetIndex` / `GetSerial` / `GetBrand` / `GetPciInfo(_v3)`（含 `busId`/`busIdLegacy`） |
| 监控 | `GetMemoryInfo`（字节）/ `GetUtilizationRates` / `GetTemperature` / `GetClockInfo`（SM/MEM/VIDEO）/ `GetCurrentClocksThrottleReasons` / `GetComputeRunningProcesses`（pid+name+显存字节）/ `GetPowerUsage`（mW） |
| 错误契约 | `NVMLError`（上游错误码表）/ `nvmlErrorString`；未初始化/非法句柄/不支持面均有明确错误 |
| 别名模块 | `nvml`（`from pynvml import *` 全量再导出） |

**不支持（平台无对应物，明确报 `NVML_ERROR_NOT_SUPPORTED`/`INVALID_ARGUMENT`）**：

- 管理类写接口（风扇/持久化模式/应用时钟设置等）——Mars 管理面经 ht-smi 等工具，不经此 API；
- `nvmlSystemGetCudaDriverVersion(_v2)`——平台无 CUDA 驱动版本概念（消费方应回退 `nvmlSystemGetDriverVersion` 或 torch）；
- `nvmlDeviceGetCudaComputeCapability`——与契约版本 nvidia-ml-py 13.620.70 行为一致（该版本亦无此函数，消费方回退 torch）；
- `GetPcieThroughput` / `GetBoardPartNumber` / 风扇转速——libhtsml 无干净对应字段。

**已知语义映射**（真机校准，详见 AGENTS.md §5/§6）：`GetUtilizationRates().memory` 恒 0（平台无显存控制器利用率对应物）；`GetBrand` 恒 `NVML_BRAND_UNKNOWN`；节流原因按语义近似映射（过流/过压折入 HwSlowdown）。

## 编译

纯 Python，无需编译。构建 wheel：

```bash
python3 setup.py bdist_wheel   # 产出 dist/pynvml_mars-<版本>+pynvml13.620.70.hpcc<SDK>-py3-none-any.whl
```

前置：Python >= 3.8；运行机需 Mars 驱动（`/opt/htdriver/lib/libhtsml.so`，ht-smi 同机即在位）。

## 验证

离线真卡机（2× Mars GPU，SDK 3.10.2.6，torch 2.13.0+mars，py3.12）：

- 静态探针：生命周期（未初始化错误契约/init/shutdown/重 init）、双卡枚举、名称/UUID/序列号/PCI（设备 ID 与 sysfs 一致）、显存（与 ht-smi 基线一致）、温度/时钟/节流/功耗、句柄 UUID 往返、非法参数错误——全过。
- 负载探针：matmul 负载下利用率 0%→96%、核心时钟 437→1134 MHz、功耗 42→303 W、显存增量与逐进程显存（字节）同设备级增量吻合。
- 消费侧 e2e：SGLang-Omni `check-gpu` 从 "NVML Shared Library Not Found" 变为完整 GPU 清单（名称/显存/UUID/PCI）。

逐项数据见 AGENTS.md §6。

## 运行

```bash
# 安装（与已装 nvidia-ml-py 冲突时先卸载后者）
pip uninstall -y nvidia-ml-py
pip install pynvml_mars-*.whl

# 使用
import pynvml
pynvml.nvmlInit()
print(pynvml.nvmlDeviceGetCount())
h = pynvml.nvmlDeviceGetHandleByIndex(0)
print(pynvml.nvmlDeviceGetName(h), pynvml.nvmlDeviceGetMemoryInfo(h).total)
pynvml.nvmlShutdown()
```

## Release 情况

各版本以 tag 发布，预编译 wheel（py3-none-any，含 vendor pyhtsml）见附件；见 [Releases](../../releases) 页。
许可：本适配层代码见仓库 LICENSE；上游 nvidia-ml-py 为 BSD-3-Clause；vendor 的 pyhtsml 为 Mars 管理库官方 Python 绑定（SDK htsml-devel 包内分发）。

## Disclaimer / 免责声明

本仓库代码基于上游开源项目适配修改，仅供研究测试使用。运行产生的任何系统异常、GPU 硬件损坏、数据丢失等风险，均由使用者自行承担，仓库维护者不承担相关责任。使用即表示同意本声明。联系邮箱：labelnet@foxmail.com。
