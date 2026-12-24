# AGENTS.md — pynvml-mars

> 面向 AI agent 与开发者：本仓库是什么、如何构建/适配、真卡验证结果与已知限制。
> 本仓库内容零厂商源栈标识，统一 **hpcc / mars / ht** 口径。

## 1. 仓库概述

- **项目**：pynvml-mars = `pynvml`（NVIDIA Management Library Python 绑定，上游 nvidia-ml-py）在 Mars HTHPCC 的适配实现，对接 Mars 管理库 libhtsml。
- **API 契约**：nvidia-ml-py **13.620.70**（BSD-3-Clause）。清洁室适配：仅对齐公开 API 契约，不复制上游源码。
- **底座**：libhtsml（Mars 管理库，驱动包提供 `/opt/htdriver/lib/libhtsml.so`）+ pyhtsml 2.3.4（SDK `htsml-devel` 包内 Python 绑定，vendor 于本仓库）。
- **mars 版本标识**：`pynvml13.620.70-hpcc3.10.2.6`（wheel 本地版本段 `+pynvml13.620.70.hpcc3.10.2.6`，点分隔——wheel 文件名字段禁 `-`）。
- **目标栈**：Mars HTHPCC（htcore 架构）；纯 Python wheel（py3-none-any），Python >= 3.8。

## 2. 迁移规则与工具

- **清洁室适配**：`pynvml.py` 为按上游 API 契约重写的模块（函数签名/返回结构/错误码表/常量值对齐 nvidia-ml-py 13.620.70），非源码派生。
- **vendor 规则**：`python/pynvml_mars/_vendor/pyhtsml/` = SDK htsml-devel 包内 pyhtsml 2.3.4 原样拷贝（`__init__.py`/`htsml.py`/`htsml_extension.py`/`htsml_mcm.py`）；SDK 升级时同步版本并复跑验证门禁。
- **错误映射**：HTSML 错误码 → NVML 错误码表在 `backend.py::_HTSML_TO_NVML`（NO_DEVICE→GPU_NOT_FOUND、OPERATION_NOT_SUPPORT→NOT_SUPPORTED、LOAD_DLL_FAILURE→LIBRARY_NOT_FOUND 等）。
- 命名转换/发布规范参照本地 `mars-hpcc-github` / `mars-hpcc-convert` 技能。

## 3. 目录结构

| 路径 | 说明 |
|---|---|
| `python/pynvml.py` | 主适配模块（API 契约层：常量/错误类/结果对象/句柄/全部函数） |
| `python/nvml.py` | 别名模块（`from pynvml import *`） |
| `python/pynvml_mars/backend.py` | 底座桥接：pyhtsml 调用封装、错误映射、init 状态、结构体归一化 |
| `python/pynvml_mars/_vendor/pyhtsml/` | vendor 的 pyhtsml 2.3.4（SDK 原版） |
| `probe_pynvml_mars.py` | 静态探针（错误契约/枚举/监控面全量，含原始值打印） |
| `probe_active_load.py` | 负载探针（后台 torch 负载下验证利用率/时钟/功耗/逐进程显存） |
| `setup.py` | wheel 构建（py_modules + packages，版本段派生自 MARS_SDK_VERSION 环境变量） |
| `mars/PROMPT.md` | 完整提示词（环境检测/构建/安装/Demo/测试） |
| `mars/requirements.txt` | 依赖单一事实源（运行时无依赖；pytest 仅测试） |
| `mars/reports/api-coverage.md` | 函数 API 覆盖率清单（26/38，不支持项逐条原因） |
| `mars/tests/` | 功能测试套件（一键 `run_all.sh`；错误契约/错误映射/API 契约/动态负载） |
| `mars/scripts/install_deps.sh` | 依赖安装（离线感知：wheelhouse --no-index） |

注：本仓库为清洁室适配，上游 nvidia-ml-py 经 PyPI 分发（sdist 仅 README.txt，无 GitHub
源码仓库）——仓内无上游 README 可备份（`mars/README.orig.md` 不适用）；README 为本仓
原创十节文档。

## 4. 构建指南

```bash
# 纯 Python，无编译链依赖；SDK 版本进 wheel 本地版本段：
MARS_SDK_VERSION=3.10.2.6 python3 setup.py bdist_wheel
# 产出：dist/pynvml_mars-13.620.70+pynvml13.620.70.hpcc3.10.2.6-py3-none-any.whl
```

- 运行前置：Mars 驱动在位（`/opt/htdriver/lib/libhtsml.so`——pyhtsml 加载器按
  `/opt/htdriver/lib` → `/opt/hpcc/lib` → `/opt/htm205/lib` → /opt 遍历查找）；
  pyhtsml 库加载为**惰性**（首次 htSml* 调用才 CDLL），import 失败面收敛到调用期。
- 与已装 nvidia-ml-py 的共存：两者都提供顶层 `pynvml` 模块；安装本包前先
  `pip uninstall nvidia-ml-py`（或接受文件覆盖）。

## 5. 已知问题与规避（真机校准时序）

1. **显存单位**：`htSmlGetMemoryInfo` 的 vramTotal/vramUse 为 **KB**（pyhtsml 默认格式标注），
   NVML 契约为字节——backend 已 ×1024；对拍 ht-smi 基线（860 MiB）确认。
2. **时钟枚举有两套**：`htSmlGetClockInfo` 用 `HTSML_CLOCK_TYPE_*`（GRAPHICS=0/CORE=1/MEM=2/
   ENCODER=3/DECODER=4；demo 以 CORE 为 "GPU CORE" 时钟）；`HTSML_CLOCK_*`（CSC/DLA/MC…）与
   `HTSML_DPM_*` 是 DpmIp 时钟族——**用错族在 Mars GPU 上 CSC 查询直接失败**。映射：
   NVML_CLOCK_SM→CORE、NVML_CLOCK_MEM→MEM、NVML_CLOCK_VIDEO→ENCODER。
3. **逐进程显存**：`htSmlGetSingleGpuProcess_v3` 的 `processGpuInfo` 为**定容数组**——仅前
   `gpuNumber` 个槽位有效，其余为未初始化垃圾（实测全槽位遍历会得到天文数字）；有效槽位
   `gpuMemoryUsage` **单位即字节**（与设备级显存增量对拍：2104 MiB 逐进程 vs 2105 MiB 设备级）。
   backend 已按 gpuNumber 截断 + bdf 匹配过滤。
4. **温度 v1 约定**：`c_htSmlTemperature_v1_t` 需置 `version = 1<<24 | 12`、`tempSensor = 传感器`
   （GPU=0；另有 DRMOS_SOC/CORE、BOARD_EDGE、HBM），返回 °C。NVML 仅 GPU 传感器有对应
   （NVML_TEMPERATURE_GPU），其余传感器报 INVALID_ARGUMENT。
5. **无 shutdown 入口**：libhtsml 无 Shutdown 函数——`nvmlShutdown` 为清标志位的软实现
   （库保持加载，重 init 可再初始化）。
6. **brand 无 NVML 对应**：设备信息 brand 为平台原始值（实测 2），与 NVML brand 枚举
   （NVIDIA 语义）不可通约——恒返回 `NVML_BRAND_UNKNOWN`，避免误标。
7. **CUDA 驱动版本/计算能力**：`nvmlSystemGetCudaDriverVersion(_v2)` 上游返回整型编码 CUDA
   版本号（如 "12020"），平台无此概念——报 NOT_SUPPORTED（消费方回退栈版本/torch）；
   `nvmlDeviceGetCudaComputeCapability` 在契约版本 13.620.70 中**存在**（上游 sdist 实证，
   返回 (major, minor)），但平台无 CUDA 计算能力概念——报 NOT_SUPPORTED（消费方回退 torch；
   本轮功能测试新增显式 stub，此前缺失会 AttributeError）。
8. **利用率语义**：`htSmlGetHTcoreCuUsage` 为计算单元利用率（负载 96% 实测合理）；
   平台无显存控制器利用率对应物——`GetUtilizationRates().memory` 恒 0（README 已声明）。

## 6. 验证状态（真卡实测，SDK 3.10.2.6 / torch 2.13.0+mars / py3.12 / 2× Mars GPU）

- **静态探针全过**：未初始化错误契约（NVMLError value=1）；init/shutdown/重 init；双卡枚举；
  名称/UUID/序列号/PCI（busId `00000000:8A:00.0`，设备 ID 0x7801 与 sysfs 一致）；
  显存 total=68719476736 B（64 GiB）/used 与 ht-smi 基线一致；温度 45/44 °C 与 ht-smi 一致；
  时钟 SM=437（idle）/MEM=1809/VIDEO=544；节流 0x0（idle）；功耗 42 W 与 ht-smi 一致；
  句柄 UUID 往返；非法 index → NVMLError(2)；不支持面 → NVMLError(3)。
- **负载探针全过**（后台 bf16 matmul，~1.4 GiB 分配）：利用率 0%→**96%**；核心时钟
  437→**1134 MHz**；功耗 42→**303 W**；显存 used 860→2965 MiB；逐进程显存 **2206203904 B
  （2104 MiB）≈ 设备级增量 2105 MiB**；节流 0x0。
- **消费侧 e2e**：SGLang-Omni `check-gpu` 由 "NVML Shared Library Not Found" 变为完整 GPU
  清单（名称/显存 63.16/64.00 GiB/UUID/PCI 全在位）；残余告警均为诚实缺口
  （CUDA 驱动版本 NOT_SUPPORTED、计算能力 NOT_SUPPORTED、cutlass 缺）。
- **功能测试套件全过**（2026-12-24，py3.12 隔离 venv + 离线 wheel 安装口径）：
  `mars/tests/` 100 项 = 主套件 99 过（错误契约 32 错误码值/逐码异常子类/未初始化契约 +
  HTSML→NVML 映射表 10 项逐条 + API 契约 38 函数全函数面真机调用）+ 负载套件 1 过
  （matmul 负载下利用率/SM 时钟/功耗/显存/逐进程显存响应一致）。
  复现：`bash mars/tests/run_all.sh`（主）/ `--load`（负载，GPU1+flock）。
  注意：温度传感器为活值，相邻两次读取可差 1–2 °C（测试按 ±2 容差断言，非缺陷）。
- **分支等价**：`git diff --stat main origin/13.620.70` 为空（两分支同指孤儿提交
  fa5772c）——树等价，13.620.70 由 main 测试覆盖。
- **上游测试套件评估**：上游 nvidia-ml-py 13.620.70 无正式测试套件（sdist 无 tests/）；
  最接近面（README.txt doctest 19 行 / example.py 演示）均需真实 NVIDIA GPU 与
  libnvidia-ml，Mars 侧不可跑——以本仓 `mars/tests/` 契约面验证为替代口径
  （详见 `mars/reports/api-coverage.md`）。
- GPU 纪律：运行前 `ht-smi` 确认目标卡 Available 且 no process found（共享机并发负载会触发
  驱动队列超时，见 `mars-hpcc-agents` SDK 迭代项清单第 3 项）。

**测试覆盖明细**：清单 `mars/reports/api-coverage.md`（函数 API 26/38 = 68.4%，
不支持项逐条原因）；复现入口 `mars/tests/run_all.sh`（主套件）/ `run_all.sh --load`
（负载套件，GPU1+flock）；覆盖类别 = 函数 API（本项目无算子/CLI/服务/Web 面）。

## 7. 已知限制/边界

- 仅覆盖**设备发现/监控/只读面**；管理类写接口（风扇/持久化/应用时钟/ECC 设置/vBIOS/复位）
  不在平台 API 面——明确 NOT_SUPPORTED，勿在调用方静默吞错后当作「支持」。
- `GetUtilizationRates().memory` 恒 0；`GetBrand` 恒 UNKNOWN（语义映射，见 §5.5/§5.8）。
- 逐进程显存依赖 libhtsml `gpuMemoryUsage` 字段（本 SDK 实测字节单位）；SDK 升级需复校准。
- pyhtsml vendor 版本 2.3.4 与 SDK 3.10.2.6 配套；换 SDK 需同步 vendor 并复跑 §6 门禁。
- 时钟 VIDEO→ENCODER 为最近似映射（NVML VIDEO 语义 = 视频引擎，平台分 ENCODER/DECODER 两域）。

## 8. 相关

- 上游：NVIDIA/nvidia-ml-py（BSD-3-Clause，API 契约参照，源码未复用）。
- 底座：Mars 管理库 libhtsml / pyhtsml（SDK htsml-devel 包）；ht-smi（CLI 同源管理面）。
- 发布规范/技能：本地 `mars-hpcc-github`、`mars-hpcc-offline-build`；SDK 迭代项登记见
  `mars-hpcc-agents` 仓库 `hpcc-dev/sdk-iteration-items.md` 第 4 项。
