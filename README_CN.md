# pynvml-mars

[English](README.md)

## 1. 概述

1. **上游项目**：`pynvml` 是 NVIDIA Management Library 的 Python 绑定（上游
   项目 nvidia-ml-py，经 PyPI 分发，BSD-3-Clause），提供 GPU 发现/监控/遥测
   API，供框架（推理引擎、基准工具、集群管理）做 GPU 感知运行。
2. **本仓库**：pynvml API 契约向 Mars HTHPCC 平台的适配实现，对接 Mars 管理库
   **libhtsml**（经 SDK `htsml-devel` 包的 pyhtsml 绑定，已随本仓库 vendor），
   让依赖 NVML 做 GPU 发现/监控/遥测的框架在 Mars GPU 上无需改动即可工作。
3. **清洁室适配**：仅对齐上游公开 API 契约（函数签名/返回结构/错误码表/常量值，
   对齐 nvidia-ml-py 13.620.70），不复制上游源码。

> 上游：nvidia-ml-py（BSD-3-Clause，API 契约参照，经 PyPI 分发——无上游源码
> 仓库）。底座：libhtsml（Mars 管理库，驱动包提供）+ pyhtsml 2.3.4（vendor 于
> `python/pynvml_mars/_vendor/`）。

### 版本

| 分支 | 版本 | 特性要点 |
|---|---|---|
| `main`（默认） | nvidia-ml-py 13.620.70（API 契约） | 当前版本线：设备发现/监控/只读面清洁室适配；HTSML→NVML 错误映射；`nvml` 别名模块；纯 Python wheel；含发布后契约修正与延迟基线 |
| `13.620.70` | 13.620.70 | 承载 13.620.70 基线的版本分支（tag `v13.620.70`） |

> 版本线与发布标识（含 SDK 版本）见 [AGENTS.md](AGENTS.md) 与 tags；本节只记上游版本，
> README 全文不出现 SDK 版本号。

## 2. 特性

**支持（设备发现 / 监控 / 只读面）**：

1. 生命周期：`nvmlInit` / `nvmlInitWithFlags` / `nvmlShutdown` /
   `nvmlSystemGetDriverVersion`
2. 枚举与句柄：`nvmlDeviceGetCount` / `HandleByIndex` / `HandleByUUID` /
   `HandleByPciBusId`
3. 设备信息：`GetName` / `GetUUID` / `GetIndex` / `GetSerial` / `GetBrand` /
   `GetPciInfo(_v3)`（含 `busId`/`busIdLegacy`）
4. 监控：`GetMemoryInfo`（字节）/ `GetUtilizationRates` / `GetTemperature` /
   `GetClockInfo`（SM/MEM/VIDEO）/ `GetCurrentClocksThrottleReasons` /
   `GetComputeRunningProcesses`（pid+name+显存字节）/ `GetPowerUsage`（mW）
5. 错误契约：`NVMLError`（上游错误码表 + 逐码异常子类）/ `nvmlErrorString` /
   `nvmlExceptionClass`；未初始化/非法句柄/不支持面均有明确错误
6. 别名模块：`nvml`（`from pynvml import *` 全量再导出）

**不支持（平台无对应物，明确报 `NVML_ERROR_NOT_SUPPORTED`/`INVALID_ARGUMENT`）**：

1. 管理类写接口（风扇/持久化模式/应用时钟设置等）——Mars 管理面经 ht-smi 等
   工具，不经此 API
2. `nvmlSystemGetCudaDriverVersion(_v2)`——平台无 CUDA 驱动版本概念（消费方应
   回退 `nvmlSystemGetDriverVersion` 或 torch）
3. `nvmlDeviceGetCudaComputeCapability`——契约版本存在此函数，但平台无 CUDA
   计算能力概念（消费方回退 torch）
4. `GetPcieThroughput` / `GetBoardPartNumber` / `GetPciInfoExt` / 风扇转速——
   libhtsml 无干净对应字段

**已知语义映射**（真机校准，详见 [AGENTS.md](AGENTS.md) §5/§6）：
`GetUtilizationRates().memory` 恒 0（平台无显存控制器利用率对应物）；`GetBrand`
恒 `NVML_BRAND_UNKNOWN`；节流原因按语义近似映射（过流/过压折入 HwSlowdown）。

## 3. 功能

核心能力：GPU 感知框架零改动接入 Mars GPU 的管理面。

1. **设备发现**：枚举/名称/UUID/序列号/PCI 拓扑（含 sysfs 设备 ID 对拍），供
   推理引擎与基准工具做设备选择
2. **监控遥测**：显存（字节口径）/利用率/温度/时钟/节流原因/功耗/逐进程显存，
   供监控面板与调度器采集
3. **错误契约**：未初始化/非法参数/不支持面均抛 `NVMLError` 并携带上游错误码，
   支持逐码子类精确捕获（`except NVMLError_Uninitialized` 等）

**测试覆盖**（逐项清单见
[mars/reports/api-coverage.md](mars/reports/api-coverage.md)，测试代码见
[mars/tests/](mars/tests/)）：

| 覆盖类别 | 结论 | 清单 |
|---|---|---|
| 函数 API | 26/38（68.4%）对 libhtsml 真实生效；12 个不支持项全部为平台无对应物/有意裁剪（逐条原因见清单）；上游全函数面 433 个，本适配覆盖设备发现/监控/只读面 | [api-coverage.md](mars/reports/api-coverage.md) |
| 错误契约 | 30 个错误码值、逐码异常子类、HTSML→NVML 映射表 10 项逐条核对——全过 | mars/tests/test_error_contract.py、test_error_mapping.py |
| 动态负载 | matmul 负载下利用率/核心时钟/功耗/显存/逐进程显存响应一致——全过 | mars/tests/test_load_dynamic.py |

## 4. 提示词

复制以下提示词给 AI agent（完整版与约束见 [mars/PROMPT.md](mars/PROMPT.md)）：

```text
在 Mars HTHPCC 真机上部署 pynvml-mars：
1. 检测 /opt/htdriver/lib/libhtsml.so 在位、ht-smi 查 GPU 空闲；
2. git clone https://github.com/mzyuan-metax/pynvml-mars.git，
   MARS_SDK_VERSION=<SDK版本> python3 setup.py bdist_wheel 构建纯 Python wheel；
3. bash mars/scripts/install_deps.sh <wheelhouse> 离线装依赖，
   pip uninstall -y nvidia-ml-py 后 pip install dist/pynvml_mars-*.whl；
4. 运行 Demo：nvmlInit → nvmlDeviceGetCount → 逐卡 GetName/GetMemoryInfo/GetUUID → nvmlShutdown；
5. 功能测试：bash mars/tests/run_all.sh（主套件）；负载套件加 --load（GPU1+flock 排队）。
```

## 5. 编译

纯 Python，无需编译。构建 wheel：

```bash
MARS_SDK_VERSION=<SDK版本> python3 setup.py bdist_wheel
```

前置：Python >= 3.8；运行机需 Mars 驱动（`/opt/htdriver/lib/libhtsml.so`，
ht-smi 同机即在位）。环境细节与完整命令见 [AGENTS.md](AGENTS.md) §4。

## 6. 验证

```bash
bash mars/scripts/install_deps.sh <wheelhouse>   # 离线装构建/测试依赖
bash mars/tests/run_all.sh                       # 主套件（错误契约/错误映射/API 契约）
bash mars/tests/run_all.sh --load                # + 动态负载套件（GPU1 + flock 排队）
```

测试条件：Mars 驱动在位 + 至少 1 张 Mars GPU 可见；主套件只走 CPU/libhtsml
管理路径（不占 GPU 计算），libhtsml 缺失时设备类测试自动 skip；负载套件需
torch 并按共享机纪律排队限卡。逐项实测数据与方法见
[AGENTS.md](AGENTS.md) §6。

## 7. 运行（Demo）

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

更多用法（句柄往返/逐进程显存/负载监控）见 `mars/PROMPT.md` 与仓库根探针脚本
（`probe_pynvml_mars.py` / `probe_active_load.py`）；契约调用时延基线见
[mars/PERF.md](mars/PERF.md)。

## 8. Requirements

1. **硬件**：Mars GPU（管理库 libhtsml 由驱动包提供）
2. **软件门槛**：HTHPCC SDK ≥ 3.10.2.6（pyhtsml 2.3.4 配套校准；SDK 升级需同步
   vendor 并复跑验证门禁）；Mars 驱动在位（`/opt/htdriver/lib/libhtsml.so`）
3. **Python**：>= 3.8

| 依赖 | 版本 | 说明 |
|---|---|---|
| pyhtsml | 2.3.4 | vendor 于 `python/pynvml_mars/_vendor/`（SDK htsml-devel 包内绑定，随 wheel 分发） |
| libhtsml | 2.x（驱动包） | 非 pip 依赖，Mars 驱动提供 |
| pytest | >= 8 | 仅测试依赖（离线 wheelhouse 安装） |

运行时依赖：无（纯 Python 标准库）。依赖文件
[mars/requirements.txt](mars/requirements.txt)，安装脚本
[mars/scripts/install_deps.sh](mars/scripts/install_deps.sh)（离线感知）。

## 9. Release 情况

1. 各版本以 tag 发布，预编译 wheel（py3-none-any，含 vendor pyhtsml）见附件；
   见 [Releases](https://github.com/mzyuan-metax/pynvml-mars/releases) 页
2. 许可：本适配层代码见仓库 LICENSE；上游 nvidia-ml-py 为 BSD-3-Clause；
   vendor 的 pyhtsml 为 Mars 管理库官方 Python 绑定（SDK htsml-devel 包内分发）

## Disclaimer / 免责声明

本仓库代码基于上游开源项目适配修改，仅供研究测试使用。运行产生的任何系统异常、GPU 硬件损坏、数据丢失等风险，均由使用者自行承担，仓库维护者不承担相关责任。使用即表示同意本声明。联系邮箱：labelnet@foxmail.com。

The code in this repository is adapted from upstream open-source projects for research and testing only. Users shall bear all risks including system exceptions, GPU hardware damage, data loss, etc. The maintainers are not liable for any damages. By using this code, you agree to this disclaimer. Contact: labelnet@foxmail.com.