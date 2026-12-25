# PERF — pynvml-mars 性能台账（2026-12-26 优化轮 #7 首仓）

> 方法：`mars/benchmarks/mars_perf.py`（CPU-only 契约面 API 时延：import/init 一次性
> 成本 + 重复调用中位时延 n=100）。真机：Mars GPU 双卡管理面（sglang-venv，
> pynvml-mars 13.620.70+pynvml13.620.70.hpcc3.10.2.6，libhtsml 底座）。
> 本项目无算子/内核面——时延面 = NVML 契约调用链（pyhtsml → libhtsml）。

## API 时延基线（2026-12-26 实测）

| 项 | 结果 |
|---|---|
| import pynvml（一次性） | **4.9 ms** |
| nvmlInit（一次性，pyhtsml 惰性 CDLL 触发） | **9.0 ms** |
| nvmlDeviceGetCount | 0.023 ms（2 卡） |
| GetName（中位） | 0.0065 ms |
| GetUtilizationRates（中位） | **0.4019 ms**（活值读取最重面） |
| GetMemoryInfo（中位） | 0.023 ms |

## 解读与优化结论

1. **一次性成本主导冷路径**：import+init ≈ 14 ms（pyhtsml 惰性加载 libhtsml 触发）——
   高频消费方（监控守护）应长驻 init 态复用句柄，避免重复 init。
2. **利用率查询为最重单调用**（0.40 ms vs 其余 ≤0.023 ms）：活值读取走 htSmlGetHTcoreCuUsage
   等实时面；轮询型监控的采样间隔应 ≥ 数十 ms 量级（0.4 ms 调用本身可接受，但无缓存层）。
3. **只读面时延亚毫秒**：设备发现/监控面全部 ≤0.4 ms——非消费瓶颈；瓶颈面在消费方
   轮询频率与句柄管理，非绑定层。
4. 无内核/GPU 计算面——roofline 不适用；本台账为契约调用时延面。

## 复现命令

```bash
python mars/benchmarks/mars_perf.py   # sglang-venv 或装本包的任意 venv
```
