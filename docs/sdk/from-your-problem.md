# Model your own problem with activity selection

[Documentation](../README.md) · [Input fields](problems.md) · [Reduction routes](reductions.md) · [Complete script](../../examples/activity_selection.py)

After running the installation examples, choose a small instance of your own and write down its constraints, objective and resource limits. Here we model a room schedule, select a route, estimate graph size, handle a failed preflight and a solve without a candidate, then interpret the recovered schedule.

> **Call preflight explicitly.** Estimators currently cover `vertex_cover/wmis_v1|udg`, `maximum_clique/wmis_v1|udg`, `set_cover/udg_v1` and `binary_ilp_equality/qubo_v1|udg`. Neither reduce nor compile calls preflight, and the CLI has no preflight subcommand. A constructible route can return `UNSUPPORTED` if it lacks an estimator. This tutorial constructs only after `READY`, keeping input, route, scale and reduction settings identical. See [preflight](preflight.md).

## 1. Write down the scheduling decision

Five activities request one room on the same day. Accept nonoverlapping bookings to maximize total score. Intervals are half open, [start, end), so a booking can start when another finishes. Setup takes no time and scores add.

| Activity | Time | Score |
|---|---|---:|
| A | 09:00–11:00 | 8 |
| B | 10:00–12:00 | 6 |
| C | 11:00–13:00 | 5 |
| D | 12:00–14:00 | 4 |
| E | 14:00–15:00 | 3 |

Give each activity a binary decision. Only A–B, B–C and C–D conflict. Maximize 8A + 6B + 5C + 4D + 3E. There is no minimum number of bookings, total staff-hour constraint or bonus for booking activities together. Add any such business requirements before choosing a route.

Classical weighted interval scheduling solves this particular single-resource problem directly. Keep it as a cost and quality baseline when evaluating the SDK.

For weighted maximum clique, connect **compatible** activities. A clique then represents a group you can accept. Passing the conflict edges to maximum_clique reverses the meaning of the model.

```python
import rydkit as rk

problem = rk.Problem("maximum_clique", {
    "nodes": [
        {"id": "A", "weight": 8}, {"id": "B", "weight": 6},
        {"id": "C", "weight": 5}, {"id": "D", "weight": 4},
        {"id": "E", "weight": 3},
    ],
    "edges": [["A", "C"], ["A", "D"], ["A", "E"],
              ["B", "D"], ["B", "E"], ["C", "E"], ["D", "E"]],
})
```

The script builds these edges from the intervals and retains a lookup from each activity ID to its time and score. Use integers or exact rationals. For money, converting to cents avoids binary floating-point error.

## 2. Choose among WMIS, QUBO and dedicated geometry

Query the routes registered for this problem. Compare input_limits and decode_requirements before choosing one.

```python
for candidate in rk.list_routes(problem.kind):
    print(candidate.id, candidate.input_limits, candidate.decode_requirements)
```

| Business structure | Route to consider | Costs and restrictions |
|---|---|---|
| Independent rewards and pairwise conflicts | WMIS | Count objects, conflict component sizes and layout span. A sparse source can still generate a large UDG. Clique requires the complement graph. |
| Capacity, equality, counting or assignment constraints, or a quadratic objective | QUBO | Count encoded variables including slack and auxiliaries. Penalties also affect couplings and coefficient ranges. |
| A direct UDG route has exactly the required semantics | Dedicated geometry | Check prerequisites, size formula and coordinate precision. Compare actual size. |
| Input is already a UDG | Direct simplify | Check coordinates, radius, weights and intended conflicts. See the [UDG example](../../examples/direct_udg.py). |

The same maximum_clique input admits `maximum_clique/wmis_v1|udg` and `maximum_clique/qubo_v1|udg`. Try WMIS first. Three conflict edges express all constraints, and this route supports preflight. The QUBO route currently returns `UNSUPPORTED` at preflight. Generality alone says nothing about speed. There is no dedicated geometric clique route here.

Adding a two-booking cap changes the model. A,C,E are pairwise compatible but violate the cap. For `binary_ilp_equality/qubo_v1|udg`, give each conflict a zero-reward binary slack, e.g. A+B+s_AB=1. Write the cap as A+B+C+D+E+t0+2*t1=2. This gives **10 variables and four equalities**. The final five weights are zero. Fill matrix and rhs from these equations. Preserve the mapping from x1…x10 to activities and slacks. Decoded selected_objects includes slacks equal to one, so only the first five variables represent bookings.

Dedicated geometry fits other objectives. For example, selecting the fewest packages covering all needs matches `set_cover/udg_v1`, which accepts no package costs and requires a positive coordinate scale divisible by 11. Preserve the business objective when comparing routes. On the same small inputs, compare constructed vertices and edges, kernel size, phase times and recovered score before scaling up. See the [catalog](problem-catalog.md) and [worked reductions](reductions.md#three-reduction-families-and-examples).

## 3. Estimate expansion before construction

Five activities need more than five UDG vertices. The WMIS intermediate has p=5 nonnegative vertices and e=3 conflict edges, with C=p(p−1)/2=10.

- At most p+4C−e = 42 UDG vertices, a conservative expansion of 8.4 times the input count.
- At most 14C−3e = 131 edges.
- At most 256*(42+1) = 11,008 bytes of graph JSON, excluding recovery context, certificates and process memory.

Start with an intentionally tight application limit of 20 vertices.

```python
route = "maximum_clique/wmis_v1|udg"
scale = 1
reduction = rk.ReductionConfig(
    source_preprocessing=False, reduction_simplification=False,
)
report = rk.preflight(
    problem, route=route, coordinate_scale=scale, reduction=reduction,
    limits=rk.PreflightLimits(max_vertices=20),
)
print(report.status, report.vertices_upper_bound, report.reasons)
# LIMIT_EXCEEDED: vertex bound 42. Stop before reduce or compile.
```

`LIMIT_EXCEEDED` means the bound exceeds the budget. The actual graph could still fit. Here we can afford to raise our application limit to 64 and repeat preflight. The SDK ceiling remains 16,384. If 20 is a hardware limit, use a smaller instance or another route.

```python
report = rk.preflight(
    problem, route=route, coordinate_scale=scale, reduction=reduction,
    limits=rk.PreflightLimits(max_vertices=64, max_edges=256, max_graph_bytes=65536),
)
if report.status != "READY":
    raise RuntimeError((report.status, report.reasons))
reduced = rk.reduce(problem, route=route, coordinate_scale=scale, reduction=reduction)
print(len(reduced.graph.nodes), len(reduced.graph.edges))
# This layout has 14 vertices and 21 edges, a 2.8-fold vertex expansion.
```

`READY` proves neither source feasibility nor optimality, and a decoder can still reject an independent set. Source parsing, construction, saving and execution each need their own memory and deadline supervision.

With the ten-variable equality model, C=45 and b=2n−2=18. The bounds become n+4C+b=208 vertices and 14C+2b=666 edges. The 64-vertex application budget blocks construction. Include auxiliary variables in size estimates and recheck coefficient precision and weight range after changing the encoding.

| Status | Next action |
|---|---|
| `INVALID` | Correct the input, scale or precision identified by reasons. |
| `LIMIT_EXCEEDED` | Inspect the exceeded dimension. If resources permit, raise the application limit. Otherwise shrink the instance, change the equivalent encoding or choose another route, then recheck. |
| `UNESTIMABLE` | Inspect the numeric proof or scan allowance. Use exact inputs or adjust `max_estimator_terms` within available resources and recheck. |
| `UNSUPPORTED` | No estimator exists. This tutorial stops construction. Evaluate the route separately on supervised small samples with external time and memory limits and a manual size review. |

Potential simplification after construction cannot pay for constructing an oversized graph. Preprocessing may shrink the actual graph, but the estimator still bounds the unreduced model. Repeat preflight whenever inputs, route or configuration change.

## 4. Budget separately for simplification, replay and solving

Call reduce and simplify separately to observe construction size. Pass the full `ReductionResult` to preserve recovery context. Passing only reduced.graph loses that context. Do not supply the coordinate scale again when simplifying a reduction.

```python
config = rk.SimplificationConfig(
    budget=rk.Budget(wall_seconds=5, cpu_seconds=5),
    replay_budget=rk.Budget(wall_seconds=2, cpu_seconds=2),
)
compiled = rk.simplify(reduced, config=config)
print(len(compiled.kernel.vertex_ids), compiled.stop_reason)
```

Search and step verification get five seconds, final independent replay gets two additional seconds and SCIP has its own ten seconds. Wall and CPU caps apply independently. Construction and I/O lie outside those phase budgets. Supervise the process when you need a hard deadline.

Record constructed size, compiled.statistics, kernel size and the solve report before reallocating time.

| Observation | Adjustment |
|---|---|
| Construction already exceeds limits | Revisit the input or route. Solver time cannot reduce construction memory. |
| Simplification stops at resource_limit while still shrinking | Inspect statistics["termination"] for time, memory or certificate limits, then adjust the corresponding Budget. |
| Simplification helps little and solve time dominates | Try allocating more time to solve. Compare business scores as well as kernel sizes. |
| Replay raises `VerificationError` because its budget ran out | Allow more replay time and simplify again. Use a replayed artifact. |

On this small instance, the default strategy can empty the kernel. Recovery context still yields the selected bookings. Larger instances may simplify less.

## 5. Recover a schedule after a solve with no candidate

For a repeatable no-candidate example, first set a zero budget. In normal use you can start with ten seconds. Zero allows no search.

```python
from rydkit.solvers import ScipSolver

first = rk.solve(compiled.kernel, solver=ScipSolver(time_limit_seconds=0))
print(first.status, first.reason, first.solution)
# unknown budget_exhausted_before_search None

# Start a fresh search on the same kernel.
result = rk.solve(compiled.kernel, solver=ScipSolver(time_limit_seconds=10))
if result.solution is None:
    raise RuntimeError((result.status, result.reason))
decoded = rk.decode(compiled, result.solution)
if decoded.feasible is not True:
    raise RuntimeError("The candidate failed the source constraints")
print(result.status, decoded.solution.selected_objects, decoded.objective_value)
# Expected: optimal ('A', 'C', 'E') 16
```

Look up A (09:00–11:00), C (11:00–13:00) and E (14:00–15:00). Verify the intervals do not overlap and the score is 8+5+3=16. Geometric helper vertices and objective offsets prevent directly interpreting kernel IDs and weights as activities and rewards. The script independently checks IDs, times and scores and saves the business result.

You can verify this instance by hand. E is compatible with every activity and has positive score. Among A–D, A+C scores 13, compared with 12 for A+D and 10 for B+D. The maximum including E is 16. Record this source-level check separately from SCIP’s optimal status. Experimental reductions, simplification certificates and feasibility checks alone do not prove general source optimality.

### When the solve does not establish optimality

| Result | Action |
|---|---|
| No candidate (SCIP unknown) | Keep the compiled artifact and report. Inspect the reason, allow more time on the same kernel or try another backend. Source feasibility remains open. |
| Candidate available (e.g. feasible) | Decode and check source feasibility. Keep an acceptable schedule as provisional and mark optimality unresolved. |
| Decode raises or feasible is not True | Check artifact pairing and route decode requirements. Keep the report and continue solving or switch to a valid route. |
| Solver error | Diagnose dependencies, numeric range and candidate checking. More time alone rarely fixes these errors. |
| Solver optimal | Decode and check source constraints. Assess source optimality using the route contract and independent validation. |

Retain the best previously **source-validated** schedule. A new candidate may be worse or fail to decode. Compare decoded.objective_value (larger is better here). Kernel objectives across routes and floating-point kernel bounds do not establish a business-level gap. Use a classical solution, small-instance enumeration or an independent source upper bound. Without a trustworthy bound, report feasible reward and budget only.

To try an external solver, export the kernel and [import its candidate](usage.md), then decode with the matching compiled artifact. A larger budget does not guarantee an optimum.

## 6. Run the example and keep an audit record

Follow [installation and authorization](../install.md), set `RYDKIT_LICENSE_FILE` and use the `RYDKIT_PREFIX` verified with conda env list. Run from the repository root with an output directory that does not yet exist.

```bash
conda run -n rydkit "$RYDKIT_PREFIX/bin/python" examples/activity_selection.py \
  --output-dir /tmp/rydkit-activity-run-1
```

The script saves both preflights, the compiled artifact, simplification settings, both solve reports, the kernel candidate and the business result. run.json records input intervals, distribution and SDK versions, route, scale and reduction switches. Preflight reports include estimator version and actual limits. Use a fresh directory after changing SDK or input, and record the example’s repository commit. With no candidate, retain the report and artifact and omit the business result.

For your own application, first replace the input records and constraint generator, then check field meanings and decoding before increasing the instance size. Compare input objects and encoded variables, constructed vertices and edges, kernel size, phase times and verified business benefit on each run.
