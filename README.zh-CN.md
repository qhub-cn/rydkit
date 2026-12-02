# Rydkit

[<img src="https://polyformproject.org/strict.png" height="20" alt=""> PolyForm Strict 1.0.0](LICENSE) · [<img src="https://s3.dualstack.us-east-2.amazonaws.com/pythondotorg-assets/media/community/logos/python-logo-only.png" height="20" alt=""> CPython 3.11](docs/install.md)

[English](README.md) · **简体中文**

[项目概览](#项目概览) · [快速开始](#快速开始) · [代表性结果](#代表性结果) · [论文](docs/sdk/publications.md) · [文档](#文档) · [引用](#引用)

## 项目概览

![Rydkit — Rydberg Toolkit：建模、规约、简化、内置或外部求解与解恢复](assets/readme/rydkit-hero-v5.png)

**面向中性原子优化的问题规约与可验证图简化工具包。**

Rydkit（Rydberg Toolkit）是一个 Python 工具包，将组合优化问题转换为单位圆盘图（UDG）上的最大权独立集（MWIS）模型。
你可以从原问题或已有 UDG 开始，简化图、求解简化核，再恢复原问题的候选解。
既可以使用内置求解器，也可以导入外部求解器返回的候选解。

## 快速开始

[申请授权试用](docs/trial.md) · [功能验收](docs/trial.md#acceptance)

### 安装

安装实验性的**二进制 wheel＋离线签名授权**版本，不从源码安装。
当前版本为 `0.1.0b1+licensed.4`，仅面向 **CPython 3.11 / Linux x86_64**，
只在 Ubuntu 24.04.2（glibc 2.39）上验证过，不承诺 manylinux 或跨平台兼容。

向发布方获取 wheel、`constraints-linux-cp311.txt`、`INSTALL.txt`、`SHA256SUMS`
四个交付文件，以及单独签发、覆盖此版本的客户授权文件。安装包在[试用申请](docs/trial.md)通过后由发布方私下交付，
不通过 GitHub Release 提供。克隆本仓库不会自动获得安装包或使用授权。

已有 `rydkit` 环境时跳过创建步骤。将 `RYDKIT_PREFIX` 替换为 `conda env list`
显示的实际环境路径，安装前确认打印的解释器路径一致。
将 `RYDKIT_PACKAGE_DIR` 替换为四个交付文件所在的目录。

```bash
conda create -n rydkit python=3.11 pip -y
conda env list
RYDKIT_PREFIX=/absolute/path/to/envs/rydkit
conda run -n rydkit "$RYDKIT_PREFIX/bin/python" -c "import sys; print(sys.executable, sys.prefix)"
RYDKIT_PACKAGE_DIR=/absolute/path/to/licensed-package
(cd "$RYDKIT_PACKAGE_DIR" && sha256sum --check SHA256SUMS)
conda run -n rydkit "$RYDKIT_PREFIX/bin/python" -m pip install --only-binary=:all: \
  --constraint "$RYDKIT_PACKAGE_DIR/constraints-linux-cp311.txt" \
  "$RYDKIT_PACKAGE_DIR/rydkit-0.1.0b1+licensed.4-cp311-cp311-linux_x86_64.whl"
conda run -n rydkit "$RYDKIT_PREFIX/bin/python" -m pip check
conda run -n rydkit "$RYDKIT_PREFIX/bin/python" -m rydkit fingerprint > registration.json
# 私下发送登记文件，收到维护者签发的许可证后继续。
export RYDKIT_LICENSE_FILE=/absolute/path/to/customer-license.json
conda run -n rydkit "$RYDKIT_PREFIX/bin/python" -m rydkit --version
```

安装后可直接生成登记文件。请通过试用指南中的邮箱私下发送。默认试用期为 7 天。更换设备时需重新登记并申请授权。

`compile` 需要 `reduce` 和 `simplify` 权限，内置求解还需要 `solve` 权限。
授权校验在本地完成，不需要授权服务器；首次安装依赖仍可能需要联网。
详细步骤见[二进制安装与离线授权](docs/install.md)。

安装验收后，继续阅读[从自己的问题出发](docs/sdk/from-your-problem.md)：从活动预约建模，选择路线、检查规模、调整预算并解释业务结果。

### 端到端示例

下面求解一个包含两个相邻顶点的最大团问题：`compile` 完成规约和简化，`solve` 默认使用 SCIP 求解简化核，`decode` 还原原问题的解并检查可行性。

```python
import rydkit as rk

problem = rk.Problem(
    "maximum_clique",
    {
        "nodes": [{"id": "a"}, {"id": "b"}],
        "edges": [["a", "b"]],
    },
)

compiled = rk.compile(
    problem,
    route="maximum_clique/wmis_v1|udg",
)
result = rk.solve(compiled.kernel)

if result.solution is None:
    raise RuntimeError(result.reason)

decoded = rk.decode(compiled, result.solution)
print("status:", result.status)
print("feasible:", decoded.feasible, "objective:", decoded.objective_value)
```

该问题的最大团为 `{a, b}`，输出为 `status: optimal`、`feasible: True objective: 2`。示例使用默认策略 RydSAS（Rydberg Graph Simplification via Adaptive Scheduling）简化图，再用 SCIP 求解、用 Python 验证。标准安装已包含所需的 OR-Tools；默认求解预算为 10 秒、单线程。大整数目标使用 CP-SAT 进行整数最优性复核，详见 [SCIP 使用说明](docs/sdk/solvers.md)。

如果要分阶段运行，可先保存 `compiled`，下次加载后继续求解或解码：

```python
compiled.save("compiled.json")
loaded = rk.CompiledProblem.load("compiled.json")
```

包含保存与加载步骤的完整脚本见 [端到端示例](examples/end_to_end.py)。

### 接入外部解

外部求解器只需返回简化核上的顶点选择。下面用一段示例位串模拟外部结果，并只启用重顶点规则：四边形 `a—b—c—d—a` 保留在核中，另一条边 `e—f` 被简化；解码时会补回选中的原图顶点。

```python
import rydkit as rk

graph = rk.UDG(
    1,
    (
        rk.Vertex("a", 0, 0, 1),
        rk.Vertex("b", 1, 0, 1),
        rk.Vertex("c", 1, 1, 1),
        rk.Vertex("d", 0, 1, 1),
        rk.Vertex("e", 3, 0, 2),
        rk.Vertex("f", 4, 0, 1),
    ),
)
compiled = rk.simplify(
    graph,
    config=rk.SimplificationConfig(strategy=rk.RydSAS(("builtin.heavy_vertex",))),
)

# 位串按 compiled.kernel.vertex_ids 的顺序排列；本例选中 a 和 c。
bits = "1010"
if set(bits) - {"0", "1"}:
    raise ValueError("Expected a binary string")
selected = tuple(
    vertex for vertex, bit in zip(compiled.kernel.vertex_ids, bits, strict=True) if bit == "1"
)
candidate = rk.KernelSolution(compiled.kernel.state_id, selected)
decoded = rk.decode(compiled, candidate)
print("vertices:", decoded.solution)
print("feasible:", decoded.feasible, "objective:", decoded.objective_value)
```

结果为原图顶点 `('a', 'c', 'e')`，总权重为 `4`。外部位串按导出的核及其顶点顺序排列；`decode` 检查候选解并恢复原始 ID 和权重。实际接入时可用 `compiled.export_kernel(...)` 导出核，配套保存 `compiled`；读写候选解见 [外部解示例](examples/external_solution.py)。

### CLI 快速开始

CLI 通过 JSON 文件串联 `compile → solve → decode`，支持脚本和 agent 调用。
使用安装时确认的环境路径查询命令：

```bash
conda run -n rydkit "$RYDKIT_PREFIX/bin/python" -m rydkit --help
```

完整示例、参数和结果检查见 [CLI 指南](docs/sdk/cli.md)。

## 代表性结果

图表为历史实验摘要，并非当前授权二进制的重新测量，见[数据范围说明](assets/readme/README.md)。

### 规约覆盖

当前实现覆盖 **58 类问题、75 条完整 UDG 路线**，连接源问题建模、几何构造与解恢复。
路线通过一般图 WMIS、QUBO 或专用几何构造生成 UDG，保存中间模型、变量映射和目标偏移。
几何适配采用显式缩放；解码恢复原问题候选解，并检查其可行性。

| 路线类型 | 完整路线数 | 构造流程 |
|---|---:|---|
| WMIS | 10 | 原问题 → 一般图最大权独立集 → UDG |
| QUBO | 53 | 原问题 → 二次无约束二元优化 → UDG |
| 专用几何构造 | 12 | 原问题 → 几何组件 → UDG |

支持范围、路线选择和输入限制见[规约指南](docs/sdk/reductions.zh-CN.md)。

### 简化效果与后续求解

以下实验比较 KaMIS 与 RydSAS 的简化效果，以及 RydSAS 预处理对后续 SCIP 求解时间的影响。统计采用历史测试集中的 **16 类源问题，每类保留一条规约路线**：同时具有 WMIS 和 QUBO 路线的问题采用 WMIS，其余问题保留原有路线，共 10 条 WMIS、5 条 QUBO 和 1 条 Direct Grid 路线。每类问题在每个规模组包含 10 张图。

#### 简化效果与成本

实验覆盖 n1000、n3000、n5000、n7000 四个规模组，共 **640 张图**。与项目内的 KaMIS 调度相比，RydSAS 将总体顶点缩减率从 **23.50% 提高至 30.14%**，提高了 **6.64 个百分点**。平均每图简化时间从 **54.40 秒降至 23.86 秒**，总耗时减少 **56.15%**。

![16 类问题、640 张图的简化结果：KaMIS 与 RydSAS 在四个规模组的顶点缩减率和平均每图简化流程时间](assets/readme/reduction-performance-zh.png)

两种配置使用相同的 31 个算法入口、规则参数和 Python 验证实现，每张图的简化预算设为 60 秒。顶点缩减率按汇总顶点数计算，即 `1 − 简化后顶点总数 / 原图顶点总数`；简化时间按每次任务的完整耗时统计，涵盖搜索、图更新、验证及相关处理。数据见[按规模汇总](assets/readme/reduction/by-scale.csv)、[按问题汇总](assets/readme/reduction/by-problem.csv)和[统计口径](assets/readme/reduction/summary.json)。

要在同一批输入上评测当前 SDK，可先用示例脚本运行一张图，再对照清单查看该图的历史核顶点数。[640 张 UDG 和清单（ZIP）](data/RydSAS_16routes_640instances_UDG.zip) · [示例脚本](examples/run_rydkit_dataset.py) · [运行说明与数据使用条款](data/README.md#中文)

#### 求解效果

求解实验沿用上述规约路线，选取 **n1000 规模的 160 组配对实例**，每类问题 10 组。每个实例重复运行五次，每次均以相同参数分别用 SCIP 求解原图和当次生成的 RydSAS 简化核。

1. **准备配对输入**：对每个实例保留 UDG 原图，生成 RydSAS 简化核并独立重放证书，保存证书和解恢复信息。
2. **统一建模求解**：以顶点选择为二元变量、相邻顶点互斥为约束，最大化所选顶点的总权重。两组通过 OR-Tools 调用 SCIP，使用相同的求解参数。
3. **验证并还原**：用 Python 检查候选解的独立性并核对精确权重。核上的候选解先恢复到原图，再解码到源问题并检查可行性。

求解阶段耗时包括建模、SCIP 调用和候选解检查。简化、证书重放、解还原和额外的最优性检查单独计时。1,600 次 SCIP 调用均返回 `OPTIMAL`。按 SDK 的最终状态统计，原图有 140 组、简化核有 141 组在五次运行中均为 `optimal`。

对每个实例，分别取原图和简化核五次求解耗时的中位数。曲线给出中位数落在各时间阈值以内的累计实例数。

![n1000 的 SCIP 求解累计完成曲线：10 秒内完成实例数由原图的 35 增至 RydSAS 简化核的 77](assets/readme/scip-n1000-cumulative-zh.png)

在 **10 秒内**完成求解的实例数由原图的 **35 个增至简化核的 77 个**，达到原来的 **2.20 倍**。在 **30 秒内**完成的实例数由 **105 个增至 125 个**。

![n1000 的逐实例求解时间降幅分布：中位数为 37.28%](assets/readme/scip-n1000-median-reduction-zh.png)

逐实例求解时间降幅的**中位数为 37.28%**。在 **160 组**配对实例中，有 **139 组**在简化后求解更快，占 **86.88%**。

时间降幅按（原图时间 − 简化核时间）/ 原图时间 × 100% 逐实例计算。箱体表示第 25–75 百分位，箱内竖线表示中位数，散点表示各实例，须线表示观测范围。

调度流程、验证与解恢复见[图简化指南](docs/sdk/simplification.zh-CN.md)。

## 文档

中文文档包括本页、[规约指南](docs/sdk/reductions.zh-CN.md)、[图简化指南](docs/sdk/simplification.zh-CN.md)和[评测数据使用说明](data/README.md#中文)。

| 需求 | 指南或示例 |
|---|---|
| 浏览全部文档 | [文档首页](docs/README.md) |
| 升级、核对版本与排查故障 | [版本兼容性与常见故障](docs/compatibility.md) |
| 通过脚本或 agent 调用 CLI | [CLI 指南](docs/sdk/cli.md) |
| 选择问题与规约路线 | [规约指南](docs/sdk/reductions.zh-CN.md) |
| 直接输入已有 UDG | [完整 UDG 示例](examples/direct_udg.py) |
| 配置简化策略与求解预算 | [策略配置](docs/sdk/policies.md) · [求解器](docs/sdk/solvers.md) |
| 接入外部候选解 | [使用指南](docs/sdk/usage.md) · [完整示例](examples/external_solution.py) |
| 查询 API 契约与数值输入 | [API 参考](docs/sdk/api.md) |
| 构图前预估规模 | [预检](docs/sdk/preflight.md) |
| 了解使用流程 | [流程说明](docs/sdk/architecture.md) |
| 反馈问题 | [反馈指南](CONTRIBUTING.md) · [安全策略](SECURITY.md) |

图的数值输入使用整数、`Fraction` 或精确十进制字符串，坐标、半径和权重均按精确值计算。
坐标、半径和权重的精度要求见 [API 图输入](docs/sdk/api.md#graph-inputs)。点数、边数、字节数和数值幅度的上限见[预检限额](docs/sdk/preflight.md#preflight-limits)。各类存档的 JSON Schema 见[产物格式索引](docs/schemas/README.md)。

## 引用

Beijing Zhongke Liangshu Technology Co., Ltd. *Rydkit (Rydberg Toolkit)* (0.1.0b1+licensed.4) [软件]. Beijing, China. [项目仓库](https://github.com/qhub-cn/rydkit).

引用所用版本时，以 `python -m rydkit --version` 输出的发行版本为准。若引用文档中的算法说明或结果，同时记录 `git rev-parse HEAD` 输出的文档提交号。机器可读信息见 [CITATION.cff](CITATION.cff)。 项目论文进展见[论文与参考文献](docs/sdk/publications.md)。

## 许可证

版权所有 © 2026 Beijing Zhongke Liangshu Technology Co., Ltd.（许可方）。

本仓库提供文档、示例和评测数据，核心引擎以闭源二进制另行交付。
[PolyForm Strict 1.0.0](LICENSE) 条款适用于 SDK 的源码和二进制发行包，
不限制你自己编写的、调用 SDK 的脚本；`examples/` 和 `scripts/` 中的文件可以复制、改写，作为这类脚本的起点。

评测图和清单可用于本地非商业评测，允许发表评测结果。再分发或商用须事先取得书面许可。[数据许可](data/LICENSE)

使用场景所需的额外授权请向发布方取得。离线授权文件是技术上的功能许可，不代替商业合同。
许可咨询请发邮件到 [miaoran@qhub.cn](mailto:miaoran@qhub.cn)，不要在 Issue 中上传客户授权文件。
