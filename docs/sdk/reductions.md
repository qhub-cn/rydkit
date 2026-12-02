# Problem reductions

[Documentation](../README.md) · [Citing this project](publications.md#citing-this-project) · [中文](reductions.zh-CN.md)

The public SDK/CLI supports **58 problem types and 75 complete unit disk graph (UDG) reduction routes**. Routes are grouped by their construction model: weighted maximum independent set (WMIS), quadratic unconstrained binary optimization (QUBO), and dedicated geometry. A problem can offer several reduction routes.

[UDG construction vertex-count comparisons](#udg-construction-vertex-count-comparisons) provides theoretical and measured comparisons with CodingThrust and UnitDiskMapping.jl. Both comparisons use source problem sizes 10, 100 and 1000.

| Reduction approach | Complete routes | Construction pipeline |
|---|---:|---|
| [WMIS reductions](#wmis-reductions) | 10 | Source problem → General-graph WMIS → UDG |
| [QUBO reductions](#qubo-reductions) | 53 | Source problem → Optional intermediate model → QUBO → UDG |
| [Dedicated geometry](#dedicated-geometry) | 12 | Source problem → Problem-specific geometric components → UDG |

## Querying routes and naming conventions

For source JSON fields, defaults and solution meanings, see the [input guide](problems.md).
The [complete SDK catalog](problem-catalog.md) lists input formats and limits for every route.

Use the CLI to list all problems or query the available routes and input limits for one problem:

```bash
# List all supported problems
python -m rydkit problems

# List routes and input constraints for a problem
python -m rydkit routes maximum_clique
```

Select a reduction route explicitly when using the SDK. Routes for the same problem can have different input requirements and target graph sizes.

Public route IDs start with `<problem>/<first_output_model>_vN`; subsequent public models are joined by `|`. For example, `set_cover/udg_v1` constructs a UDG directly, while `circuit_sat/sat_v1|qubo|udg` passes through SAT and QUBO.

* Numbering starts at `_v1` for each model sequence of each problem. Both `graph_partitioning/qubo_v1|udg` and `graph_partitioning/maxcut_v1|qubo|udg` therefore use `_v1`.
* Multiple constructions sharing a model sequence use `_v1`, `_v2`, and so on. For 0–1 knapsack, the capacity preprocessing scheme is `knapsack_01/qubo_v1|udg` and the logical encoding scheme is `knapsack_01/qubo_v2|udg`.
* Previous route IDs remain available as aliases.

## Reduction and simplification boundaries

The pipeline is **source problem → intermediate representation / dedicated geometry → UDG → graph simplification → solve → recovery**. `rk.reduce`, `rk.compile` and `rk.preflight` accept the same `reduction=ReductionConfig(...)` argument. Its two controls are independent and both default to `False`.

```python
options = rk.ReductionConfig(
    source_preprocessing=False,
    reduction_simplification=False,
)
compiled = rk.compile(problem, route=route, reduction=options)
```

| Control | Enabled | Disabled |
|---|---|---|
| `source_preprocessing` | Permits optional route-specific cleanup, fixing, module merging, anchors and tighter bounds | Uses each route's full encoding baseline |
| `reduction_simplification` | Eliminates isolated QUBO variables | Retains all intermediate QUBO variables and both states of isolated variables |

Necessary input validation, constraint encoding, representation conversion, constant bookkeeping and geometric layout always run. WMIS construction retains all nonnegative-weight logical vertices; negative-weight filtering adapts to the target weight domain. Subsequent UDG simplification applies zero-weight, isolated-vertex, twin and domination rules according to `SimplificationConfig`.

- **Structural boundary cases.** A zero-variable QUBO can represent a constant model. With source preprocessing enabled, `max_cut/udg_v1` on a forest can produce an empty UDG and recover the cut from bridge records. Knapsack still builds a model when all items fit together.
- **Parity-network encoding length.** The default safe length is $2T\max(m-1,0)$ for $m$ wires and $T$ targets. Source preprocessing can obtain a tighter upper bound from a feasible sequence.
- **Verification.** Exact graph-width search, k-center threshold search, shortest parity-network search, QAP permutation enumeration and the Hungarian algorithm belong to separate solving or verification workflows. Reduction status, simplification certificate verification, solver status and source feasibility are reported separately.

Disabling source preprocessing retains intrinsic unlabeled representations and reversible coordinates, including color-class representatives and QAP affine coordinates. Shortest common superstring retains containment conversion because its overlap-permutation representation requires an antichain of strings. Unit-time scheduling retains finite time coordinates and gap compression; optional redundant capacity rows are removed only with source preprocessing enabled. Disabling optional preprocessing therefore does not promise an unchanged copy of every source representation.

With source preprocessing disabled, LCS retains original strings and duplicate constraints; staff scheduling and timetabling keep all demand rows and encode contradictions as ordinary constraints; multiway cut retains deletion choices for every edge, including negative and zero weights. Enabling it permits the corresponding string filtering, redundant-row removal, obvious-infeasibility handling and negative-edge fixing. Default graphs can therefore be larger.

Neither control enables degree-one or degree-two variable elimination or specialized optimization searches. Empty models, naturally constant models and constants produced by explicitly enabled isolation require no solver call. The retired `force_core` argument emits a deprecation warning and has no effect.

## Monotone crossing layout

WMIS and QUBO routes share a four-state crossing-cell layout. Selecting diagonal vertex $d_i$ represents $x_i=1$. Each off-diagonal cell $(i,j)$ contains four candidate states whose two bits represent copies of the row and column variables. States in a cell are mutually exclusive. Moving outward from the diagonal, row copies propagate right and column copies propagate up. When each consecutive cell selects one state, geometric conflicts between adjacent cells prohibit a transition from $1$ to $0$ while allowing $0$ to $1$.

Sparse layout is applied during raw UDG construction: a horizontal segment extends only to its row's rightmost required interaction, and a vertical segment only to its column's topmost required interaction. If a cell needs propagation in only one direction, the other copy is fixed to $1$, leaving two states. Cells traversed by neither segment remain empty. Hard conflicts delete forbidden states, such as deleting $11$ to forbid selecting both variables.

For a wiring block with $n$ variables, retaining four states in every off-diagonal cell gives $2n^2-n$ vertices before conflict-state deletion. Let $P$ be the total cell-span length of horizontal and vertical active segments, and $s_R$ the number of states removed by hard constraints. The sparse vertex count is

$$n + 2P - s_R.$$

WMIS routes lay out connected components separately and sum their counts. QUBO routes add one extra vertex representing $0$ for each isolated variable with no active propagation segment. [Counting notation](#shared-layout-counting-notation)

## Three reduction families and examples

> **Example measurements and plots.** Vertex and edge counts below come from `rk.reduce(...).graph`, after UDG construction and before `rk.simplify`. Diagrams use SDK-exported coordinates at equal scale and radius `1` (two vertices are adjacent when their Euclidean distance is at most `1`). Labels are vertex `id` values from UDG V3 JSON; blue vertices show one maximum-weight independent set found by solving. V3 JSON stores coordinates, weights and radius as decimal strings and is exported with `reduced.adapted.to_wire_graph()`.

### WMIS reductions

WMIS reductions encode selectable source objects as vertices, conflicts as edges and objective contributions as vertex weights. They first construct a general-graph WMIS model, then convert it to a UDG through the upper-triangular crossing layout.

The SDK places source weights $w_i$ on diagonal vertices and assigns every off-diagonal state the same base weight $\delta_M=1+\sum_i w_i$, strictly larger than the sum of diagonal weights in that block. For $K$ nonempty off-diagonal cells, every optimal UDG independent set selects one state per cell, contributing the fixed offset $C_M=K\delta_M$. When a diagonal bit is $1$, monotone propagation delivers $1$ to each relevant conflict cell. Deletion of its $11$ state ensures that diagonal readout is a valid independent set, with total UDG weight equal to $C_M$ plus its source weight. This remains true even if a diagonal $0$ has peripheral copies equal to $1$. The SDK lays out connected components of the retained nonnegative-weight graph separately and sums offsets; zero-weight and isolated vertices remain for graph simplification.

These routes cover SAT/MAX-SAT, maximum clique, set packing, vertex cover, exact cover, exact hitting set, three-dimensional matching, graph coloring, vertex clique cover and longest common subsequence. Decoding recovers the logical independent set, extracts the source selection, coloring or subsequence, and recomputes its objective.

#### Weighted maximum clique example

**Source problem:** find a maximum-weight clique in a five-vertex cycle. Problem ID: `maximum_clique`; route ID: `maximum_clique/wmis_v1|udg`.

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

**Intermediate WMIS:** retain all five vertices and weights, and add a conflict edge for every missing source edge (take the complement). For example, `a` and `c` are nonadjacent in the source and adjacent in the intermediate graph, forbidding their joint selection. Intermediate independent sets correspond to source cliques of the same weight. The complete intermediate edge set is:

```json
[["a", "c"], ["a", "d"], ["b", "d"], ["b", "e"], ["c", "e"]]
```

**Reduced UDG before simplification:** wire vertices in the order `a, b, c, d, e`. Horizontal and vertical active spans each total 8; the five WMIS conflicts each delete one $11$ state, yielding $5+2(8+8)-5=32$ vertices. Cell `(a,e)` is empty: `a`'s horizontal segment ends at `d`, and `e`'s vertical segment ends at `b`. Checking coordinates at radius `1` gives 67 edges.

![Weighted maximum clique UDG; blue vertices form a maximum-weight independent set](reduction-examples/maximum-clique.svg)

The blue vertices have total weight `153`. Nine nonempty off-diagonal cells each contribute base weight `16`, giving offset `144`; the remaining weight `9` comes from diagonal readout `{a, b}`, a maximum-weight source clique. [Complete UDG JSON](reduction-examples/maximum-clique.json)

### QUBO reductions

QUBO reductions encode the source as a quadratic unconstrained binary optimization model. Binary variables express selections or assignments, and a quadratic polynomial expresses the objective and constraint penalties. The upper-triangular QUBO geometry then converts it to a UDG.

These routes cover Boolean integer programming, SAT/MAX-SAT, set and numerical combinatorics, graph partitioning, graph width, traveling salesman, quadratic assignment, strings, sequencing, scheduling, staff scheduling and timetabling. SAT, Boolean equality ILP and cut models connect to QUBO through squared clause residuals, squared equality residuals and negative cut-weight expressions, respectively.

**QUBO compilation and decoding:**

* The default is `algebra=none`. `reduction_simplification=True` selects `algebra=isolated`; all three layouts (`components`, `full`, `single_sparse`) follow this control.
* Isolation applies only to variables with neither a nonzero quadratic term nor a hard conflict. A linear coefficient $h<0$ fixes the bit to $1$; otherwise it is fixed to $0$. The constant increases by $\min(0,h)$ and fixed bits are saved. Like-term collection, $x_i^2=x_i$, exact rescaling, component layout and variable ordering always remain enabled.
* `encoding=value_preserving` describes the model passed to geometry. With isolation enabled, encoding accepts fixed-compatible candidates and preserves the optimum. `context.contract=v2` records the actual controls, which are used for reconstruction on load and decode. Historical `v1` uses `source_preprocessing=True` and `reduction_simplification=False`.
* Decoding restores source variables, constants and objective offsets, then recomputes the source objective and checks its constraints. Decision problems retain and check feasibility thresholds. Scheduling recovery recomputes the actual penalty from the complete recovered job order; it can differ from the intermediate model's penalty for unselected jobs.

Isolation recovery validates saved bits and the constant shift against the source model; incompatible input candidates are rejected. Verification reports local identities and fixed-compatible assignment checks separately. `encoding=value_preserving` does not mean that every assignment of the original QUBO is preserved. Source-specific decoding, such as scheduling or Steiner tree recovery, may also improve noncanonical candidates.

Only `ReductionConfig` can authorize isolation. Legacy `preprocess_qubo=True` and source-metadata minimization requests remain rejected. Historical `v1` archives undergo strict model and geometry comparison on load; older incompatible elimination archives still require regeneration. Zero-coefficient removal and constant bookkeeping always run.

#### Subset sum example

**Source problem:** select numbers from `[2, 3, 6]` that sum exactly to `5`. Problem ID: `subset_sum`; route ID: `subset_sum/qubo_v1|udg`.

```json
{
  "values": [2, 3, 6],
  "target": 5
}
```

**Intermediate QUBO:** bits $x_1, x_2, x_3$ indicate whether `2`, `3`, `6` are selected. Minimize the squared residual:

$$Q(x) = (2x_1 + 3x_2 + 6x_3 - 5)^2 = 25 - 16x_1 - 21x_2 - 24x_3 + 12x_1x_2 + 24x_1x_3 + 36x_2x_3.$$

**Reduced UDG before simplification:** the upper-triangular QUBO construction has 15 vertices and 34 edges.

![Subset sum UDG; blue vertices form a maximum-weight independent set](reduction-examples/subset-sum.svg)

The blue vertices have total weight `1231`. Base offset $C_Q = 1206$ and QUBO constant $c = 25$ give energy $Q(x) = 1206 + 25 - 1231 = 0$. Decoding returns `(1, 1, 0)`, selecting `2` and `3`, whose sum is exactly `5`. [Complete UDG JSON](reduction-examples/subset-sum.json)

#### Balanced graph bisection example

**Source problem:** split the four vertices of path `0–1–2–3` into equal groups while minimizing crossing edges. Problem ID: `graph_partitioning`; route ID: `graph_partitioning/maxcut_v1|qubo|udg`.

```json
{
  "num_vertices": 4,
  "edges": [[0, 1], [1, 2], [2, 3]]
}
```

**Stage 1 (weighted MaxCut):** complete the graph on the four source vertices, assigning weight `3` to source edges and `4` to added edges. The larger baseline encourages balanced groups: for a `2 + 2` split, intermediate cut weight equals `16` minus the source crossing-edge count. Maximizing the former therefore minimizes the latter. Edges are listed as `[endpoint, endpoint, weight]`:

```json
{
  "num_vertices": 4,
  "edges": [[0, 1, 3], [0, 2, 4], [0, 3, 4], [1, 2, 3], [1, 3, 4], [2, 3, 3]]
}
```

**Stage 2 (QUBO):** bit $x_i\in\{0,1\}$ gives vertex $i$'s group. Each intermediate edge $(u,v)$ contributes $-w_{uv}(x_u+x_v-2x_ux_v)$, so minimizing energy maximizes intermediate cut weight:

$$Q(x) = -11x_0 - 10x_1 - 10x_2 - 11x_3 + 6(x_0x_1 + x_1x_2 + x_2x_3) + 8(x_0x_2 + x_0x_3 + x_1x_3).$$

**Reduced UDG before simplification:** 28 vertices and 72 edges.

![Balanced graph bisection UDG; blue vertices form a maximum-weight independent set](reduction-examples/graph-partitioning.svg)

The blue vertices have total weight `1545`. Base offset $C_Q = 1530$ and constant $c = 0$ give QUBO energy $Q(x) = 1530 - 1545 = -15$, corresponding to intermediate cut weight `15`. Decoding gives groups `{0, 1}` and `{2, 3}`; `[1, 2]` is the only crossing source edge. [Complete UDG JSON](reduction-examples/graph-partitioning.json)

### Dedicated geometry

Dedicated constructions use source structure to build a UDG through cover grids, module-cover layouts, permutation geometry or network components, retaining the mapping between geometric selections and source objects.

These routes cover set cover, dominating set, graph coloring, vertex clique cover, maximum cut, directed feedback vertex set, feedback arc set, directed and undirected Hamiltonian circuits, Steiner tree, prize-collecting Steiner forest and rational quadratic assignment. Prize-collecting Steiner forest first reduces to Steiner tree and then uses its geometry. Decoding recovers source sets, partitions, circuits, tree edges or assignments using saved mappings.

#### Minimum set cover example

**Source problem:** select as few of three candidate sets as possible to cover `{a, b, c}`. Problem ID: `set_cover`; route ID: `set_cover/udg_v1`.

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

**Cover grid:** rows are sets, columns are elements, and `1` indicates membership:

| Set | a | b | c |
|---|---:|---:|---:|
| S1 | 1 | 1 | 0 |
| S2 | 0 | 1 | 1 |
| S3 | 1 | 0 | 1 |

The route encodes set cover directly in rectangular grid components. An ordinary cell has left and right horizontal types, each with vertical states $0$ and $1$. If the row's set contains the column's element, the two right-type states merge into special state $T$. Horizontally, $T$ is a right-type state; once a right type appears it continues to the row end, indicating selection of that set. Vertically, $T$ can interrupt propagation constraints between adjacent cells. Trimming column boundaries to the first and last containing rows forces the transition from top $0$ to bottom $1$ to pass through at least one $T$, ensuring every element is covered by a selected set.

For a coverable nonempty universe and at least two candidate sets, every cell receives base weight $m+1$ and each unselected set receives an extra reward of $1$ at its row end ($m$ sets, $r$ elements). Every optimal independent set fills the grid, with total weight $mr(m+1)+m$ minus the number of selected sets. The geometry uses decimal coordinates with radius `1` and pitch `13/10`; the default `coordinate_scale=1` exports this UDG.

**Reduced UDG before simplification:** 9 cells. For $m$ sets, $r$ elements and $\nu$ memberships, the vertex count is $2mr-\nu+2\sum_j(\ell_j-f_j)$, where $f_j, \ell_j$ are the first and last containing row indices in column $j$. Here $\nu=6$, and column spans are `2`, `1`, `1`, giving $2\cdot 3\cdot 3 - 6 + 2(2+1+1) = 20$ vertices and 27 edges, with one blue vertex in each cell.

![Minimum set cover UDG; blue vertices form a maximum-weight independent set](reduction-examples/set-cover.svg)

The base weight is `4` per cell; each unselected set adds `1` at its row end. For an independent set selecting one state per cell, UDG weight plus selected-set count equals `9 × 4 + 3 = 39`. The blue vertices weigh `37`, so the minimum cover uses `39 - 37 = 2` sets. Row-end decoding returns `{S1, S3}`; symmetry means a reproduction can instead return the equally optimal `{S1, S2}` or `{S2, S3}`. [Complete UDG JSON](reduction-examples/set-cover.json)

## Objective mapping, solution recovery and verification

Each route must define candidate encoding, the relationship between source objective and target weight, and solution recovery. For example, `maximum_clique/wmis_v1|udg` first takes the complement while retaining weights, giving a weight-preserving correspondence between source cliques and intermediate independent sets. Before geometry, only negative-weight vertices are excluded: allowing an empty clique makes their omission optimum-preserving. Zero-weight vertices remain for UDG simplification. Geometry then records its own mapping, offsets and recovery conditions.

* **Invocation and decoding:** `rk.reduce` records the route, intermediate models, variable mappings and objective offsets. Given a kernel solution, `rk.decode` restores graph selections before applying the route decoder. Inspect `DecodedSolution.feasible` for source feasibility and use the recomputed source objective as the final value.
* **Experimental status and test scope:** all catalog routes are marked `experimental`. Internal tests provide regression and acceptance checks on bounded instances; their source is not distributed in this repository. A general correctness proof must establish objective correspondence and recovery for all inputs satisfying the route's assumptions.
* For logical reductions, Ising encodings and unit disk graph constructions, see the [algorithm references](publications.md#algorithm-references).

> **Verification boundary:** successful reduction construction means structural and interface checks passed; it does not establish bounded exact verification or mathematical certification. Internal tests can compare solutions of bounded source problems, intermediate models and target UDGs, but this is outside ordinary reduction and cannot replace a general proof.

## Reproducing the examples

Fill `problem_id`, `route_id` and `data` with the IDs and source JSON of any example above. Disabling simplification algorithms preserves original UDG vertex IDs for comparison with the blue vertices; the solver may return another equivalent set when multiple optima exist.

```python
import rydkit as rk

reduced = rk.reduce(rk.Problem(problem_id, data), route=route_id)

# reduced.graph is the raw UDG before simplification; export V3 JSON with:
wire_graph = reduced.adapted.to_wire_graph()

# algorithms=() disables simplification rules and preserves the plotted IDs
compiled = rk.simplify(
    reduced,
    config=rk.SimplificationConfig(strategy=rk.KaMIS(algorithms=())),
)
solved = rk.solve(compiled.kernel)
assert solved.status == "optimal" and solved.solution is not None
decoded = rk.decode(compiled, solved.solution)

print("UDG vertices:", solved.solution.vertices)
print("Decoded solution:", decoded.solution)
```

Private proof documents are not included here. For the status of the project's papers, see [Citing this project](publications.md#citing-this-project).

## Supported problems

The table lists all 58 problem types alphabetically by English identifier. Numbers count complete UDG routes in each family. The [input guide index](problems.md#find-a-model) links to fields and examples for common problems. The [complete catalog](problem-catalog.md) lists route IDs and input limits for every problem.

| Problem | Identifier | WMIS | QUBO | Dedicated geometry |
|---|---|---:|---:|---:|
| 0-1 ILP (Integer Equalities) | `binary_ilp_equality` | — | 1 | — |
| Chromatic Number | `chromatic_number` | 1 | 1 | 1 |
| Circuit Satisfiability | `circuit_sat` | — | 1 | — |
| Closest Vector Problem | `closest_vector_problem` | — | 1 | — |
| Cutwidth | `cutwidth` | — | 1 | — |
| Cyclic Ordering | `cyclic_ordering` | — | 1 | — |
| Minimum Directed Feedback Vertex Set | `directed_feedback_vertex_set` | — | — | 1 |
| Directed Hamiltonian Circuit | `directed_hamiltonian_circuit` | — | — | 1 |
| Minimum Exact Cover | `exact_cover` | 1 | 1 | — |
| Minimum Exact Hitting Set | `exact_hitting_set` | 1 | 1 | — |
| Graph Partitioning (Balanced Bisection) | `graph_partitioning` | — | 2 | — |
| Grouping by Swapping | `grouping_by_swapping` | — | 1 | — |
| Discrete k-Center | `k_center` | — | 1 | — |
| 0–1 Knapsack (v1: positive integers; v2: nonnegative integers) | `knapsack_01` | — | 2 | — |
| Longest Common Subsequence | `longest_common_subsequence` | 1 | — | — |
| MAX-2SAT | `max2sat` | — | 2 | — |
| Weighted Max-3-Lin2 | `max3lin2` | — | 1 | — |
| 3-SAT / MAX-3-SAT / Weighted MAX-3-SAT | `max3sat` | — | 1 | — |
| Weighted MAX-CUT | `max_cut` | — | — | 1 |
| SAT / MAX-SAT / Weighted MAX-SAT | `max_sat` | 1 | 1 | — |
| Maximum (Weight) Clique | `maximum_clique` | 1 | 1 | — |
| Maximum Likelihood Ranking | `maximum_likelihood_ranking` | — | 1 | — |
| Minimal Parity Network with Encoded Inputs | `minimal_parity_network_encoded_inputs` | — | 1 | — |
| Minimum Dominating Set | `minimum_dominating_set` | — | — | 1 |
| Minimum Feedback Arc Set | `minimum_feedback_arc_set` | — | — | 1 |
| Minimum Multiway Cut | `minimum_multiway_cut` | — | 1 | — |
| Minimum Penalty Job Scheduling | `minimum_penalty_job_scheduling` | — | 1 | — |
| Minimum Steiner Tree | `minimum_steiner_tree` | — | — | 1 |
| Minimum Tardiness Sequencing (Unit Time) | `minimum_tardiness_sequencing` | — | 1 | — |
| Minimum Vertex Clique Cover | `minimum_vertex_clique_cover` | 1 | 1 | 1 |
| Not-All-Equal Satisfiability | `nae_satisfiability` | — | 2 | — |
| Numerical Matching with Target Sums | `numerical_matching_with_target_sums` | — | 1 | — |
| One-in-Three Satisfiability | `one_in_three_satisfiability` | — | 1 | — |
| Optimal Linear Arrangement | `optimal_linear_arrangement` | — | 1 | — |
| Paint Shop | `paint_shop` | — | 1 | — |
| Minimum-Difference Partition | `partition` | — | 1 | — |
| Pathwidth | `pathwidth` | — | 1 | — |
| Precedence Constrained Scheduling | `precedence_constrained_scheduling` | — | 1 | — |
| Prize-Collecting Steiner Forest | `prize_collecting_steiner_forest` | — | — | 1 |
| Rational Quadratic Assignment | `quadratic_assignment` | — | — | 1 |
| Integer Quadratic Assignment Injection | `quadratic_assignment_injection` | — | 1 | — |
| Scheduling With Individual Deadlines | `scheduling_with_individual_deadlines` | — | 1 | — |
| Sequencing to Minimize Weighted Completion Time | `sequencing_to_minimize_weighted_completion_time` | — | 1 | — |
| Minimum Set Cover | `set_cover` | — | — | 1 |
| Maximum (Weight) Set Packing | `set_packing` | 1 | 1 | — |
| Shortest Common Superstring | `shortest_common_superstring` | — | 1 | — |
| Integer Spin Glass | `spin_glass` | — | 2 | — |
| Stacker Crane | `stacker_crane` | — | 1 | — |
| Staff Scheduling with Shift Templates | `staff_scheduling` | — | 1 | — |
| Subset Sum (Exact Equality) | `subset_sum` | — | 1 | — |
| Sum of Squares Partition | `sum_of_squares_partition` | — | 1 | — |
| Maximum (Weight) 3-Dimensional Matching | `three_dimensional_matching` | 1 | 1 | — |
| 3-Partition | `three_partition` | — | 2 | — |
| Timetable Design (Availability and Exact Workload) | `timetable_design` | — | 1 | — |
| Traveling Salesman | `traveling_salesman` | — | 1 | — |
| Treewidth | `treewidth` | — | 1 | — |
| Undirected Hamiltonian Circuit | `undirected_hamiltonian_circuit` | — | — | 1 |
| Minimum (Weight) Vertex Cover | `vertex_cover` | 1 | 1 | — |

## Physical vertex-count formulas by problem

This section gives physical vertex-count formulas and upper bounds for all **58 problem types and 75 complete UDG routes**, measured after `rk.reduce` and before `rk.simplify` (the vertex count of `reduced.graph`). Parameters are local to each row and do not share meanings across problems.

### Shared layout counting notation

Using the notation from [monotone crossing layout](#monotone-crossing-layout), consider a block with $n$ logical objects, total active cell-span length $P=\sum_{i=1}^n(R_i-L_i)$, and $s_R$ states deleted by hard conflicts. Sparse and full upper-triangular counts are defined as follows:

- **WMIS routes:** lay out connected components $G_a=(V_a,E_a)$ of the nonnegative-weight logical graph separately and sum their counts. Let $N_a=\lvert V_a \rvert$ and $e_a=\lvert E_a \rvert$. A sparse block has $N_a + 2P_a - e_a$ vertices; its full upper-triangular bound is

$$\mathcal{U}_{\mathrm{M}}(N, e) = \begin{cases} N, & N \le 1,\\ 2N^2 - N - e, & N \ge 2. \end{cases}$$

  Here $N=1$ is an isolated logical vertex retained by `rk.reduce` for later `rk.simplify`. Multiple components satisfy $N_{\mathrm{UDG}} \le \sum_a \mathcal{U}_{\mathrm{M}}(N_a, e_a) \le \mathcal{U}_{\mathrm{M}}(N, e)$.

- **QUBO routes:** `algebra=none` retains isolated and low-degree variables. For $t$ final logical variables and $n_{\mathrm{iso}}$ isolated variables with no active propagation segment, each isolated variable retains mutually exclusive physical vertices for $0$ and $1$. The sparse count is

$$N_{\mathrm{UDG}} = t + 2P - s_R + n_{\mathrm{iso}}.$$

  The full upper-triangular count function is

$$\mathcal{U}_{\mathrm{Q}}(t) = \begin{cases} 0, & t = 0,\\ 2, & t = 1,\\ 2t^2 - t, & t \ge 2. \end{cases}$$

  With $s_R$ hard-conflict pairs, no isolated variables, and $t\ge 2$, the full layout after state deletion has exactly $\mathcal{U}_{\mathrm{Q}}(t) - s_R$ vertices. Splitting into interaction components bounds the total by the sum of their $\mathcal{U}_{\mathrm{Q}}(t_a)$ values.

- **Intermediate MaxCut to QUBO:** direct conversion of an $N$-vertex cut graph retains all $N$ variables, with at most $\mathcal{U}_{\mathrm{Q}}(N)$ physical vertices. Splitting into biconnected blocks and fixing one bit per block, as in the dedicated `max_cut` route, gives at most $\sum_B \mathcal{U}_{\mathrm{Q}}(\lvert B \rvert - 1) \le \mathcal{U}_{\mathrm{Q}}(\max\{N-1, 0\})$.

- **Intermediate SAT to QUBO:** retain all SAT variables and add $a(k)$ auxiliary bits for each clause of length $k$. For $k\ge 1$, $a(k)=\lceil\log_2 k\rceil$; for an empty clause, $a(0)=0$. This count applies to routes bridged from a SAT model.

### Vertex-count summary for all 58 problem types

Rows follow the same identifier order as [supported problems](#supported-problems) and cover all 75 public routes. Rows involving source-data trimming or module selection use `source_preprocessing=True`; QUBO geometry counts use `reduction_simplification=False`. For other configurations, obtain the actual intermediate model and layout before applying the general formulas. Graph-width routes build a one-vertex terminal graph when the source has at most one vertex or compilation leaves no variables. Parity-network routes build a one-vertex terminal graph when all targets are already satisfied or any target is unreachable.

| Problem | Identifier | Route family | Intermediate size and key parameters | Physical vertex count and bounds |
|---|---|---|---|---|
| 0-1 ILP (Integer Equalities) | `binary_ilp_equality` | QUBO | $t = n - k$ ($n$ is the source variable count; $k$ is the number of verified integer affine eliminations; $k=0$ if none) | $N_{\mathrm{UDG}} = t + 2P + n_{\mathrm{iso}} \le \mathcal{U}_{\mathrm{Q}}(n - k) \le \mathcal{U}_{\mathrm{Q}}(n) = O(n^2)$ |
| Chromatic Number | `chromatic_number` | WMIS / QUBO / Dedicated geometry | Color bound $k$, anchor clique size $r$, allowed colors $D_v$ and explicit colors $B_v = D_v \setminus \{d_v\}$; $N_R = \binom{n}{2} - m$; $t_C = \sum_{v\notin C}(\lvert D_v \rvert - 1) + (k - r)$, $h_C = \sum_{v\notin C}\binom{\lvert B_v \rvert}{2} + \sum_{\{u,v\}\in E,\,u,v\notin C}\lvert B_u \cap B_v \rvert + \sum_{v\notin C}\lvert B_v \setminus [r] \rvert$ | **WMIS (representative graph)**: $\le \mathcal{U}_{\mathrm{M}}(N_R, e_R) = O(N_R^2)$;<br>**QUBO (default-color hard conflicts)**: sparse $t_C + 2P - h_C + n_{\mathrm{iso}}$, full $\mathcal{U}_{\mathrm{Q}}(t_C) - h_C = O(n^2k^2)$;<br>**Dedicated geometry**: best bound $\min\{\mathcal{U}_{\mathrm{M}}(N_R, e_R),\ \mathcal{U}_{\mathrm{Q}}(t_C) - h_C\} = O(n^4)$ |
| Circuit Satisfiability | `circuit_sat` | QUBO | Via SAT: $n_{\mathrm{SAT}} = n + g \le n + 2N$, $m_{\mathrm{SAT}} = 2g_{\neg} + 3g_{\land} + 3g_{\lor} + 4g_{\oplus} + 2O_v + O_c \le 8N + 2O$, $L_{\mathrm{SAT}} = 4g_{\neg} + 7g_{\land} + 7g_{\lor} + 12g_{\oplus} + 4O_v + O_c \le 24N + 4O$; then QUBO bit count $t = n_{\mathrm{SAT}} + \sum_{C \in \mathcal{C}_{\mathrm{SAT}}} a(\lvert C \rvert)$, where $\mathcal{C}_{\mathrm{SAT}}$ is the generated clause sequence | $N_{\mathrm{UDG}} \le \mathcal{U}_{\mathrm{Q}}(t) = O((n_{\mathrm{SAT}} + L_{\mathrm{SAT}})^2) \subseteq O((n + N + O)^2)$ |
| Closest Vector Problem | `closest_vector_problem` | QUBO | Integer box widths $M_i = u_i - \ell_i$, $b_i = \lceil\log_2(M_i + 1)\rceil$ ($b_i=0$ when $M_i=0$), $t = \sum_{i=1}^n b_i = O(n^2h + n^2\log(n+1) + n\log(m+1))$ ($h$ is the maximum input integer bit length) | $N_{\mathrm{UDG}} = t + 2P + n_{\mathrm{iso}} \le \mathcal{U}_{\mathrm{Q}}(t)$ |
| Cutwidth | `cutwidth` | QUBO | Twin-class sizes $d_a$, clique indicators $\iota_a$, $\ell_a = \lceil\log_2(d_a+1)\rceil$, $L = \sum_a \ell_a$, $q_{\mathrm{type}} = \sum_{a<b,\,A_{ab}=1}\ell_a\ell_b + \sum_{a:\iota_a=1}\binom{\ell_a}{2}$; $t_{\mathrm{type}} = (n-1)(L + q_{\mathrm{type}}) + n\lceil\log_2(m+1)\rceil$ | **Terminal branch**: $1$ vertex.<br>**Other branches**: $N_{\mathrm{UDG}} = t_{\mathrm{type}} + 2P + n_{\mathrm{iso}} \le \mathcal{U}_{\mathrm{Q}}(t_{\mathrm{type}}) = O(n^6)$ |
| Cyclic Ordering | `cyclic_ordering` | QUBO | $t = \binom{n}{2}$, $e_Q = 3\binom{n}{3}$ | $N_{\mathrm{UDG}} \le \mathcal{U}_{\mathrm{Q}}\!\left(\binom{n}{2}\right) = O(n^4)$ |
| Minimum Directed Feedback Vertex Set | `directed_feedback_vertex_set` | Dedicated geometry | Nontrivial strongly connected blocks $D_\ell=(V_\ell,A_\ell)$ ($n_\ell=\lvert V_\ell \rvert$, $m_\ell=\lvert A_\ell \rvert$, reverse-arc pair count $a_\ell$, $m_{1,\ell}=m_\ell-2a_\ell$, $b_\ell=\lceil\log_2 n_\ell\rceil$): height QUBO $t_{F,\ell} = n_\ell(1+b_\ell) + m_{1,\ell}(b_\ell+2)$, hard conflicts $a_\ell$; layered WMIS $N_\ell = n_\ell^2$, $e_{F,\ell} = n_\ell\binom{n_\ell}{2} + m_\ell\frac{n_\ell(n_\ell+1)}{2} - a_\ell n_\ell$ | $N_{\mathrm{UDG}} \le \sum_\ell \min\{\mathcal{U}_{\mathrm{M}}(n_\ell^2, e_{F,\ell}),\ \mathcal{U}_{\mathrm{Q}}(t_{F,\ell}) - a_\ell\} = O(n_0^4)$ (each sparse block with $m_\ell = O(n_\ell)$ has bound $O(n_\ell^2\log^2 n_\ell)$) |
| Directed Hamiltonian Circuit | `directed_hamiltonian_circuit` | Dedicated geometry | $n\ge 3$, fixed root $r$: position WMIS $N' = (n-1)(n-3) + d^+(r) + d^-(r)$, deduplicated conflict edges $e'$; flow QUBO $t_{\mathrm{HC}} = m(1 + 2\lceil\log_2 n\rceil)$ | $N_{\mathrm{UDG}} \le \min\{\mathcal{U}_{\mathrm{M}}(N', e'),\ \mathcal{U}_{\mathrm{Q}}(t_{\mathrm{HC}})\}$, with respective bounds $O(n^4)$ and $O(m^2\log^2 n)$ |
| Minimum Exact Cover | `exact_cover` | WMIS / QUBO | Source preprocessing retains $m' \le m$ distinct nonempty candidate sets and $e'_C$ intersecting pairs | **WMIS**: $\le \mathcal{U}_{\mathrm{M}}(m', e'_C) = O((m')^2)$;<br>**QUBO**: $\le \mathcal{U}_{\mathrm{Q}}(m') = O((m')^2) \subseteq O(m^2)$ |
| Minimum Exact Hitting Set | `exact_hitting_set` | WMIS / QUBO | Source preprocessing retains $r' \le r$ candidate elements and $e'_H$ conflict edges from shared constraints | **WMIS**: $\le \mathcal{U}_{\mathrm{M}}(r', e'_H) = O((r')^2)$;<br>**QUBO**: $\le \mathcal{U}_{\mathrm{Q}}(r') = O((r')^2) \subseteq O(r^2)$ |
| Graph Partitioning (Balanced Bisection) | `graph_partitioning` | QUBO (2 routes) | Even order $n$; both routes have complete coupling support $K_n$ ($e_Q = \binom{n}{2}$) | **Direct QUBO**: $N_{\mathrm{UDG}} = \mathcal{U}_{\mathrm{Q}}(n) = 2n^2 - n$ ($n\ge 2$);<br>**Via MaxCut**: direct QUBO conversion also gives $\mathcal{U}_{\mathrm{Q}}(n) = 2n^2 - n$ (fixing one bit per block gives $\le \mathcal{U}_{\mathrm{Q}}(n-1)$) |
| Grouping by Swapping | `grouping_by_swapping` | QUBO | Explicit alphabet size $a$; $t = \binom{a}{2}$, $e_Q = 3\binom{a}{3}$ | $N_{\mathrm{UDG}} \le \mathcal{U}_{\mathrm{Q}}\!\left(\binom{a}{2}\right) = O(a^4)$ |
| Discrete k-Center | `k_center` | QUBO | Client domain sizes $q_v \le n$, distinct cost levels $R \le n^2$, rational-mode slack bits $\beta_{\mathrm{mode}} = \lfloor\log_2 \min\{k,n\}\rfloor + 1$ ($0$ in native mode); $t_0 = n + \sum_v(q_v - 1) + (R - 1) + \beta_{\mathrm{mode}}$, $t = \max\{2, t_0\}$ | $N_{\mathrm{UDG}} \le \mathcal{U}_{\mathrm{Q}}(t) = O((n+1)^4)$ (full layout: $2t^2 - t$) |
| 0–1 Knapsack (v1: positive integers; v2: nonnegative integers) | `knapsack_01` | QUBO (2 routes) | Capacity $B$. v1 requires positive integer weights, profits and capacity; removing overweight items leaves $r$ items, $t_1=r+\lceil\log_2(B+1)\rceil$. v2 permits nonnegative integers and retains all items, with $p$ positive-weight and $z$ zero-weight items. The fully interacting group, including slack bits, has $t_2=p+\max\{1,\lceil\log_2(B+1)\rceil\}$ variables | **v1 (capacity preprocessing)**: $r=0$ gives $0$ vertices; otherwise $\mathcal{U}_{\mathrm{Q}}(t_1)$.<br>**v2 (logical encoding)**: $\mathcal{U}_{\mathrm{Q}}(t_2)+2z$, with one isolated variable per zero-weight item |
| Longest Common Subsequence | `longest_common_subsequence` | WMIS | $k$ strings of total length $T$ and shortest length $L$; anchor graph $N_a = h(m+1) + \sum_{r,p} a_{r,p}$ with $e_a$ edges; tuple graph $N_t = \sum_{p=0}^{h-1}\prod_{r=0}^{m-1} a_{r,p}$ with $e_t$ edges; choose the smaller to obtain $(N, e)$, satisfying $N \le L(k+T-L)$, $e \le A(S-A) + L(k-1)$ | $N_{\mathrm{UDG}} \le \mathcal{U}_{\mathrm{M}}(N, e) = O\bigl(L^2(k + T - L)^2\bigr)$ |
| MAX-2SAT | `max2sat` | QUBO (2 routes) | $n$ variables, $m$ two-literal clauses; signed MaxCut gives an $n+1$-vertex cut graph ($e \le \min\{\binom{n+1}{2}, n+m, 3m\}$) | **Direct QUBO**: $t = n$, $\le \mathcal{U}_{\mathrm{Q}}(n) = O(n^2)$;<br>**Via MaxCut**: direct QUBO conversion $\le \mathcal{U}_{\mathrm{Q}}(n+1)$ (fixing the reference vertex gives $\le \mathcal{U}_{\mathrm{Q}}(n)$), both $O(n^2)$ |
| Weighted Max-3-Lin2 | `max3lin2` | QUBO | Auxiliary-bit budget $B_{\mathrm{aux}} = \sum_a \min\!\left\{D_a,\ b_a + \binom{b_a}{2}\right\} + \lvert \mathcal{P}_0 \rvert$ ($b_a = \lceil\log_2(D_a+1)\rceil$); $t_0 = n + B_{\mathrm{aux}}$, $t = \max\{2, t_0\}$ | $N_{\mathrm{UDG}} \le \mathcal{U}_{\mathrm{Q}}(t) = O((n + B_{\mathrm{aux}} + 1)^2)$ (linear-auxiliary subclass $O((n+1)^2)$; general pair-cover fallback $O((n+1)^4)$) |
| 3-SAT / MAX-3-SAT / Weighted MAX-3-SAT | `max3sat` | QUBO | After normalization, $n'$ variables and $m_3$ three-literal clauses; $t_3 = n' + m_3$ (original clause count $m_0$; after pure-literal simplification $t_3 \le \lfloor 5m_0/2 \rfloor$) | $N_{\mathrm{UDG}} \le \mathcal{U}_{\mathrm{Q}}(t_3) = O((n' + m_3)^2) \subseteq O(m_0^2)$ |
| Weighted MAX-CUT | `max_cut` | Dedicated geometry | Remove zero-weight edges and split into biconnected blocks $B$; fix one bit in each nonbridge block, leaving $\lvert B \rvert - 1$ variables | $N_{\mathrm{UDG}} \le \sum_{B\text{  nonbridge}} \mathcal{U}_{\mathrm{Q}}(\lvert B \rvert - 1) \le \mathcal{U}_{\mathrm{Q}}(\max\{n-1, 0\}) = O(n^2)$ |
| SAT / MAX-SAT / Weighted MAX-SAT | `max_sat` | WMIS / QUBO | After normalization, $n'$ variables and $m'$ clauses (lengths $k_j$, total occurrences $L' = \sum_j k_j \le L_0$); $e_{\mathrm{SAT}} = \sum_j \binom{k_j}{2} + \sum_i a_i b_i$; $d_j = \max\{0, \lceil\log_2 k_j\rceil - 1\}$, $t_{\mathrm{SAT}} = n' + \sum_j d_j$ | **WMIS**: $\le \mathcal{U}_{\mathrm{M}}(L', e_{\mathrm{SAT}}) = O(L_0^2)$;<br>**QUBO**: $\le \mathcal{U}_{\mathrm{Q}}(t_{\mathrm{SAT}}) = O((n' + \sum_j d_j)^2) \subseteq O(L_0^2)$ |
| Maximum (Weight) Clique | `maximum_clique` | WMIS / QUBO | After excluding negative weights, WMIS retains $n_{\ge 0}$ vertices and $m_{\ge 0}$ source edges, with complement edge count $e_{\mathrm{L}} = \binom{n_{\ge 0}}{2} - m_{\ge 0}$; QUBO retains all $n$ variables | **WMIS**: sparse $\sum_a(N_a + 2P_a - e_a) \le \mathcal{U}_{\mathrm{M}}(n_{\ge 0}, e_{\mathrm{L}}) = O(n^2)$;<br>**QUBO**: $\le \mathcal{U}_{\mathrm{Q}}(n) = O(n^2)$ |
| Maximum Likelihood Ranking | `maximum_likelihood_ranking` | QUBO | $t = \binom{n}{2}$, $e_Q = 3\binom{n}{3}$ | $N_{\mathrm{UDG}} \le \mathcal{U}_{\mathrm{Q}}\!\left(\binom{n}{2}\right) = O(n^4)$ |
| Minimal Parity Network with Encoded Inputs | `minimal_parity_network_encoded_inputs` | QUBO | $m$ wires, bit width $n$, rank $d = \operatorname{rank}(E)$, distinct uncovered targets $s \le L$, feasible horizon $U \le 2s(m-1)$; $q = U(4md + d + 2m + 1 + sm)$ | **Terminal branch**: $1$ vertex.<br>**Other branches** use the full layout, $N_{\mathrm{UDG}} = 2q^2 - q = O\bigl(L^2 m^4 (\min\{m,n\} + L)^2\bigr)$ |
| Minimum Dominating Set | `minimum_dominating_set` | Dedicated geometry | Certified module count $r \le n$, quotient graph $H$, internal universal-vertex indicators $u_i \in \{0,1\}$; $q = 2\lvert E(H) \rvert + \sum_{i=1}^r u_i$ | **Direct cover grid (exact)**: $N_{\mathrm{UDG}} = 4r^2 + 2r - q \le 4r^2 + r \le 4n^2 + n = O(n^2)$ (all singleton modules: $4n^2 + n - 2m$) |
| Minimum Feedback Arc Set | `minimum_feedback_arc_set` | Dedicated geometry | Remove self-loops and reverse-arc pairs, then split into nontrivial strongly connected blocks $D_\ell=(V_\ell,A_\ell)$ ($n_\ell, m_\ell$, $b_\ell = \lceil\log_2 n_\ell\rceil$): pairwise QUBO $t_{\mathrm{pair},\ell} = \binom{n_\ell}{2}$; height QUBO $t_{\mathrm{height},\ell} = n_\ell b_\ell + m_\ell(b_\ell + 2)$ | $N_{\mathrm{UDG}} \le \sum_\ell \min\!\left\{\mathcal{U}_{\mathrm{Q}}\!\left(\binom{n_\ell}{2}\right),\ \mathcal{U}_{\mathrm{Q}}(t_{\mathrm{height},\ell})\right\} = O(\lvert V \rvert^4)$ (each sparse block with $m_\ell = O(n_\ell)$ has bound $O(n_\ell^2\log^2 n_\ell)$) |
| Minimum Multiway Cut | `minimum_multiway_cut` | QUBO | $n$ vertices, $k$ terminals ($2\le k\le n$); $t = nk$, $e_Q = n\binom{k}{2} + m_+ k(k-1)$ | $N_{\mathrm{UDG}} \le \mathcal{U}_{\mathrm{Q}}(nk) = O(n^2k^2) \subseteq O(n^4)$ |
| Minimum Penalty Job Scheduling | `minimum_penalty_job_scheduling` | QUBO | $p$ jobs, $m\le p$ effective deadlines $d_g < T_{\mathrm{sum}}$, $b_g = \lceil\log_2(d_g+1)\rceil$, $b_T = \lceil\log_2(T_{\mathrm{sum}}+1)\rceil$; $q_J = p + \sum_{g=1}^m b_g \le 2pb_T$, hard-conflict count $\lvert \mathcal{H}_J \rvert$ | Sparse $q_J + 2P - \lvert \mathcal{H}_J \rvert + n_{\mathrm{iso}}$, full layout after state deletion $\mathcal{U}_{\mathrm{Q}}(q_J) - \lvert \mathcal{H}_J \rvert = O((p + \sum_g b_g)^2) \subseteq O(p^2 b_T^2)$ |
| Minimum Steiner Tree | `minimum_steiner_tree` | Dedicated geometry | Terminal component with $n$ vertices and $m$ edges, terminal set $R$ ($\lvert R \rvert \ge 2$), root $r\in R$: integer-flow QUBO $t_S = m(1 + 3\lceil\log_2 \lvert R \rvert\rceil)$; parent-pointer WMIS $N_S = 1 + n - \lvert R \rvert + 2m(n-1) - (2n-3)\deg(r)$, deduplicated edge count $e_S$ | $N_{\mathrm{UDG}} \le \min\{\mathcal{U}_{\mathrm{Q}}(t_S),\ \mathcal{U}_{\mathrm{M}}(N_S, e_S)\}$; flow route $O(m^2\log^2 \lvert R \rvert) \subseteq O(n^4\log^2 n)$; state route $O(n_0^6)$ |
| Minimum Tardiness Sequencing (Unit Time) | `minimum_tardiness_sequencing` | QUBO | $n$ unit-time tasks; $t = n^2$, $e_Q \le \min\!\left\{\binom{n^2}{2},\ n^2(n-1) + q\frac{n(n+1)}{2}\right\}$ | $N_{\mathrm{UDG}} \le \mathcal{U}_{\mathrm{Q}}(n^2) = O(n^4)$ |
| Minimum Vertex Clique Cover | `minimum_vertex_clique_cover` | WMIS / QUBO / Dedicated geometry | Complement chromatic bound $k$, anchor independent-set size $r$, allowed labels $D_v$ and $B_v = D_v \setminus \{d_v\}$; $N_R = m$; $t_\theta = \sum_{v\notin C}(\lvert D_v \rvert - 1) + (k - r)$, $h_\theta = \sum_{v\notin C}\binom{\lvert B_v \rvert}{2} + \sum_{u<v,\,\{u,v\}\notin E,\,u,v\notin C}\lvert B_u \cap B_v \rvert + \sum_{v\notin C}\lvert B_v \setminus [r] \rvert$ | **WMIS (representative graph)**: $\le \mathcal{U}_{\mathrm{M}}(m, e_R) = O(m^2)$;<br>**QUBO (default-label hard conflicts)**: sparse $t_\theta + 2P - h_\theta + n_{\mathrm{iso}}$, full $\mathcal{U}_{\mathrm{Q}}(t_\theta) - h_\theta = O(n^2k^2)$;<br>**Dedicated geometry**: best bound $\min\{\mathcal{U}_{\mathrm{M}}(m, e_R),\ \mathcal{U}_{\mathrm{Q}}(t_\theta) - h_\theta\} = O(n^4)$ |
| Not-All-Equal Satisfiability | `nae_satisfiability` | QUBO (2 routes) | $n$ variables, $m$ clauses (lengths $r_j \ge 2$, $L = \sum_j r_j$); SAT gives $2m$ clauses and $2L$ occurrences ($t_1 = n + 2\sum_j a(r_j)$); nonnegative MaxCut expansion $q = n + \sum_j \max(r_j - 3, 0)$ gives a cut graph with $N = 2q$ vertices | **Via SAT**: $\le \mathcal{U}_{\mathrm{Q}}(t_1)$.<br>**Via MaxCut**: $\le \mathcal{U}_{\mathrm{Q}}(2q)$. Both routes are $O((n+L)^2)$ |
| Numerical Matching with Target Sums | `numerical_matching_with_target_sums` | QUBO | Valid sum-triple count $t = \lvert \{(i,j,k)\in[m]^3 : a_i + d_j = B_k\} \rvert \le m^3$ (via equality-only ILP to QUBO) | $N_{\mathrm{UDG}} \le \mathcal{U}_{\mathrm{Q}}(t) = O(t^2) \subseteq O(m^6)$ |
| One-in-Three Satisfiability | `one_in_three_satisfiability` | QUBO | $n$ variables, $m$ equalities (via equality-only ILP to QUBO, $t = n$) | $N_{\mathrm{UDG}} \le \mathcal{U}_{\mathrm{Q}}(n) = O(n^2)$ |
| Optimal Linear Arrangement | `optimal_linear_arrangement` | QUBO | $t = \binom{n}{2}$, $e_Q = 3\binom{n}{3}$ | $N_{\mathrm{UDG}} \le \mathcal{U}_{\mathrm{Q}}\!\left(\binom{n}{2}\right) = O(n^4)$ |
| Paint Shop | `paint_shop` | QUBO | $n$ car types (sequence length $2n$); $t = n$, $e_Q \le \min\!\left\{\binom{n}{2},\ \max(2n-1, 0)\right\}$ | $N_{\mathrm{UDG}} \le \mathcal{U}_{\mathrm{Q}}(n) = O(n^2)$ |
| Minimum-Difference Partition | `partition` | QUBO | $r$ nonzero integers; fixing one bit leaves $r-1$; multiplicity encoding gives $t_{\mathrm{cnt}} = \sum_a \lceil\log_2(U_a + 1)\rceil \le r - 1$ | $N_{\mathrm{UDG}} \le \mathcal{U}_{\mathrm{Q}}(\min\{r - 1,\ t_{\mathrm{cnt}}\}) \le \mathcal{U}_{\mathrm{Q}}(r - 1) = O(r^2) \subseteq O(n^2)$ |
| Pathwidth | `pathwidth` | QUBO | Twin-class count $r$, quotient edges $m_H$, $f = \lvert \{i: s_i>1, c_i=0, \delta_i>0\} \rvert$, $b = \lceil\log_2 n\rceil$; type model $q_{\mathrm{type}} = 2r^2 - r + (r-1)(2m_H + f) + 2rb$; interval fallback $q_{\mathrm{int}} = O(n^2\log(n+1))$ | **Terminal branch**: $1$ vertex.<br>**Other branches**: $N_{\mathrm{UDG}} = T + 2P + n_{\mathrm{iso}} \le \mathcal{U}_{\mathrm{Q}}(T)$ ($T$ is the selected model's bit count). Type model $O((r^3 + r\log(n+1))^2)$; general bound with interval fallback $O(n^4\log^2(n+1))$ |
| Precedence Constrained Scheduling | `precedence_constrained_scheduling` | QUBO | $n$ tasks, $m$ machines, common deadline $D$; $h = \min(D, n)$, active capacity slots $c = h\cdot [m < n]$, $b = \lfloor\log_2 m\rfloor + 1$ ($m=0$ gives $0$); $t = nh + cb \le n^2 + n\lceil\log_2 n\rceil$ | $N_{\mathrm{UDG}} \le \mathcal{U}_{\mathrm{Q}}(nh + cb) = O(n^4)$ |
| Prize-Collecting Steiner Forest | `prize_collecting_steiner_forest` | Dedicated geometry | Positive-prize vertex count $k = \lvert \{v: p_v > 0\} \rvert$; reduce to Steiner tree with $n + k + 1$ vertices, $m + n + 2k$ edges and $k + 1$ terminals; flow route $t_S = (m + n + 2k)(1 + 3\lceil\log_2(k + 1)\rceil)$ ($k\ge 1$) | $N_{\mathrm{UDG}} \le \mathcal{U}_{\mathrm{Q}}(t_S) = O((m + n)^2\log^2(k + 1))$ ($k=0$ gives an empty forest with $0$ vertices; also compare with the state route) |
| Rational Quadratic Assignment | `quadratic_assignment` | Dedicated geometry | $n\times n$ rational square matrices, $q = n - 1$, $t = q^2$, row/column hard conflicts $e_{\mathrm{h}} = q^2(q-1)$ | **Full layout after state deletion (exact for $n\ge 3$)**: $N_{\mathrm{UDG}} = 2(n-1)^4 - (n-1)^3 = O(n^4)$ |
| Integer Quadratic Assignment Injection | `quadratic_assignment_injection` | QUBO | $n$ facilities, $m$ locations ($n\le m$); $t = nm$, $e_Q \le \binom{nm}{2}$ | $N_{\mathrm{UDG}} \le \mathcal{U}_{\mathrm{Q}}(nm) = O(n^2 m^2)$ |
| Scheduling With Individual Deadlines | `scheduling_with_individual_deadlines` | QUBO | $h_i = \min(d_i, n)$, active capacity-slot count $c = \lvert \{t < \max_i h_i : \lvert \{i: t < h_i\} \rvert > m\} \rvert$, $b(m) = \lfloor\log_2 m\rfloor + 1$ ($m=0$ gives $0$); $t = \sum_{i=1}^n h_i + c\,b(m) \le n^2 + n\lceil\log_2 n\rceil$ | $N_{\mathrm{UDG}} \le \mathcal{U}_{\mathrm{Q}}(t) = O(n^4)$ |
| Sequencing to Minimize Weighted Completion Time | `sequencing_to_minimize_weighted_completion_time` | QUBO | $t = \binom{n}{2}$, $e_Q = 3\binom{n}{3}$ | $N_{\mathrm{UDG}} \le \mathcal{U}_{\mathrm{Q}}\!\left(\binom{n}{2}\right) = O(n^4)$ |
| Minimum Set Cover | `set_cover` | Dedicated geometry | $m$ candidate sets, $r$ universe elements, $\nu = \sum_i \lvert S_i \rvert$ memberships; $f_j, \ell_j$ are the first/last containing row indices in column $j$ | **Trimmed cover grid (exact for $m\ge 2, r>0$ and nonempty columns)**: $N_{\mathrm{UDG}} = 2mr - \nu + 2\sum_{j=1}^r(\ell_j - f_j) \le 4mr - 4r = O(mr)$ |
| Maximum (Weight) Set Packing | `set_packing` | WMIS / QUBO | After excluding negative weights, WMIS retains $m_{\ge 0}$ candidates and $e_P$ intersection edges; QUBO retains all $m$ variables | **WMIS**: $\le \mathcal{U}_{\mathrm{M}}(m_{\ge 0}, e_P) = O(m^2)$;<br>**QUBO**: $\le \mathcal{U}_{\mathrm{Q}}(m) = O(m^2)$ |
| Shortest Common Superstring | `shortest_common_superstring` | QUBO | Removing empty and contained strings leaves $k \le r$ strings; $t = k^2$, $e_Q \le k(k-1)(2k-1)$ ($k\ge 1$) | $N_{\mathrm{UDG}} \le \mathcal{U}_{\mathrm{Q}}(k^2) = O(k^4) \subseteq O(r^4)$ |
| Integer Spin Glass | `spin_glass` | QUBO (2 routes) | $n$ spins, $m$ edges, $r_h = \lvert \{i: h_i \ne 0\} \rvert$, $\delta = [r_h > 0]$; intermediate MaxCut graph has $N = n + \delta$ vertices | **Direct QUBO**: $t = n$, $\le \mathcal{U}_{\mathrm{Q}}(n) = O(n^2)$;<br>**Via MaxCut**: direct QUBO conversion $\le \mathcal{U}_{\mathrm{Q}}(n+\delta)$ (fixing one bit per block gives $\le \mathcal{U}_{\mathrm{Q}}(\max\{n+\delta-1, 0\})$), both $O(n^2)$ |
| Stacker Crane | `stacker_crane` | QUBO | $r$ required directed arcs; $t = r^2$, $e_Q \le \min\!\left\{\binom{r^2}{2},\ 2r^2(r-1)\right\}$ | $N_{\mathrm{UDG}} \le \mathcal{U}_{\mathrm{Q}}(r^2) = O(r^4)$ |
| Staff Scheduling with Shift Templates | `staff_scheduling` | QUBO | $s$ templates, $p$ periods, budget $W$, $b(B) = \lceil\log_2(B+1)\rceil$; $t = (s+1)b(W) + \sum_{r_{t'} > 0} b(W - r_{t'}) \le (s+p+1)b(W)$ (an $r_t > W$ demand triggers an early result with $0$ bits) | $N_{\mathrm{UDG}} \le \mathcal{U}_{\mathrm{Q}}(t) = O\bigl((s+p)^2\log^2(W+1)\bigr)$ |
| Subset Sum (Exact Equality) | `subset_sum` | QUBO | $n$ integers, of which $r$ are nonzero; nonzero terms form complete graph $K_r$ ($e_Q = \binom{r}{2}$) | For $r\ge 2$ with zero terms removed, exactly $2r^2 - r$; retaining $n-r$ zero terms ($2$ vertices per isolated variable) gives $2r^2 - r + 2(n-r)$; general bound $\mathcal{U}_{\mathrm{Q}}(n) = O(n^2)$ |
| Sum of Squares Partition | `sum_of_squares_partition` | QUBO | $n$ elements, $k \le n$ groups; $t = nk$, $e_Q = n\binom{k}{2} + k\binom{n}{2}$ | $N_{\mathrm{UDG}} \le \mathcal{U}_{\mathrm{Q}}(nk) = O(n^2k^2) \subseteq O(n^4)$ |
| Maximum (Weight) 3-Dimensional Matching | `three_dimensional_matching` | WMIS / QUBO | Candidate triple count $s = \lvert T \rvert$ ($s \le q^3$ when all three domains have size $q$); after excluding negative weights, WMIS retains $s_{\ge 0}$ vertices and $e_T$ conflict edges; QUBO retains all $s$ variables | **WMIS**: $\le \mathcal{U}_{\mathrm{M}}(s_{\ge 0}, e_T) = O(s^2)$;<br>**QUBO**: $\le \mathcal{U}_{\mathrm{Q}}(s) = O(s^2) \subseteq O(q^6)$ |
| 3-Partition | `three_partition` | QUBO (2 routes) | $n = 3m$; valid index-triple count $t_I \le \binom{n}{3}$; value-type multiplicity encoding $N_Q = \sum_{T\in \mathcal{T}_V} b_T \le \frac{n(n-1)}{6}$ | **Via equality-only ILP**: $\le \mathcal{U}_{\mathrm{Q}}(t_I) = O(n^6)$;<br>**Direct count QUBO**: $\le \mathcal{U}_{\mathrm{Q}}(N_Q) = O(n^4)$ |
| Timetable Design (Availability and Exact Workload) | `timetable_design` | QUBO | $c_0$ workers, $t_0$ tasks, $h_0$ periods; candidate-cell count $N = \lvert \Omega \rvert \le c_0 t_0 h_0$ (early infeasibility still retains $N$ isolated variables) | Normal branch $\le \mathcal{U}_{\mathrm{Q}}(N) = O((c_0 t_0 h_0)^2)$; early-infeasible branch (zero coupling) $2N$ |
| Traveling Salesman | `traveling_salesman` | QUBO | $n$ vertices; for $n\ge 3$, $t = n^2$, $e_Q = n^2(n-1) + 2nr_+$ | $N_{\mathrm{UDG}} \le \mathcal{U}_{\mathrm{Q}}(n^2) = O(n^4)$ (degenerate infeasible branch $n < 3$ has zero coupling and $2n^2$ vertices) |
| Treewidth | `treewidth` | QUBO | Certified module count $r \le n$, quotient edges $m_H$, $p = \binom{r}{2}$, $f = (p - m_H)(r - 2)$ ($r\ge 2$), $L = \lceil\log_2 n\rceil$, nonclique blocks $h$; $q_{\mathrm{mod}} = 4p - m_H + f + (r+1)L + h$ | **Terminal branch**: $1$ vertex.<br>**Other branches**: $N_{\mathrm{UDG}} = q_{\mathrm{mod}} + 2P + n_{\mathrm{iso}} \le \mathcal{U}_{\mathrm{Q}}(q_{\mathrm{mod}}) = O((r^3 + r\log(n+1))^2) \subseteq O(n^6)$ |
| Undirected Hamiltonian Circuit | `undirected_hamiltonian_circuit` | Dedicated geometry | $n\ge 3$, fixed root $r$: position WMIS $N' = (n-1)(n-3) + 2\deg(r)$, deduplicated conflict edges $e'$; degree-flow QUBO $t_{\mathrm{HC}} = m(1 + 3\lceil\log_2 n\rceil)$ | $N_{\mathrm{UDG}} \le \min\{\mathcal{U}_{\mathrm{M}}(N', e'),\ \mathcal{U}_{\mathrm{Q}}(t_{\mathrm{HC}})\}$, with respective bounds $O(n^4)$ and $O(m^2\log^2 n)$ |
| Minimum (Weight) Vertex Cover | `vertex_cover` | WMIS / QUBO | $n$ vertices, $m$ edges | **WMIS**: $\le \mathcal{U}_{\mathrm{M}}(n, m) = O(n^2)$ (verified source UDG coordinates and threshold can be reused directly, giving $n$ vertices);<br>**QUBO**: $\le \mathcal{U}_{\mathrm{Q}}(n) = O(n^2)$ |

> **Counting convention.** The table counts the raw UDG produced by `rk.reduce`. Sparse layouts compute total wiring length $P$ in the current variable order; formulas containing $2P$ give exact counts. $\mathcal{U}_{\mathrm{M}}$ and $\mathcal{U}_{\mathrm{Q}}$ are full upper-triangular bounds. The three fixed instance sizes come from historical internal experiments; generators and raw records are not distributed here. See [historical comparisons](#udg-construction-vertex-count-comparisons).

## UDG construction vertex-count comparisons

Figures and tables summarize historical experiments, not fresh measurements of the current licensed binary. See [figure and data scope](../../assets/readme/README.md).

This section compares the vertex count $V$ of raw unit disk graphs constructed by Rydkit and external tools. Counts include encoding auxiliaries and construction-stage preprocessing, measured after UDG construction and before SDK export or `rk.simplify`. Rydkit's theoretical formulas and internal routes are described in [physical vertex-count formulas](#physical-vertex-count-formulas-by-problem).

- [Comparison with CodingThrust](#comparison-with-codingthrust): fixed shared inputs expressible by both tools, comparing CodingThrust's ordinary-MIS prefixes followed by King-grid and triangular-grid construction.
- [Comparison with UnitDiskMapping.jl](#comparison-with-unitdiskmappingjl): reuse Rydkit's logical prefixes and pass the same WMIS or QUBO intermediate model to both geometric backends, comparing full layouts and sparse cycle graphs.

Both external comparisons use source problem sizes **S = 10, M = 100, L = 1000** in their unified-size experiments.

Rydkit's reproduction scripts explicitly enable `source_preprocessing=True` and retain `reduction_simplification=False`, reproducing the tables' source preprocessing and layouts that retain isolated variables. Both SDK defaults are `False`. Counts are taken from the raw UDG. [Reduction configuration](#reduction-and-simplification-boundaries)

### Comparison with CodingThrust

The upstream version is pinned to `problemreductions` 0.6.0, commit `e7bacb375f6f4c1fc2154b3af9d5fb7ffdb9d548`. Searching backward from MIS on integer-weight UDGs through registered rules with solution extraction gives 21 reachable variants, including the endpoint and other geometric variants. General-graph problems enter through unweighted `MaximumIndependentSet<SimpleGraph, One>`, then pass through King or triangular grids to UDGs. [Pinned commit](https://github.com/CodingThrust/problem-reductions/tree/e7bacb375f6f4c1fc2154b3af9d5fb7ffdb9d548) · [Upstream route catalog](https://codingthrust.github.io/problem-reductions/graph.html)

#### Theoretical vertex-count comparison

Let $N$ be the vertex count of the upstream **intermediate ordinary MIS**, and $B$ the number of Rydkit intermediate variables or vertices **before geometry**. These usually come from different logical prefixes.

| Geometric construction | UDG vertex-count formula or bound | Construction and counting basis |
|---|---|---|
| Rydkit WMIS / QUBO upper-triangular construction | General bound $2B^2 - B + \mathbf{1}_{B=1}$ (exact component-wise sparse counts: [physical vertex-count formulas](#physical-vertex-count-formulas-by-problem)) | Sparse wiring spans, hard-conflict state deletion and isolated variables affect exact counts; single-vertex terminal graphs are counted separately |
| CodingThrust King grid | Registered bound $5N^2$; source code gives the tighter bound $5N^2 - 4N$ for constructible $N>0$ | Copy lines are placed at spacing 4 for ordinary MIS vertices; local components replace crossings. [King reduction](https://github.com/CodingThrust/problem-reductions/blob/e7bacb375f6f4c1fc2154b3af9d5fb7ffdb9d548/src/rules/maximumindependentset_gridgraph.rs#L39-L55) |
| CodingThrust triangular grid | Registered bound $36N^2 + 36N$ | Triangular-grid copy lines use dedicated spacing and crossing components. [Triangular-grid reduction](https://github.com/CodingThrust/problem-reductions/blob/e7bacb375f6f4c1fc2154b3af9d5fb7ffdb9d548/src/rules/maximumindependentset_triangular.rs#L41-L66) |

Upstream grid-to-UDG conversion maps coordinates vertex by vertex and preserves the exact count. Actual grid counts depend on copy-line intervals and crossing types. [Geometric conversion](https://github.com/CodingThrust/problem-reductions/blob/e7bacb375f6f4c1fc2154b3af9d5fb7ffdb9d548/src/rules/maximumindependentset_casts.rs)

For a particular source problem, first calculate the $N$ or $B$ produced by each logical prefix, then apply the corresponding geometric formula. Upstream ordinary-MIS prefix sizes are:

| Upstream prefix | Intermediate ordinary-MIS count $N$ or bound |
|---|---|
| Maximum clique | $N = n$ ($n$ is the source vertex count); conflicts are complement edges. [Implementation](https://github.com/CodingThrust/problem-reductions/blob/e7bacb375f6f4c1fc2154b3af9d5fb7ffdb9d548/src/rules/maximumclique_maximumindependentset.rs) |
| Set packing, X3C | $N = m$ ($m$ is the candidate-set count); intersecting sets conflict. X3C first becomes set packing with coverage threshold $\lvert U \rvert / 3$. [X3C to set packing](https://github.com/CodingThrust/problem-reductions/blob/e7bacb375f6f4c1fc2154b3af9d5fb7ffdb9d548/src/rules/exactcoverby3sets_maximumsetpacking.rs) · [Set packing to MIS](https://github.com/CodingThrust/problem-reductions/blob/e7bacb375f6f4c1fc2154b3af9d5fb7ffdb9d548/src/rules/maximumindependentset_maximumsetpacking.rs) |
| SAT, 2-SAT, 3-SAT | $N = L$ ($L$ is the total literal-occurrence count entering SAT→MIS); the satisfiability threshold is the clause count. [Implementation](https://github.com/CodingThrust/problem-reductions/blob/e7bacb375f6f4c1fc2154b3af9d5fb7ffdb9d548/src/rules/sat_maximumindependentset.rs) |
| NAE-SAT | For $L$ source literal occurrences, generate both the original clauses and their literalwise negations, giving $N = 2L$. [Implementation](https://github.com/CodingThrust/problem-reductions/blob/e7bacb375f6f4c1fc2154b3af9d5fb7ffdb9d548/src/rules/naesatisfiability_satisfiability.rs) |
| Circuit SAT | Tseitin literal count gives $N$, with registered bound $24E + 4O$ ($E$ expression nodes, $O$ outputs). Each of the $t$ two-input AND equations in the experiments below produces 11 literal occurrences, so $N = 11t$. [Implementation](https://github.com/CodingThrust/problem-reductions/blob/e7bacb375f6f4c1fc2154b3af9d5fb7ffdb9d548/src/rules/circuit_sat.rs#L310-L316) |
| Longest common subsequence, minimum vertex cover | LCS builds an anchor-string model or matching tuples from symbol positions; $N$ depends on string contents. Unweighted vertex cover first turns $n$ vertices and $m$ edges into $m+1$ strings; the anchor model gives $N \le n + m(3n - 2)$. [Vertex cover to LCS](https://github.com/CodingThrust/problem-reductions/blob/e7bacb375f6f4c1fc2154b3af9d5fb7ffdb9d548/src/rules/minimumvertexcover_longestcommonsubsequence.rs) · [LCS to MIS](https://github.com/CodingThrust/problem-reductions/blob/e7bacb375f6f4c1fc2154b3af9d5fb7ffdb9d548/src/rules/longestcommonsubsequence_maximumindependentset.rs) |
| Boolean equality ILP threshold decision | Build decision ILP with the same equalities and objective threshold, then convert through arithmetic circuits to SAT. $N$ is the output literal-occurrence count, depending on constraint-term counts and coefficient bit widths. [Implementation](https://github.com/CodingThrust/problem-reductions/blob/e7bacb375f6f4c1fc2154b3af9d5fb7ffdb9d548/src/rules/decisionilp_sat.rs) |

#### Small shared-instance checks

##### Shared inputs and counting conventions

- **Matched inputs:** maximum clique, vertex cover and set packing use unit weights. Exact cover uses triples (three elements per set, so every feasible solution selects $\lvert U \rvert / 3$ sets). Other shared instances use fixed inputs at three small sizes. Upstream uses the shortest registered prefix to ordinary MIS before each grid construction; Rydkit runs every public route for the problem.
- **Decision interpretation:** Max-SAT families ask whether all clauses can be satisfied, corresponding to Rydkit's optimal satisfied weight reaching the total clause weight. Boolean equality ILP asks whether a feasible solution has objective at least $\tau$, chosen as the sum of objective coefficients in positions 1, 3, 5, and so on. Upstream constructs decision models; Rydkit expresses the threshold through the UDG of its corresponding optimization route.
- **Grid-to-UDG counts:** upstream grids are actually constructed. For at most 3,000 vertices, the UDG constructor runs and its count is checked. Above 3,000, distinct, numerically valid grid coordinates are verified and the exact vertexwise conversion is counted, avoiding enumeration of all vertex-pair edges. Logs record the counting method, upstream route, intermediate MIS size, Rydkit route and count, and shared source-input SHA-256. [Upstream UDG constructor](https://github.com/CodingThrust/problem-reductions/blob/e7bacb375f6f4c1fc2154b3af9d5fb7ffdb9d548/src/topology/unit_disk_graph.rs)

##### Small-instance results with shared objectives

Each group of three numbers corresponds to the three small input sizes. Rydkit routes are labeled by their intermediate models; complete route IDs appear under [supported problems](#supported-problems). Upstream $N$ is the intermediate ordinary-MIS count; King and triangular columns give final UDG counts.

| Source problem | Shared input size | Upstream $N$ | Rydkit counts by route | King count | Triangular-grid count |
|---|---|---:|---|---:|---:|
| Circuit SAT | Two-input AND equations 1 / 2 / 3 | 11 / 22 / 33 | SAT→QUBO 140 / 455 / 956 | 161 / 331 / 510 | 299 / 615 / 948 |
| Exact cover by triples | Elements × sets 6×6 / 9×9 / 12×12 | 6 / 9 / 12 | WMIS 50 / 95 / 140; QUBO 62 / 113 / 164 | 90 / 152 / 214 | 173 / 283 / 393 |
| Longest common subsequence | Strings × length 2×2 / 2×3 / 2×4 | 2 / 4 / 8 | WMIS 5 / 20 / 88 | 2 / 26 / 143 | 6 / 48 / 276 |
| Unit-weight maximum clique | Vertices × edges 5×5 / 7×14 / 9×27 | 5 / 7 / 9 | WMIS 28 / 44 / 60; QUBO 33 / 51 / 69 | 33 / 51 / 69 | 69 / 103 / 137 |
| NAE-SAT | Variables × clauses 3×4 / 4×5 / 5×6 | 18 / 22 / 26 | Decision MaxCut→QUBO 58 / 80 / 102; SAT→QUBO 235 / 348 / 477 | 634 / 818 / 913 | 1125 / 1469 / 1642 |
| Unit-weight set packing | Elements × sets 3×4 / 4×5 / 5×6 | 4 / 5 / 6 | WMIS 22 / 35 / 49; QUBO 28 / 43 / 58 | 35 / 61 / 86 | 75 / 124 / 162 |
| Unit-weight minimum vertex cover | Vertices × edges 5×5 / 7×7 / 9×9 | 70 / 140 / 234 | WMIS 28 / 44 / 60; QUBO 33 / 51 / 69 | 4626 / 20393 / 50886 | 8067 / 34902 / 85457 |

##### Small-instance threshold-decision results

| Source problem | Shared input size | Threshold | Upstream $N$ | Rydkit counts by route | King count | Triangular-grid count |
|---|---|---:|---:|---|---:|---:|
| Boolean equality ILP | Variables × equalities 3×1 / 4×2 / 5×3 | 4 / 4 / 9 | 107 / 212 / 464 | QUBO 15 / 28 / 45 | 10846 / 39161 / 142659 | 18668 / 66674 / 244036 |
| Max-2SAT | Variables × clauses 3×4 / 4×5 / 5×6 | 4 / 5 / 6 | 8 / 10 / 12 | QUBO 11 / 16 / 21; Signed MaxCut→QUBO 24 / 33 / 42 | 80 / 98 / 116 | 155 / 189 / 223 |
| Max-3SAT | Variables × clauses 3×3 / 4×4 / 5×5 | 6 / 7 / 9 | 9 / 12 / 15 | QUBO 58 / 102 / 158 | 162 / 266 / 377 | 298 / 485 / 671 |
| Max-SAT | Variables × clauses 3×7 / 4×9 / 5×11 | 13 / 18 / 21 | 16 / 21 / 26 | WMIS 331 / 554 / 827; QUBO 60 / 104 / 156 | 548 / 915 / 1174 | 971 / 1607 / 2040 |

The 33 shared inputs produced 54 Rydkit graphs and 66 upstream counts: 54 upstream graphs were fully constructed as UDGs; 12 vertex-cover and threshold-ILP results used vertexwise grid-conversion counts. Every upstream count was within its registered bound. Comparing each tool's smallest route count on the 21 shared-objective inputs, Rydkit was smaller on 18; CodingThrust was smaller on two circuit-SAT inputs and one LCS input:

- **Circuit SAT reverses its advantage with size:** for one equation, Rydkit (140 vertices) is smaller than King (161); for three, King (510) is smaller than Rydkit (956).
- **Vertex cover mainly differs in its logical prefix:** the upstream LCS prefix expands a nine-vertex source graph to 234 MIS vertices, yielding 50,886 King vertices; Rydkit's WMIS route yields 60. For unit-weight maximum clique, both intermediate conflict graphs have the same size, and all three King counts happen to equal Rydkit's QUBO counts.
- **NAE-SAT depends strongly on the prefix:** at the largest small size, upstream SAT produces 26 MIS vertices and 913 King vertices; Rydkit SAT→QUBO gives 477, while decision MaxCut→QUBO gives 102.
- **Threshold decisions amplify prefix overhead:** the largest small Boolean equality ILP produces 464 upstream MIS vertices through arithmetic circuits and SAT, then 142,659 King vertices; Rydkit's QUBO route gives 45.

Set cover, maximum cut, balanced graph bisection and subset sum are outside the UDG-reachable set of this pinned upstream version, so they are omitted here. Their Rydkit formulas remain in [physical vertex-count formulas](#physical-vertex-count-formulas-by-problem).

#### Unified-size comparison (S = 10, M = 100, L = 1000)

##### Fixed-input generation and counting rules

The unified-size experiments here and in the next section use generators with fixed structure and numbering, and record source-input SHA-256 values.

- **Graph and set problems:** vertices are numbered sequentially. Vertex cover uses an $n$-vertex cycle; maximum clique uses its complement; set packing uses adjacent pairs on the cycle. Exact cover by triples uses nine elements per ten candidate sets, concatenating disjoint identical blocks.
- **Strings, circuits and logic:** LCS uses two length-$n$ strings, one sequential and one with adjacent pairs swapped. Circuit SAT uses $n$ independent two-input AND equations. Other clause families are generated cyclically over $n$ variables. Equality ILP uses $n$ variables and the single equation $\sum_i x_i = n/2$.
- **Counts and timeouts:** Rydkit uses the actual intermediate model and component formulas for exact counts, checked by actual construction at S. For maximum clique at L, complement conflicts are directly equivalent to an $n$-vertex cycle, with horizontal and vertical spans each totaling $2n-3$. CodingThrust uses shortest registered prefixes, also directly generating that equivalent conflict graph for L-size maximum clique. Both grid constructions use breadth-first order starting from increasing MIS IDs and the vertexwise conversion rule above; the small-instance checks use upstream's default vertex order. Prefixes exceeding 10,000 vertices use theoretical bounds directly: equality ILP first computes the exact SAT literal count for MIS size, while vertex cover uses prefix bound $n+m(3n-2)$. Other measurements have a 40-second per-run limit; timeout entries apply $5N^2 - 4N$ and $36N^2 + 36N$ to the MIS size. Values marked $\le$ are upper bounds and **must not be used directly to rank actual vertex counts**.

##### Unified-size results

Each group of three values corresponds to **S = 10, M = 100, L = 1000**. Max-SAT thresholds equal total clause weight; equality-ILP thresholds equal $n/2$. Upstream SAT prefixes first produce decision MIS, then ordinary unweighted MIS, followed by either King grid → integer-weight UDG or triangular grid → integer-weight UDG.

| Source problem | Size unit | CodingThrust prefix (to ordinary MIS) | MIS count | Rydkit routes and counts | King count | Triangular-grid count |
|---|---|---|---:|---|---:|---:|
| Circuit SAT | AND equations | Circuit SAT → SAT | 110 / 1,100 / 11,000 | `sat_v1\|qubo\|udg` 1,400 / 14,000 / 140,000 | 1,880 / 18,800 / ≤604,956,000 | 3,430 / 34,300 / ≤4,356,396,000 |
| Exact cover by triples | candidate sets | X3C → Set packing | 10 / 100 / 1,000 | `qubo_v1\|udg` 182 / 1,820 / 18,200<br>`wmis_v1\|udg` 147 / 1,470 / 14,700 | 256 / ≤49,600 / 25,600 | 519 / ≤363,600 / 51,900 |
| Longest common subsequence | Length per string (two strings) | LCS | 10 / 100 / 1,000 | `wmis_v1\|udg` 25 / 250 / 2,500 | 10 / 100 / ≤4,996,000 | 30 / 300 / ≤36,036,000 |
| Unit-weight maximum clique | source vertices | Maximum clique | 10 / 100 / 1,000 | `qubo_v1\|udg` 78 / 888 / 8,988<br>`wmis_v1\|udg` 68 / 788 / 7,988 | 93 / 1,053 / 10,653 | 186 / 2,016 / 20,316 |
| NAE-SAT | variables | NAE-SAT → SAT | 46 / 406 / 4,006 | `decision_maxcut_v1\|qubo\|udg` 212 / 2,192 / 21,992<br>`sat_v1\|qubo\|udg` 1,392 / 94,812 / 9,048,012 | ≤10,396 / 9,895 / ≤80,224,156 | ≤77,832 / 17,857 / ≤577,873,512 |
| Unit-weight set packing | candidate sets | Set packing | 10 / 100 / 1,000 | `qubo_v1\|udg` 78 / 888 / 8,988<br>`wmis_v1\|udg` 68 / 788 / 7,988 | 93 / 1,053 / 10,653 | 186 / 2,016 / 20,316 |
| Unit-weight minimum vertex cover | source vertices | Vertex cover → LCS | 290 / ≤29,900 / ≤2,999,000 | `qubo_v1\|udg` 78 / 888 / 8,988<br>`wmis_v1\|udg` 68 / 788 / 7,988 | 120,525 / ≤4,469,930,400 / ≤44,969,993,004,000 | 203,869 / ≤32,185,436,400 / ≤323,784,143,964,000 |
| Boolean equality ILP (decision) | variables | Decision ILP → SAT | 1,167 / 25,580 / 377,971 | `qubo_v1\|udg` 190 / 19,900 / 1,999,000 | ≤6,804,777 / ≤3,271,579,680 / ≤714,308,872,321 | ≤49,070,016 / ≤23,557,031,280 / ≤5,143,048,373,232 |
| Max-2SAT (decision) | variables | 2-SAT → SAT | 22 / 202 / 2,002 | `qubo_v1\|udg` 46 / 496 / 4,996<br>`signed_maxcut_v1\|qubo\|udg` 87 / 897 / 8,997 | 245 / 2,165 / ≤20,032,012 | 454 / 4,114 / ≤144,360,216 |
| Max-3SAT (decision) | variables | 3-SAT → SAT | 30 / 300 / 3,000 | `qubo_v1\|udg` 546 / 41,766 / 4,017,966 | 831 / 9,710 / ≤44,988,000 | 1,500 / 17,430 / ≤324,108,000 |
| Max-SAT (decision) | variables | SAT | 51 / 501 / 5,001 | `qubo_v1\|udg` 548 / 41,768 / 4,017,968<br>`wmis_v1\|udg` 2,942 / 254,762 / 25,047,962 | ≤12,801 / 25,503 / ≤125,030,001 | ≤95,472 / 44,479 / ≤900,540,072 |

Of 33 unified-size inputs, upstream obtained exact counts for both grids on 19, timed out on 10, and used bounds on four because their prefixes exceeded the size limit. On L-size cycle conflict graphs for maximum clique and set packing, Rydkit WMIS has **7,988** vertices, below King (**10,653**) and triangular (**20,316**). For S/M LCS, King (**10 / 100**) is smaller than Rydkit (**25 / 250**).

#### Scope of reproduction materials

This section retains historical experimental settings and results. Adapters, generators, execution scripts and raw logs are not distributed in this repository.
The public documentation is not a complete reproduction package and does not report new measurements of the current offline-licensed binary.
Upstream versions remain pinned to the commits recorded here; these summaries alone do not reconstruct every input.

### Comparison with UnitDiskMapping.jl

Upstream is pinned to UnitDiskMapping.jl 0.5.1, commit `86cb5f0e0963d0fb8af2a269b0da160c8a7fb056`. Both tools provide geometry for general-graph WMIS and general QUBO. Rydkit's public routes generate intermediate models, then the same model is passed to both geometric backends. Factorization is a dedicated Julia route with no corresponding source problem in Rydkit's public catalog. The square-lattice nearest-neighbor QUBO API requires a specified lattice embedding; general QUBOs here use `map_qubo`. [Pinned commit](https://github.com/QuEraComputing/UnitDiskMapping.jl/tree/86cb5f0e0963d0fb8af2a269b0da160c8a7fb056)

#### Theoretical counts and matching rules

For a geometric-stage model with $B\ge2$ variables or logical vertices, define $D_{\mathrm{Julia}}(B)=8\binom{B}{2}+2(B-2)=4B^2-2B-4$. `map_qubo` builds a full crossing grid, retaining eight vertices per variable pair and two per interior turn; zero couplings still traverse crossing cells. On the same layout, `map_simple_wmis` uses seven-vertex crossings for conflict edges, giving $D_{\mathrm{Julia}}(B)-e$, where $e$ is the intermediate WMIS conflict-edge count. [Full-grid construction and state counts](https://github.com/QuEraComputing/UnitDiskMapping.jl/blob/86cb5f0e0963d0fb8af2a269b0da160c8a7fb056/src/dragondrop.jl)

For QUBO conversion, set $x_i=(1+z_i)/2$ and negate the spin quadratic coefficients to match Julia's $-J_{ij}z_i z_j$ convention. Constants are tracked separately. Apply positive scaling so the sum of absolute coefficient values is sufficiently small. Weight transformations do not change occupied coordinates. QUBO rows use intermediate models directly expressible as unconstrained objectives.

#### Full-layout counts at unified sizes

Triples are ordered **S = 10, M = 100, L = 1000**. Size units refer to source problems; $B$ is the common intermediate model size. Julia counts are exact source-code formulas; the L difference is Julia minus Rydkit. Route IDs omit the problem-name prefix. Small-size formulas were checked by construction with the pinned Julia package.

| Source problem (size unit) | Rydkit route for the shared prefix | Julia API | Model size $B$ | Rydkit count | Julia count | Extra Julia vertices at L |
|---|---|---|---:|---:|---:|---:|
| Circuit SAT (AND equations) | `sat_v1\|qubo\|udg` | `map_qubo` | 100 / 1,000 / 10,000 | 1,400 / 14,000 / 140,000 | 39,796 / 3,997,996 / 399,979,996 | 399,839,996 |
| Exact cover by triples (candidate sets) | `qubo_v1\|udg` | `map_qubo` | 10 / 100 / 1,000 | 182 / 1,820 / 18,200 | 376 / 39,796 / 3,997,996 | 3,979,796 |
| Exact cover by triples (candidate sets) | `wmis_v1\|udg` | `map_simple_wmis` | 10 / 100 / 1,000 | 147 / 1,470 / 14,700 | 341 / 39,446 / 3,994,496 | 3,979,796 |
| Longest common subsequence (length per string) | `wmis_v1\|udg` | `map_simple_wmis` | 10 / 100 / 1,000 | 25 / 250 / 2,500 | 371 / 39,746 / 3,997,496 | 3,994,996 |
| Unit-weight maximum clique (source vertices) | `qubo_v1\|udg` | `map_qubo` | 10 / 100 / 1,000 | 78 / 888 / 8,988 | 376 / 39,796 / 3,997,996 | 3,989,008 |
| Unit-weight maximum clique (source vertices) | `wmis_v1\|udg` | `map_simple_wmis` | 10 / 100 / 1,000 | 68 / 788 / 7,988 | 366 / 39,696 / 3,996,996 | 3,989,008 |
| NAE-SAT (variables) | `decision_maxcut_v1\|qubo\|udg` | `map_qubo` | 20 / 200 / 2,000 | 212 / 2,192 / 21,992 | 1,556 / 159,596 / 15,995,996 | 15,974,004 |
| NAE-SAT (variables) | `sat_v1\|qubo\|udg` | `map_qubo` | 34 / 304 / 3,004 | 1,392 / 94,812 / 9,048,012 | 4,552 / 369,052 / 36,090,052 | 27,042,040 |
| Unit-weight set packing (candidate sets) | `qubo_v1\|udg` | `map_qubo` | 10 / 100 / 1,000 | 78 / 888 / 8,988 | 376 / 39,796 / 3,997,996 | 3,989,008 |
| Unit-weight set packing (candidate sets) | `wmis_v1\|udg` | `map_simple_wmis` | 10 / 100 / 1,000 | 68 / 788 / 7,988 | 366 / 39,696 / 3,996,996 | 3,989,008 |
| Unit-weight minimum vertex cover (source vertices) | `qubo_v1\|udg` | `map_qubo` | 10 / 100 / 1,000 | 78 / 888 / 8,988 | 376 / 39,796 / 3,997,996 | 3,989,008 |
| Unit-weight minimum vertex cover (source vertices) | `wmis_v1\|udg` | `map_simple_wmis` | 10 / 100 / 1,000 | 68 / 788 / 7,988 | 366 / 39,696 / 3,996,996 | 3,989,008 |
| Boolean equality ILP (variables) | `qubo_v1\|udg` | `map_qubo` | 10 / 100 / 1,000 | 190 / 19,900 / 1,999,000 | 376 / 39,796 / 3,997,996 | 1,998,996 |
| Max-2SAT (variables) | `qubo_v1\|udg` | `map_qubo` | 10 / 100 / 1,000 | 46 / 496 / 4,996 | 376 / 39,796 / 3,997,996 | 3,993,000 |
| Max-2SAT (variables) | `signed_maxcut_v1\|qubo\|udg` | `map_qubo` | 11 / 101 / 1,001 | 87 / 897 / 8,997 | 458 / 40,598 / 4,005,998 | 3,997,001 |
| Max-3SAT (variables) | `qubo_v1\|udg` | `map_qubo` | 20 / 200 / 2,000 | 546 / 41,766 / 4,017,966 | 1,556 / 159,596 / 15,995,996 | 11,978,030 |
| Max-SAT (variables) | `qubo_v1\|udg` | `map_qubo` | 20 / 200 / 2,000 | 548 / 41,768 / 4,017,968 | 1,556 / 159,596 / 15,995,996 | 11,978,028 |
| Max-SAT (variables) | `wmis_v1\|udg` | `map_simple_wmis` | 51 / 501 / 5,001 | 2,942 / 254,762 / 25,047,962 | 10,195 / 1,001,995 / 100,019,995 | 74,972,033 |
| Balanced graph bisection (source vertices) | `maxcut_v1\|qubo\|udg`, `qubo_v1\|udg` | `map_qubo` | 10 / 100 / 1,000 | 190 / 19,900 / 1,999,000 | 376 / 39,796 / 3,997,996 | 1,998,996 |
| Subset sum (input numbers) | `qubo_v1\|udg` | `map_qubo` | 10 / 100 / 1,000 | 190 / 19,900 / 1,999,000 | 376 / 39,796 / 3,997,996 | 1,998,996 |
| Integer Ising spin glass (spins) | `qubo_v1\|udg` | `map_qubo` | 10 / 100 / 1,000 | 80 / 890 / 8,990 | 376 / 39,796 / 3,997,996 | 3,989,006 |
| Integer Ising spin glass (spins) | `signed_maxcut_v1\|qubo\|udg` | `map_qubo` | 11 / 101 / 1,001 | 147 / 7,497 / 674,997 | 458 / 40,598 / 4,005,998 | 3,331,001 |
| 0–1 Knapsack (items) | `qubo_v1\|udg`, `qubo_v2\|udg` | `map_qubo` | 14 / 107 / 1,010 | 378 / 22,791 / 2,039,190 | 752 / 45,578 / 4,078,376 | 2,039,186 |

At L, balanced graph bisection and subset sum each use 1,000 mutually interacting intermediate variables. The constructions have **1,999,000** and **3,997,996** vertices, respectively. Circuit SAT uses component layout: Rydkit has **140,000** vertices at L, while Julia's full layout has **399,979,996**.

#### Sparse measurements on cycle conflict graphs

The WMIS routes for unit-weight maximum clique, minimum vertex cover and set packing produce the same sequentially numbered cycle on these inputs. Run `map_graph(Weighted(), g; vertex_order=collect(1:n), ruleset=())`, disabling extra simplification rules, and count unique coordinates in the returned `grid_graph`. Sizes are **10 / 100 / 1000 source vertices or candidate sets**. [Sparse mapping implementation](https://github.com/QuEraComputing/UnitDiskMapping.jl/blob/86cb5f0e0963d0fb8af2a269b0da160c8a7fb056/src/mapping.jl)

| Size | Rydkit WMIS (exact) | QuEra `map_simple_wmis` (exact) | QuEra `map_graph(Weighted())` (measured) | Sparse Julia − Rydkit |
|---|---:|---:|---:|---:|
| S = 10 | 68 | 366 | 82 | 14 |
| M = 100 | 788 | 39,696 | 892 | 104 |
| L = 1000 | 7,988 | 3,996,996 | 8,992 | 1,004 |

#### Scope of Julia experiment materials

Historical internal scripts checked full-layout formulas for 2, 3 and 10 variables and collected sparse counts at all three sizes.
The script is not distributed here. This section retains the experimental settings, upstream references and results, and omits incomplete reproduction commands.
