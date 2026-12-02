# 问题归约

[文档首页](../README.md) · [如何引用本项目](publications.md#citing-this-project) · [English](reductions.md)

公开 SDK/CLI 支持 **58 类问题、75 条完整单位圆盘图（UDG, Unit Disk Graph）归约路线**。按构图所用的中间模型，归约分为加权最大独立集（WMIS, Weighted Maximum Independent Set）、二次无约束二元优化（QUBO, Quadratic Unconstrained Binary Optimization）和专用几何构造三类。同一问题可按需选择不同的归约路线。

[UDG 构造点数对比](#udg-构造点数对比)给出对 CodingThrust 和 UnitDiskMapping.jl 的理论与实测数据。两项对比统一使用原问题规模 10、100、1000。

| 归约方式 | 完整路线数 | 构造流程 |
|---|---:|---|
| [WMIS 归约](#wmis-归约) | 10 | 源问题 → 一般图 WMIS → UDG |
| [QUBO 归约](#qubo-归约) | 53 | 源问题 → 可选的中间模型 → QUBO → UDG |
| [专用几何构造](#专用几何构造) | 12 | 源问题 → 问题专用的几何组件 → UDG |

从业务输入开始选型，可先读[活动选择贯穿教程](from-your-problem.md)：比较 WMIS、QUBO 与专用几何的适用条件，显式预检膨胀，并处理预算不足及非最优候选。

## 快速查询路线与命名规则

准备 `source.json` 时，先查[输入字段、最小 JSON 与输出解读](problems.md)；
[完整问题目录](problem-catalog.md)列出全部 58 类问题的 SDK 输入格式和逐路线限制。

使用 CLI 查看全部问题目录，或查询某类问题的可用归约路线与输入限制：

```bash
# 查看所有支持的问题
python -m rydkit problems

# 查看指定问题的可用归约路线与输入约束
python -m rydkit routes maximum_clique
```

调用 SDK 时需显式指定归约路线。同一问题的不同路线可能对应不同的输入前置条件和目标图规模。

公开路线 ID 采用 `<问题>/<首个输出模型>_vN` 的前缀格式，后续经过的公开模型按顺序以 `|` 连接。例如 `set_cover/udg_v1` 直接构造 UDG，`circuit_sat/sat_v1|qubo|udg` 先经由 SAT 再转 QUBO 与 UDG。

* 每个问题的每条模型序列均从 `_v1` 开始编号。例如平衡图二划分的 `graph_partitioning/qubo_v1|udg` 与 `graph_partitioning/maxcut_v1|qubo|udg` 均使用 `_v1`。
* 同一模型序列下的多个构造方案按 `_v1`、`_v2` 依次区分。例如 0–1 背包的容量预处理方案为 `knapsack_01/qubo_v1|udg`，逻辑编码方案为 `knapsack_01/qubo_v2|udg`。
* 旧版路线 ID 仍可作为别名传入。

## 归约与简化的职责边界

求解主流程为 **原问题 → 中间表示／专用几何 → UDG → 图简化 → 求解 → 解恢复**。SDK 的 `rk.reduce`、`rk.compile` 和 `rk.preflight` 接受同一个 `reduction=ReductionConfig(...)` 参数。两个开关相互独立，均默认为 `False`。

```python
options = rk.ReductionConfig(
    source_preprocessing=False,
    reduction_simplification=False,
)
compiled = rk.compile(problem, route=route, reduction=options)
```

| 开关 | 开启时 | 关闭时 |
|---|---|---|
| `source_preprocessing` | 允许各路线的可选清理、固定、模块合并、锚点和上界裁剪 | 使用各路线的完整编码基线 |
| `reduction_simplification` | 执行 QUBO 孤立变量消元 | 保留中间 QUBO 的所有变量及孤立变量的两个状态 |

必要的输入校验、约束编码、表示转换、常数记账以及几何布局始终执行。WMIS 构图保留所有非负权的逻辑顶点，负权过滤用于适配目标权重域。图简化阶段按 `SimplificationConfig` 在 UDG 上执行零权、孤立点、孪生和支配等规则。

- **结构性边界处理**。零变量 QUBO 可表示为常数模型。开启源预处理时，森林上的 `max_cut/udg_v1` 可生成空 UDG，通过桥边记录恢复割。0–1 背包的物品能全部同时装入时照常建模。
- **奇偶网络编码长度**。默认从线路数 $m$ 和目标数 $T$ 取安全长度 $2T\max(m-1,0)$。开启源预处理时，可从一条可行序列得到更紧的长度上界。
- **验证**。图宽精确搜索、K-center 阈值搜索、奇偶网络最短序列搜索、二次指派排列枚举和匈牙利算法属于独立的求解或验证流程。归约状态、简化证书验证、求解器状态与原问题可行性分别报告。

关闭源预处理时，仍保留颜色类代表、二次指派仿射坐标等无标签表示或可逆坐标变换。最短公共超串保留包含关系转换，因为重叠置换表示要求字符串构成反链。单位时间调度保留有限时间坐标与间隙压缩，仅在开启源预处理时删除可选的冗余容量行。因此，关闭可选预处理不保证源表示原样保留。

LCS 在关闭源预处理时保留原字符串与重复约束；人员配置与课表设计保留全部需求行，将矛盾编码为普通约束；多路割保留所有边（包括负权与零权边）的删除选择。开启后才允许相应的字符串过滤、冗余行删除、显然不可行处理与负边固定。默认图因而可能更大。

两个开关均不启用度为 1 或 2 的变量消元，也不启用专用优化搜索。空模型、自然常数模型及显式孤立消元产生的常数无需调用求解器。已弃用的 `force_core` 参数只发出弃用警告，不再生效。

## 单调交叉布局

WMIS 与 QUBO 路线共用四态交叉格布局实现。对角顶点 $d_i$ 被选中时，表示原变量 $x_i=1$。非对角格 $(i,j)$ 包含四个候选状态，各以两个比特分别表示行变量与列变量的副本；同格状态两两互斥，最多选中一个。沿对角线向外，行副本向右传播，列副本向上传播。只要连续经过的格子均选有一个状态，相邻格间的几何冲突就会禁止副本从 $1$ 变为 $0$，同时允许从 $0$ 变为 $1$。

稀疏布局在构造原始 UDG 时执行：横向传播段仅延伸至本行最右侧的必要交互，纵向传播段仅延伸至本列最上方的必要交互。若某格只需单方向传播副本，另一方向的副本在该格固定为 $1$，仅保留两个状态；两条传播段均未经过的格子留空。硬冲突通过删除对应格内的禁止状态实现（例如删除 $11$ 表示两变量不可同时取 $1$）。

对含 $n$ 个变量的布线块，若所有非对角格均保留四个状态，删去冲突状态前的总点数为 $2n^2-n$。记横向与纵向活跃段的总跨格长度为 $P$，硬约束删除的状态数为 $s_R$，则稀疏布局的顶点数为

$$n + 2P - s_R.$$

WMIS 路线按连通分量分别布线并累加点数；QUBO 路线还会为每个没有活跃传播段的孤立变量额外计入一个表示 $0$ 的顶点。[点数计算](#公共布局点数记号)

## 三类归约路线与算例

> **算例采集与绘图约定**：以下各算例的顶点数与边数均取自 `rk.reduce(...).graph`，采集时点为 UDG 构造完成后、`rk.simplify` 执行之前。示意图按 SDK 导出的坐标等比例绘制，圆盘半径均为 `1`（两点欧氏距离不超过 `1` 时连边）；圆内编号对应 UDG V3 JSON 中的顶点 `id`，蓝色顶点表示求解得到的一组最大权独立集。V3 JSON 使用十进制字符串保存坐标、权重与半径，可通过 `reduced.adapted.to_wire_graph()` 导出。

### WMIS 归约

WMIS 归约将源问题的选择对象编码为顶点、对象冲突编码为边、目标贡献编码为顶点权重，先构造一般图上的加权最大独立集，再经由上三角交叉布局转换为 UDG。

构图时，SDK 将原顶点权重 $w_i$ 置于对角顶点上，每个非对角格内的状态均赋予相同基础权重 $\delta_M=1+\sum_i w_i$（严格大于该块所有对角权重之和）。若该块含 $K$ 个非空的非对角格，则任意最优 UDG 独立集必在每格各选一个状态，贡献固定偏移 $C_M=K\delta_M$。当对角位取 $1$ 时，单调传播保证 $1$ 送达对应冲突格；由于该格已删除 $11$ 状态，对角读出必然构成合法独立集，且总权重等于 $C_M$ 加上原图独立集权重。即使某个取 $0$ 的对角位在外围出现取 $1$ 的副本，对角读出仍保持上述等价性。SDK 对保留的非负权图按连通分量构图并累加偏移，零权与孤立顶点留待图简化阶段处理。

该类路线覆盖 SAT/MAX-SAT、最大团、集合打包、顶点覆盖、精确覆盖、精确命中集、三维匹配、图着色、顶点团覆盖与最长公共子序列。解码先恢复逻辑独立集，再提取源问题的选择集合、着色或子序列，并重算目标值。

#### 加权最大团算例

**原问题**是在五点环中寻找总权重最大的团。问题 ID 为 `maximum_clique`，路线 ID 为 `maximum_clique/wmis_v1|udg`。

```json
{
  "nodes": [
    {"id": "a", "weight": 5},
    {"id": "b", "weight": 4},
    {"id": "c", "weight": 3},
    {"id": "d", "weight": 2},
    {"id": "e", "weight": 1}
  ],
  "edges": [["a", "b"], ["b", "c"], ["c", "d"], ["d", "e"], ["e", "a"]]
}
```

**中间 WMIS** 保留全部五个顶点及权重，并为原图中缺边的每对顶点添加冲突边（取补图）。例如原图中 `a` 与 `c` 不相邻，在中间图中相连以禁止同时入团，使中间图的独立集与原图的同权团一一对应。中间图的完整边集如下：

```json
[["a", "c"], ["a", "d"], ["b", "d"], ["b", "e"], ["c", "e"]]
```

**简化前的归约 UDG** 按 `a, b, c, d, e` 顺序布线。横、纵活跃段总长度各为 8，五条 WMIS 冲突边各删去一个 $11$ 状态，共得 $5+2(8+8)-5=32$ 个顶点。其中 `(a,e)` 格为空（`a` 的横向段止于 `d`，`e` 的纵向段止于 `b`）。按半径 `1` 核对坐标共得 67 条边。

![加权最大团的归约 UDG，蓝点表示最大权独立集](reduction-examples/maximum-clique.svg)

图中蓝点总权重为 `153`。九个非空的非对角格各贡献基础权重 `16`，构成偏移量 `144`；剩余权重 `9` 来自对角读出 `{a, b}`，即原图的最大权团。[完整 UDG JSON](reduction-examples/maximum-clique.json)

### QUBO 归约

QUBO 归约将源问题编码为二次无约束二元优化模型，以二元变量表达选择或赋值，用二次多项式表达目标函数与约束惩罚，再经由 QUBO 上三角几何布局转换为 UDG。

该类路线覆盖布尔整数规划、SAT/MAX-SAT、集合与数值组合、图划分、图宽类问题、旅行商、二次指派、字符串、排序调度、人员配置与课表设计等问题。其中 SAT、布尔等式 ILP 与割模型分别通过子句残差平方、等式残差平方与负割权表达式接入 QUBO。

**QUBO 编译策略与解码行为**如下：

* 默认使用 `algebra=none`。`reduction_simplification=True` 时使用 `algebra=isolated`，三种布局 `components`、`full` 和 `single_sparse` 都遵循同一配置。
* 孤立消元仅处理既无非零二次项也无硬冲突的变量。若线性系数 $h<0$，固定为 $1$，否则固定为 $0$。常数增加 $\min(0,h)$，固定值随归约结果保存。合并同类项、使用 $x_i^2=x_i$、精确重标度、分量布局和变量排序始终保留。
* `encoding=value_preserving` 描述交给几何构造的模型。开启孤立消元时，编码接受与固定值相容的候选并保持最优值。编译产物的 `context.contract=v2` 记录实际配置，加载和解码按该配置重建。历史 `v1` 使用 `source_preprocessing=True` 和 `reduction_simplification=False`。
* 解码恢复原变量后，补回常数与目标偏移，重算源问题目标值并校验源约束；判定问题同步保存并校验可行性阈值。调度类解码根据恢复后的完整作业顺序重算真实罚金，真实罚金与中间模型中的“未选中作业罚金”可能不同。

孤立消元的恢复会对照源模型核验保存的固定值与常数偏移，不相容的输入候选会被拒绝。验证分别报告局部恒等式与固定值相容的赋值检查。`encoding=value_preserving` 不表示保留原 QUBO 的所有赋值；调度和 Steiner 树等源问题解码还可能改进非规范候选。

只有 `ReductionConfig` 可以启用孤立消元；旧的 `preprocess_qubo=True` 与源元数据中的最小化请求仍被拒绝。历史 `v1` 产物加载时严格比较模型与几何，较早的不兼容消元存档仍需重新生成。零系数删除与常数记账始终执行。

#### 子集和算例

**原问题**是从 `[2, 3, 6]` 中选出若干个数，使其和恰好等于 `5`。问题 ID 为 `subset_sum`，路线 ID 为 `subset_sum/qubo_v1|udg`。

```json
{
  "values": [2, 3, 6],
  "target": 5
}
```

**中间 QUBO** 用二元变量 $x_1, x_2, x_3$ 分别表示是否选入 `2`、`3`、`6`，最小化选数之和与目标值之差的平方：

$$Q(x) = (2x_1 + 3x_2 + 6x_3 - 5)^2 = 25 - 16x_1 - 21x_2 - 24x_3 + 12x_1x_2 + 24x_1x_3 + 36x_2x_3.$$

**简化前的归约 UDG** 由 QUBO 上三角构图生成，共 15 个顶点、34 条边。

![子集和归约得到的 UDG，蓝点表示最大权独立集](reduction-examples/subset-sum.svg)

图中蓝点总权重为 `1231`。本例构图基础偏移 $C_Q = 1206$，QUBO 常数 $c = 25$，对应能量 $Q(x) = 1206 + 25 - 1231 = 0$。解码得到 `(1, 1, 0)`，即选入 `2` 与 `3`，其和恰好为 `5`。[完整 UDG JSON](reduction-examples/subset-sum.json)

#### 平衡图二划分算例

**原问题**是在路径 `0–1–2–3` 上将四个顶点均分为两组，使跨组边数最少。问题 ID 为 `graph_partitioning`，路线 ID 为 `graph_partitioning/maxcut_v1|qubo|udg`。

```json
{
  "num_vertices": 4,
  "edges": [[0, 1], [1, 2], [2, 3]]
}
```

**第一阶段（带权 MaxCut）**：在四个原顶点间补全完全图，原图已有边权设为 `3`，补入边权设为 `4`。较高的基准边权鼓励均分顶点：在 `2 + 2` 划分下，中间图割权等于 `16` 减去原图跨组边数，因此最大化中间图割权等价于最小化原图跨组边数。完整边集按 `[端点, 端点, 权重]` 给出：

```json
{
  "num_vertices": 4,
  "edges": [[0, 1, 3], [0, 2, 4], [0, 3, 4], [1, 2, 3], [1, 3, 4], [2, 3, 3]]
}
```

**第二阶段（QUBO）**：以 $x_i\in\{0,1\}$ 表示顶点 $i$ 的分组。每条中间边 $(u,v)$ 贡献 $-w_{uv}(x_u+x_v-2x_ux_v)$，最小化能量对应最大化中间割权：

$$Q(x) = -11x_0 - 10x_1 - 10x_2 - 11x_3 + 6(x_0x_1 + x_1x_2 + x_2x_3) + 8(x_0x_2 + x_0x_3 + x_1x_3).$$

**简化前的归约 UDG** 共 28 个顶点、72 条边。

![平衡图二划分归约得到的 UDG，蓝点表示最大权独立集](reduction-examples/graph-partitioning.svg)

图中蓝点总权重为 `1545`，基础偏移 $C_Q = 1530$（常数 $c = 0$），对应 QUBO 能量 $Q(x) = 1530 - 1545 = -15$，即中间图割权为 `15`。解码得到划分 `{0, 1}` 与 `{2, 3}`，原图跨组边仅 `[1, 2]` 一条。[完整 UDG JSON](reduction-examples/graph-partitioning.json)

### 专用几何构造

专用几何构造直接结合源问题结构，采用覆盖网格、模块覆盖、置换几何或网络组件生成 UDG，并保存几何选择与源问题对象之间的映射。

该类路线覆盖集合覆盖、支配集、图着色、顶点团覆盖、最大割、有向反馈顶点集、反馈弧集、有向与无向哈密顿回路、Steiner 树、带奖惩的 Steiner 森林与有理数二次指派。其中带奖惩的 Steiner 森林先归约为 Steiner 树，再接入相应几何构造。解码依据保存的映射直接还原集合、划分、回路、树边或指派。

#### 最小集合覆盖算例

**原问题**是从三个候选集合中选出数量最少的集合，使其并集覆盖 `{a, b, c}`。问题 ID 为 `set_cover`，路线 ID 为 `set_cover/udg_v1`。

```json
{
  "universe": ["a", "b", "c"],
  "sets": [
    {"id": "S1", "elements": ["a", "b"]},
    {"id": "S2", "elements": ["b", "c"]},
    {"id": "S3", "elements": ["a", "c"]}
  ]
}
```

**覆盖网格**以集合为行、元素为列，表中 `1` 表示该行集合包含对应列元素：

| 集合 | a | b | c |
|---|---:|---:|---:|
| S1 | 1 | 1 | 0 |
| S2 | 0 | 1 | 1 |
| S3 | 1 | 0 | 1 |

该路线使用矩形网格组件直接编码集合覆盖。普通格具有左、右两种横向类型，每种类型各含 $0$、$1$ 两种纵向状态。若某行集合包含对应列元素，则将该格右类型的两个状态合并为特殊状态 $T$：横向上 $T$ 属于右类型，右类型一旦出现便延续至行尾，表示选中该集合；纵向上 $T$ 可中断相邻格间的传播约束。列边界按首、末包含位置裁剪，迫使从列顶 $0$ 到列尾 $1$ 的跳变至少经过一个 $T$，从而保证每列均被至少一个选中集合覆盖。

对可覆盖的非空论域与至少两个候选集合，实现为每格赋予基础权重 $m+1$，并对每个未选集合的行尾额外奖励 $1$（$m$ 为集合数，$r$ 为元素数）。由此任一最优独立集必占满网格，总权重为 $mr(m+1)+m$ 减去所选集合数。几何布局采用半径 `1`、节距 `13/10` 的十进制坐标，默认 `coordinate_scale=1` 即可导出本例的 UDG。

**简化前的归约 UDG** 包含 9 个格子。对 $m$ 个集合、$r$ 个元素与 $\nu$ 次包含关系，顶点数为 $2mr-\nu+2\sum_j(\ell_j-f_j)$，其中 $f_j, \ell_j$ 分别为第 $j$ 列首、末包含的行号。本例 $\nu=6$，三列的首末跨度依次为 `2`、`1`、`1`，共得 $2\cdot 3\cdot 3 - 6 + 2(2+1+1) = 20$ 个顶点、27 条边，每格含一个蓝点。

![最小集合覆盖归约得到的 UDG，蓝点表示最大权独立集](reduction-examples/set-cover.svg)

每格基础权重为 `4`，未选集合的行尾额外贡献 `1`。对每格恰选一个状态的独立集，UDG 权重加上所选集合数等于 `9 × 4 + 3 = 39`。图中蓝点总权重为 `37`，对应最少需选 `39 - 37 = 2` 个集合。解码读取行尾状态得到 `{S1, S3}`（由于本例对称，复现求解也可能输出同等最优的 `{S1, S2}` 或 `{S2, S3}`）。[完整 UDG JSON](reduction-examples/set-cover.json)

## 目标值映射、解恢复与验证

每条归约路线均需明确候选解编码、原目标值与目标图权重之间的映射关系，以及解的还原逻辑。以 `maximum_clique/wmis_v1|udg` 为例：第一步取补图并保留原权重，使原图团与中间图独立集同权对应；几何构造前仅排除负权顶点（因允许空团，去除负权顶点不降低最优值），零权顶点留待 UDG 简化；随后几何构造保存自身映射、偏移量与恢复条件。

* **调用与解码**：`rk.reduce` 保存选定路线、中间模型、变量映射与目标偏移。取得简化核的解后，`rk.decode` 先还原图上顶点选择，再调用路线解码器。原问题可行性见 `DecodedSolution.feasible`，最终目标值以还原后的重算结果为准。
* **实验状态与测试范围**：当前目录中的路线均标记为 `experimental`。内部测试提供有限规模实例的回归与验收检查，测试源码不在本仓库交付；一般性的正确性证明需针对满足前置条件的所有输入建立目标值对应与解恢复性质。
* 逻辑归约、Ising 编码和单位圆盘图构造的文献见[算法依据及参考文献](publications.md#algorithm-references)。

> **验证边界**：归约构造成功仅表示结构与接口检查通过，不代表已通过有限规模精确验证或获得数学认证。内部测试可以分别求解有限规模的源问题、中间模型与目标 UDG 作比较，但这不属于常规归约流程，也不能替代一般性证明。

## 复现算例

将上方任一算例的问题 ID、路线 ID 与原问题 JSON 填入 `problem_id`、`route_id` 与 `data` 即可复现。以下配置清空简化算法以保留原始 UDG 顶点编号，便于与示意图中的蓝点直接对照（存在多个最优解时，求解器可能返回另一组等价蓝点）。

```python
import rydkit as rk

reduced = rk.reduce(rk.Problem(problem_id, data), route=route_id)

# reduced.graph 保存简化前的原始 UDG；如需导出 V3 JSON 结构，可调用：
wire_graph = reduced.adapted.to_wire_graph()

# algorithms=() 用于禁用化简规则，保持顶点 ID 与算例示意图一致
compiled = rk.simplify(
    reduced,
    config=rk.SimplificationConfig(strategy=rk.KaMIS(algorithms=())),
)
solved = rk.solve(compiled.kernel)
assert solved.status == "optimal" and solved.solution is not None
decoded = rk.decode(compiled, solved.solution)

print("UDG 顶点集:", solved.solution.vertices)
print("解码结果:", decoded.solution)
```

内部证明文档不随本仓库交付。项目论文进展见[如何引用本项目](publications.md#citing-this-project)。

## 支持的问题

下表按英文标识字母序完整列出全部 58 类问题，数字表示各类完整 UDG 路线的数量。常用问题的字段和示例见[输入指南索引](problems.md#find-a-model)，各问题的路线 ID 与输入限制见[完整目录](problem-catalog.md)。

| 问题 | 标识 | WMIS | QUBO | 专用几何 |
|---|---|---:|---:|---:|
| 0–1 整数线性规划（整数等式约束） | `binary_ilp_equality` | — | 1 | — |
| 图着色 / 最小色数 | `chromatic_number` | 1 | 1 | 1 |
| 布尔电路可满足性 | `circuit_sat` | — | 1 | — |
| 最近向量问题 | `closest_vector_problem` | — | 1 | — |
| 割宽 | `cutwidth` | — | 1 | — |
| 循环排序 | `cyclic_ordering` | — | 1 | — |
| 最小有向反馈顶点集 | `directed_feedback_vertex_set` | — | — | 1 |
| 有向哈密顿回路 | `directed_hamiltonian_circuit` | — | — | 1 |
| 最小精确覆盖 | `exact_cover` | 1 | 1 | — |
| 最小精确命中集 | `exact_hitting_set` | 1 | 1 | — |
| 平衡图二划分 | `graph_partitioning` | — | 2 | — |
| 交换分组 | `grouping_by_swapping` | — | 1 | — |
| 离散 k 中心 | `k_center` | — | 1 | — |
| 0–1 背包（v1 要求正整数，v2 支持非负整数） | `knapsack_01` | — | 2 | — |
| 最长公共子序列 | `longest_common_subsequence` | 1 | — | — |
| MAX-2SAT | `max2sat` | — | 2 | — |
| 加权 Max-3-Lin2 | `max3lin2` | — | 1 | — |
| 3-SAT / MAX-3-SAT / 加权 MAX-3-SAT | `max3sat` | — | 1 | — |
| 加权最大割 | `max_cut` | — | — | 1 |
| SAT / MAX-SAT / 加权 MAX-SAT | `max_sat` | 1 | 1 | — |
| 最大团 / 最大权团 | `maximum_clique` | 1 | 1 | — |
| 最大似然排序 | `maximum_likelihood_ranking` | — | 1 | — |
| 带编码输入的最小奇偶网络 | `minimal_parity_network_encoded_inputs` | — | 1 | — |
| 最小支配集 | `minimum_dominating_set` | — | — | 1 |
| 最小反馈弧集 | `minimum_feedback_arc_set` | — | — | 1 |
| 最小多路割 | `minimum_multiway_cut` | — | 1 | — |
| 最小惩罚作业调度 | `minimum_penalty_job_scheduling` | — | 1 | — |
| 最小 Steiner 树 | `minimum_steiner_tree` | — | — | 1 |
| 最小总拖期排序（单位处理时间） | `minimum_tardiness_sequencing` | — | 1 | — |
| 最小顶点团覆盖 | `minimum_vertex_clique_cover` | 1 | 1 | 1 |
| 非全相等可满足性 | `nae_satisfiability` | — | 2 | — |
| 带目标和的数值匹配 | `numerical_matching_with_target_sums` | — | 1 | — |
| 恰一 3-SAT | `one_in_three_satisfiability` | — | 1 | — |
| 最优线性排列 | `optimal_linear_arrangement` | — | 1 | — |
| 涂装车间 | `paint_shop` | — | 1 | — |
| 最小差值划分 | `partition` | — | 1 | — |
| 路径宽 | `pathwidth` | — | 1 | — |
| 有优先约束的调度 | `precedence_constrained_scheduling` | — | 1 | — |
| 带奖惩的 Steiner 森林 | `prize_collecting_steiner_forest` | — | — | 1 |
| 有理数二次指派 | `quadratic_assignment` | — | — | 1 |
| 整数二次指派（单射） | `quadratic_assignment_injection` | — | 1 | — |
| 独立截止期调度 | `scheduling_with_individual_deadlines` | — | 1 | — |
| 最小加权完成时间排序 | `sequencing_to_minimize_weighted_completion_time` | — | 1 | — |
| 最小集合覆盖 | `set_cover` | — | — | 1 |
| 最大集合打包 / 最大权集合打包 | `set_packing` | 1 | 1 | — |
| 最短公共超串 | `shortest_common_superstring` | — | 1 | — |
| 整数 Ising 自旋玻璃 | `spin_glass` | — | 2 | — |
| 堆垛机路线 | `stacker_crane` | — | 1 | — |
| 班次模板人员配置 | `staff_scheduling` | — | 1 | — |
| 子集和（精确等式） | `subset_sum` | — | 1 | — |
| 平方和划分 | `sum_of_squares_partition` | — | 1 | — |
| 最大三维匹配 / 最大权三维匹配 | `three_dimensional_matching` | 1 | 1 | — |
| 3-划分 | `three_partition` | — | 2 | — |
| 课表设计（可用时段与精确工作量） | `timetable_design` | — | 1 | — |
| 旅行商 | `traveling_salesman` | — | 1 | — |
| 树宽 | `treewidth` | — | 1 | — |
| 无向哈密顿回路 | `undirected_hamiltonian_circuit` | — | — | 1 |
| 最小顶点覆盖 / 最小权顶点覆盖 | `vertex_cover` | 1 | 1 | — |

## 各问题物理点数计算公式

本节汇总公开 SDK/CLI 全部 **58 类问题、75 条完整 UDG 归约路线**在 `rk.reduce` 完成后、`rk.simplify` 执行之前的物理顶点数（即 `reduced.graph` 的顶点数）计算公式与上界。各行参数仅在所属问题内定义，不跨行共享含义。

### 公共布局点数记号

沿用[单调交叉布局](#单调交叉布局)的记号，对单块含 $n$ 个逻辑对象、总活跃段跨格长度为 $P=\sum_{i=1}^n(R_i-L_i)$、硬冲突删态数为 $s_R$ 的布线块，稀疏布局与完整上三角布局的点数分别记为：

- **WMIS 路线**：按非负权逻辑图的连通分量 $G_a=(V_a,E_a)$ 分别布线并累加点数（记 $N_a=\lvert V_a \rvert$、$e_a=\lvert E_a \rvert$），单块稀疏点数为 $N_a + 2P_a - e_a$；完整上三角布局上界记为

$$\mathcal{U}_{\mathrm{M}}(N, e) = \begin{cases} N, & N \le 1,\\ 2N^2 - N - e, & N \ge 2. \end{cases}$$

  其中 $N=1$ 对应 `rk.reduce` 保留的孤立逻辑顶点（留待 `rk.simplify` 化简）。多连通分量时满足 $N_{\mathrm{UDG}} \le \sum_a \mathcal{U}_{\mathrm{M}}(N_a, e_a) \le \mathcal{U}_{\mathrm{M}}(N, e)$。

- **QUBO 路线**：在 `algebra=none` 策略下不消去孤立变量或低度变量；设最终逻辑变量数为 $t$，无活跃传播段的孤立变量数为 $n_{\mathrm{iso}}$（每个孤立变量保留互斥的 $0$、$1$ 两个物理点），则稀疏布局点数为

$$N_{\mathrm{UDG}} = t + 2P - s_R + n_{\mathrm{iso}}.$$

  完整上三角布局点数函数记为

$$\mathcal{U}_{\mathrm{Q}}(t) = \begin{cases} 0, & t = 0,\\ 2, & t = 1,\\ 2t^2 - t, & t \ge 2. \end{cases}$$

  存在 $s_R$ 对硬冲突时，无孤立变量的完整删态布局精确为 $\mathcal{U}_{\mathrm{Q}}(t) - s_R$（$t\ge 2$）；按相互作用连通分量拆分时，总点数不超过各分量 $\mathcal{U}_{\mathrm{Q}}(t_a)$ 之和。

- **中间 MaxCut 接入 QUBO**：对含 $N$ 个顶点的中间割图，直接转 QUBO 保留全部 $N$ 个变量，物理点数至多 $\mathcal{U}_{\mathrm{Q}}(N)$；若采用双连通块拆分并每块固定一位（如 `max_cut` 专用路线），则至多 $\sum_B \mathcal{U}_{\mathrm{Q}}(\lvert B \rvert - 1) \le \mathcal{U}_{\mathrm{Q}}(\max\{N-1, 0\})$。

- **中间 SAT 接入 QUBO**。保留 SAT 的全部变量，并为每个长度为 $k$ 的子句增加 $a(k)$ 个辅助位。$k\ge 1$ 时 $a(k)=\lceil\log_2 k\rceil$，空子句的 $a(0)=0$。该计数用于从 SAT 模型桥接的路线。

### 58 类问题物理点数汇总

下表按与[支持的问题](#支持的问题)完全一致的英文标识字母序排列，覆盖全部 75 条公开路线。
涉及源数据裁剪或模块选择的各行使用 `source_preprocessing=True`，QUBO 几何计数按 `reduction_simplification=False` 给出。使用其他配置时，先取得实际中间模型和布局，再代入通用计数式。
图宽路线在原图至多有一个顶点或编译后无变量时构造单点终止图。奇偶网络在目标已全部满足或存在不可达目标时构造单点终止图。

| 问题 | 标识 | 路线类型 | 中间规模与关键参数 | 物理点数计算公式与上界 |
|---|---|---|---|---|
| 0–1 整数线性规划（整数等式约束） | `binary_ilp_equality` | QUBO | $t = n - k$（$n$ 为原变量数，$k$ 为已验证整数仿射消元数，无消元时 $k=0$） | $N_{\mathrm{UDG}} = t + 2P + n_{\mathrm{iso}} \le \mathcal{U}_{\mathrm{Q}}(n - k) \le \mathcal{U}_{\mathrm{Q}}(n) = O(n^2)$ |
| 图着色 / 最小色数 | `chromatic_number` | WMIS / QUBO / 专用几何 | 颜色上界 $k$、锚团大小 $r$、允许色集 $D_v$ 与显式色集 $B_v = D_v \setminus \{d_v\}$；$N_R = \binom{n}{2} - m$；$t_C = \sum_{v\notin C}(\lvert D_v \rvert - 1) + (k - r)$，$h_C = \sum_{v\notin C}\binom{\lvert B_v \rvert}{2} + \sum_{\{u,v\}\in E,\,u,v\notin C}\lvert B_u \cap B_v \rvert + \sum_{v\notin C}\lvert B_v \setminus [r] \rvert$ | **WMIS（代表图）**：$\le \mathcal{U}_{\mathrm{M}}(N_R, e_R) = O(N_R^2)$；<br>**QUBO（默认色硬冲突）**：稀疏 $t_C + 2P - h_C + n_{\mathrm{iso}}$，完整 $\mathcal{U}_{\mathrm{Q}}(t_C) - h_C = O(n^2k^2)$；<br>**专用几何**：择优上界 $\min\{\mathcal{U}_{\mathrm{M}}(N_R, e_R),\ \mathcal{U}_{\mathrm{Q}}(t_C) - h_C\} = O(n^4)$ |
| 布尔电路可满足性 | `circuit_sat` | QUBO | 经 SAT：$n_{\mathrm{SAT}} = n + g \le n + 2N$，$m_{\mathrm{SAT}} = 2g_{\neg} + 3g_{\land} + 3g_{\lor} + 4g_{\oplus} + 2O_v + O_c \le 8N + 2O$，$L_{\mathrm{SAT}} = 4g_{\neg} + 7g_{\land} + 7g_{\lor} + 12g_{\oplus} + 4O_v + O_c \le 24N + 4O$；再转 QUBO 位数 $t = n_{\mathrm{SAT}} + \sum_{C \in \mathcal{C}_{\mathrm{SAT}}} a(\lvert C \rvert)$，其中 $\mathcal{C}_{\mathrm{SAT}}$ 为生成的子句序列 | $N_{\mathrm{UDG}} \le \mathcal{U}_{\mathrm{Q}}(t) = O((n_{\mathrm{SAT}} + L_{\mathrm{SAT}})^2) \subseteq O((n + N + O)^2)$ |
| 最近向量问题 | `closest_vector_problem` | QUBO | 整数盒宽 $M_i = u_i - \ell_i$，$b_i = \lceil\log_2(M_i + 1)\rceil$（$M_i=0$ 时 $b_i=0$），$t = \sum_{i=1}^n b_i = O(n^2h + n^2\log(n+1) + n\log(m+1))$（$h$ 为输入整数最大位长） | $N_{\mathrm{UDG}} = t + 2P + n_{\mathrm{iso}} \le \mathcal{U}_{\mathrm{Q}}(t)$ |
| 割宽 | `cutwidth` | QUBO | 孪生类大小 $d_a$、团标志 $\iota_a$、$\ell_a = \lceil\log_2(d_a+1)\rceil$、$L = \sum_a \ell_a$、$q_{\mathrm{type}} = \sum_{a<b,\,A_{ab}=1}\ell_a\ell_b + \sum_{a:\iota_a=1}\binom{\ell_a}{2}$；$t_{\mathrm{type}} = (n-1)(L + q_{\mathrm{type}}) + n\lceil\log_2(m+1)\rceil$ | **终止分支**为 $1$ 点。<br>**其余分支** $N_{\mathrm{UDG}} = t_{\mathrm{type}} + 2P + n_{\mathrm{iso}} \le \mathcal{U}_{\mathrm{Q}}(t_{\mathrm{type}}) = O(n^6)$ |
| 循环排序 | `cyclic_ordering` | QUBO | $t = \binom{n}{2}$，$e_Q = 3\binom{n}{3}$ | $N_{\mathrm{UDG}} \le \mathcal{U}_{\mathrm{Q}}\!\left(\binom{n}{2}\right) = O(n^4)$ |
| 最小有向反馈顶点集 | `directed_feedback_vertex_set` | 专用几何 | 非平凡强连通块 $D_\ell=(V_\ell,A_\ell)$（$n_\ell=\lvert V_\ell \rvert$、$m_\ell=\lvert A_\ell \rvert$、反向弧对数 $a_\ell$、$m_{1,\ell}=m_\ell-2a_\ell$、$b_\ell=\lceil\log_2 n_\ell\rceil$）：高度 QUBO $t_{F,\ell} = n_\ell(1+b_\ell) + m_{1,\ell}(b_\ell+2)$、硬冲突 $a_\ell$；层级 WMIS $N_\ell = n_\ell^2$、$e_{F,\ell} = n_\ell\binom{n_\ell}{2} + m_\ell\frac{n_\ell(n_\ell+1)}{2} - a_\ell n_\ell$ | $N_{\mathrm{UDG}} \le \sum_\ell \min\{\mathcal{U}_{\mathrm{M}}(n_\ell^2, e_{F,\ell}),\ \mathcal{U}_{\mathrm{Q}}(t_{F,\ell}) - a_\ell\} = O(n_0^4)$（稀疏块 $m_\ell = O(n_\ell)$ 时单块为 $O(n_\ell^2\log^2 n_\ell)$） |
| 有向哈密顿回路 | `directed_hamiltonian_circuit` | 专用几何 | $n\ge 3$，固定根 $r$：位置 WMIS $N' = (n-1)(n-3) + d^+(r) + d^-(r)$、去重冲突边 $e'$；流 QUBO $t_{\mathrm{HC}} = m(1 + 2\lceil\log_2 n\rceil)$ | $N_{\mathrm{UDG}} \le \min\{\mathcal{U}_{\mathrm{M}}(N', e'),\ \mathcal{U}_{\mathrm{Q}}(t_{\mathrm{HC}})\}$，分别界于 $O(n^4)$ 与 $O(m^2\log^2 n)$ |
| 最小精确覆盖 | `exact_cover` | WMIS / QUBO | 源预处理后保留 $m' \le m$ 个非空互异候选集合，相交对数 $e'_C$ | **WMIS**：$\le \mathcal{U}_{\mathrm{M}}(m', e'_C) = O((m')^2)$；<br>**QUBO**：$\le \mathcal{U}_{\mathrm{Q}}(m') = O((m')^2) \subseteq O(m^2)$ |
| 最小精确命中集 | `exact_hitting_set` | WMIS / QUBO | 源预处理后保留 $r' \le r$ 个候选元素，同约束冲突边数 $e'_H$ | **WMIS**：$\le \mathcal{U}_{\mathrm{M}}(r', e'_H) = O((r')^2)$；<br>**QUBO**：$\le \mathcal{U}_{\mathrm{Q}}(r') = O((r')^2) \subseteq O(r^2)$ |
| 平衡图二划分 | `graph_partitioning` | QUBO（2 条） | 偶数阶 $n$ 顶点；两条路线耦合支撑均为完全图 $K_n$（$e_Q = \binom{n}{2}$） | **直接 QUBO**：$N_{\mathrm{UDG}} = \mathcal{U}_{\mathrm{Q}}(n) = 2n^2 - n$（$n\ge 2$）；<br>**经 MaxCut**：直接转 QUBO 同为 $\mathcal{U}_{\mathrm{Q}}(n) = 2n^2 - n$（若按块固定一位则 $\le \mathcal{U}_{\mathrm{Q}}(n-1)$） |
| 交换分组 | `grouping_by_swapping` | QUBO | 显式字母表大小 $a$；$t = \binom{a}{2}$，$e_Q = 3\binom{a}{3}$ | $N_{\mathrm{UDG}} \le \mathcal{U}_{\mathrm{Q}}\!\left(\binom{a}{2}\right) = O(a^4)$ |
| 离散 k 中心 | `k_center` | QUBO | 客户域大小 $q_v \le n$，不同成本档数 $R \le n^2$，有理模式松弛位 $\beta_{\mathrm{mode}} = \lfloor\log_2 \min\{k,n\}\rfloor + 1$（原生模式为 $0$）；$t_0 = n + \sum_v(q_v - 1) + (R - 1) + \beta_{\mathrm{mode}}$，$t = \max\{2, t_0\}$ | $N_{\mathrm{UDG}} \le \mathcal{U}_{\mathrm{Q}}(t) = O((n+1)^4)$（完整布局为 $2t^2 - t$） |
| 0–1 背包 | `knapsack_01` | QUBO（2 条） | 容量 $B$。v1 要求正整数重量、收益和容量，过滤超重物品后剩 $r$ 项，$t_1=r+\lceil\log_2(B+1)\rceil$。v2 允许非负整数重量、收益和容量，保留全部物品，其中 $p$ 项为正重量，$z$ 项为零重量。与松弛位构成完全交互的变量有 $t_2=p+\max\{1,\lceil\log_2(B+1)\rceil\}$ 个 | **v1（容量预处理）** 在 $r=0$ 时为 $0$ 点，其余为 $\mathcal{U}_{\mathrm{Q}}(t_1)$。<br>**v2（逻辑编码）** 为 $\mathcal{U}_{\mathrm{Q}}(t_2)+2z$，其中零重量物品各对应一个孤立变量 |
| 最长公共子序列 | `longest_common_subsequence` | WMIS | $k$ 串总长 $T$、最短长 $L$；锚图 $N_a = h(m+1) + \sum_{r,p} a_{r,p}$、边数 $e_a$；元组图 $N_t = \sum_{p=0}^{h-1}\prod_{r=0}^{m-1} a_{r,p}$、边数 $e_t$；择小得 $(N, e)$，满足 $N \le L(k+T-L)$，$e \le A(S-A) + L(k-1)$ | $N_{\mathrm{UDG}} \le \mathcal{U}_{\mathrm{M}}(N, e) = O\bigl(L^2(k + T - L)^2\bigr)$ |
| MAX-2SAT | `max2sat` | QUBO（2 条） | $n$ 变量、$m$ 条二文字子句；经带符号 MaxCut 生成 $n+1$ 顶点割图（$e \le \min\{\binom{n+1}{2}, n+m, 3m\}$） | **直接 QUBO**：$t = n$，$\le \mathcal{U}_{\mathrm{Q}}(n) = O(n^2)$；<br>**经 MaxCut**：直接转 QUBO $\le \mathcal{U}_{\mathrm{Q}}(n+1)$（固定参考点时 $\le \mathcal{U}_{\mathrm{Q}}(n)$），均为 $O(n^2)$ |
| 加权 Max-3-Lin2 | `max3lin2` | QUBO | 辅助位预算 $B_{\mathrm{aux}} = \sum_a \min\!\left\{D_a,\ b_a + \binom{b_a}{2}\right\} + \lvert \mathcal{P}_0 \rvert$（$b_a = \lceil\log_2(D_a+1)\rceil$）；$t_0 = n + B_{\mathrm{aux}}$，$t = \max\{2, t_0\}$ | $N_{\mathrm{UDG}} \le \mathcal{U}_{\mathrm{Q}}(t) = O((n + B_{\mathrm{aux}} + 1)^2)$（线性辅助子类 $O((n+1)^2)$，一般成对覆盖回退 $O((n+1)^4)$） |
| 3-SAT / MAX-3-SAT / 加权 MAX-3-SAT | `max3sat` | QUBO | 规范化后 $n'$ 变量、$m_3$ 条三文字子句；$t_3 = n' + m_3$（原子句数 $m_0$，纯文字化简后 $t_3 \le \lfloor 5m_0/2 \rfloor$） | $N_{\mathrm{UDG}} \le \mathcal{U}_{\mathrm{Q}}(t_3) = O((n' + m_3)^2) \subseteq O(m_0^2)$ |
| 加权最大割 | `max_cut` | 专用几何 | 删零权边后拆分为双连通块 $B$，非桥块固定一位得 $\lvert B \rvert - 1$ 变量 | $N_{\mathrm{UDG}} \le \sum_{B\text{ 非桥块}} \mathcal{U}_{\mathrm{Q}}(\lvert B \rvert - 1) \le \mathcal{U}_{\mathrm{Q}}(\max\{n-1, 0\}) = O(n^2)$ |
| SAT / MAX-SAT / 加权 MAX-SAT | `max_sat` | WMIS / QUBO | 规范化后 $n'$ 变量、$m'$ 子句（长度 $k_j$、总出现 $L' = \sum_j k_j \le L_0$）；$e_{\mathrm{SAT}} = \sum_j \binom{k_j}{2} + \sum_i a_i b_i$；$d_j = \max\{0, \lceil\log_2 k_j\rceil - 1\}$，$t_{\mathrm{SAT}} = n' + \sum_j d_j$ | **WMIS**：$\le \mathcal{U}_{\mathrm{M}}(L', e_{\mathrm{SAT}}) = O(L_0^2)$；<br>**QUBO**：$\le \mathcal{U}_{\mathrm{Q}}(t_{\mathrm{SAT}}) = O((n' + \sum_j d_j)^2) \subseteq O(L_0^2)$ |
| 最大团 / 最大权团 | `maximum_clique` | WMIS / QUBO | WMIS 排除负权后保留 $n_{\ge 0}$ 点、$m_{\ge 0}$ 原边，补图边数 $e_{\mathrm{L}} = \binom{n_{\ge 0}}{2} - m_{\ge 0}$；QUBO 保留全部 $n$ 变量 | **WMIS**：稀疏 $\sum_a(N_a + 2P_a - e_a) \le \mathcal{U}_{\mathrm{M}}(n_{\ge 0}, e_{\mathrm{L}}) = O(n^2)$；<br>**QUBO**：$\le \mathcal{U}_{\mathrm{Q}}(n) = O(n^2)$ |
| 最大似然排序 | `maximum_likelihood_ranking` | QUBO | $t = \binom{n}{2}$，$e_Q = 3\binom{n}{3}$ | $N_{\mathrm{UDG}} \le \mathcal{U}_{\mathrm{Q}}\!\left(\binom{n}{2}\right) = O(n^4)$ |
| 带编码输入的最小奇偶网络 | `minimal_parity_network_encoded_inputs` | QUBO | $m$ 条线、位宽 $n$、秩 $d = \operatorname{rank}(E)$、去重未覆盖目标数 $s \le L$、可行时限 $U \le 2s(m-1)$；$q = U(4md + d + 2m + 1 + sm)$ | **终止分支**为 $1$ 点。<br>**其余分支**采用完整布局，$N_{\mathrm{UDG}} = 2q^2 - q = O\bigl(L^2 m^4 (\min\{m,n\} + L)^2\bigr)$ |
| 最小支配集 | `minimum_dominating_set` | 专用几何 | 认证模块数 $r \le n$、商图 $H$、内部全能标志 $u_i \in \{0,1\}$；$q = 2\lvert E(H) \rvert + \sum_{i=1}^r u_i$ | **直接覆盖网格（精确）**：$N_{\mathrm{UDG}} = 4r^2 + 2r - q \le 4r^2 + r \le 4n^2 + n = O(n^2)$（全单点时 $4n^2 + n - 2m$） |
| 最小反馈弧集 | `minimum_feedback_arc_set` | 专用几何 | 删自环与双向弧对后拆分为非平凡强连通块 $D_\ell=(V_\ell,A_\ell)$（$n_\ell, m_\ell$，$b_\ell = \lceil\log_2 n_\ell\rceil$）：成对 QUBO $t_{\mathrm{pair},\ell} = \binom{n_\ell}{2}$；高度 QUBO $t_{\mathrm{height},\ell} = n_\ell b_\ell + m_\ell(b_\ell + 2)$ | $N_{\mathrm{UDG}} \le \sum_\ell \min\!\left\{\mathcal{U}_{\mathrm{Q}}\!\left(\binom{n_\ell}{2}\right),\ \mathcal{U}_{\mathrm{Q}}(t_{\mathrm{height},\ell})\right\} = O(\lvert V \rvert^4)$（稀疏块 $m_\ell = O(n_\ell)$ 时单块为 $O(n_\ell^2\log^2 n_\ell)$） |
| 最小多路割 | `minimum_multiway_cut` | QUBO | $n$ 顶点、$k$ 终端（$2\le k\le n$）；$t = nk$，$e_Q = n\binom{k}{2} + m_+ k(k-1)$ | $N_{\mathrm{UDG}} \le \mathcal{U}_{\mathrm{Q}}(nk) = O(n^2k^2) \subseteq O(n^4)$ |
| 最小惩罚作业调度 | `minimum_penalty_job_scheduling` | QUBO | $p$ 个作业、$m\le p$ 个有效截止期 $d_g < T_{\mathrm{sum}}$、$b_g = \lceil\log_2(d_g+1)\rceil$、$b_T = \lceil\log_2(T_{\mathrm{sum}}+1)\rceil$；$q_J = p + \sum_{g=1}^m b_g \le 2pb_T$，硬冲突数 $\lvert \mathcal{H}_J \rvert$ | 稀疏 $q_J + 2P - \lvert \mathcal{H}_J \rvert + n_{\mathrm{iso}}$，完整删态 $\mathcal{U}_{\mathrm{Q}}(q_J) - \lvert \mathcal{H}_J \rvert = O((p + \sum_g b_g)^2) \subseteq O(p^2 b_T^2)$ |
| 最小 Steiner 树 | `minimum_steiner_tree` | 专用几何 | 终端分量 $n$ 点 $m$ 边、终端集 $R$（$\lvert R \rvert \ge 2$）、根 $r\in R$：整数流 QUBO $t_S = m(1 + 3\lceil\log_2 \lvert R \rvert\rceil)$；父指针 WMIS $N_S = 1 + n - \lvert R \rvert + 2m(n-1) - (2n-3)\deg(r)$、去重边数 $e_S$ | $N_{\mathrm{UDG}} \le \min\{\mathcal{U}_{\mathrm{Q}}(t_S),\ \mathcal{U}_{\mathrm{M}}(N_S, e_S)\}$，流路线为 $O(m^2\log^2 \lvert R \rvert) \subseteq O(n^4\log^2 n)$，状态路线为 $O(n_0^6)$ |
| 最小总拖期排序（单位处理时间） | `minimum_tardiness_sequencing` | QUBO | $n$ 个单位工时任务；$t = n^2$，$e_Q \le \min\!\left\{\binom{n^2}{2},\ n^2(n-1) + q\frac{n(n+1)}{2}\right\}$ | $N_{\mathrm{UDG}} \le \mathcal{U}_{\mathrm{Q}}(n^2) = O(n^4)$ |
| 最小顶点团覆盖 | `minimum_vertex_clique_cover` | WMIS / QUBO / 专用几何 | 补图色数上界 $k$、锚独立集大小 $r$、允许标签集 $D_v$ 与 $B_v = D_v \setminus \{d_v\}$；$N_R = m$；$t_\theta = \sum_{v\notin C}(\lvert D_v \rvert - 1) + (k - r)$，$h_\theta = \sum_{v\notin C}\binom{\lvert B_v \rvert}{2} + \sum_{u<v,\,\{u,v\}\notin E,\,u,v\notin C}\lvert B_u \cap B_v \rvert + \sum_{v\notin C}\lvert B_v \setminus [r] \rvert$ | **WMIS（代表图）**：$\le \mathcal{U}_{\mathrm{M}}(m, e_R) = O(m^2)$；<br>**QUBO（默认标签硬冲突）**：稀疏 $t_\theta + 2P - h_\theta + n_{\mathrm{iso}}$，完整 $\mathcal{U}_{\mathrm{Q}}(t_\theta) - h_\theta = O(n^2k^2)$；<br>**专用几何**：择优上界 $\min\{\mathcal{U}_{\mathrm{M}}(m, e_R),\ \mathcal{U}_{\mathrm{Q}}(t_\theta) - h_\theta\} = O(n^4)$ |
| 非全相等可满足性 | `nae_satisfiability` | QUBO（2 条） | $n$ 变量、$m$ 子句（长 $r_j \ge 2$、$L = \sum_j r_j$）；经 SAT 得 $2m$ 子句与 $2L$ 出现（$t_1 = n + 2\sum_j a(r_j)$）；经非负 MaxCut 展开 $q = n + \sum_j \max(r_j - 3, 0)$，割图 $N = 2q$ 点 | **经 SAT** $\le \mathcal{U}_{\mathrm{Q}}(t_1)$。<br>**经 MaxCut** $\le \mathcal{U}_{\mathrm{Q}}(2q)$。两条路线均为 $O((n+L)^2)$ |
| 带目标和的数值匹配 | `numerical_matching_with_target_sums` | QUBO | 合法和三元组数 $t = \lvert \{(i,j,k)\in[m]^3 : a_i + d_j = B_k\} \rvert \le m^3$（经纯等式 ILP 转 QUBO） | $N_{\mathrm{UDG}} \le \mathcal{U}_{\mathrm{Q}}(t) = O(t^2) \subseteq O(m^6)$ |
| 恰一 3-SAT | `one_in_three_satisfiability` | QUBO | $n$ 变量、$m$ 条等式（经纯等式 ILP 转 QUBO，$t = n$） | $N_{\mathrm{UDG}} \le \mathcal{U}_{\mathrm{Q}}(n) = O(n^2)$ |
| 最优线性排列 | `optimal_linear_arrangement` | QUBO | $t = \binom{n}{2}$，$e_Q = 3\binom{n}{3}$ | $N_{\mathrm{UDG}} \le \mathcal{U}_{\mathrm{Q}}\!\left(\binom{n}{2}\right) = O(n^4)$ |
| 涂装车间 | `paint_shop` | QUBO | $n$ 种车型（序列长 $2n$）；$t = n$，$e_Q \le \min\!\left\{\binom{n}{2},\ \max(2n-1, 0)\right\}$ | $N_{\mathrm{UDG}} \le \mathcal{U}_{\mathrm{Q}}(n) = O(n^2)$ |
| 最小差值划分 | `partition` | QUBO | $r$ 个非零整数；固定一位得 $r-1$，重数计数编码得 $t_{\mathrm{cnt}} = \sum_a \lceil\log_2(U_a + 1)\rceil \le r - 1$ | $N_{\mathrm{UDG}} \le \mathcal{U}_{\mathrm{Q}}(\min\{r - 1,\ t_{\mathrm{cnt}}\}) \le \mathcal{U}_{\mathrm{Q}}(r - 1) = O(r^2) \subseteq O(n^2)$ |
| 路径宽 | `pathwidth` | QUBO | 孪生类数 $r$、商边数 $m_H$、$f = \lvert \{i: s_i>1, c_i=0, \delta_i>0\} \rvert$、$b = \lceil\log_2 n\rceil$；类型模型 $q_{\mathrm{type}} = 2r^2 - r + (r-1)(2m_H + f) + 2rb$；区间回退 $q_{\mathrm{int}} = O(n^2\log(n+1))$ | **终止分支**为 $1$ 点。<br>**其余分支** $N_{\mathrm{UDG}} = T + 2P + n_{\mathrm{iso}} \le \mathcal{U}_{\mathrm{Q}}(T)$（$T$ 为所选模型位数）。类型模型 $O((r^3 + r\log(n+1))^2)$，含区间回退通用上界 $O(n^4\log^2(n+1))$ |
| 有优先约束的调度 | `precedence_constrained_scheduling` | QUBO | $n$ 任务、$m$ 机、公共截止期 $D$；$h = \min(D, n)$，活跃容量时隙 $c = h\cdot [m < n]$，$b = \lfloor\log_2 m\rfloor + 1$（$m=0$ 时为 $0$）；$t = nh + cb \le n^2 + n\lceil\log_2 n\rceil$ | $N_{\mathrm{UDG}} \le \mathcal{U}_{\mathrm{Q}}(nh + cb) = O(n^4)$ |
| 带奖惩的 Steiner 森林 | `prize_collecting_steiner_forest` | 专用几何 | 正奖金顶点数 $k = \lvert \{v: p_v > 0\} \rvert$；规约为 $n + k + 1$ 点、$m + n + 2k$ 边、$k + 1$ 终端的 Steiner 树；流路线 $t_S = (m + n + 2k)(1 + 3\lceil\log_2(k + 1)\rceil)$（$k\ge 1$） | $N_{\mathrm{UDG}} \le \mathcal{U}_{\mathrm{Q}}(t_S) = O((m + n)^2\log^2(k + 1))$（$k=0$ 空森林为 $0$ 点；亦与状态路线择小） |
| 有理数二次指派 | `quadratic_assignment` | 专用几何 | $n\times n$ 有理方阵，$q = n - 1$，$t = q^2$，行列硬冲突 $e_{\mathrm{h}} = q^2(q-1)$ | **完整删态布局（$n\ge 3$ 精确）**：$N_{\mathrm{UDG}} = 2(n-1)^4 - (n-1)^3 = O(n^4)$ |
| 整数二次指派（单射） | `quadratic_assignment_injection` | QUBO | $n$ 设施、$m$ 位置（$n\le m$）；$t = nm$，$e_Q \le \binom{nm}{2}$ | $N_{\mathrm{UDG}} \le \mathcal{U}_{\mathrm{Q}}(nm) = O(n^2 m^2)$ |
| 独立截止期调度 | `scheduling_with_individual_deadlines` | QUBO | $h_i = \min(d_i, n)$，活跃容量时隙数 $c = \lvert \{t < \max_i h_i : \lvert \{i: t < h_i\} \rvert > m\} \rvert$，$b(m) = \lfloor\log_2 m\rfloor + 1$（$m=0$ 时为 $0$）；$t = \sum_{i=1}^n h_i + c\,b(m) \le n^2 + n\lceil\log_2 n\rceil$ | $N_{\mathrm{UDG}} \le \mathcal{U}_{\mathrm{Q}}(t) = O(n^4)$ |
| 最小加权完成时间排序 | `sequencing_to_minimize_weighted_completion_time` | QUBO | $t = \binom{n}{2}$，$e_Q = 3\binom{n}{3}$ | $N_{\mathrm{UDG}} \le \mathcal{U}_{\mathrm{Q}}\!\left(\binom{n}{2}\right) = O(n^4)$ |
| 最小集合覆盖 | `set_cover` | 专用几何 | $m$ 个候选集合、$r$ 个论域元素、$\nu = \sum_i \lvert S_i \rvert$ 次包含关系；$f_j, \ell_j$ 为第 $j$ 列首、末包含行号 | **裁剪覆盖网格（$m\ge 2, r>0$ 且各列非空，精确）**：$N_{\mathrm{UDG}} = 2mr - \nu + 2\sum_{j=1}^r(\ell_j - f_j) \le 4mr - 4r = O(mr)$ |
| 最大集合打包 / 最大权集合打包 | `set_packing` | WMIS / QUBO | WMIS 排除负权后保留 $m_{\ge 0}$ 候选、$e_P$ 条相交边；QUBO 保留全部 $m$ 变量 | **WMIS**：$\le \mathcal{U}_{\mathrm{M}}(m_{\ge 0}, e_P) = O(m^2)$；<br>**QUBO**：$\le \mathcal{U}_{\mathrm{Q}}(m) = O(m^2)$ |
| 最短公共超串 | `shortest_common_superstring` | QUBO | 去空串与包含冗余后剩 $k \le r$ 个串；$t = k^2$，$e_Q \le k(k-1)(2k-1)$（$k\ge 1$） | $N_{\mathrm{UDG}} \le \mathcal{U}_{\mathrm{Q}}(k^2) = O(k^4) \subseteq O(r^4)$ |
| 整数 Ising 自旋玻璃 | `spin_glass` | QUBO（2 条） | $n$ 自旋、$m$ 边、$r_h = \lvert \{i: h_i \ne 0\} \rvert$、$\delta = [r_h > 0]$；MaxCut 中间图有 $N = n + \delta$ 顶点 | **直接 QUBO**：$t = n$，$\le \mathcal{U}_{\mathrm{Q}}(n) = O(n^2)$；<br>**经 MaxCut**：直接转 QUBO $\le \mathcal{U}_{\mathrm{Q}}(n+\delta)$（按块固定一位时 $\le \mathcal{U}_{\mathrm{Q}}(\max\{n+\delta-1, 0\})$），均为 $O(n^2)$ |
| 堆垛机路线 | `stacker_crane` | QUBO | $r$ 条必需有向弧；$t = r^2$，$e_Q \le \min\!\left\{\binom{r^2}{2},\ 2r^2(r-1)\right\}$ | $N_{\mathrm{UDG}} \le \mathcal{U}_{\mathrm{Q}}(r^2) = O(r^4)$ |
| 班次模板人员配置 | `staff_scheduling` | QUBO | $s$ 个模板、$p$ 个时段、预算 $W$、$b(B) = \lceil\log_2(B+1)\rceil$；$t = (s+1)b(W) + \sum_{r_{t'} > 0} b(W - r_{t'}) \le (s+p+1)b(W)$（存在 $r_t > W$ 时早判为 $0$ 位） | $N_{\mathrm{UDG}} \le \mathcal{U}_{\mathrm{Q}}(t) = O\bigl((s+p)^2\log^2(W+1)\bigr)$ |
| 子集和（精确等式） | `subset_sum` | QUBO | $n$ 个整数中含 $r$ 个非零项；非零项间构成完全图 $K_r$（$e_Q = \binom{r}{2}$） | $r\ge 2$ 且删去零项时精确为 $2r^2 - r$；保留 $n-r$ 个零项（孤立变量各占 $2$ 点）时为 $2r^2 - r + 2(n-r)$；通用上界 $\mathcal{U}_{\mathrm{Q}}(n) = O(n^2)$ |
| 平方和划分 | `sum_of_squares_partition` | QUBO | $n$ 个元素、$k \le n$ 组；$t = nk$，$e_Q = n\binom{k}{2} + k\binom{n}{2}$ | $N_{\mathrm{UDG}} \le \mathcal{U}_{\mathrm{Q}}(nk) = O(n^2k^2) \subseteq O(n^4)$ |
| 最大三维匹配 / 最大权三维匹配 | `three_dimensional_matching` | WMIS / QUBO | 候选三元组数 $s = \lvert T \rvert$（三域均为 $q$ 时 $s \le q^3$）；WMIS 排除负权后剩 $s_{\ge 0}$ 点、$e_T$ 条冲突边；QUBO 保留全部 $s$ 变量 | **WMIS**：$\le \mathcal{U}_{\mathrm{M}}(s_{\ge 0}, e_T) = O(s^2)$；<br>**QUBO**：$\le \mathcal{U}_{\mathrm{Q}}(s) = O(s^2) \subseteq O(q^6)$ |
| 3-划分 | `three_partition` | QUBO（2 条） | $n = 3m$；合法索引三元组数 $t_I \le \binom{n}{3}$；数值类型重数编码 $N_Q = \sum_{T\in \mathcal{T}_V} b_T \le \frac{n(n-1)}{6}$ | **经纯等式 ILP**：$\le \mathcal{U}_{\mathrm{Q}}(t_I) = O(n^6)$；<br>**直接计数 QUBO**：$\le \mathcal{U}_{\mathrm{Q}}(N_Q) = O(n^4)$ |
| 课表设计（可用时段与精确工作量） | `timetable_design` | QUBO | $c_0$ 工人、$t_0$ 任务、$h_0$ 时段；候选格数 $N = \lvert \Omega \rvert \le c_0 t_0 h_0$（早判不可行时仍保留 $N$ 个孤立变量） | 正常分支 $\le \mathcal{U}_{\mathrm{Q}}(N) = O((c_0 t_0 h_0)^2)$；早判不可行分支（零耦合）为 $2N$ |
| 旅行商 | `traveling_salesman` | QUBO | $n$ 顶点；$n\ge 3$ 时 $t = n^2$，$e_Q = n^2(n-1) + 2nr_+$ | $N_{\mathrm{UDG}} \le \mathcal{U}_{\mathrm{Q}}(n^2) = O(n^4)$（$n < 3$ 退化不可行分支零耦合为 $2n^2$） |
| 树宽 | `treewidth` | QUBO | 认证模块数 $r \le n$、商边数 $m_H$、$p = \binom{r}{2}$、$f = (p - m_H)(r - 2)$（$r\ge 2$）、$L = \lceil\log_2 n\rceil$、非团块数 $h$；$q_{\mathrm{mod}} = 4p - m_H + f + (r+1)L + h$ | **终止分支**为 $1$ 点。<br>**其余分支** $N_{\mathrm{UDG}} = q_{\mathrm{mod}} + 2P + n_{\mathrm{iso}} \le \mathcal{U}_{\mathrm{Q}}(q_{\mathrm{mod}}) = O((r^3 + r\log(n+1))^2) \subseteq O(n^6)$ |
| 无向哈密顿回路 | `undirected_hamiltonian_circuit` | 专用几何 | $n\ge 3$，固定根 $r$：位置 WMIS $N' = (n-1)(n-3) + 2\deg(r)$、去重冲突边 $e'$；度流 QUBO $t_{\mathrm{HC}} = m(1 + 3\lceil\log_2 n\rceil)$ | $N_{\mathrm{UDG}} \le \min\{\mathcal{U}_{\mathrm{M}}(N', e'),\ \mathcal{U}_{\mathrm{Q}}(t_{\mathrm{HC}})\}$，分别界于 $O(n^4)$ 与 $O(m^2\log^2 n)$ |
| 最小顶点覆盖 / 最小权顶点覆盖 | `vertex_cover` | WMIS / QUBO | $n$ 顶点、$m$ 边 | **WMIS**：$\le \mathcal{U}_{\mathrm{M}}(n, m) = O(n^2)$（若原图自带经核验的 UDG 坐标与阈值则直接复用，为 $n$ 点）；<br>**QUBO**：$\le \mathcal{U}_{\mathrm{Q}}(n) = O(n^2)$ |

> **点数口径**。上表统计 `rk.reduce` 生成的原始 UDG。稀疏布局按当前变量顺序计算总布线长度 $P$，带有 $2P$ 的公式给出精确计数。$\mathcal{U}_{\mathrm{M}}$ 和 $\mathcal{U}_{\mathrm{Q}}$ 给出完整上三角布局上界。三档固定实例来自历史内部实验；生成脚本与原始记录不随本仓库发布，点数对比见[历史对比说明](#udg-构造点数对比)。

## UDG 构造点数对比

图表为历史实验摘要，并非当前授权二进制的重新测量；[数据范围与清理说明](../../assets/readme/README.md).

本节比较 Rydkit 与外部工具在构造原始单位圆盘图（UDG, Unit Disk Graph）时的顶点数 $V$。统计口径包含编码辅助顶点及构图阶段的预处理，取值时点位于 UDG 构造完成后、SDK 导出与 `rk.simplify` 执行之前。Rydkit 各路线的理论点数公式与内部路线说明见[问题归约](#各问题物理点数计算公式)。

- [与 CodingThrust 的对比](#与-codingthrust-的对比)：在双方均可表达的固定共享输入上，对照 CodingThrust 经由普通 MIS 转 King 格点与三角格点的构图规模。
- [与 UnitDiskMapping.jl 的对比](#与-unitdiskmappingjl-的对比)：复用 Rydkit 的逻辑前缀，将同一 WMIS 或 QUBO 中间模型分别交给两套几何后端构图，对比完整布局与稀疏环图的点数差异。

两项外部对比的统一规模实验均取原问题规模 **S = 10、M = 100、L = 1000**。

Rydkit 的复现脚本显式启用 `source_preprocessing=True` 并保留 `reduction_simplification=False`，以复现表中采用的源问题预处理和保留孤立变量的布局。SDK 的两项默认值均为 `False`。点数取自原始 UDG。[归约配置](#归约与简化的职责边界)

### 与 CodingThrust 的对比

上游版本锁定为 `problemreductions` 0.6.0（提交 `e7bacb375f6f4c1fc2154b3af9d5fb7ffdb9d548`）。以整数权 UDG 上的 MIS 为终点，按已注册且可提取解的规则反向搜索，上游共有 21 个可达变体（包含终点及其他几何变体）。一般图问题的统一入口为无权 `MaximumIndependentSet<SimpleGraph, One>`，随后经由 King 格点或三角格点转换至 UDG。[上游提交](https://github.com/CodingThrust/problem-reductions/tree/e7bacb375f6f4c1fc2154b3af9d5fb7ffdb9d548) · [上游路线目录](https://codingthrust.github.io/problem-reductions/graph.html)

#### 理论点数对比

设 $N$ 为上游**中间普通 MIS** 的顶点数，$B$ 为 Rydkit **几何阶段前**的中间变量或顶点数；两者通常来自不同的逻辑前缀模型。

| 几何构造 | UDG 点数公式或上界 | 构图与计数依据 |
|---|---|---|
| Rydkit WMIS / QUBO 上三角构造 | 通用上界 $2B^2 - B + \mathbf{1}_{B=1}$（精确分块稀疏点数见[问题归约](#各问题物理点数计算公式)） | 稀疏布线跨度、硬冲突删态与孤立变量均影响精确点数；单点终止图另计 |
| CodingThrust King 格点 | 注册上界 $5N^2$；源码对可构造的 $N>0$ 给出紧界 $5N^2 - 4N$ | 按普通 MIS 顶点以间距 4 布置复制线，交叉处替换为局部组件。[King 归约](https://github.com/CodingThrust/problem-reductions/blob/e7bacb375f6f4c1fc2154b3af9d5fb7ffdb9d548/src/rules/maximumindependentset_gridgraph.rs#L39-L55) |
| CodingThrust 三角格点 | 注册上界 $36N^2 + 36N$ | 三角格点复制线采用专用间距与交叉组件。[三角格点归约](https://github.com/CodingThrust/problem-reductions/blob/e7bacb375f6f4c1fc2154b3af9d5fb7ffdb9d548/src/rules/maximumindependentset_triangular.rs#L41-L66) |

上游从格点图到 UDG 的转换逐点映射坐标，顶点数精确保留；实际格点点数取决于复制线区间与交叉类型。[几何转换](https://github.com/CodingThrust/problem-reductions/blob/e7bacb375f6f4c1fc2154b3af9d5fb7ffdb9d548/src/rules/maximumindependentset_casts.rs)

比较具体原问题时，需先计算各自逻辑前缀产生的 $N$ 或 $B$，再代入对应几何公式。上游各前缀的中间普通 MIS 规模如下：

| 上游前缀 | 中间普通 MIS 点数 $N$ 或上界 |
|---|---|
| 最大团 | $N = n$（$n$ 为原顶点数），冲突边为原图补边。[实现](https://github.com/CodingThrust/problem-reductions/blob/e7bacb375f6f4c1fc2154b3af9d5fb7ffdb9d548/src/rules/maximumclique_maximumindependentset.rs) |
| 集合打包、X3C | $N = m$（$m$ 为候选集合数），相交集合连冲突边；X3C 先转集合打包并取覆盖阈值 $\lvert U \rvert / 3$。[X3C 到集合打包](https://github.com/CodingThrust/problem-reductions/blob/e7bacb375f6f4c1fc2154b3af9d5fb7ffdb9d548/src/rules/exactcoverby3sets_maximumsetpacking.rs) · [集合打包到 MIS](https://github.com/CodingThrust/problem-reductions/blob/e7bacb375f6f4c1fc2154b3af9d5fb7ffdb9d548/src/rules/maximumindependentset_maximumsetpacking.rs) |
| SAT、2-SAT、3-SAT | $N = L$（$L$ 为进入 SAT→MIS 步骤的字面量出现总数），可满足阈值为子句数。[实现](https://github.com/CodingThrust/problem-reductions/blob/e7bacb375f6f4c1fc2154b3af9d5fb7ffdb9d548/src/rules/sat_maximumindependentset.rs) |
| NAE-SAT | 对 $L$ 次原字面量出现同时生成原子句与逐字面量取反子句，得 $N = 2L$。[实现](https://github.com/CodingThrust/problem-reductions/blob/e7bacb375f6f4c1fc2154b3af9d5fb7ffdb9d548/src/rules/naesatisfiability_satisfiability.rs) |
| 电路 SAT | Tseitin 编码的字面量数给出 $N$，注册上界 $24E + 4O$（$E$ 为表达式节点数，$O$ 为输出数）；下述实验中的 $t$ 条二输入 AND 等式每条产生 11 次字面量出现，故 $N = 11t$。[实现](https://github.com/CodingThrust/problem-reductions/blob/e7bacb375f6f4c1fc2154b3af9d5fb7ffdb9d548/src/rules/circuit_sat.rs#L310-L316) |
| 最长公共子序列、最小顶点覆盖 | LCS 按符号出现位置构造锚串模型或匹配元组，$N$ 取决于具体字符串内容；无权顶点覆盖先由 $n$ 点、$m$ 边生成 $m+1$ 个字符串，锚串模型给出 $N \le n + m(3n - 2)$。[顶点覆盖到 LCS](https://github.com/CodingThrust/problem-reductions/blob/e7bacb375f6f4c1fc2154b3af9d5fb7ffdb9d548/src/rules/minimumvertexcover_longestcommonsubsequence.rs) · [LCS 到 MIS](https://github.com/CodingThrust/problem-reductions/blob/e7bacb375f6f4c1fc2154b3af9d5fb7ffdb9d548/src/rules/longestcommonsubsequence_maximumindependentset.rs) |
| 布尔等式 ILP 阈值判定 | 按相同等式约束与目标阈值构造判定 ILP，经算术电路转 SAT 后令 $N$ 等于输出字面量出现总数，规模受约束项数与系数位宽影响。[实现](https://github.com/CodingThrust/problem-reductions/blob/e7bacb375f6f4c1fc2154b3af9d5fb7ffdb9d548/src/rules/decisionilp_sat.rs) |

#### 小样本共享实例核对

##### 共享实例与计数约定

- **输入统一**：最大团、顶点覆盖与集合打包采用单位权；精确覆盖采用三元集合实例（每集合含 3 个元素，任意可行解均选 $\lvert U \rvert / 3$ 个集合）；其余共享实例采用三档小样本固定输入。上游使用最短注册前缀到达普通 MIS 后分别执行两种格点构造，Rydkit 运行该问题的全部公开路线。
- **判定口径**：Max-SAT 系列以“能否同时满足全部子句”为判定目标（对应 Rydkit 最优满足权达到总权重）；布尔等式 ILP 以“是否存在可行解使目标至少为 $\tau$”为判定目标（$\tau$ 取目标系数第 1、3、5 等奇数位之和）。上游按判定模型构图，Rydkit 使用对应优化路线的 UDG 表达阈值条件。
- **格点转 UDG 计数**：上游先实际构造格点图。顶点数不超过 3,000 时，运行 UDG 构造器并核对点数；超过 3,000 时，在核验格点坐标互异且数值有效后，按逐点转换的精确映射计点，以避免枚举全点对边表。实验日志同时记录计数方式、上游路线、中间 MIS 规模、Rydkit 路线与点数，以及共享源输入的 SHA-256。[上游 UDG 构造器](https://github.com/CodingThrust/problem-reductions/blob/e7bacb375f6f4c1fc2154b3af9d5fb7ffdb9d548/src/topology/unit_disk_graph.rs)

##### 共享目标小样本结果

下表每组三个数字依次对应三档小样本。Rydkit 列以中间模型标识路线（完整路线 ID 见[问题归约](#支持的问题)），上游 $N$ 为中间普通 MIS 点数，King 与三角格点列为最终 UDG 点数。

| 原问题 | 共享输入规模 | 上游 $N$ | Rydkit 各路线点数 | King 点数 | 三角格点点数 |
|---|---|---:|---|---:|---:|
| 电路 SAT | 二输入 AND 等式 1 / 2 / 3 | 11 / 22 / 33 | SAT→QUBO 140 / 455 / 956 | 161 / 331 / 510 | 299 / 615 / 948 |
| 三元集合精确覆盖 | 元素×集合 6×6 / 9×9 / 12×12 | 6 / 9 / 12 | WMIS 50 / 95 / 140；QUBO 62 / 113 / 164 | 90 / 152 / 214 | 173 / 283 / 393 |
| 最长公共子序列 | 串数×串长 2×2 / 2×3 / 2×4 | 2 / 4 / 8 | WMIS 5 / 20 / 88 | 2 / 26 / 143 | 6 / 48 / 276 |
| 单位权最大团 | 顶点×边 5×5 / 7×14 / 9×27 | 5 / 7 / 9 | WMIS 28 / 44 / 60；QUBO 33 / 51 / 69 | 33 / 51 / 69 | 69 / 103 / 137 |
| NAE-SAT | 变量×子句 3×4 / 4×5 / 5×6 | 18 / 22 / 26 | 判定 MaxCut→QUBO 58 / 80 / 102；SAT→QUBO 235 / 348 / 477 | 634 / 818 / 913 | 1125 / 1469 / 1642 |
| 单位权集合打包 | 元素×集合 3×4 / 4×5 / 5×6 | 4 / 5 / 6 | WMIS 22 / 35 / 49；QUBO 28 / 43 / 58 | 35 / 61 / 86 | 75 / 124 / 162 |
| 单位权最小顶点覆盖 | 顶点×边 5×5 / 7×7 / 9×9 | 70 / 140 / 234 | WMIS 28 / 44 / 60；QUBO 33 / 51 / 69 | 4626 / 20393 / 50886 | 8067 / 34902 / 85457 |

##### 阈值判定小样本结果

| 原问题 | 共享输入规模 | 阈值 | 上游 $N$ | Rydkit 各路线点数 | King 点数 | 三角格点点数 |
|---|---|---:|---:|---|---:|---:|
| 布尔等式 ILP | 变量×等式 3×1 / 4×2 / 5×3 | 4 / 4 / 9 | 107 / 212 / 464 | QUBO 15 / 28 / 45 | 10846 / 39161 / 142659 | 18668 / 66674 / 244036 |
| Max-2SAT | 变量×子句 3×4 / 4×5 / 5×6 | 4 / 5 / 6 | 8 / 10 / 12 | QUBO 11 / 16 / 21；有符号 MaxCut→QUBO 24 / 33 / 42 | 80 / 98 / 116 | 155 / 189 / 223 |
| Max-3SAT | 变量×子句 3×3 / 4×4 / 5×5 | 6 / 7 / 9 | 9 / 12 / 15 | QUBO 58 / 102 / 158 | 162 / 266 / 377 | 298 / 485 / 671 |
| Max-SAT | 变量×子句 3×7 / 4×9 / 5×11 | 13 / 18 / 21 | 16 / 21 / 26 | WMIS 331 / 554 / 827；QUBO 60 / 104 / 156 | 548 / 915 / 1174 | 971 / 1607 / 2040 |

上述 33 份共享输入共产生 54 张 Rydkit 图与 66 组上游点数结果（其中 54 张上游图完整构建为 UDG，单位权顶点覆盖与阈值 ILP 的 12 组结果按格点逐点转换计数），所有上游点数均落在注册上界内。在 21 份共享目标输入上取各自最小路线点数对比，Rydkit 在 18 份输入上点数更少，CodingThrust 在 2 份电路 SAT 输入与 1 份 LCS 输入上更少：

- **电路 SAT 随规模出现优势反转**：1 条等式时 Rydkit（140 点）少于 King（161 点），3 条等式时 King（510 点）少于 Rydkit（956 点）。
- **顶点覆盖差异主要源于逻辑前缀**：9 点原图经上游 LCS 前缀膨胀为 234 个 MIS 点，King 构造达 50,886 点；Rydkit WMIS 路线直接映射为 60 点。而在单位权最大团上，双方中间冲突图规模相同，三档 King 点数与 Rydkit QUBO 点数恰好一致。
- **NAE-SAT 前缀影响显著**：大档输入下，上游 SAT 前缀产生 26 个 MIS 点、King 得 913 点；Rydkit 的 SAT→QUBO 为 477 点，而判定 MaxCut→QUBO 仅 102 点。
- **阈值判定放大前缀开销**：大档布尔等式 ILP 经上游算术电路与 SAT 产生 464 个 MIS 点，King 构图达 142,659 点，Rydkit QUBO 路线仅 45 点。

集合覆盖、最大割、平衡图二划分与子集和等问题不在该锁定版本的上游 UDG 可达集合内，未列入本节对比（其 Rydkit 理论点数见[问题归约](#各问题物理点数计算公式)）。

#### 统一规模对比（S = 10、M = 100、L = 1000）

##### 固定输入生成与计数规则

本节及下一节的统一规模实验均采用固定结构与编号的生成器，输出保存源输入 SHA-256。

- **图与集合问题**：顶点按顺序编号；顶点覆盖取 $n$ 点环，最大团取 $n$ 点环的补图，集合打包取环上相邻二元集合；三元精确覆盖每 10 个候选集合对应 9 个元素，由互不相交的相同块拼成。
- **串、电路与逻辑问题**：LCS 的两串各长 $n$，分别为顺序排列与相邻成对交换序列；电路 SAT 取 $n$ 条独立二输入 AND 等式；其余子句族在 $n$ 个变量上循环生成；等式 ILP 取 $n$ 变量单等式 $\sum_i x_i = n/2$。
- **计数与超时处理**：Rydkit 按实际中间模型与分块公式精确计点，并在 S 档以真实构图复核（最大团 L 档的补图冲突结构直接等价于 $n$ 点环，横、纵活跃段总长度各为 $2n-3$）。CodingThrust 沿用最短注册前缀（L 档最大团亦直接生成该等价冲突图），两种格点构造统一按 MIS 编号递增的广度优先序排列，并按前述逐点转换规则计点（小样本核对使用上游默认顶点序）。前缀规模超过 10,000 点时直接使用理论上界（布尔等式 ILP 先实算 SAT 字面量数得精确 MIS 点数，顶点覆盖按 $n+m(3n-2)$ 计算前缀上界）；其余实测单次限时 40 秒，超时项依据 MIS 点数套用 $5N^2 - 4N$ 与 $36N^2 + 36N$。表中带 $\le$ 的数值均为上界，**不得直接用于判定双方实际点数的大小关系**。

##### 统一规模实测结果

下表每组三个数值依次对应 **S = 10、M = 100、L = 1000**。Max-SAT 系列阈值取总子句权重，等式 ILP 阈值取 $n/2$；经 SAT 的上游前缀先转判定 MIS，再转普通无权 MIS，最后分别接入 King 格点 → 整数权 UDG 与三角格点 → 整数权 UDG。

| 原问题 | 规模单位 | CodingThrust 前缀（接普通 MIS） | MIS 点数 | Rydkit 路线与点数 | King 点数 | 三角格点点数 |
|---|---|---|---:|---|---:|---:|
| 电路 SAT | AND 等式数 | Circuit SAT → SAT | 110 / 1,100 / 11,000 | `sat_v1\|qubo\|udg` 1,400 / 14,000 / 140,000 | 1,880 / 18,800 / ≤604,956,000 | 3,430 / 34,300 / ≤4,356,396,000 |
| 三元精确覆盖 | 候选集合数 | X3C → 集合打包 | 10 / 100 / 1,000 | `qubo_v1\|udg` 182 / 1,820 / 18,200<br>`wmis_v1\|udg` 147 / 1,470 / 14,700 | 256 / ≤49,600 / 25,600 | 519 / ≤363,600 / 51,900 |
| 最长公共子序列 | 每串长度（两串） | LCS | 10 / 100 / 1,000 | `wmis_v1\|udg` 25 / 250 / 2,500 | 10 / 100 / ≤4,996,000 | 30 / 300 / ≤36,036,000 |
| 单位权最大团 | 原图顶点数 | 最大团 | 10 / 100 / 1,000 | `qubo_v1\|udg` 78 / 888 / 8,988<br>`wmis_v1\|udg` 68 / 788 / 7,988 | 93 / 1,053 / 10,653 | 186 / 2,016 / 20,316 |
| NAE-SAT | 变量数 | NAE-SAT → SAT | 46 / 406 / 4,006 | `decision_maxcut_v1\|qubo\|udg` 212 / 2,192 / 21,992<br>`sat_v1\|qubo\|udg` 1,392 / 94,812 / 9,048,012 | ≤10,396 / 9,895 / ≤80,224,156 | ≤77,832 / 17,857 / ≤577,873,512 |
| 单位权集合打包 | 候选集合数 | 集合打包 | 10 / 100 / 1,000 | `qubo_v1\|udg` 78 / 888 / 8,988<br>`wmis_v1\|udg` 68 / 788 / 7,988 | 93 / 1,053 / 10,653 | 186 / 2,016 / 20,316 |
| 单位权最小顶点覆盖 | 原图顶点数 | 顶点覆盖 → LCS | 290 / ≤29,900 / ≤2,999,000 | `qubo_v1\|udg` 78 / 888 / 8,988<br>`wmis_v1\|udg` 68 / 788 / 7,988 | 120,525 / ≤4,469,930,400 / ≤44,969,993,004,000 | 203,869 / ≤32,185,436,400 / ≤323,784,143,964,000 |
| 布尔等式 ILP（判定） | 变量数 | 判定 ILP → SAT | 1,167 / 25,580 / 377,971 | `qubo_v1\|udg` 190 / 19,900 / 1,999,000 | ≤6,804,777 / ≤3,271,579,680 / ≤714,308,872,321 | ≤49,070,016 / ≤23,557,031,280 / ≤5,143,048,373,232 |
| Max-2SAT（判定） | 变量数 | 2-SAT → SAT | 22 / 202 / 2,002 | `qubo_v1\|udg` 46 / 496 / 4,996<br>`signed_maxcut_v1\|qubo\|udg` 87 / 897 / 8,997 | 245 / 2,165 / ≤20,032,012 | 454 / 4,114 / ≤144,360,216 |
| Max-3SAT（判定） | 变量数 | 3-SAT → SAT | 30 / 300 / 3,000 | `qubo_v1\|udg` 546 / 41,766 / 4,017,966 | 831 / 9,710 / ≤44,988,000 | 1,500 / 17,430 / ≤324,108,000 |
| Max-SAT（判定） | 变量数 | SAT | 51 / 501 / 5,001 | `qubo_v1\|udg` 548 / 41,768 / 4,017,968<br>`wmis_v1\|udg` 2,942 / 254,762 / 25,047,962 | ≤12,801 / 25,503 / ≤125,030,001 | ≤95,472 / 44,479 / ≤900,540,072 |

33 份统一规模输入中，上游有 19 份获得两种格点构造的精确点数、10 份超时、4 份因前缀规模超限使用上界。在最大团与集合打包的 L 档环冲突图上，Rydkit WMIS 为 **7,988** 点，低于 King（**10,653** 点）与三角格点（**20,316** 点）；在 LCS 的 S/M 档上，King（**10 / 100** 点）小于 Rydkit（**25 / 250** 点）。

#### 复现材料范围

此处保留历史实验设置与结果；适配器、生成器、运行脚本及原始日志不随本仓库发布。
公开文档不是完整复现包，也不表示已对当前离线授权二进制重新测量。
上游版本仍按本页锁定的提交记录，不能仅凭这些摘要重建全部输入。

### 与 UnitDiskMapping.jl 的对比

上游固定为 UnitDiskMapping.jl 0.5.1 的提交 `86cb5f0e0963d0fb8af2a269b0da160c8a7fb056`。双方共有一般图 WMIS 和一般 QUBO 的几何构造。由 Rydkit 的公开路线生成中间模型，再将同一个模型交给两套几何后端。因数分解属于 Julia 包的专用路线，Rydkit 公开目录没有对应的原问题。方格近邻 QUBO API 要求指定方格嵌入，本节的一般 QUBO 使用 `map_qubo`。[上游提交](https://github.com/QuEraComputing/UnitDiskMapping.jl/tree/86cb5f0e0963d0fb8af2a269b0da160c8a7fb056)

#### 理论点数与匹配规则

对几何阶段有 $B\ge2$ 个变量或逻辑顶点的模型，记 $D_{\mathrm{Julia}}(B)=8\binom{B}{2}+2(B-2)=4B^2-2B-4$。`map_qubo` 先铺完整的交叉网格，所有变量对各保留 8 点，内部转角各保留 2 点，零耦合也经过交叉格。`map_simple_wmis` 在同样的布局上为每条冲突边使用 7 点交叉格，最终为 $D_{\mathrm{Julia}}(B)-e$，其中 $e$ 是中间 WMIS 的冲突边数。[完整网格与状态计数](https://github.com/QuEraComputing/UnitDiskMapping.jl/blob/86cb5f0e0963d0fb8af2a269b0da160c8a7fb056/src/dragondrop.jl)

转换 QUBO 时令 $x_i=(1+z_i)/2$，按 Julia 接口的 $-J_{ij}z_i z_j$ 约定传入自旋二次系数的相反数。常数项单独记账。对目标作正比例缩放，使系数绝对值之和足够小。权重变换不改变占用坐标。QUBO 行使用可直接表达为无约束目标的中间模型。

#### 统一规模的完整布局点数

各列的三个数依次为 **S = 10、M = 100、L = 1000**。规模单位针对原问题，$B$ 是两边共同的中间模型大小。Julia 列按源码公式精确计点，L 档差值为 Julia 减去 Rydkit。路线 ID 省略问题名前缀。小规模公式已用锁定版本的 Julia 包构图核对。

| 原问题（规模单位） | 共同前缀的 Rydkit 路线 | Julia API | 模型规模 $B$ | Rydkit 点数 | Julia 点数 | L 档多出的 Julia 点数 |
|---|---|---|---:|---:|---:|---:|
| 电路 SAT（AND 等式数） | `sat_v1\|qubo\|udg` | `map_qubo` | 100 / 1,000 / 10,000 | 1,400 / 14,000 / 140,000 | 39,796 / 3,997,996 / 399,979,996 | 399,839,996 |
| 三元精确覆盖（候选集合数） | `qubo_v1\|udg` | `map_qubo` | 10 / 100 / 1,000 | 182 / 1,820 / 18,200 | 376 / 39,796 / 3,997,996 | 3,979,796 |
| 三元精确覆盖（候选集合数） | `wmis_v1\|udg` | `map_simple_wmis` | 10 / 100 / 1,000 | 147 / 1,470 / 14,700 | 341 / 39,446 / 3,994,496 | 3,979,796 |
| 最长公共子序列（每串长度） | `wmis_v1\|udg` | `map_simple_wmis` | 10 / 100 / 1,000 | 25 / 250 / 2,500 | 371 / 39,746 / 3,997,496 | 3,994,996 |
| 单位权最大团（原图顶点数） | `qubo_v1\|udg` | `map_qubo` | 10 / 100 / 1,000 | 78 / 888 / 8,988 | 376 / 39,796 / 3,997,996 | 3,989,008 |
| 单位权最大团（原图顶点数） | `wmis_v1\|udg` | `map_simple_wmis` | 10 / 100 / 1,000 | 68 / 788 / 7,988 | 366 / 39,696 / 3,996,996 | 3,989,008 |
| NAE-SAT（变量数） | `decision_maxcut_v1\|qubo\|udg` | `map_qubo` | 20 / 200 / 2,000 | 212 / 2,192 / 21,992 | 1,556 / 159,596 / 15,995,996 | 15,974,004 |
| NAE-SAT（变量数） | `sat_v1\|qubo\|udg` | `map_qubo` | 34 / 304 / 3,004 | 1,392 / 94,812 / 9,048,012 | 4,552 / 369,052 / 36,090,052 | 27,042,040 |
| 单位权集合打包（候选集合数） | `qubo_v1\|udg` | `map_qubo` | 10 / 100 / 1,000 | 78 / 888 / 8,988 | 376 / 39,796 / 3,997,996 | 3,989,008 |
| 单位权集合打包（候选集合数） | `wmis_v1\|udg` | `map_simple_wmis` | 10 / 100 / 1,000 | 68 / 788 / 7,988 | 366 / 39,696 / 3,996,996 | 3,989,008 |
| 单位权最小顶点覆盖（原图顶点数） | `qubo_v1\|udg` | `map_qubo` | 10 / 100 / 1,000 | 78 / 888 / 8,988 | 376 / 39,796 / 3,997,996 | 3,989,008 |
| 单位权最小顶点覆盖（原图顶点数） | `wmis_v1\|udg` | `map_simple_wmis` | 10 / 100 / 1,000 | 68 / 788 / 7,988 | 366 / 39,696 / 3,996,996 | 3,989,008 |
| 布尔等式 ILP（变量数） | `qubo_v1\|udg` | `map_qubo` | 10 / 100 / 1,000 | 190 / 19,900 / 1,999,000 | 376 / 39,796 / 3,997,996 | 1,998,996 |
| Max-2SAT（变量数） | `qubo_v1\|udg` | `map_qubo` | 10 / 100 / 1,000 | 46 / 496 / 4,996 | 376 / 39,796 / 3,997,996 | 3,993,000 |
| Max-2SAT（变量数） | `signed_maxcut_v1\|qubo\|udg` | `map_qubo` | 11 / 101 / 1,001 | 87 / 897 / 8,997 | 458 / 40,598 / 4,005,998 | 3,997,001 |
| Max-3SAT（变量数） | `qubo_v1\|udg` | `map_qubo` | 20 / 200 / 2,000 | 546 / 41,766 / 4,017,966 | 1,556 / 159,596 / 15,995,996 | 11,978,030 |
| Max-SAT（变量数） | `qubo_v1\|udg` | `map_qubo` | 20 / 200 / 2,000 | 548 / 41,768 / 4,017,968 | 1,556 / 159,596 / 15,995,996 | 11,978,028 |
| Max-SAT（变量数） | `wmis_v1\|udg` | `map_simple_wmis` | 51 / 501 / 5,001 | 2,942 / 254,762 / 25,047,962 | 10,195 / 1,001,995 / 100,019,995 | 74,972,033 |
| 平衡图二划分（原图顶点数） | `maxcut_v1\|qubo\|udg`、`qubo_v1\|udg` | `map_qubo` | 10 / 100 / 1,000 | 190 / 19,900 / 1,999,000 | 376 / 39,796 / 3,997,996 | 1,998,996 |
| 子集和（输入数值个数） | `qubo_v1\|udg` | `map_qubo` | 10 / 100 / 1,000 | 190 / 19,900 / 1,999,000 | 376 / 39,796 / 3,997,996 | 1,998,996 |
| 整数 Ising 自旋玻璃（自旋数） | `qubo_v1\|udg` | `map_qubo` | 10 / 100 / 1,000 | 80 / 890 / 8,990 | 376 / 39,796 / 3,997,996 | 3,989,006 |
| 整数 Ising 自旋玻璃（自旋数） | `signed_maxcut_v1\|qubo\|udg` | `map_qubo` | 11 / 101 / 1,001 | 147 / 7,497 / 674,997 | 458 / 40,598 / 4,005,998 | 3,331,001 |
| 0–1 背包（物品数） | `qubo_v1\|udg`、`qubo_v2\|udg` | `map_qubo` | 14 / 107 / 1,010 | 378 / 22,791 / 2,039,190 | 752 / 45,578 / 4,078,376 | 2,039,186 |

平衡图二划分和子集和在 L 档均用 1,000 个两两交互的中间变量。两套构图分别为 **1,999,000** 点和 **3,997,996** 点。电路 SAT 使用分量布局，L 档 Rydkit 为 **140,000** 点，Julia 的完整布局为 **399,979,996** 点。

#### 环冲突图的稀疏实测

单位权最大团、最小顶点覆盖和集合打包的三条 WMIS 路线在本节输入下生成同一个按顺序编号的环。对该冲突图运行 `map_graph(Weighted(), g; vertex_order=collect(1:n), ruleset=())`，关闭额外的简化规则，在返回的 `grid_graph` 上统计唯一坐标。三档规模是 **10 / 100 / 1000 个原图顶点或候选集合**。[稀疏构图实现](https://github.com/QuEraComputing/UnitDiskMapping.jl/blob/86cb5f0e0963d0fb8af2a269b0da160c8a7fb056/src/mapping.jl)

| 规模 | Rydkit WMIS（精确） | QuEra `map_simple_wmis`（精确） | QuEra `map_graph(Weighted())`（实测） | 稀疏 Julia − Rydkit |
|---|---:|---:|---:|---:|
| S = 10 | 68 | 366 | 82 | 14 |
| M = 100 | 788 | 39,696 | 892 | 104 |
| L = 1000 | 7,988 | 3,996,996 | 8,992 | 1,004 |

#### Julia 实验材料范围

历史内部脚本核对了 2、3、10 个变量的完整布局公式并采集三档稀疏点数。
该脚本不在此仓库交付；此处仅保留实验设置、上游引用及结果，不提供不完整的复现命令。
