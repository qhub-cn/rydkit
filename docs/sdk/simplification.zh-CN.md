# 图简化：流程、调度与实验

图表为历史实验摘要，并非当前授权二进制的重新测量；[数据范围与清理说明](../../assets/readme/README.md).

[文档首页](../README.md) · [论文与引用](publications.md) · [English](simplification.md)

图简化利用局部结构与权重关系，通过删除、固定、折叠和权重转移缩小 UDG，为后续求解减少变量与冲突约束，并保存解恢复记录。

Rydkit 的简化目标是单位圆盘图（Unit Disk Graph，UDG）上的最大权独立集（Maximum Weight Independent Set，MWIS）。默认使用 **RydSAS** 调度，也支持 **KaMIS**。两者共享候选算法、Python 验证器和解恢复机制，区别在于规则的执行顺序与搜索投入。

规约阶段可清理源问题中的约束，并对 QUBO 表达式作等价变换。默认配置不对 QUBO 变量做条件最小化。规约阶段不调用专用优化算法提前求出原问题的最优解。生成 UDG 后，简化器统一处理零权顶点删除、孤立顶点固定、孪生顶点合并和支配删除等规则。简化器也可通过有界精确搜索求解小连通分量或比较小核上的分支。这些规则有时能将小实例化为空核。详见[规约与简化的职责](reductions.zh-CN.md#归约与简化的职责边界)。

## 输入与输出

| 起点 | 调用方式 | 完成的工作 |
|---|---|---|
| 已有 UDG | `rk.simplify(graph, config=...)` | 准备图、执行简化并独立重放证书 |
| 已有规约结果 | `rk.simplify(reduced, config=...)` | 保留源问题与规约上下文，再简化 UDG |
| 原始组合优化问题 | `rk.compile(problem, route=..., simplification=...)` | 先规约为 UDG，再执行同一套简化流程 |

成功返回的 `CompiledProblem` 包含：

- `kernel`：简化后的图、当前状态标识和顶点顺序，供求解器使用。
- `certificate`：已经接受的变换序列，用于独立重放和恢复解。
- `offset`：简化前后 UDG 最优目标值之间的偏移量。
- `stop_reason` 与 `statistics`：停止原因、图规模和执行统计。
- 源图 ID 映射、数值尺度，以及存在时的源问题规约上下文。

`simplify` 完成图预处理，`solve` 使用 SCIP 等求解器处理剩余核。部分规则通过有界的局部精确搜索寻找简化机会。

## 简化流程

![简化流程：准备图与映射后，调度器循环执行搜索、在线验证与提交并更新统计。简化结束后独立重放证书，输出简化核与证书。](../../assets/readme/simplification-workflow-zh.svg)

### 1. 准备图与映射

校验顶点、坐标、半径和权重，建立内部编号到源 ID 的映射。数值使用整数、`Fraction` 或精确十进制字符串。来自 `reduce` 的输入同时携带源问题、规约路线与坐标尺度，供后续恢复使用。

### 2. 调度与搜索

调度器根据当前图和可用预算选择规则，搜索候选变换及其证明。默认启用 **31 个候选算法入口、30 类验证规则**；多个搜索入口可以使用同一验证规则，例如重顶点对与三顶点重集合共用 `FORCE_HEAVY_SET`。

| 变换 | 作用 | 示例 |
|---|---|---|
| 删除 | 排除冗余选择，保持最优值 | 零权顶点、支配规则、Unconfined |
| 固定 | 选入顶点或集合，并处理冲突邻居 | 重顶点、重集合 |
| 折叠与权重转移 | 用更少的顶点表达局部选择 | 度一折叠、三角形折叠、孪生顶点合并 |
| 有界精确搜索 | 在局部邻域或分量上确定简化方案 | 小分量精确消解、局部等价规则 |

### 3. 验证与提交

**验证在 SDK 内完成。** 二进制发行版通过 Python 接口调用编译后的验证核心，不需要私有服务器。在线验证器检查候选的规则条件、证明与数值关系；通过后更新顶点和权重，追加证书与恢复记录。每次提交至少移除一个顶点，并更新相关规则的复查标记和调度统计；这里的“在线”指简化执行期间，并非联网服务。

### 4. 独立重放与输出

简化结束后，从原图依次重放证书，重新构造简化核并核对最终状态。重放使用独立的 `replay_budget`。结果封装为 `CompiledProblem`，用于求解、解恢复和保存。

## KaMIS 与 RydSAS 的规则调度

### KaMIS：固定优先级与受影响顶点复查

项目内的 KaMIS 配置按预设优先级扫描规则，并为每条规则维护待检查顶点。变换成功后标记受影响区域；当前批次完成后，若有简化进展，就从优先级序列的开头继续。整轮无进展或预算用完时结束。

自定义算法子集沿用 KaMIS 的优先级顺序；删除与权重变化决定后续复查范围。

### RydSAS：基础层优先，再安排探索

RydSAS（**Rydberg Graph Simplification via Adaptive Scheduling**）采用两层自适应调度。它优先完成成本较低的基础规则，再为探索任务分配时间。

![RydSAS 两层调度：基础规则优先、探索任务选择、验证提交及统计反馈](../../assets/readme/rydsas-flow-zh.png)

**基础层。** 默认按以下顺序尝试已启用且可执行的规则：

| 顺序 | 算法入口 | 主要作用 |
|---:|---|---|
| 1 | `builtin.zero` | 删除零权顶点 |
| 2 | `builtin.heavy_vertex` | 通过邻域上界固定重顶点 |
| 3 | `builtin.domination` | 搜索加权支配关系 |
| 4 | `builtin.degree_one_fold` | 度一顶点折叠与权重转移 |
| 5 | `builtin.triangle_fold` | 三角形局部折叠 |
| 6 | `builtin.simplicial_weight_transfer` | 单纯顶点的权重转移 |

基础层每段可以连续完成多次变换。扫描进度、等待顺序和复查标记共同决定下一次执行机会。

**探索层。** 没有可执行的基础任务时，按以下顺序选择满足条件的任务：

| 入口 | 含义与选择方式 |
|---|---|
| H3 | **Heavy Set of size 3**，三顶点重集合；先通过基于顶点度数与权重的抽样筛查，再进行有界搜索 |
| U / WU | **Unconfined / Weighted Unconfined**，两类交换链删除规则；从低度顶点开始，先尝试 U，再尝试 WU |
| 普通探索 | 为其他规则安排初始探索，并结合已观察到的简化收益、搜索覆盖进展、等待时间与运行成本分配后续额度 |

H3 与 U/WU 入口选出的任务共用“搜索 → Python 验证 → 提交”流程。探索层每段最多提交一次变换，随后回到基础层，继续处理新出现的低成本简化。

**反馈与额度。** 每段结束后更新顶点缩减量、耗时与搜索覆盖。评分结合近期、累计和后续基础层的关联收益，安排下一轮探索。搜索保留可续用的根顶点或分量进度，已花费时间持续计入规则额度。

## 历史实验

### 四个规模组的简化效果

实验覆盖 16 类问题，每类选用一条规约路线。每类问题在 n1000、n3000、n5000、n7000 四个规模组中各取 10 张图，共 640 张图。项目内的 KaMIS 与 RydSAS 使用相同的 31 个算法入口、Python 验证器和每图 60 秒的简化预算。RydSAS 将总体顶点缩减率从 **23.50% 提高至 30.14%**，平均每图简化时间从 **54.40 秒降至 23.86 秒**，简化流程总耗时降低 **56.15%**。顶点缩减率按各图顶点数汇总，简化时间采用每次简化任务记录的完整耗时。[按规模汇总](../../assets/readme/reduction/by-scale.csv) · [统计口径](../../assets/readme/reduction/summary.json)

给示例脚本传入 `--scale n1000 --limit 1`，即可用已安装的 SDK 简化其中一张 UDG 并求解其简化核。输出 CSV 的每一行都可对照同一实例的 `historical_kernel_vertices`（历史核顶点数）与 `kernel_vertices`（本次核顶点数）。[图和清单（ZIP）](../../data/RydSAS_16routes_640instances_UDG.zip) · [示例脚本](../../examples/run_rydkit_dataset.py) · [运行说明与数据使用条款](../../data/README.md#中文)

![四个规模组的 KaMIS 与 RydSAS 顶点缩减率和平均每图简化时间](../../assets/readme/reduction-performance-zh.png)

### n1000 的 SCIP 求解效果

实验使用 SCIP 9.2.2 和 OR-Tools 9.14.6206，采用单线程，每次求解预算为 3600 秒。数据见[五次运行记录](../../assets/readme/scip/five-run-stage-times.csv)、[逐实例中位数](../../assets/readme/scip/instances-by-problem.csv)和[统计口径与结果](../../assets/readme/scip/display-summary.json)。

在 n1000 的 **160 组配对实例**上，分别对原图和 RydSAS 简化核运行 SCIP，每种配置重复五次，按实例取各自的求解时间中位数。求解阶段包含建模、SCIP 调用和候选解检查。简化、证书重放、解还原和额外的最优性检查另行计时。[主 README 的求解效果](../../README.zh-CN.md#求解效果)

在 **10 秒**内完成的实例由 **35 个增至 77 个**，达到原来的 **2.20 倍**。在 **30 秒**内完成的实例由 **105 个增至 125 个**。

![原图和 RydSAS 简化核随求解时间增加的累计完成实例数](../../assets/readme/scip-n1000-cumulative-zh.png)

**139/160 组实例**在简化后求解更快，占 **86.88%**。以各实例的原图求解时间为基准，逐实例耗时降幅的**中位数为 37.28%**。全部 1,600 次 SCIP 调用均返回 `OPTIMAL`。按 SDK 最终状态统计，原图有 140 组、简化核有 141 组在五次运行中均为 `optimal`。

![160 组配对实例的 SCIP 求解时间降幅分布](../../assets/readme/scip-n1000-median-reduction-zh.png)

### QUBO、WMIS 与 Direct Grid 的结果及图结构

下表按规约路线拆分同一批 n1000 实例。简化列采用上述 640 图实验中 RydSAS 的 n1000 记录，求解列采用五次重复实验。每类源问题在表中只出现一次，兼有 WMIS 和 QUBO 路线时保留 WMIS。[逐图简化记录](../../assets/readme/reduction/instances-by-problem.csv) · [求解统计口径](../../assets/readme/scip/display-summary.json)

| 规约路线 | 问题类数 / 图数 | 顶点缩减率 | 平均每图简化时间（秒） | 10 秒内完成（原图 → 核） | 求解时间降幅中位数 | 求解更快的实例 |
|---|---:|---:|---:|---:|---:|---:|
| QUBO | 5 / 50 | 4.76% | 10.05 | 18 → 18 | 4.64% | 33/50 |
| WMIS | 10 / 100 | 51.06% | 10.10 | 8 → 49 | 69.84% | 97/100 |
| Direct Grid | 1 / 10 | 14.99% | 17.14 | 9 → 10 | 30.95% | 9/10 |
| **总体** | **16 / 160** | **34.79%** | **10.52** | **35 → 77** | **37.28%** | **139/160** |

三类路线都把选择之间的冲突表示为 UDG 中的边。影响缩减率的一个结构特征是：**一个顶点能否由另一个顶点替代，以及移除它后，相邻区域是否又出现可替代的顶点**。例如，相邻的两个顶点中，如果选 B 引入的冲突都包含在选 A 的冲突之内，而且 B 的权重至少与 A 相等，那么任何选 A 的解都可以改选 B，A 就可以安全移除。

我们用简化前的坐标和连接半径重建了全部 160 张原图。下表先按邻接关系找出具有潜在替代者的顶点，再加入原始点权检查替代是否成立。每个顶点只计一次，各比例以该组原图顶点总数为分母。为观察局部变化能否继续传递，还在所有输入上重复应用相同的两种局部操作，单列其缩减率，与完整 RydSAS 的结果对照。

| 路线 | 原图平均度 | 有潜在替代者 | 满足权重条件、可直接替代 | 仅用两种局部操作的缩减率 | 完整 RydSAS 顶点缩减率 |
|---|---:|---:|---:|---:|---:|
| QUBO | 6.55 | 8.60% | 0.00% | 0.00% | **4.76%** |
| WMIS | 6.07 | 7.55% | 7.36% | 35.04% | **51.06%** |
| Direct Grid | 5.61 | 10.19% | 6.94% | 13.31% | **14.99%** |

**QUBO 的状态单元重复排列，点权区分同一单元里的不同选择。** 单元内的状态彼此冲突，单元间的边约束相邻位置上的变量取值。目标函数的系数体现在点权上。本批 50 张图具有相同的坐标布局。每张图都有 85 个顶点能找到满足邻域包含条件的候选替代顶点，但这些候选顶点的权重均低于原顶点，因此无法直接替代。完整 RydSAS 每张图只移除了相同的 47 个位置，其中 42 个位于最上行或最右列；内部的大部分状态仍需保留。每张图都从 988 个顶点减至 941 个，因此顶点缩减率均为 **4.76%**。**4.64%** 是 SCIP 求解时间降幅的中位数。

**WMIS 的单元随源冲突图变化，辅助顶点共享权重。** 源图中有冲突的两个选择不能同时选中，几何构造在对应单元省去“双选”状态。不同单元保留的状态和对外连接因此有所不同，同一构造中的非对角辅助顶点又采用相同权重。当两个状态的冲突范围出现包含关系时，用冲突较少的状态替代另一个通常可以保住权重。实测 7,817 个具有潜在替代者的顶点中，有 7,617 个从一开始就满足权重条件。删除后还会改变相邻单元的冲突范围，使新的替代关系出现。这种连续简化在四条 SAT 类路线尤其明显：仅用两种局部操作就可移除这 40 张图中 **61.25%** 的顶点，完整 RydSAS 移除 **94.98%**，其中 33 张化为空核。其余 60 张 WMIS 图的完整缩减率为 **19.15%**。

**Direct Grid 的局部缺口来自覆盖关系，网格内部仍通过端口相连。** Set Cover 构造以集合为行、元素为列。有覆盖关系的位置使用三顶点单元，其余位置使用四顶点单元，并按该元素首次和末次出现的位置裁剪上下端口。这些缺口使部分顶点的邻域变小，初始可直接替代的顶点占 **6.94%**，接近 WMIS 的 **7.36%**。差别在于后续传播：相同的两种操作在 Grid 上累计只缩减 **13.31%**，在 WMIS 上则达到 **35.04%**。这一结果与 Grid 内部保留行列连接的结构相符：端口附近的冗余可以消去，保留下来的单元仍需协调相邻行列的选择。本批 10 张 Set Cover 图的最终缩减率为 **14.99%**。

![三个 n1000 实例的全图与局部邻域。上排对照原图与简化核，下排比较候选顶点 A 和替代顶点 B。](../../assets/readme/simplification-neighborhood-example-zh.png)

上图分别取 MAX-CUT、3-SAT 和 Set Cover 的第 1 个 n1000 实例。上排标出完整 RydSAS 实际移除的顶点。下排按原始坐标画出框内所选 A、B 的全部邻居与这些点之间的冲突边，括号内为原始点权。三例中，选 B 引入的冲突都包含在选 A 的冲突之内。左图若把 A 换成 B，权重会从 41,805 降到 953；中图可保住权重 25，同时避开一个橙色方块；右图的 B 只与 A 相连，替换后保住权重 17，并避开三个橙色方块。下排展示的是原图上的一次替代判断，上排的缩减率来自整张图的全部简化步骤。

局部操作的统计方法：按输入文件的顶点顺序反复扫描当前图。若相邻顶点 B 的闭邻域（自身及邻居）包含在 A 的闭邻域内，且 B 的权重不低于 A，则删除 A。否则，若 A 的邻居两两相邻且权重均不高于 A，则固定 A 并移除其闭邻域。每步立即更新邻域，直到整轮没有变化。各组包含不同的源问题，上述比较描述这批输入图的结构。[逐图邻域与缩减数据](../../assets/readme/simplification-n1000/input-neighborhoods.csv)

逐图结构记录提供原图布局指纹与证书中各规则的接受次数。指纹取自连接半径和排序后的顶点坐标。规则次数按已提交的变换计，每步可移除多个顶点。[逐图结构与规则计数](../../assets/readme/simplification-n1000/structure-by-instance.csv)

## 使用示例

下面的图包含四边形 `a—b—c—d—a` 和独立的一条边 `e—f`。为便于观察，这里只启用重顶点规则；`e` 的权重为 2，`f` 为 1，因此可以固定 `e` 并移除这一分量，四边形保留在核中。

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
    config=rk.SimplificationConfig(
        strategy=rk.RydSAS(("builtin.heavy_vertex",)),
    ),
)
print("vertices:", len(graph.vertices), "->", len(compiled.kernel.vertex_ids))
print("steps:", compiled.statistics["accepted_steps"])
print("stop:", compiled.stop_reason)
```

输出为顶点数 `6 -> 4`、接受步骤数 `1`、停止原因 `fixed_point`，表示本例的重顶点规则已完成简化。使用 `rk.simplify(graph)` 可启用全部默认算法。

接着求解并恢复原图解：

```python
result = rk.solve(compiled.kernel)  # 默认使用 SCIP
if result.solution is None:
    raise RuntimeError(result.reason)
decoded = rk.decode(compiled, result.solution)
print("feasible:", decoded.feasible, "objective:", decoded.objective_value)
```

本例输出 `feasible: True objective: 4`。恢复时补回 `e`，再加上四边形中的一组对角顶点。具体选择哪组对角顶点取决于求解器返回的最优解。

## 配置算法与预算

单次调用 `simplify` 或 `compile` 时，`budget` 用于候选搜索与逐步验证，`replay_budget` 单独用于最终证书重放。后续求解使用单独的预算。

以下配置启用全部默认算法，并分别为简化与最终重放设置预算：

```python
config = rk.SimplificationConfig(
    strategy=rk.RydSAS(),
    budget=rk.Budget(wall_seconds=60, cpu_seconds=60),
    replay_budget=rk.Budget(wall_seconds=10, cpu_seconds=10),
)
# 将 config 传给 simplify 的 config 参数，或 compile 的 simplification 参数。
```

使用 `strategy=rk.KaMIS()` 切换调度。简化与重放分别计时，默认各为 60 秒墙钟和 60 秒进程 CPU；上例将重放设为 10 秒。`Budget` 还提供 `memory_mib` 和 `certificate_mib`，默认分别为 1024 MiB 和 64 MiB，运行时通过检查点管理资源。

`strategy.algorithms` 选择算法，`SimplificationConfig.algorithms` 设置所选算法的参数。例如：

```python
local_config = rk.SimplificationConfig(
    strategy=rk.RydSAS(("builtin.heavy_vertex", "builtin.small_component_exact")),
    algorithms=(rk.AlgorithmConfig("builtin.small_component_exact", {"max_vertices": 12}),),
)
```

可查询当前算法、是否包含内部精确搜索及参数范围：

```python
for algorithm in rk.list_simplification_algorithms():
    print(algorithm.id, algorithm.uses_internal_solving, algorithm.parameters)
```

`rk.RydSAS(())` 保留输入图并重放空证书。`cancelled` 回调用于协作取消，执行器随后重放已接受步骤并返回结果。

## 停止原因与统计

`compiled.stop_reason` 记录本次简化的结束原因：

| 常见值 | 含义 |
|---|---|
| `empty_kernel` | 图已简化为空核，解通过证书恢复 |
| `fixed_point` | 所选算法在当前配置下完成简化 |
| `resource_limit` | 达到时间、内存、证书或规则额度 |
| `cancelled` | 响应调用方的取消请求，保留已接受步骤 |
| `candidate_rejected` | 在线验证拒绝候选，返回此前已接受的变换结果 |

`compiled.statistics["termination"]` 提供细分原因，例如 `rule_limit` 对应规则额度用尽，`no_promising_exploration` 对应剩余额度低于继续探索所需的最小额度。

```python
stats = compiled.statistics
print("vertices:", stats["original_vertices"], "->", stats["remaining_vertices"])
print("accepted steps:", stats["accepted_steps"])
print("termination:", stats["termination"])
print("simplification seconds:", stats["simplification_seconds"])
print("replay seconds:", stats["replay_seconds"])
```

`stats["simplification"]["algorithms"]` 保存算法调用数、接受步骤数、删除顶点数与候选生成耗时。`simplification_seconds` 包含输入准备、调度、搜索和在线验证，`replay_seconds` 记录最终独立重放。算法级耗时是简化阶段的细分统计；更细的阶段观测可使用 `capture_timings()`，见[计时说明](timing.md)。

## 求解后的恢复与验证

`rk.decode(compiled, candidate)` 重放证书、核对候选状态和独立性，再逆序执行恢复操作，恢复源 ID 与权重单位。来自规约的输入还会继续恢复源问题解并检查原约束。

在相同权重单位下，简化保留以下最优值关系：

```text
OPT(原始 UDG) = OPT(简化核) + offset
```

可行核解在折叠恢复时还可能获得额外的非负收益。`decoded.objective_value` 给出恢复后的目标值，`decoded.feasible` 给出源问题可行性。

外部候选按对应核的 `vertex_ids` 编码并绑定 `state_id`，与匹配的 `CompiledProblem` 一同使用，见[外部解示例](../../examples/external_solution.py)。

## 保存结果与分阶段执行

下面的代码接续前面的示例：

```python
compiled.save("compiled.json")
compiled.export_kernel("kernel.json")

loaded = rk.CompiledProblem.load("compiled.json")
result = rk.solve(loaded.kernel)
if result.solution is None:
    raise RuntimeError(result.reason)
decoded = rk.decode(loaded, result.solution)
```

`compiled.json` 保存完整上下文、核、证书和统计；`kernel.json` 用于向求解器提供核。加载 `CompiledProblem` 时会重建上下文并独立重放证书，后续可以继续求解或解码。

## 调度参考文献

1. Sebastian Lamm, Christian Schulz, Darren Strash, Robert Williger, Huashuo Zhang.
   [Exactly Solving the Maximum Weight Independent Set Problem on Large Real-World Graphs](https://doi.org/10.1137/1.9781611975499.12).
   ALENEX 2019, pp. 144–158. 调度参考第 4.1 节 *Incremental Reductions*。
   [arXiv:1810.10834](https://arxiv.org/abs/1810.10834)。
2. KaMIS（Karlsruhe Maximum Independent Sets）：[项目仓库](https://github.com/KarlsruheMIS/KaMIS)；
   [内核化调度参考源码](https://github.com/KarlsruheMIS/KaMIS/blob/2e4b3861b8063f05e8520434b97ce59e21ca49e7/wmis/lib/mis/kernel/branch_and_reduce_algorithm.cpp)，参考版本 `2e4b386`。

## 进一步阅读

核心实现以二进制交付，不在本仓库提供源码入口。

| 主题 | 文档 |
|---|---|
| 公开接口与配置 | [SDK API](api.md) · [策略配置](policies.md) |
| 输入、验证与解恢复 | [使用流程](architecture.md) · [外部解](usage.md) |
| 执行计时 | [计时说明](timing.md) |
| 安装与功能授权 | [二进制安装](../install.md) |
