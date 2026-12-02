# Problem inputs

[Documentation](../README.md) · [CLI](cli.md) · [Reductions](reductions.md) · [Catalog of 58 problems and 75 routes](problem-catalog.md)

This guide explains the JSON for compile --input source.json and the source solutions recovered by decode in **`0.1.0b1+licensed.4`**. It covers 22 common problem types, including TSP, knapsack and all seven scheduling types. The [complete catalog](problem-catalog.md) gives SDK formats, limits, route status and decoding requirements for the others.

## Input conventions

Supply only source data in the input file. Select the type with --problem or rk.Problem(kind, data), without a problem, data or `schema_version` envelope. Save one JSON example below as source.json, list its routes, then [compile, solve and decode](cli.md). For example, use `--problem traveling_salesman --route 'traveling_salesman/qubo_v1|udg'`.

You can check the input model in Python before authorization. Parsing does not check that the route can construct its graph.

```python
import json
from pathlib import Path
import rydkit as rk

problem = rk.Problem("traveling_salesman", json.loads(Path("source.json").read_text()))
for route in rk.list_routes(problem.kind):
    print(route.id, route.input_limits)
```

- **Required fields** have no default. Supply [] even for an empty required edge or precedence list. Several models reject unknown fields.
- **Indexing** varies. Numbered graphs and tasks generally start at 0, SAT variables at 1. Named graphs and sets use string IDs. Knapsack items are stored at zero-based array positions but recovered as x1, x2, etc.
- **Numbers** in integer fields must be JSON integers. For rational fields use integers or exact strings such as "1/3" and "0.25". i64 spans −2^63 through 2^63−1.
- **Routes** impose additional limits on UDG size, precision and weight. Inspect the catalog or `python -m rydkit routes PROBLEM`. Use [preflight](preflight.md) before larger supported constructions.
- **Outputs** below describe decoded.solution in Python. CLI JSON tags objects with type/fields, tuples with type/items and mappings with type/entries. TSP’s bit vector is at solution.fields.edge_selection.items. Check `has_solution` in the solve report, then decoded.feasible is True and decoded.objective_value. Decision problems may have a null objective. Check optimality separately. See the [API](api.md).

Examples use small feasible inputs with few fields. Equivalent optima can yield different selections.

## Find a model

[Traveling salesman](#traveling-salesman) · [Knapsack](#knapsack) · [Named graphs](#graph-selection) · [Set families](#set-family) · [Integer selection](#integer-selection) · [Equality ILP](#binary-ilp) · [SAT](#sat) · [Bisection](#graph-partitioning) · [Single-machine scheduling](#single-machine) · [Parallel scheduling](#parallel-scheduling) · [Staff scheduling](#staff-scheduling) · [Timetables](#timetable-design) · [Other problems](problem-catalog.md)

<a id="traveling-salesman"></a>

## Traveling salesman `traveling_salesman`

Find a minimum-weight simple undirected cycle spanning every vertex. Supply an edge list. Convert a distance matrix to edges first.

| Field | Type and default | Constraints |
|---|---|---|
| num_vertices | Integer, required | Nonnegative. Vertices are 0..n−1. A cycle needs at least three. |
| edges | Array of integer pairs, required | Simple undirected graph, in-range endpoints, no loops or duplicate edges including reversed pairs. |
| weights | Integer array, required | One signed weight per input edge in order. Zero is allowed. |

Example input

```json
{"num_vertices":3,"edges":[[0,1],[1,2],[2,0]],"weights":[-1,2,3]}
```

`edge_selection` is a bit vector in **input edge order**. Here (1,1,1) selects all three edges at cost 4. The selected edges must form one connected cycle with degree two at every vertex. Disconnected subtours are infeasible. [Route limits](problem-catalog.md#traveling_salesman)

<a id="knapsack"></a>

## 0–1 knapsack `knapsack_01`

| Field | Type and default | Constraints |
|---|---|---|
| weights | Integer array, required | One weight per item, same length as profits. |
| profits | Integer array, required | One profit per item. |
| capacity | Integer, required | Maximum total weight. |

The source accepts nonnegative integers. **Both current UDG routes require strictly positive weights, profits and capacity.** IDs are generated in input order as x1, x2, ….

```json
{"weights":[2,3],"profits":[3,4],"capacity":3}
```

`selected_objects` contains the item IDs. Here ("x2",) selects item two, weight 3, maximum profit 4. The objective sums profits. Both `knapsack_01/qubo_v1|udg` and `knapsack_01/qubo_v2|udg` take this input. [Route limits](problem-catalog.md#knapsack_01)

<a id="graph-selection"></a>

## Named graphs `maximum_clique` and `vertex_cover`

| Field | Type and default | Constraints |
|---|---|---|
| nodes | Object array, required | Each entry has id and optional weight. |
| nodes[].id | String, required | Unique, nonempty, no surrounding whitespace. |
| nodes[].weight | Rational, default 1 | Clique accepts signed weights. Vertex cover requires positive weights. |
| edges | Array of string pairs, required | Declared IDs, undirected, no loops or duplicates. |

The following input works for both problems.

```json
{"nodes":[{"id":"a"},{"id":"b"}],"edges":[["a","b"]]}
```

`selected_objects` contains original vertex IDs. Every chosen pair in a clique must be adjacent. The empty clique is allowed. Here ("a","b") scores 2. A vertex cover selects at least one endpoint of every edge. Either ("a",) or ("b",) attains the minimum 1. Both objectives sum selected vertex weights. [Clique](problem-catalog.md#maximum_clique) · [Vertex cover](problem-catalog.md#vertex_cover)

<a id="set-family"></a>

## Set families

These fields cover set_cover, set_packing, exact_cover and exact_hitting_set.

| Field | Type and default | Constraints |
|---|---|---|
| universe | String array, required | Unique nonempty element IDs, no surrounding whitespace. |
| sets | Object array, required | One entry per candidate set. |
| sets[].id | String, required | Unique nonempty set ID, no surrounding whitespace. |
| sets[].elements | String array, required | Elements belong to universe. Duplicates are removed. |
| sets[].weight | Rational, default 1 | Only set_packing accepts the field, including signed values. |

Example for all four problems

```json
{"universe":["a","b"],"sets":[{"id":"S1","elements":["a"]},{"id":"S2","elements":["b"]}]}
```

| Problem | Feasibility and objective | Recovered selection here |
|---|---|---|
| [set_cover](problem-catalog.md#set_cover) | Cover all elements with the fewest sets. Input containing an uncoverable element is rejected. | selected_sets contains set IDs ("S1","S2"), objective 2. |
| [set_packing](problem-catalog.md#set_packing) | Choose disjoint sets of maximum total weight. | selected_objects contains set IDs ("S1","S2"), objective 2. |
| [exact_cover](problem-catalog.md#exact_cover) | Cover each element once with the fewest sets. | selected_objects contains set IDs ("S1","S2"), objective 2. |
| [exact_hitting_set](problem-catalog.md#exact_hitting_set) | Choose the fewest universe elements hitting each set exactly once. | selected_objects contains **element IDs** ("a","b"), objective 2. |

<a id="integer-selection"></a>

## Integer selection with `subset_sum` and `partition`

| Field | Type and default | Constraints |
|---|---|---|
| values | Integer array, required | Signed values including zero. Equal values in different positions remain distinct items. |
| target | Integer, required for subset_sum | Exact target sum. Partition rejects this field. |

Subset sum example

```json
{"values":[2,3],"target":3}
```

selected_objects numbers positions as x1, x2, etc. Here ("x2",) sums to target exactly. Feasibility requires equality. A feasible result has objective 0 regardless of the selected sum.

Partition example

```json
{"values":[2,3]}
```

selected_objects describes one side, all other items the opposite side. Minimize the absolute difference in sums, here 1. [Subset sum](problem-catalog.md#subset_sum) · [Partition](problem-catalog.md#partition)

<a id="binary-ilp"></a>

## Binary equality ILP `binary_ilp_equality`

Maximize weights · x subject to matrix · x = rhs, with each x equal to 0 or 1.

| Field | Type and default | Constraints |
|---|---|---|
| weights | Rational array, required | Length n, signed profits allowed. |
| matrix | Integer matrix, required | Exactly n entries per row, equality rows only. |
| rhs | Integer array, required | One value per row. Coefficients and right-hand sides can be signed. |

```json
{"weights":[2,3],"matrix":[[1,1]],"rhs":[1]}
```

selected_objects returns one-based variable IDs for bits equal to one. Here ("x2",) scores 3 with all other bits zero. [Route limits](problem-catalog.md#binary_ilp_equality)

<a id="sat"></a>

## SAT and MAX-SAT with `max_sat`, `max3sat` and `max2sat`

| Field | Type and default | Constraints |
|---|---|---|
| number_of_variables | Nonnegative integer, required for max_sat and max3sat | IDs are 1..n. |
| n | Nonnegative integer, required for max2sat | Variable count in max2sat. |
| clauses | Array of arrays, required | Positive i denotes a variable, −i its negation. Zero is invalid. |
| weights | Nonnegative rational array, defaults to 1 per clause | One value per clause, including exact strings like "1/3". |
| mode | String, defaults to "max" | Only max_sat and max3sat accept "max" or "sat". |

Count literal occurrences including repeats. max3sat allows at most three per clause, max2sat two and max_sat has no such limit. Empty clauses [] are false. max_sat and max3sat accept true and false as constant literals. With mode="sat", all clauses must hold and each has weight 1.

Example for max_sat and max3sat

```json
{"number_of_variables":2,"clauses":[[1],[-2]]}
```

JSON for max2sat

```json
{"n":2,"clauses":[[1],[-2]]}
```

assignment maps **one-based variable IDs** to 0/1 integers. Here {1:1, 2:0} satisfies every clause and scores 2. Maximization scores satisfied clause weight, so a feasible candidate can leave clauses unsatisfied. For max_sat and max3sat, inspect satisfiable on the recovered solution. In sat mode top-level feasible also requires every clause to hold. [Routes](problem-catalog.md#max_sat)

<a id="graph-partitioning"></a>

## Balanced bisection `graph_partitioning`

| Field | Type and default | Constraints |
|---|---|---|
| num_vertices | Nonnegative even integer, required | Vertices are 0..n−1. Empty graph allowed. |
| edges | Array of integer pairs, required | Simple undirected graph, no loops, duplicate edges or weights. |

```json
{"num_vertices":2,"edges":[[0,1]]}
```

assignment[i] gives vertex i’s side (0 or 1), each with n/2 vertices. Here (0,1) or (1,0) yields one crossing edge, the minimum. [Route limits](problem-catalog.md#graph_partitioning)

<a id="single-machine"></a>

## Single-machine scheduling

### Late penalties `minimum_penalty_job_scheduling`

| Field | Type and default | Constraints |
|---|---|---|
| processing_times | Positive integer array, required | Job durations. |
| deadlines | Positive integer array, required | One deadline per duration. |
| penalties | Nonnegative integer array, required | One late penalty per job, possibly zero. |

```json
{"processing_times":[2,1],"deadlines":[2,2],"penalties":[3,4]}
```

One machine starts at time 0 with no release times. Finishing exactly at a deadline is on time. Job IDs j1, j2, … follow the input order. selected_objects contains jobs completed on time in the full schedule. Its metadata gives order, completion_times and late_jobs. Here ("j2","j1") finishes at 1 and 3, selected_objects=("j2",) and minimum penalty is 3. Recompute the objective from the full order. [Route limits](problem-catalog.md#minimum_penalty_job_scheduling)

### Number of tardy jobs `minimum_tardiness_sequencing`

| Field | Type and default | Constraints |
|---|---|---|
| deadlines | i64 array, required | Tasks take one unit. Nonpositive deadlines allowed. |
| precedences | Array of task pairs, default [] | IDs start at 0. [a,b] requires a before b. |

```json
{"deadlines":[1,1],"precedences":[[0,1]]}
```

order permutes all tasks. Here (0,1) finishes at 1 and 2. The objective counts one tardy task regardless of how late it finishes. There is no weight field. [Route limits](problem-catalog.md#minimum_tardiness_sequencing)

### Weighted completion times `sequencing_to_minimize_weighted_completion_time`

| Field | Type and default | Constraints |
|---|---|---|
| processing_times | i64 array, required | Ordinary scheduling uses positive times. The SDK also supports a signed extension. |
| weights | i64 array, required | One per task, signed or zero. |
| precedences | Array of task pairs, default [] | IDs 0..n−1; [a,b] imposes strict precedence. |

```json
{"processing_times":[2,1],"weights":[3,5]}
```

order is the task permutation. Minimize sum(weights[i] * completion_time[i]). Here (1,0) completes task 1 at time 1 and task 0 at 3, for a minimum objective of 14. [Route limits](problem-catalog.md#sequencing_to_minimize_weighted_completion_time)

<a id="parallel-scheduling"></a>

## Unit-time parallel scheduling

Both problems ask whether unit tasks can run on identical processors. A processor can run at most one task per slot.

| Field | Type and default | Constraints |
|---|---|---|
| num_tasks | Nonnegative integer, required | IDs 0..n−1. |
| num_processors | Nonnegative integer, required | Number of identical processors. |
| precedences | Array of task pairs, required | [a,b] means a strictly before b. Supply [] for no constraints. |
| deadline | Nonnegative i64, required only for precedence_constrained_scheduling | Shared deadline. A nonempty instance needs positive processors and deadline. |
| deadlines | Nonnegative i64 array, required only for scheduling_with_individual_deadlines | One finish deadline per task. |

Shared deadline example

```json
{"num_tasks":2,"num_processors":1,"deadline":2,"precedences":[[0,1]]}
```

Individual deadlines example

```json
{"num_tasks":2,"num_processors":1,"deadlines":[1,2],"precedences":[[0,1]]}
```

starts[i] is task i’s zero-based start slot, here (0,1) in both examples. Require starts[i]+1 ≤ the applicable deadline, no more simultaneous tasks than processors and strictly earlier starts for predecessors. There are no processor IDs, penalties or weights. A feasible decision has null objective. Cycles and self-dependencies are infeasible even if parsing succeeds. [Shared deadline](problem-catalog.md#precedence_constrained_scheduling) · [Individual deadlines](problem-catalog.md#scheduling_with_individual_deadlines)

<a id="staff-scheduling"></a>

## Staff scheduling `staff_scheduling`

| Field | Type and default | Constraints |
|---|---|---|
| k | Nonnegative integer, required | Each shift template has exactly k working slots. |
| schedules | Binary matrix, required | One row per template, one column per slot in requirements. |
| requirements | i64 array, required | Minimum people per slot. Negative demands parse and impose no effective lower bound. |
| num_workers | Nonnegative i64, required | Total workforce cap. num_workers+1 must also fit the counting domain. |

```json
{"k":1,"schedules":[[1,0],[0,1]],"requirements":[1,1],"num_workers":2}
```

counts gives staffing per template in input order, here (1,1). Total staff cannot exceed num_workers. Coverage may exceed demand. The model has no employee names, IDs or wage weights, and does not minimize staff. The objective is null. Check feasible. [Route limits](problem-catalog.md#staff_scheduling)

<a id="timetable-design"></a>

## Timetable design `timetable_design`

| Field | Type and default | Constraints |
|---|---|---|
| num_periods | Nonnegative integer, required | Number P of periods. |
| num_craftsmen | Nonnegative integer, required | Number C of people. |
| num_tasks | Nonnegative integer, required | Number T of tasks. |
| craftsman_avail | C × P binary matrix, required | Staff availability. |
| task_avail | T × P binary matrix, required | Task availability. |
| requirements | C × T i64 matrix, required | Exact periods for each person/task combination. Negative values parse but cannot give a feasible schedule. |

```json
{"num_periods":1,"num_craftsmen":1,"num_tasks":1,"craftsman_avail":[[1]],"task_avail":[[1]],"requirements":[[1]]}
```

People, tasks and periods use zero-based array positions. There are no optional IDs or weight fields. schedule[c][t][p] is 1 when person c does task t in period p, here (((1,),),). Each person can do at most one task per period, each task can have at most one person, and both must be available. Workloads must equal requirements exactly. This decision problem has null objective. [Route limits](problem-catalog.md#timetable_design)

## Query problems and routes

The [complete catalog](problem-catalog.md) lists problems, routes, format limits, parameters and decoding requirements for the documented distribution. Use rk.list_problems(), rk.list_routes(kind), or the CLI catalog commands to inspect your installation. Listing problems and routes requires no trial license.
