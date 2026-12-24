# PROMPT — pynvml-mars 完整提示词

> 结构化任务文档（非技能）。覆盖环境检测 → 获取源码 → 构建 → 安装 → 运行 Demo → 功能测试。
> 精简可复制版见仓库 README「提示词」节；本文是完整版与约束。

## 1. 项目定位

`pynvml`（NVIDIA Management Library Python 绑定，上游 nvidia-ml-py，BSD-3-Clause）在
Mars HTHPCC 平台的清洁室适配：仅对齐公开 API 契约，对接 Mars 管理库 libhtsml（经 vendor
的 pyhtsml 绑定）。纯 Python wheel（py3-none-any），Python >= 3.8。

## 2. 环境检测

```bash
# 驱动/管理库在位（pyhtsml 加载器按 /opt/htdriver/lib → /opt/hpcc/lib → /opt/htm205/lib 查找）
ls -la /opt/htdriver/lib/libhtsml.so*
# GPU 空闲状态（共享机纪律：测试前查 Process 段）
ht-smi | tail -14
# Python >= 3.8
python3 --version
```

## 3. 获取源码与构建

```bash
git clone https://github.com/mzyuan-metax/pynvml-mars.git
cd pynvml-mars
# 纯 Python，无编译链；SDK 版本进 wheel 本地版本段：
MARS_SDK_VERSION=<SDK版本> python3 setup.py bdist_wheel
# 产出：dist/pynvml_mars-<API版本>+pynvml<API版本>.hpcc<SDK版本>-py3-none-any.whl
```

依赖安装（离线真机口径）：

```bash
bash mars/scripts/install_deps.sh /path/to/wheelhouse   # 无 wheelhouse 参数时走默认索引
```

## 4. 安装

```bash
# 与已装 nvidia-ml-py 冲突（两者都提供顶层 pynvml 模块）时先卸载后者
pip uninstall -y nvidia-ml-py
pip install dist/pynvml_mars-*.whl
```

## 5. 运行 Demo

```bash
python3 - <<'EOF'
import pynvml
pynvml.nvmlInit()
print("driver:", pynvml.nvmlSystemGetDriverVersion())
print("device count:", pynvml.nvmlDeviceGetCount())
for i in range(pynvml.nvmlDeviceGetCount()):
    h = pynvml.nvmlDeviceGetHandleByIndex(i)
    m = pynvml.nvmlDeviceGetMemoryInfo(h)
    print(i, pynvml.nvmlDeviceGetName(h), f"{m.total/2**30:.1f} GiB",
          pynvml.nvmlDeviceGetUUID(h))
pynvml.nvmlShutdown()
EOF
```

## 6. 功能测试

```bash
bash mars/tests/run_all.sh          # 主套件（错误契约/错误映射/API 契约）
bash mars/tests/run_all.sh --load   # + 动态负载套件（GPU1 + flock 排队，需 torch）
```

约束：
- 主套件只走 CPU/libhtsml 管理路径，不占 GPU 计算；libhtsml 缺失时设备类测试自动 skip。
- 负载套件经 `flock /home/test/.gpu-test.lock` 排队、`CUDA_VISIBLE_DEVICES=1` 限卡；
  测试前后用 `ht-smi` 复核无残留进程（共享机纪律）。
- 测试清单与覆盖率结论见 `mars/reports/api-coverage.md`；逐项校准时序见仓库 AGENTS.md。

## 7. 红线约束（提交前）

- commit message / README / 注释零厂商标识、零 GPU 型号（泛称 Mars GPU）、README 零 SDK 版本号。
- 清洁室：不得引入上游源码副本；vendor pyhtsml 仅限 SDK htsml-devel 包内文件原样拷贝。
