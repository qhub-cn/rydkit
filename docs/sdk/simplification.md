# Graph simplification: workflow, scheduling and results

Figures summarize historical experiments, not new measurements of the licensed binary; [data scope and sanitization](../../assets/readme/README.md).

[Documentation](../README.md) · [Papers and citations](publications.md) · [中文](simplification.zh-CN.md)

Graph simplification uses local structure and weights to shrink a UDG through deletion, fixing, folding and weight transfer. It reduces variables and conflict constraints for subsequent solving while retaining solution-recovery records.

Rydkit simplifies maximum weight independent set (MWIS) problems on unit disk graphs (UDGs). **RydSAS** is the default scheduler; **KaMIS** is also available. They share candidate algorithms, the Python verifier and solution recovery, while choosing different execution orders and search allocations.

Reduction can simplify source constraints and rewrite QUBO expressions in equivalent form. By default, it does not conditionally minimize QUBO variables. Reduction does not use specialized optimizers to solve the source problem in advance. After geometry construction, the simplifier removes zero-weight vertices, fixes isolated vertices and applies twin merging and domination rules. Bounded exact searches can solve small components or compare branches on small kernels. These rules can reduce a small instance to an empty kernel. See [the roles of reduction and simplification](reductions.md#reduction-and-simplification-boundaries).

## Inputs and outputs

| Starting point | Call | Work performed |
|---|---|---|
| An existing UDG | `rk.simplify(graph, config=...)` | Prepare the graph, simplify it and independently replay the certificate |
| An existing reduction result | `rk.simplify(reduced, config=...)` | Preserve source and reduction context, then simplify the UDG |
| A source optimization problem | `rk.compile(problem, route=..., simplification=...)` | Reduce to a UDG, then run the same simplification workflow |

A successfully returned `CompiledProblem` contains:

- `kernel`: the remaining graph, current state identifier and vertex order for solving.
- `certificate`: the accepted transformation sequence for replay and recovery.
- `offset`: the shift between the optimal original-UDG and kernel objective values.
- `stop_reason` and `statistics`: termination details, graph sizes and execution statistics.
- Source ID mappings, numeric scales and, where applicable, source-problem reduction context.

`simplify` preprocesses the graph; `solve` uses SCIP or another solver on the remaining kernel. Some rules use bounded local exact searches to find simplification opportunities.

## Simplification workflow

![Graph simplification workflow. The scheduler verifies and commits transformations, updates the graph and reschedules. Independent replay precedes output of the kernel and certificate.](../../assets/readme/simplification-workflow-en.svg)

### 1. Prepare the graph and mappings

Validate vertices, coordinates, radius and weights, then map internal identifiers to source IDs. Numeric inputs use integers, `Fraction` values or exact decimal strings. A `reduce` result also carries its source problem, route and coordinate scale for recovery.

### 2. Schedule and search

The scheduler selects a rule using the current graph and available budget, then searches for a candidate and its proof. Defaults enable **31 candidate algorithm entries and 30 verification rules**. Multiple search entries can use the same verifier rule: heavy pairs and heavy triples both use `FORCE_HEAVY_SET`.

| Transformation | Purpose | Examples |
|---|---|---|
| Deletion | Remove redundant choices while preserving the optimum | Zero-weight vertices, domination, Unconfined |
| Fixing | Select a vertex or set and handle conflicting neighbors | Heavy vertices and heavy sets |
| Folding and weight transfer | Represent local choices with fewer vertices | Degree-one folds, triangle folds, twin merging |
| Bounded exact search | Determine reductions within a local neighborhood or component | Small-component elimination, local equivalence |

### 3. Verify and commit

**Verification runs inside the SDK.** The binary distribution exposes the compiled verification core through Python interfaces; no private server is required. The online verifier checks rule conditions, proofs and numeric relationships. Accepted transformations update vertices and weights, append certificate and recovery records, and refresh recheck markers and statistics. Each commit removes at least one vertex. Here, “online” means during simplification, not a network service.

### 4. Replay and return

After simplification, replay the certificate from the original graph to reconstruct the kernel and check the final state. Replay has its own `replay_budget`. The result is a `CompiledProblem` ready for solving, recovery and saving.

## Scheduling workflow

### KaMIS: fixed priorities and affected-vertex checks

The project's KaMIS configuration scans rules in predefined priority order and maintains roots to check for each rule. Successful transformations mark affected regions. After a batch makes progress, scheduling returns to the highest-priority rule; a round without progress or an exhausted budget ends execution.

Custom algorithm subsets retain the KaMIS priority order. Deletions and weight changes determine the next recheck scope.

### RydSAS: base rules first, then exploration

RydSAS (**Rydberg Graph Simplification via Adaptive Scheduling**) uses a two-tier schedule. It prioritizes inexpensive base rules, then allocates time to exploration tasks.

![RydSAS scheduling: base rules first, exploration selection, verified commits and statistical feedback](../../assets/readme/rydsas-flow-en.png)

**Base tier.** The default order for selected, eligible base rules is:

| Order | Algorithm entry | Main purpose |
|---:|---|---|
| 1 | `builtin.zero` | Delete zero-weight vertices |
| 2 | `builtin.heavy_vertex` | Fix a heavy vertex using a neighborhood upper bound |
| 3 | `builtin.domination` | Find weighted domination |
| 4 | `builtin.degree_one_fold` | Fold a degree-one vertex and transfer weight |
| 5 | `builtin.triangle_fold` | Fold a local triangle structure |
| 6 | `builtin.simplicial_weight_transfer` | Transfer weight from a simplicial vertex |

A base-tier segment can accept several transformations. Scan progress, waiting order and recheck markers determine subsequent execution opportunities.

**Exploration tier.** When no base task can execute, the scheduler selects an eligible task in this order:

| Entry | Meaning and selection |
|---|---|
| H3 | **Heavy Set of size 3**; bounded heavy-triple search after a sampled degree-and-weight check |
| U / WU | **Unconfined / Weighted Unconfined**; two exchange-chain deletion rules, starting from low-degree roots and trying U before WU |
| Ordinary exploration | Initial exploration and later allocations based on observed reduction, search coverage, waiting time and cost |

H3 and U/WU tasks use the shared Search → Python verification → Commit workflow. Each exploration segment accepts at most one transformation, then returns to the base tier to apply newly available inexpensive reductions.

**Feedback and allowances.** Each segment updates vertex reduction, cost and search coverage. Scores combine recent, cumulative and associated subsequent base-tier gains to allocate further exploration. Searches retain reusable root or component progress, while consumed time continues to count toward rule allowances.

## Historical experiments

### Simplification across four size groups

The benchmark included 16 problem classes, with one route per class. Each class contributed 10 graphs to each of four size groups (n1000, n3000, n5000 and n7000), for a total of 640 graphs. The project's KaMIS and RydSAS configurations use the same 31 algorithm entries, Python verifier and 60-second simplification budget per graph. RydSAS raised pooled vertex reduction from **23.50% to 30.14%** and reduced mean simplification time per graph from **54.40 to 23.86 seconds**. Total simplification time fell by **56.15%**. Vertex reduction uses pooled vertex counts and timing uses the full recorded duration of each simplification task. [Results by size](../../assets/readme/reduction/by-scale.csv) · [Statistical definitions](../../assets/readme/reduction/summary.json)

Run the example with `--scale n1000 --limit 1` to simplify one of these UDGs with your installed SDK and solve its kernel. The output CSV pairs `historical_kernel_vertices` with the current `kernel_vertices` for the same instance. [Graphs and manifest (ZIP)](../../data/RydSAS_16routes_640instances_UDG.zip) · [Example script](../../examples/run_rydkit_dataset.py) · [Instructions and data terms](../../data/README.md#english)

![KaMIS and RydSAS vertex reduction and mean simplification time across four size groups](../../assets/readme/reduction-performance-en.png)

### SCIP solving performance at n1000

The experiment used SCIP 9.2.2 and OR-Tools 9.14.6206 with one thread and a 3600-second budget per solve. See the [five-run timings](../../assets/readme/scip/five-run-stage-times.csv), [per-instance medians](../../assets/readme/scip/instances-by-problem.csv) and [statistical definitions and results](../../assets/readme/scip/display-summary.json).

For **160 paired n1000 instances**, SCIP solved each original graph and its RydSAS kernel five times per configuration. Each instance contributes the median solve time for each configuration. Solve-stage timing includes modeling, the SCIP call and candidate checks. Simplification, certificate replay, recovery and additional optimality checks are timed separately. [Solving performance in the main README](../../README.md#solving-performance)

Within **10 seconds**, the count rose from **35 to 77** instances, or **2.20 times** the original count. Within **30 seconds**, it rose from **105 to 125**.

![Cumulative SCIP completions for original graphs and RydSAS kernels](../../assets/readme/scip-n1000-cumulative-en.png)

**139 of 160 instances (86.88%)** solved faster after simplification. The **median per-instance reduction was 37.28%**, measured against each original graph's solve time. All 1,600 SCIP calls returned `OPTIMAL`. The SDK reported a final status of `optimal` in all five runs for 140 original graphs and 141 kernels.

![Distribution of per-instance SCIP solve-time reductions across 160 pairs](../../assets/readme/scip-n1000-median-reduction-en.png)

### Results and graph structure by encoding route

The table groups the same n1000 instances by route. Simplification metrics use the n1000 RydSAS records from the 640-graph experiment above. Solve metrics use the five-run experiment. Each source problem contributes one route, preferring WMIS when both WMIS and QUBO are available. [Per-graph simplification records](../../assets/readme/reduction/instances-by-problem.csv) · [Solve-stage definitions](../../assets/readme/scip/display-summary.json)

| Route | Problems / graphs | Vertex reduction | Mean simplification time per graph (s) | Solved in 10 s (original → kernel) | Median solve-time reduction | Faster instances |
|---|---:|---:|---:|---:|---:|---:|
| QUBO | 5 / 50 | 4.76% | 10.05 | 18 → 18 | 4.64% | 33/50 |
| WMIS | 10 / 100 | 51.06% | 10.10 | 8 → 49 | 69.84% | 97/100 |
| Direct Grid | 1 / 10 | 14.99% | 17.14 | 9 → 10 | 30.95% | 9/10 |
| **Overall** | **16 / 160** | **34.79%** | **10.52** | **35 → 77** | **37.28%** | **139/160** |

All three routes encode conflicts as UDG edges. One structural distinction is **whether a vertex has a substitute, and whether removing it exposes substitutes in nearby cells**. For example, suppose A and B are adjacent. If choosing B introduces only conflicts already present when choosing A, and B weighs at least as much as A, any solution containing A can use B in its place.

We reconstructed all 160 original graphs from their coordinates and connection radii. The table first counts vertices with a potential substitute based on adjacency alone, then checks the original weights. Each vertex counts once and percentages use pooled original vertex counts. To measure how far local changes propagate, we also applied the same two local operations repeatedly on each input and compared the resulting vertex reduction with full RydSAS.

| Route | Original mean degree | Potential substitute | Substitute of sufficient weight | Reduction with two local operations | Full RydSAS vertex reduction |
|---|---:|---:|---:|---:|---:|
| QUBO | 6.55 | 8.60% | 0.00% | 0.00% | **4.76%** |
| WMIS | 6.07 | 7.55% | 7.36% | 35.04% | **51.06%** |
| Direct Grid | 5.61 | 10.19% | 6.94% | 13.31% | **14.99%** |

**QUBO repeats state cells and uses weights to distinguish assignments.** States within a cell conflict, while edges between cells constrain assignments at neighboring positions. Vertex weights encode objective coefficients. All 50 graphs in this sample share one layout. Each graph has 85 vertices with a potential substitute that meets the neighborhood condition. Every such substitute weighs less than the vertex it would replace, so none qualifies for direct substitution. Full RydSAS removed the same 47 positions from every graph, 42 along the top row or rightmost column, leaving most interior states intact. Every graph shrank from 988 to 941 vertices, giving **4.76%** vertex reduction. **4.64%** is the median SCIP solve-time reduction. QUBO states and weights (implementation outside this repository)

**WMIS varies the cells with the source conflict graph and assigns common weights to auxiliary vertices.** Two conflicting source choices cannot both be selected, so the corresponding cell omits the state representing that combination. Cells can therefore differ in their states and external connections, while off-diagonal auxiliary vertices within a construction share a weight. When one state's conflicts are contained in another's, switching to the less restrictive state often preserves the weight. Of 7,817 vertices with a potential substitute, 7,617 already had one of sufficient weight on the original graph. Deletions can expose new substitutions by changing the conflicts in neighboring cells. This propagation was especially pronounced on the four SAT-family routes. The two local operations alone removed **61.25%** of the vertices across those 40 graphs. Full RydSAS removed **94.98%**, leaving 33 empty kernels. Full reduction on the other 60 WMIS graphs was **19.15%**. WMIS cells and weights (implementation outside this repository) · Conflict pairs and cell states (implementation outside this repository)

**Direct Grid has gaps determined by set membership and retains connections across the grid interior.** The Set Cover construction uses rows for sets and columns for elements. It places three-vertex cells at incidences and four-vertex cells elsewhere, trimming vertical ports according to the element’s first and last incidences. These gaps shrink some neighborhoods. Initially **6.94%** of vertices had a substitute of sufficient weight, close to **7.36%** for WMIS. The difference appeared as removals propagated: the same two operations removed **13.31%** of Grid vertices and **35.04%** of WMIS vertices. This is consistent with the row and column connections in the grid interior. Some choices near trimmed ports become redundant, while the surviving cells still coordinate choices across adjacent rows and columns. Full RydSAS removed **14.99%** of the vertices on these 10 Set Cover graphs. Coverage cells and ports (implementation outside this repository) · Grid connections and trimming (implementation outside this repository)

![Full graphs and local neighborhoods for three n1000 instances. The top row shows which vertices RydSAS removed. The bottom row compares vertex A and its potential replacement B.](../../assets/readme/simplification-neighborhood-example-en.png)

The figure uses the first n1000 instance of MAX-CUT, 3-SAT and Set Cover. The top row marks the vertices removed by full RydSAS. The bottom row shows A, B, all their neighbors and the conflict edges among them at their original relative positions. Parentheses give the original vertex weights. In all three neighborhoods, choosing B introduces only conflicts that choosing A already entails. On the left, substituting B for A would drop the weight from 41,805 to 953. In the center it preserves weight 25 and avoids the orange square. On the right B is adjacent only to A, so the substitution preserves weight 17 and avoids all three orange squares. Each lower panel tests one substitution on the original graph. The upper percentages cover all simplification steps on that graph.

For the two-operation comparison, scan the current graph in input vertex order. Delete A if an adjacent B has a closed neighborhood (itself and its neighbors) contained in A's and weighs at least as much. Otherwise, if A's neighbors are pairwise adjacent and none outweighs A, fix A and remove its closed neighborhood. Update after each operation and stop when a full pass makes no changes. Each route group covers different source problems, and the comparison describes this sample. [Per-graph neighborhood and reduction data](../../assets/readme/simplification-n1000/input-neighborhoods.csv)

The per-graph records give a layout fingerprint based on the connection radius and sorted vertex coordinates, together with the number of accepted certificate steps for each rule. A single step can remove several vertices. [Graph structure and rule counts](../../assets/readme/simplification-n1000/structure-by-instance.csv)

## Usage example

The graph below consists of a square `a—b—c—d—a` and a separate edge `e—f`. To make the transformation easy to inspect, only the heavy-vertex rule is enabled. Vertex `e` has weight 2 and `f` has weight 1, so `e` can be fixed and that component removed, leaving the square in the kernel.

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

The output is `6 -> 4` vertices, `1` accepted step and `fixed_point`: the heavy-vertex rule has completed simplification for this example. Use `rk.simplify(graph)` to enable all default algorithms.

Continue by solving the kernel and recovering the original solution:

```python
result = rk.solve(compiled.kernel)  # SCIP by default
if result.solution is None:
    raise RuntimeError(result.reason)
decoded = rk.decode(compiled, result.solution)
print("feasible:", decoded.feasible, "objective:", decoded.objective_value)
```

This prints `feasible: True objective: 4`. Recovery adds `e` to one diagonal pair of the square. Which diagonal pair is selected depends on the solver's returned optimum.

## Configure algorithms and budgets

For a single call to `simplify` or `compile`, `budget` covers candidate search and per-step verification. The final certificate replay has a separate `replay_budget`. The solver has its own budget.

This configuration enables all default algorithms and sets separate simplification and final-replay budgets:

```python
config = rk.SimplificationConfig(
    strategy=rk.RydSAS(),
    budget=rk.Budget(wall_seconds=60, cpu_seconds=60),
    replay_budget=rk.Budget(wall_seconds=10, cpu_seconds=10),
)
# Pass config as simplify(config=...) or compile(simplification=...).
```

Use `strategy=rk.KaMIS()` to switch schedulers. Simplification and replay have separate budgets, each defaulting to 60 wall-clock and 60 process CPU seconds; the example sets replay to 10 seconds. `Budget` also provides `memory_mib` and `certificate_mib`, defaulting to 1024 MiB and 64 MiB. Runtime checkpoints manage these resources.

`strategy.algorithms` selects algorithms; `SimplificationConfig.algorithms` configures their parameters. For example:

```python
local_config = rk.SimplificationConfig(
    strategy=rk.RydSAS(("builtin.heavy_vertex", "builtin.small_component_exact")),
    algorithms=(rk.AlgorithmConfig("builtin.small_component_exact", {"max_vertices": 12}),),
)
```

Query the current algorithms, internal-search flags and parameter ranges with:

```python
for algorithm in rk.list_simplification_algorithms():
    print(algorithm.id, algorithm.uses_internal_solving, algorithm.parameters)
```

`rk.RydSAS(())` retains the input graph and replays an empty certificate. The `cancelled` callback supports cooperative cancellation; the executor then replays accepted steps and returns the result.

## Stopping reasons and statistics

`compiled.stop_reason` records why this simplification run ended:

| Common value | Meaning |
|---|---|
| `empty_kernel` | The kernel is empty; recover the solution through its certificate |
| `fixed_point` | The selected algorithms completed simplification under the current configuration |
| `resource_limit` | A time, memory, certificate or rule allowance was reached |
| `cancelled` | The caller requested cancellation; previously accepted steps are retained |
| `candidate_rejected` | Online verification rejected a candidate; the result retains earlier accepted transformations |

`compiled.statistics["termination"]` provides finer details: `rule_limit` indicates an exhausted rule allowance, and `no_promising_exploration` indicates a remaining allowance below the minimum needed for further exploration.

```python
stats = compiled.statistics
print("vertices:", stats["original_vertices"], "->", stats["remaining_vertices"])
print("accepted steps:", stats["accepted_steps"])
print("termination:", stats["termination"])
print("simplification seconds:", stats["simplification_seconds"])
print("replay seconds:", stats["replay_seconds"])
```

`stats["simplification"]["algorithms"]` records algorithm calls, accepted steps, removed vertices and candidate-generation time. `simplification_seconds` includes preparation, scheduling, search and online verification; `replay_seconds` records final replay. Algorithm-level times are a breakdown of the simplification stage. Use `capture_timings()` for finer phase observations; see the [timing guide](timing.md).

## Recover and verify a solution

`rk.decode(compiled, candidate)` replays the certificate, checks the candidate state and independence, and applies recovery operations in reverse order. It restores source IDs and weight units. Inputs produced by reduction also undergo source-problem decoding and constraint checks.

In matching weight units, simplification preserves this optimal-value relationship:

```text
OPT(original UDG) = OPT(kernel) + offset
```

A feasible kernel candidate can gain additional nonnegative weight during fold recovery. `decoded.objective_value` reports the recovered objective, and `decoded.feasible` reports source-problem feasibility.

Encode external candidates using the matching kernel's `vertex_ids` and `state_id`, and use them with the corresponding `CompiledProblem`. See the [external-solution example](../../examples/external_solution.py).

## Save results and run in stages

Continue the example above with:

```python
compiled.save("compiled.json")
compiled.export_kernel("kernel.json")

loaded = rk.CompiledProblem.load("compiled.json")
result = rk.solve(loaded.kernel)
if result.solution is None:
    raise RuntimeError(result.reason)
decoded = rk.decode(loaded, result.solution)
```

`compiled.json` stores context, kernel, certificate and statistics; `kernel.json` exports the kernel for solving. Loading a `CompiledProblem` reconstructs the context and independently replays the certificate before further solving or decoding.

## Scheduling references

1. Sebastian Lamm, Christian Schulz, Darren Strash, Robert Williger, Huashuo Zhang.
   [Exactly Solving the Maximum Weight Independent Set Problem on Large Real-World Graphs](https://doi.org/10.1137/1.9781611975499.12).
   ALENEX 2019, pp. 144–158. Scheduling follows Section 4.1, *Incremental Reductions*.
   [arXiv:1810.10834](https://arxiv.org/abs/1810.10834).
2. KaMIS (Karlsruhe Maximum Independent Sets): [project repository](https://github.com/KarlsruheMIS/KaMIS);
   [kernelization scheduling reference code](https://github.com/KarlsruheMIS/KaMIS/blob/2e4b3861b8063f05e8520434b97ce59e21ca49e7/wmis/lib/mis/kernel/branch_and_reduce_algorithm.cpp), reference commit `2e4b386`.

## Further reading

The core implementation is delivered as a binary, not as source in this repository.

| Topic | Documentation |
|---|---|
| Public APIs and configuration | [SDK API](api.md) · [Policies](policies.md) |
| Inputs, verification and recovery | [Workflow](architecture.md) · [External solutions](usage.md) |
| Execution timing | [Timing](timing.md) |
| Installation and feature permissions | [Binary installation](../install.md) |
