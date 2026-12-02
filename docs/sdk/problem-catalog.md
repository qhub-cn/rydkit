# Complete problem catalog

[Problem inputs](problems.md) · [CLI](cli.md) · [Documentation](../README.md)

Generated from SDK **`0.1.0.dev0+licensed.3`**: **58 problems**, **75 routes**.

The descriptions, limits and decoding requirements below reproduce SDK metadata. For required fields, defaults and output interpretation, see the [input guide](problems.md). Some examples include explanatory text or use other formats. For CLI JSON files, copy only the JSON object. Each route lists its maturity separately. Catalog coverage does not certify a route.

| Identifier | Problem | Routes |
|---|---|---:|
| [`binary_ilp_equality`](#binary_ilp_equality) | 0-1 ILP (Integer Equalities) | 1 |
| [`chromatic_number`](#chromatic_number) | Chromatic Number | 3 |
| [`circuit_sat`](#circuit_sat) | Circuit Satisfiability | 1 |
| [`closest_vector_problem`](#closest_vector_problem) | Closest Vector Problem | 1 |
| [`cutwidth`](#cutwidth) | Cutwidth | 1 |
| [`cyclic_ordering`](#cyclic_ordering) | Cyclic Ordering | 1 |
| [`directed_feedback_vertex_set`](#directed_feedback_vertex_set) | Minimum Directed Feedback Vertex Set | 1 |
| [`directed_hamiltonian_circuit`](#directed_hamiltonian_circuit) | Directed Hamiltonian Circuit | 1 |
| [`exact_cover`](#exact_cover) | Minimum Exact Cover | 2 |
| [`exact_hitting_set`](#exact_hitting_set) | Minimum Exact Hitting Set | 2 |
| [`graph_partitioning`](#graph_partitioning) | Graph Partitioning (Balanced Bisection) | 2 |
| [`grouping_by_swapping`](#grouping_by_swapping) | Grouping by Swapping | 1 |
| [`k_center`](#k_center) | Discrete k-Center | 1 |
| [`knapsack_01`](#knapsack_01) | 0-1 Knapsack | 2 |
| [`longest_common_subsequence`](#longest_common_subsequence) | Longest Common Subsequence | 1 |
| [`max2sat`](#max2sat) | MAX-2SAT | 2 |
| [`max3lin2`](#max3lin2) | Weighted Max-3-Lin2 | 1 |
| [`max3sat`](#max3sat) | 3-SAT / MAX-3-SAT / Weighted MAX-3-SAT | 1 |
| [`max_cut`](#max_cut) | Weighted MAX-CUT | 1 |
| [`max_sat`](#max_sat) | SAT / MAX-SAT / Weighted MAX-SAT | 2 |
| [`maximum_clique`](#maximum_clique) | Maximum (Weight) Clique | 2 |
| [`maximum_likelihood_ranking`](#maximum_likelihood_ranking) | Maximum Likelihood Ranking | 1 |
| [`minimal_parity_network_encoded_inputs`](#minimal_parity_network_encoded_inputs) | Minimal Parity Network with Encoded Inputs | 1 |
| [`minimum_dominating_set`](#minimum_dominating_set) | Minimum Dominating Set | 1 |
| [`minimum_feedback_arc_set`](#minimum_feedback_arc_set) | Minimum Feedback Arc Set | 1 |
| [`minimum_multiway_cut`](#minimum_multiway_cut) | Minimum Multiway Cut | 1 |
| [`minimum_penalty_job_scheduling`](#minimum_penalty_job_scheduling) | Minimum Penalty Job Scheduling | 1 |
| [`minimum_steiner_tree`](#minimum_steiner_tree) | Minimum Steiner Tree | 1 |
| [`minimum_tardiness_sequencing`](#minimum_tardiness_sequencing) | Minimum Tardiness Sequencing (Unit Time) | 1 |
| [`minimum_vertex_clique_cover`](#minimum_vertex_clique_cover) | Minimum Vertex Clique Cover | 3 |
| [`nae_satisfiability`](#nae_satisfiability) | Not-All-Equal Satisfiability | 2 |
| [`numerical_matching_with_target_sums`](#numerical_matching_with_target_sums) | Numerical Matching with Target Sums | 1 |
| [`one_in_three_satisfiability`](#one_in_three_satisfiability) | One-in-Three Satisfiability | 1 |
| [`optimal_linear_arrangement`](#optimal_linear_arrangement) | Optimal Linear Arrangement | 1 |
| [`paint_shop`](#paint_shop) | Paint Shop | 1 |
| [`partition`](#partition) | Minimum-Difference Partition | 1 |
| [`pathwidth`](#pathwidth) | Pathwidth | 1 |
| [`precedence_constrained_scheduling`](#precedence_constrained_scheduling) | Precedence Constrained Scheduling | 1 |
| [`prize_collecting_steiner_forest`](#prize_collecting_steiner_forest) | Prize-Collecting Steiner Forest | 1 |
| [`quadratic_assignment`](#quadratic_assignment) | Rational Quadratic Assignment | 1 |
| [`quadratic_assignment_injection`](#quadratic_assignment_injection) | Integer Quadratic Assignment Injection | 1 |
| [`scheduling_with_individual_deadlines`](#scheduling_with_individual_deadlines) | Scheduling With Individual Deadlines | 1 |
| [`sequencing_to_minimize_weighted_completion_time`](#sequencing_to_minimize_weighted_completion_time) | Sequencing to Minimize Weighted Completion Time | 1 |
| [`set_cover`](#set_cover) | Minimum Set Cover | 1 |
| [`set_packing`](#set_packing) | Maximum (Weight) Set Packing | 2 |
| [`shortest_common_superstring`](#shortest_common_superstring) | Shortest Common Superstring | 1 |
| [`spin_glass`](#spin_glass) | Integer Spin Glass | 2 |
| [`stacker_crane`](#stacker_crane) | Stacker Crane | 1 |
| [`staff_scheduling`](#staff_scheduling) | Staff Scheduling | 1 |
| [`subset_sum`](#subset_sum) | Subset Sum (Exact Equality) | 1 |
| [`sum_of_squares_partition`](#sum_of_squares_partition) | Sum of Squares Partition | 1 |
| [`three_dimensional_matching`](#three_dimensional_matching) | Maximum (Weight) 3-Dimensional Matching | 2 |
| [`three_partition`](#three_partition) | 3-Partition | 2 |
| [`timetable_design`](#timetable_design) | Timetable Design | 1 |
| [`traveling_salesman`](#traveling_salesman) | Traveling Salesman | 1 |
| [`treewidth`](#treewidth) | Treewidth | 1 |
| [`undirected_hamiltonian_circuit`](#undirected_hamiltonian_circuit) | Undirected Hamiltonian Circuit | 1 |
| [`vertex_cover`](#vertex_cover) | Minimum (Weight) Vertex Cover | 2 |

<a id="binary_ilp_equality"></a>

## 0-1 ILP (Integer Equalities) (`binary_ilp_equality`)

Maximize weights*x subject to integer matrix*x=rhs.

### Input format and limits

```text
{"weights":[2,3],"matrix":[[1,1]],"rhs":[1]}
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `binary_ilp_equality/qubo_v1|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Original choice variables -> QUBO -> existing corrected QUBO/UDG stage.
- Each cell must select exactly one state consistent with diagonal bits.
- Restore isolated bits and saved constants before source evaluation.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="chromatic_number"></a>

## Chromatic Number (`chromatic_number`)

Find a proper coloring of a simple unweighted graph using the fewest colors.

### Input format and limits

```text
{"nodes":[{"id":"a"},{"id":"b"}],"edges":[["a","b"]]} (simple unweighted graph)
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `chromatic_number/qubo_v1|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Greedy palette, anchor clique, default-color elimination and hard pair exclusions.
- Each cell must select exactly one state consistent with diagonal bits.
- Restore isolated bits and saved constants before source evaluation.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.

#### `chromatic_number/udg_v1`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Compare final point counts of default-color and representative routes; build the smaller.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.

#### `chromatic_number/wmis_v1|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- One vertex per nonedge, representative-star conflicts, component-wise MWIS geometry.
- Every off-diagonal cell must be occupied.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="circuit_sat"></a>

## Circuit Satisfiability (`circuit_sat`)

Simultaneous Boolean equations over shared named variables.

### Input format and limits

```text
{"equations":[{"outputs":["z"],"expr":{"and":["a",{"not":"b"}]}}]}
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `circuit_sat/sat_v1|qubo|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Balanced Boolean normalization and exact Tseitin gate equivalences.
- Exact native constraints and objective compiled to QUBO.
- Exact geometry with saved native assignment and objective recovery.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="closest_vector_problem"></a>

## Closest Vector Problem (`closest_vector_problem`)

Minimize exact squared distance to a full-column-rank integer lattice.

### Input format and limits

```text
{"basis":[[2,0],[0,2]],"target":[1,1]} (basis is column-major signed i64 integers; n <= m and full column rank; empty basis and empty target are allowed)
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `closest_vector_problem/qubo_v1|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Exact automatic coefficient box -> truncated binary -> squared-distance QUBO.
- Exact geometry with saved native assignment and objective recovery.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="cutwidth"></a>

## Cutwidth (`cutwidth`)

Minimize the maximum edge cut across an original-vertex ordering.

### Input format and limits

```text
{"num_vertices":3,"edges":[[0,1],[1,2]]} (optional partition: nonempty original-label blocks)
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `cutwidth/qubo_v1|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Structural width models without presolving, finite support orders and gated sparse UDG.
- Structural width models without presolving, finite support orders and gated sparse UDG.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="cyclic_ordering"></a>

## Cyclic Ordering (`cyclic_ordering`)

Find a bijective rank vector satisfying every ordered cyclic triple.

### Input format and limits

```text
{"num_elements":3,"triples":[[0,1,2]]} (n >= 1; zero-based distinct elements per triple; duplicates allowed)
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `cyclic_ordering/decision_qubo_v1|qubo|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Pairwise comparisons, unit triangle penalties and cyclic-triple squares.
- Exact native constraints and objective compiled to QUBO.
- Exact geometry with saved native assignment and objective recovery.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="directed_feedback_vertex_set"></a>

## Minimum Directed Feedback Vertex Set (`directed_feedback_vertex_set`)

Delete the fewest vertices so the remaining induced directed graph is acyclic.

### Input format and limits

```text
{"nodes":[{"id":"a"},{"id":"b"}],"arcs":[["a","b"],["b","a"]]} (simple unweighted directed graph; arc order matters); self-loops are allowed and force vertex deletion
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `directed_feedback_vertex_set/udg_v1`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Certified graph blocks and counted position, order, height or integer-flow layouts.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="directed_hamiltonian_circuit"></a>

## Directed Hamiltonian Circuit (`directed_hamiltonian_circuit`)

Decide whether a loop-free directed graph has a cycle visiting every vertex once; empty and single-vertex graphs have no such cycle.

### Input format and limits

```text
{"nodes":[{"id":"a"},{"id":"b"}],"arcs":[["a","b"],["b","a"]]} (simple unweighted directed graph; arc order matters)
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `directed_hamiltonian_circuit/udg_v1`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Certified graph blocks and counted position, order, height or integer-flow layouts.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="exact_cover"></a>

## Minimum Exact Cover (`exact_cover`)

Cover every universe element exactly once with the fewest sets.

### Input format and limits

```text
{"universe": ["a", "b"], "sets": [{"id": "S1", "elements": ["a"]}, {"id": "S2", "elements": ["b"]}]} Universe is the candidate domain for exact hitting set.
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `exact_cover/qubo_v1|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Original choice variables -> QUBO -> existing corrected QUBO/UDG stage.
- Each cell must select exactly one state consistent with diagonal bits.
- Restore isolated bits and saved constants before source evaluation.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.

#### `exact_cover/wmis_v1|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Natural source objects -> WMIS -> existing upper-triangular UDG stage.
- Every off-diagonal cell must be occupied.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="exact_hitting_set"></a>

## Minimum Exact Hitting Set (`exact_hitting_set`)

Choose the fewest candidates meeting each input set exactly once.

### Input format and limits

```text
{"universe": ["a", "b"], "sets": [{"id": "S1", "elements": ["a"]}, {"id": "S2", "elements": ["b"]}]} Universe is the candidate domain for exact hitting set.
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `exact_hitting_set/qubo_v1|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Original choice variables -> QUBO -> existing corrected QUBO/UDG stage.
- Each cell must select exactly one state consistent with diagonal bits.
- Restore isolated bits and saved constants before source evaluation.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.

#### `exact_hitting_set/wmis_v1|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Natural source objects -> WMIS -> existing upper-triangular UDG stage.
- Every off-diagonal cell must be occupied.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="graph_partitioning"></a>

## Graph Partitioning (Balanced Bisection) (`graph_partitioning`)

Minimize cut edges with exactly half of the vertices on each side.

### Input format and limits

```text
{"num_vertices":4,"edges":[[0,1],[1,2],[2,3]]} (even vertex count; empty allowed)
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `graph_partitioning/qubo_v1|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Direct balance-penalty QUBO for minimum bisection.
- Exact geometry with saved native assignment and objective recovery.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.

#### `graph_partitioning/maxcut_v1|qubo|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Direct nonnegative weighted complete-graph MaxCut for minimum bisection.
- Exact native constraints and objective compiled to QUBO.
- Exact geometry with saved native assignment and objective recovery.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="grouping_by_swapping"></a>

## Grouping by Swapping (`grouping_by_swapping`)

Group equal symbols into contiguous blocks with at most K adjacent swaps.

### Input format and limits

```text
{"alphabet_size":3,"string":[0,1,2,0],"budget":2} (explicit zero-based alphabet; exactly budget instructions, with len(string)-1 no-op)
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `grouping_by_swapping/decision_qubo_v1|qubo|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Block comparisons, inversion counts and M+1 triangle penalties.
- Exact native constraints and objective compiled to QUBO.
- Exact geometry with saved native assignment and objective recovery.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="k_center"></a>

## Discrete k-Center (`k_center`)

Exact rational metrics or explicit checked-i64 graph multicenter evaluation.

### Input format and limits

```text
{"mode":"metric","distances":[[0,1],[1,0]],"k":1,"pseudometric":false}
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `k_center/qubo_v1|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Metric/native k-center encoded as a full-grid radius QUBO without presolving.
- Metric/native k-center encoded as a full-grid radius QUBO without presolving.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="knapsack_01"></a>

## 0-1 Knapsack (`knapsack_01`)

Maximize nonnegative integer profits within a nonnegative integer capacity.

### Input format and limits

```text
{"weights":[2,3,4],"profits":[3,4,5],"capacity":5} (nonnegative integers; the physical route requires strictly positive data)
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `knapsack_01/qubo_v1|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Positive knapsack with preprocessing -> capacity-square QUBO -> UDG.
- Requires strictly positive weights, profits and capacity.
- Overweight items are fixed to zero; trivial instances need no graph.
- Optimal capacity-square encodings have zero residual; energy=-profit.
- Each cell must select exactly one state consistent with diagonal bits.
- Restore isolated bits and saved constants before source evaluation.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.

#### `knapsack_01/qubo_v2|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Nonnegative knapsack: original item bits and binary slack -> logical i64 QUBO.
- Exact geometry with saved native assignment and objective recovery.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="longest_common_subsequence"></a>

## Longest Common Subsequence (`longest_common_subsequence`)

Maximize the length of a subsequence shared by all input strings.

### Input format and limits

```text
{"alphabet_size":2,"strings":[[0,1],[1,0]]} (integer symbols in 0..alphabet_size-1; empty input lists and strings allowed)
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `longest_common_subsequence/wmis_v1|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Normalized reward-anchor graph with a size-dominating match-tuple alternative.
- Exact geometry with saved native assignment and objective recovery.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="max2sat"></a>

## MAX-2SAT (`max2sat`)

Maximize satisfied clause count or nonnegative weight, with at most two literals per clause.

### Input format and limits

```text
First line: n m (nonnegative integers). Then exactly m lines: one or two signed literals.
Literals are nonzero signed variable IDs in 1..n.
Weighted JSON: {"n":2,"clauses":[[1,2],[-1]],"weights":[2,"1/2"]}. Empty clauses: JSON [] only.
Example:
3 4
1 2
-1 3
2 -3
-2 -3
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `max2sat/qubo_v1|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Unsatisfied clause penalties -> QUBO -> corrected QUBO/UDG stage; zero auxiliary QUBO variables.
- Each cell must select exactly one state consistent with diagonal bits.
- Restore isolated bits and saved constants before source evaluation.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.

#### `max2sat/signed_maxcut_v1|qubo|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Raw unweighted two-occurrence clauses with a reference vertex; 2*S=C0+cut.
- Exact native constraints and objective compiled to QUBO.
- Exact geometry with saved native assignment and objective recovery.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="max3lin2"></a>

## Weighted Max-3-Lin2 (`max3lin2`)

Maximize satisfied integer weight of at-most-three GF(2) equations.

### Input format and limits

```text
{"num_variables":3,"equations":[{"variables":[1,2,3],"rhs":1,"weight":2}]} (one-based IDs; optional statistics and residual_pairs certify the structure)
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `max3lin2/qubo_v1|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Certified statistic readout and shared residual pairs -> integer QUBO -> complete UDG.
- Each cell must select exactly one state consistent with diagonal bits.
- Restore isolated bits and saved constants before source evaluation.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="max3sat"></a>

## 3-SAT / MAX-3-SAT / Weighted MAX-3-SAT (`max3sat`)

SAT / weighted Max-3-SAT with at most three occurrences per clause.

### Input format and limits

```text
{"number_of_variables": 2, "clauses": [[1, 1, -2]], "weights": [1]}
Signed integer literals; Boolean true/false are constant literals. Nonnegative rational weights default to 1 (strings such as 1/3 are exact). mode=max (default) maximizes weight; mode=sat makes every clause hard with weight 1. At most 3 occurrences per clause.
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `max3sat/qubo_v1|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Shared CNF normalization and private logarithmic clause readout -> QUBO -> UDG.
- Each cell must select exactly one state consistent with diagonal bits.
- Restore isolated bits and saved constants before source evaluation.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="max_cut"></a>

## Weighted MAX-CUT (`max_cut`)

Maximize crossing edge weight; signed finite edge weights supported.

### Input format and limits

```text
{"nodes":["a","b"],"edges":[{"u":"a","v":"b","weight":3}]}
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `max_cut/udg_v1`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Certified graph blocks and counted position, order, height or integer-flow layouts.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="max_sat"></a>

## SAT / MAX-SAT / Weighted MAX-SAT (`max_sat`)

Maximize satisfied clause weight and report whether all CNF clauses are satisfied.

### Input format and limits

```text
{"number_of_variables": 2, "clauses": [[1, -2], [2]], "weights": [1, 1]}
Signed integer literals; Boolean true/false are constant literals. Nonnegative rational weights default to 1 (strings such as 1/3 are exact). mode=max (default) maximizes weight; mode=sat makes every clause hard with weight 1.
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `max_sat/qubo_v1|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Shared CNF normalization and private logarithmic clause readout -> QUBO -> UDG.
- Each cell must select exactly one state consistent with diagonal bits.
- Restore isolated bits and saved constants before source evaluation.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.

#### `max_sat/wmis_v1|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Natural source objects -> WMIS -> existing upper-triangular UDG stage.
- Every off-diagonal cell must be occupied.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="maximum_clique"></a>

## Maximum (Weight) Clique (`maximum_clique`)

Maximum total vertex weight in a clique; empty clique allowed.

### Input format and limits

```text
{"nodes":[{"id":"a","weight":1},{"id":"b","weight":2}],"edges":[["a","b"]]} (weight defaults to 1)
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `maximum_clique/qubo_v1|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Original choice variables -> QUBO -> existing corrected QUBO/UDG stage.
- Each cell must select exactly one state consistent with diagonal bits.
- Restore isolated bits and saved constants before source evaluation.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.

#### `maximum_clique/wmis_v1|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Natural source objects -> WMIS -> existing upper-triangular UDG stage.
- Every off-diagonal cell must be occupied.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="maximum_likelihood_ranking"></a>

## Maximum Likelihood Ranking (`maximum_likelihood_ranking`)

Minimize later-to-earlier signed disagreement cost under constant pair sums.

### Input format and limits

```text
{"matrix":[[0,1,2],[3,0,1],[2,3,0]]} (square signed i64 matrix; zero diagonal; all M[i][j]+M[j][i] equal; n=0,1 allowed)
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `maximum_likelihood_ranking/qubo_v1|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Signed pair costs and strict integer-range tournament penalties.
- Exact geometry with saved native assignment and objective recovery.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="minimal_parity_network_encoded_inputs"></a>

## Minimal Parity Network with Encoded Inputs (`minimal_parity_network_encoded_inputs`)

Minimize actual CNOT gates until all target row vectors have been visited.

### Input format and limits

```text
{"num_bits":2,"num_lines":2,"encoding":[[1,0],[0,1]],"targets":[[1,1]]}
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `minimal_parity_network_encoded_inputs/qubo_v1|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Encoded CNOT target visitation with a certified horizon and complete rational UDG grid.
- Encoded CNOT target visitation with a certified horizon and complete rational UDG grid.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="minimum_dominating_set"></a>

## Minimum Dominating Set (`minimum_dominating_set`)

Select the fewest vertices meeting every closed neighborhood.

### Input format and limits

```text
{"nodes":[{"id":"a","weight":1},{"id":"b","weight":2}],"edges":[["a","b"]]} (weight defaults to 1)
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `minimum_dominating_set/udg_v1`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Certified modules with mixed self-coverage -> full direct K3/K4 grid.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="minimum_feedback_arc_set"></a>

## Minimum Feedback Arc Set (`minimum_feedback_arc_set`)

Delete the fewest directed arcs so the remaining graph is acyclic.

### Input format and limits

```text
{"nodes":[{"id":"a"},{"id":"b"}],"arcs":[["a","b"],["b","a"]]} (simple unweighted directed graph; arc order matters); self-loops are allowed and must be deleted
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `minimum_feedback_arc_set/udg_v1`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Certified graph blocks and counted position, order, height or integer-flow layouts.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="minimum_multiway_cut"></a>

## Minimum Multiway Cut (`minimum_multiway_cut`)

Delete signed-weight edges to separate each pair of ordered terminals.

### Input format and limits

```text
{"num_vertices":3,"edges":[[0,1],[1,2]],"weights":[-2,3],"terminals":[0,2]} (simple graph; signed i64 weights; distinct terminals)
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `minimum_multiway_cut/qubo_v1|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Terminal labels and explicit edge deletions, with optional signed-cut preprocessing.
- Exact geometry with saved native assignment and objective recovery.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="minimum_penalty_job_scheduling"></a>

## Minimum Penalty Job Scheduling (`minimum_penalty_job_scheduling`)

Minimize the total penalty of late jobs on one machine without release times.

### Input format and limits

```text
{"processing_times":[2,1],"deadlines":[2,2],"penalties":[3,4]} (equal-length arrays; positive integer times/deadlines; nonnegative integer penalties)
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `minimum_penalty_job_scheduling/qubo_v1|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- EDD deadline squares with independent binary slack and hard pair deletion.
- EDD deadline squares with independent binary slack and hard pair deletion.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="minimum_steiner_tree"></a>

## Minimum Steiner Tree (`minimum_steiner_tree`)

Minimum nonnegative integer edge weight of a tree covering all terminals.

### Input format and limits

```text
{"nodes":[{"id":"a"},{"id":"b"}],"edges":[{"u":"a","v":"b","weight":2}],"terminals":["a","b"]} (simple undirected graph; nonnegative integer edge weights)
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `minimum_steiner_tree/udg_v1`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Certified graph blocks and counted position, order, height or integer-flow layouts.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="minimum_tardiness_sequencing"></a>

## Minimum Tardiness Sequencing (Unit Time) (`minimum_tardiness_sequencing`)

Minimize unweighted tardy task count under strict precedences and unit processing times.

### Input format and limits

```text
{"deadlines":[1,2,3],"precedences":[[0,1]]} (signed i64 deadlines; unit task times)
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `minimum_tardiness_sequencing/qubo_v1|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Unit processing times, row/column assignment and strict precedence penalties.
- Exact geometry with saved native assignment and objective recovery.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="minimum_vertex_clique_cover"></a>

## Minimum Vertex Clique Cover (`minimum_vertex_clique_cover`)

Partition all vertices of a simple unweighted graph into the fewest cliques.

### Input format and limits

```text
{"nodes":[{"id":"a"},{"id":"b"}],"edges":[["a","b"]]} (simple unweighted graph)
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `minimum_vertex_clique_cover/qubo_v1|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Greedy palette, anchor clique, default-color elimination and hard pair exclusions.
- Each cell must select exactly one state consistent with diagonal bits.
- Restore isolated bits and saved constants before source evaluation.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.

#### `minimum_vertex_clique_cover/udg_v1`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Compare final point counts of default-color and representative routes; build the smaller.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.

#### `minimum_vertex_clique_cover/wmis_v1|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Representative stars in the complement, decoded as original vertex clique groups.
- Every off-diagonal cell must be occupied.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="nae_satisfiability"></a>

## Not-All-Equal Satisfiability (`nae_satisfiability`)

Each literal list must contain both a true and a false occurrence.

### Input format and limits

```text
{"num_variables":3,"clauses":[[1,2,-3],[-1,2]]} (signed one-based literals)
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `nae_satisfiability/sat_v1|qubo|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Each NAE list becomes the original and negated CNF clause.
- Exact native constraints and objective compiled to QUBO.
- Exact geometry with saved native assignment and objective recovery.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.

#### `nae_satisfiability/decision_maxcut_v1|qubo|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Private NAE chains and positive literal edges with a cut certificate.
- Exact native constraints and objective compiled to QUBO.
- Exact geometry with saved native assignment and objective recovery.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="numerical_matching_with_target_sums"></a>

## Numerical Matching with Target Sums (`numerical_matching_with_target_sums`)

Match indexed integer lists so pair sums equal a target multiset.

### Input format and limits

```text
{"sizes_x":[1,4,7],"sizes_y":[2,5,3],"targets":[3,7,12]}
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `numerical_matching_with_target_sums/ilp_v1|qubo|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Compatible X/Y/target index triples with three families of equality rows.
- Exact native constraints and objective compiled to QUBO.
- Exact geometry with saved native assignment and objective recovery.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="one_in_three_satisfiability"></a>

## One-in-Three Satisfiability (`one_in_three_satisfiability`)

Exactly one true literal occurrence in every three-occurrence clause.

### Input format and limits

```text
{"number_of_variables":3,"clauses":[[1,2,3],[-1,-2,3]]}
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `one_in_three_satisfiability/ilp_v1|qubo|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Original Boolean variables with one occurrence-count equality per clause.
- Exact native constraints and objective compiled to QUBO.
- Exact geometry with saved native assignment and objective recovery.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="optimal_linear_arrangement"></a>

## Optimal Linear Arrangement (`optimal_linear_arrangement`)

Minimize the sum of edge rank distances in a simple undirected graph.

### Input format and limits

```text
{"num_vertices":3,"edges":[[0,1],[1,2]]} (simple graph; n=0 allowed)
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `optimal_linear_arrangement/qubo_v1|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Edge-between-vertex XOR costs and tournament penalties.
- Exact geometry with saved native assignment and objective recovery.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="paint_shop"></a>

## Paint Shop (`paint_shop`)

Minimize color switches with opposite colors for each label's two occurrences.

### Input format and limits

```text
{"sequence":["A","B","A","B"]} (each string/integer label exactly twice)
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `paint_shop/qubo_v1|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- First-occurrence colors; adjacency parity determines signed QUBO terms.
- Exact geometry with saved native assignment and objective recovery.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="partition"></a>

## Minimum-Difference Partition (`partition`)

Partition indexed integers to minimize the absolute sum difference.

### Input format and limits

```text
{"values":[2,3]}
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `partition/qubo_v1|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Original choice variables -> QUBO -> existing corrected QUBO/UDG stage.
- Each cell must select exactly one state consistent with diagonal bits.
- Restore isolated bits and saved constants before source evaluation.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="pathwidth"></a>

## Pathwidth (`pathwidth`)

Minimize path-decomposition width while preserving arbitrary original labels.

### Input format and limits

```text
{"vertices":["甲",-2],"edges":[["甲",-2]]} (optional partition: nonempty original-label blocks)
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `pathwidth/qubo_v1|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Structural width models without presolving, finite support orders and gated sparse UDG.
- Structural width models without presolving, finite support orders and gated sparse UDG.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="precedence_constrained_scheduling"></a>

## Precedence Constrained Scheduling (`precedence_constrained_scheduling`)

Decide unit-task feasibility on identical processors by a common deadline.

### Input format and limits

```text
{"num_tasks":3,"num_processors":2,"deadline":2,"precedences":[[0,2]]}
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `precedence_constrained_scheduling/decision_qubo_v1|qubo|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Bounded task windows, binary capacity slack and precedence conflicts.
- Exact native constraints and objective compiled to QUBO.
- Exact geometry with saved native assignment and objective recovery.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="prize_collecting_steiner_forest"></a>

## Prize-Collecting Steiner Forest (`prize_collecting_steiner_forest`)

Minimize omitted prizes, selected edge costs and a per-component penalty.

### Input format and limits

```text
{"num_vertices":2,"edges":[[0,1]],"vertex_prizes":[3,2],"edge_costs":[1],"beta":1,"omega":1} (nonnegative i64 parameters)
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `prize_collecting_steiner_forest/steiner_tree_v1|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Artificial root and prize terminals with nonnegative integer Steiner costs.
- Exact geometry with saved native assignment and objective recovery.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="quadratic_assignment"></a>

## Rational Quadratic Assignment (`quadratic_assignment`)

Signed rational permutation QAP, including ordered diagonal products and linear costs.

### Input format and limits

```text
{"a":[[0,1],[2,0]],"b":[[1,2],[3,4]],"c":[[0,0],[0,0]]}
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `quadratic_assignment/udg_v1`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Rational QAP completion with deleted hard states and exact full-grid weights.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="quadratic_assignment_injection"></a>

## Integer Quadratic Assignment Injection (`quadratic_assignment_injection`)

Signed rectangular injection QAP, excluding facility diagonals and retaining ordered pairs.

### Input format and limits

```text
{"a":[[0,1],[2,0]],"d":[[0,1,2],[3,0,4],[5,6,0]]}
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `quadratic_assignment_injection/qubo_v1|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Ordered signed rectangular QAP with exact row and at-most-one column penalties.
- Exact geometry with saved native assignment and objective recovery.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="scheduling_with_individual_deadlines"></a>

## Scheduling With Individual Deadlines (`scheduling_with_individual_deadlines`)

Decide unit-task feasibility under individual deadlines and strict precedences.

### Input format and limits

```text
{"num_tasks":3,"num_processors":2,"deadlines":[1,1,2],"precedences":[[0,2]]}
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `scheduling_with_individual_deadlines/decision_qubo_v1|qubo|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Bounded task windows, binary capacity slack and precedence conflicts.
- Exact native constraints and objective compiled to QUBO.
- Exact geometry with saved native assignment and objective recovery.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="sequencing_to_minimize_weighted_completion_time"></a>

## Sequencing to Minimize Weighted Completion Time (`sequencing_to_minimize_weighted_completion_time`)

Minimize weighted completion times under strict precedences, with signed integer extension.

### Input format and limits

```text
{"processing_times":[2,1,3],"weights":[3,5,1],"precedences":[[0,2]]} (signed i64 arrays)
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `sequencing_to_minimize_weighted_completion_time/qubo_v1|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Checked weighted prefix costs with tournament and precedence penalties.
- Exact geometry with saved native assignment and objective recovery.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="set_cover"></a>

## Minimum Set Cover (`set_cover`)

Choose the fewest sets whose union covers every universe element.

### Input format and limits

```text
JSON object with universe (unique string IDs) and sets (id/elements objects).
Example:
{"universe":["u1","u2"],"sets":[{"id":"S1","elements":["u1","u2"]},{"id":"S2","elements":["u2"]}]}
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

```text
Direct set cover uses rational coordinates with denominator 11; coordinate_scale must be divisible by 11.
```

#### `set_cover/udg_v1`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Direct K3/K4 coverage grid with first/last incidence states and boundaries removed.
- Select one surviving state per cell; deleted boundary points are virtual.
- Decoded sets must cover the source universe and match the target weight.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="set_packing"></a>

## Maximum (Weight) Set Packing (`set_packing`)

Choose pairwise disjoint sets of maximum total gain.

### Input format and limits

```text
{"universe": ["a", "b"], "sets": [{"id": "S1", "elements": ["a"], "weight": 2}, {"id": "S2", "elements": ["b"]}]} Universe is the candidate domain for exact hitting set.
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `set_packing/qubo_v1|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Original choice variables -> QUBO -> existing corrected QUBO/UDG stage.
- Each cell must select exactly one state consistent with diagonal bits.
- Restore isolated bits and saved constants before source evaluation.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.

#### `set_packing/wmis_v1|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Natural source objects -> WMIS -> existing upper-triangular UDG stage.
- Every off-diagonal cell must be occupied.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="shortest_common_superstring"></a>

## Shortest Common Superstring (`shortest_common_superstring`)

Minimize a word containing every input as a contiguous substring.

### Input format and limits

```text
{"alphabet_size":2,"strings":[[0,1],[1,0]]} (at least one string; unsigned symbols; witness padded to total input length)
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `shortest_common_superstring/qubo_v1|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Filtered-string overlap paths with row and column assignment penalties.
- Exact geometry with saved native assignment and objective recovery.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="spin_glass"></a>

## Integer Spin Glass (`spin_glass`)

Minimize sum J*s_i*s_j + sum h*s_i on a simple interaction graph.

### Input format and limits

```text
{"num_vertices":2,"edges":[[0,1]],"couplings":[1],"fields":[0,0]}
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `spin_glass/qubo_v1|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Positive-sign integer Ising energy with the affine spin map s=2x-1.
- Exact geometry with saved native assignment and objective recovery.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.

#### `spin_glass/signed_maxcut_v1|qubo|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Signed couplings and optional field reference vertex; H=sum(J)+sum(h)-2*cut.
- Exact native constraints and objective compiled to QUBO.
- Exact geometry with saved native assignment and objective recovery.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="stacker_crane"></a>

## Stacker Crane (`stacker_crane`)

Minimize a closed route covering numbered required arcs using mixed-graph connectors.

### Input format and limits

```text
{"num_vertices":2,"arcs":[[0,1]],"edges":[[0,1]],"arc_lengths":[2],"edge_lengths":[3]} (nonnegative i64 lengths; duplicates allowed)
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `stacker_crane/qubo_v1|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Cyclic arc orders with shortest connectors and unavailable-transition penalties.
- Exact geometry with saved native assignment and objective recovery.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="staff_scheduling"></a>

## Staff Scheduling (`staff_scheduling`)

Decide whether shift-template multiplicities meet demands within a worker budget.

### Input format and limits

```text
{"k":1,"schedules":[[1,0],[0,1]],"requirements":[1,1],"num_workers":2}
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `staff_scheduling/decision_qubo_v1|qubo|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Exact bounded counts, unused budget and coverage residual squares.
- Exact native constraints and objective compiled to QUBO.
- Exact geometry with saved native assignment and objective recovery.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="subset_sum"></a>

## Subset Sum (Exact Equality) (`subset_sum`)

Select indexed integers whose sum equals the target.

### Input format and limits

```text
{"values":[2,3],"target":3}
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `subset_sum/qubo_v1|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Original choice variables -> QUBO -> existing corrected QUBO/UDG stage.
- Each cell must select exactly one state consistent with diagonal bits.
- Restore isolated bits and saved constants before source evaluation.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="sum_of_squares_partition"></a>

## Sum of Squares Partition (`sum_of_squares_partition`)

Minimize squared group totals with labeled, possibly empty groups.

### Input format and limits

```text
{"sizes":[1,2,3],"num_groups":2} (positive i64 sizes; 1 <= k <= n; empty groups allowed)
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `sum_of_squares_partition/qubo_v1|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Squared group totals with row-only one-hot penalties.
- Exact geometry with saved native assignment and objective recovery.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="three_dimensional_matching"></a>

## Maximum (Weight) 3-Dimensional Matching (`three_dimensional_matching`)

Choose triples sharing no coordinate in the same dimension.

### Input format and limits

```text
{"X":["a"],"Y":["b"],"Z":["c"],"triples":[{"id":"t1","coordinates":["a","b","c"],"weight":1}]}
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `three_dimensional_matching/qubo_v1|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Original choice variables -> QUBO -> existing corrected QUBO/UDG stage.
- Each cell must select exactly one state consistent with diagonal bits.
- Restore isolated bits and saved constants before source evaluation.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.

#### `three_dimensional_matching/wmis_v1|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Natural source objects -> WMIS -> existing upper-triangular UDG stage.
- Every off-diagonal cell must be occupied.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="three_partition"></a>

## 3-Partition (`three_partition`)

Partition indexed bounded positive sizes into triples summing to B.

### Input format and limits

```text
{"sizes":[4,5,6,4,6,5],"bound":15}
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `three_partition/ilp_v1|qubo|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Eligible original-index triples with one exact-cover equality per item.
- Exact native constraints and objective compiled to QUBO.
- Exact geometry with saved native assignment and objective recovery.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.

#### `three_partition/decision_qubo_v1|qubo|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Exact bounded value-triple multiplicities with unit inventory-square penalties.
- Exact native constraints and objective compiled to QUBO.
- Exact geometry with saved native assignment and objective recovery.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="timetable_design"></a>

## Timetable Design (`timetable_design`)

Decide exact workloads with worker/task availability and slot exclusivity.

### Input format and limits

```text
{"num_periods":1,"num_craftsmen":1,"num_tasks":1,"craftsman_avail":[[1]],"task_avail":[[1]],"requirements":[[1]]}
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `timetable_design/decision_qubo_v1|qubo|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Exact workload rows and same-slot resource conflicts.
- Exact native constraints and objective compiled to QUBO.
- Exact geometry with saved native assignment and objective recovery.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="traveling_salesman"></a>

## Traveling Salesman (`traveling_salesman`)

Minimum integer-weight spanning simple cycle, retaining original edge indices.

### Input format and limits

```text
{"num_vertices":3,"edges":[[0,1],[1,2],[2,0]],"weights":[-1,2,3]}
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `traveling_salesman/qubo_v1|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Original-edge signed TSP to a logical position QUBO with a strict feasibility gate.
- Exact geometry with saved native assignment and objective recovery.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="treewidth"></a>

## Treewidth (`treewidth`)

Minimize maximum tree-decomposition bag size minus one; empty width is -1.

### Input format and limits

```text
{"num_vertices":3,"edges":[[0,1],[1,2]]} (optional partition: nonempty original-label blocks)
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `treewidth/qubo_v1|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Structural width models without presolving, finite support orders and gated sparse UDG.
- Structural width models without presolving, finite support orders and gated sparse UDG.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="undirected_hamiltonian_circuit"></a>

## Undirected Hamiltonian Circuit (`undirected_hamiltonian_circuit`)

Decide whether a simple unweighted graph has a cycle visiting every vertex once; graphs with fewer than three vertices have no such simple cycle.

### Input format and limits

```text
{"nodes":[{"id":"a"},{"id":"b"},{"id":"c"}],"edges":[["a","b"],["b","c"],["c","a"]]} (simple unweighted graph)
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `undirected_hamiltonian_circuit/udg_v1`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Certified graph blocks and counted position, order, height or integer-flow layouts.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.


<a id="vertex_cover"></a>

## Minimum (Weight) Vertex Cover (`vertex_cover`)

Minimum positive vertex cost covering every edge.

### Input format and limits

```text
{"nodes":[{"id":"a","weight":1},{"id":"b","weight":2}],"edges":[["a","b"]]} (weight defaults to 1)
```

```text
V3: <=16384 vertices, <=2000000 edges, <=64 MiB graph input.
```

```text
V3: exact five-decimal geometry and nonnegative weights, magnitude <=1e9.
```

#### `vertex_cover/qubo_v1|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Original choice variables -> QUBO -> existing corrected QUBO/UDG stage.
- Each cell must select exactly one state consistent with diagonal bits.
- Restore isolated bits and saved constants before source evaluation.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.

#### `vertex_cover/wmis_v1|udg`

Status: `experimental`

Parameters:

- coordinate_scale: positive integer, default 1

Decode requirements:

- Natural source objects -> WMIS -> existing upper-triangular UDG stage.
- Every off-diagonal cell must be occupied.
- A feasible UDG independent set alone does not guarantee source feasibility.
- The selected route's decode hook and source-solution validator must accept.
