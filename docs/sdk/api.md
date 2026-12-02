# Python API reference

[Documentation](../README.md) · [Installation and authorization](../install.md)

[Version compatibility and troubleshooting](../compatibility.md)
collects version meanings, common failures and diagnostic commands.

This reference describes the experimental **`0.1.0b1+licensed.4`** distribution.
The SDK serialization version (`rk.__version__`) remains `0.1.0.dev0`; saved
artifacts use schema `v3`. Import the public API with `import rydkit as rk`.
Signatures below show every argument of the five workflow operations. `*` means
subsequent arguments are keyword-only; `decode` accepts both arguments positionally
or by keyword.

| Operation | Input → return | Reference |
|---|---|---|
| `rk.reduce` | `Problem` → `ReductionResult` | [Construct a UDG](#reduce) |
| `rk.compile` | `Problem` → `CompiledProblem` | [Reduce and simplify](#compile) |
| `rk.simplify` | `UDG` or `ReductionResult` → `CompiledProblem` | [Simplify a graph](#simplify) |
| `rk.solve` | `KernelView` → `SolveResult` | [Solve a kernel](#solve) |
| `rk.decode` | `CompiledProblem`, `KernelSolution` → `DecodedSolution` | [Recover a source solution](#decode) |

Also on this page: [inputs and catalogs](#inputs-and-catalogs),
[configuration](#configuration), [return objects](#return-objects),
[complete examples](#handle-each-outcome-separately),
[saving and external candidates](#saving-and-external-candidates), and [errors](#errors).
[Preflight](preflight.md) and [timing capture](timing.md) have separate references.

## Inputs and catalogs

### Source problems

`rk.Problem(kind: str, data: object)` requires both arguments. `kind` is a public
problem name. `data` is a JSON-compatible input mapping or a JSON string containing
that mapping, without an enclosing `problem` or `data` field. Construction parses
and validates the source, raising `InputError` on invalid data or an unknown kind;
it does not construct a reduction or establish source feasibility.

| Query | Return and fields |
|---|---|
| `rk.list_problems()` | `tuple[ProblemInfo, ...]`; each entry has `name`, `display_name`, `description` (strings). |
| `rk.list_routes(problem_type: str)` | `tuple[RouteInfo, ...]`; each entry has `id`, `status` (strings), and `parameters`, `input_limits`, `decode_requirements` (tuples of strings). |

These queries and `Problem` construction need no license. Use the returned route
ID explicitly; there is no default route. Route IDs containing `|` are ordinary
Python strings. Input fields and recovered source-solution fields vary by problem:
see the [input reference](problems.md) and [complete catalog](problem-catalog.md).

```python
import rydkit as rk

problem = rk.Problem(
    "maximum_clique",
    {"nodes": [{"id": "a", "weight": 2}, {"id": "b", "weight": 1}],
     "edges": [["a", "b"]]},
)
for route in rk.list_routes(problem.kind):
    print(route.id, route.status, route.input_limits, route.decode_requirements)
```

### Graph inputs

```text
rk.Vertex(id: str, x: Scalar, y: Scalar, weight: Scalar = 1)
rk.UDG(radius: Scalar, vertices: tuple[Vertex, ...])
Scalar = int | fractions.Fraction | str
```

`id`, `x`, `y`, `radius` and `vertices` are required. Graph scalar strings must be
plain decimal strings such as `"0.25"`, not fractions (`"1/3"`) or exponent notation.
Use `Fraction(1, 3)` for a rational input. Floats and booleans are rejected.
Constructors normalize scalars to `Fraction` and accept vertex lists as well as
tuples, storing them as tuples. Vertex IDs must be nonempty, unique strings;
coordinates must be distinct, weights nonnegative, and radius positive.
An empty vertex tuple is allowed. Constructor validation raises `InputError`.

Vertices are adjacent when their Euclidean distance is **at most** the radius.
When adapting a graph for simplification, coordinates and radius after scaling,
and unscaled weights, must be exactly representable with at most five decimal
places and magnitude at most `1_000_000_000`. V3 limits are 16,384 vertices,
2,000,000 edges and 64 MiB graph JSON. Constructing a `UDG` alone does not
perform all these adaptation checks.

### Coordinate scaling

`coordinate_scale` is a positive integer (not a boolean). It multiplies **both
coordinates and radius**, preserving adjacency; it does not scale weights.
There is no automatic scaling or rounding. For example, a direct UDG containing
`Fraction(1, 3)` coordinates can use scale `3`. The `set_cover/udg_v1` route needs
a scale divisible by `11`. Scaling can resolve coordinate precision, but cannot
repair unrepresentable weights and may exceed magnitude limits.

`reduce` and `compile` default to scale `1`. For `simplify`, `None` means scale `1`
for a direct UDG, or the recorded scale for a `ReductionResult`. Passing any
non-`None` scale with a `ReductionResult`, even the same scale, raises `InputError`.

## Workflow operations

### reduce

```text
rk.reduce(problem: Problem, *, route: str, coordinate_scale: int = 1,
          reduction: ReductionConfig | None = None) -> ReductionResult
```

| Parameter | Default | Meaning |
|---|---|---|
| `problem` | Required | Validated `rk.Problem`; a bare mapping or `UDG` is not accepted. |
| `route` | Required, keyword-only | Route belonging to this problem kind, from `list_routes(problem.kind)`. |
| `coordinate_scale` | `1` | Exact uniform geometry scaling described above. |
| `reduction` | `None` | Uses `ReductionConfig()`; both optional reduction controls are off. |

Constructs and adapts the target UDG, retaining the source and recovery context in
a [ReductionResult](#reductionresult). It does not simplify or solve the graph.
Current routes report `route_status="experimental"`; successful construction does
not certify a reduction or prove the source problem feasible.

Requires the `reduce` license feature. Raises `InputError` for invalid public
arguments/source data, `RouteError` for an unavailable route, `ReductionError` if
construction fails, or `GeometryError` if the target cannot be represented exactly
or its geometry is inconsistent. Authorization can raise `LicenseError` first.

### compile

```text
rk.compile(problem: Problem, *, route: str, coordinate_scale: int = 1,
           simplification: SimplificationConfig | None = None,
           reduction: ReductionConfig | None = None,
           cancelled: Callable[[], bool] | None = None) -> CompiledProblem
```

| Parameter | Default | Meaning |
|---|---|---|
| `problem`, `route` | Required | Same source and explicit route as `reduce`. |
| `coordinate_scale` | `1` | Passed to reduction; retained for simplification and recovery. |
| `simplification` | `None` | Uses `SimplificationConfig()`. This argument is named `simplification`, not `config`. |
| `reduction` | `None` | Uses `ReductionConfig()` independently of simplification settings. |
| `cancelled` | `None` | Optional zero-argument callback returning `True` to request a cooperative stop during simplification. |

Equivalent to `simplify(reduce(problem, route=route, coordinate_scale=coordinate_scale,
reduction=reduction), config=simplification, cancelled=cancelled)`. Returns a
[CompiledProblem](#compiledproblem) after independent certificate replay; it does
not call a solver. Requires both `reduce` and `simplify` license features and can
raise the errors documented for both operations.

The simplification budget and cancellation callback do not bound the preceding
reduction. Neither `compile` nor `reduce` automatically calls `preflight`; callers
needing a size gate must call it explicitly with matching inputs and controls.

### simplify

```text
rk.simplify(source: ReductionResult | UDG, *,
            config: SimplificationConfig | None = None,
            coordinate_scale: int | None = None,
            cancelled: Callable[[], bool] | None = None) -> CompiledProblem
```

| Parameter | Default | Meaning |
|---|---|---|
| `source` | Required | A direct `rk.UDG` or the complete result of `rk.reduce`; do not pass `reduced.graph`. |
| `config` | `None` | Uses `SimplificationConfig()` (RydSAS, default algorithm parameters and budgets). |
| `coordinate_scale` | `None` | Direct UDG: use scale `1`; reduction result: retain its scale and reject an explicit override. |
| `cancelled` | `None` | Zero-argument callback polled at cooperative checkpoints. `True` requests a stop. |

Returns a [CompiledProblem](#compiledproblem) containing an independently replayed
accepted prefix, including when search stops for a resource limit or cancellation.
Inspect `stop_reason` and `statistics["termination"]`; a returned object does not
necessarily represent a fixed point. Final replay has its own budget and must
succeed before anything is returned. Source preparation precedes the search
budget. Cancellation is not a hard deadline and does not skip final replay;
exceptions raised by the caller's callback can propagate.

Requires the `simplify` feature. Raises `InputError` for invalid source/configuration
or changed source/route context, `GeometryError` for adaptation failures,
`VerificationError` for failed verification/final replay, and
`UnsupportedPlatformError` if required resource accounting is unavailable.
Serialization failures can raise `SerializationError`. See also [errors](#errors).

### solve

```text
rk.solve(kernel: KernelView, *, solver: Solver | None = None) -> SolveResult
```

| Parameter | Default | Meaning |
|---|---|---|
| `kernel` | Required | Use `compiled.kernel`, not the whole compiled object or its graph alone. |
| `solver` | `None` | Uses `ScipSolver(time_limit_seconds=10, num_workers=1, random_seed=0)`. An explicit solver must implement `solve(kernel: KernelView) -> SolveResult`. |

Maximizes the weight of an independent set on the active kernel. Returns a
[SolveResult](#solveresult), whose objective is in **kernel** weight units.
Requires the `solve` feature. Backend classes are imported from `rydkit.solvers`;
the protocol type, if needed for annotations, is `rydkit.solvers.base.Solver`.

Invalid solver options/input or an unavailable dependency/backend raise
`SolverError`; failures during backend execution may instead return `status="error"`
with no candidate. There is no automatic fallback to another backend. The default
SCIP backend uses OR-Tools, included in the standard installation. Custom solver
exceptions can propagate; `rk.solve` delegates to the supplied solver.

### decode

```text
rk.decode(compiled: CompiledProblem, solution: KernelSolution) -> DecodedSolution
```

Both arguments are required. `compiled` must come from successful `compile`,
`simplify` or `CompiledProblem.load`. `solution` is a matching `KernelSolution`,
such as `result.solution`, **not** a `SolveResult`, report dictionary or bit string.

Checks the candidate's state ID, selected vertices and independence, lifts it
through the simplification certificate, then runs source recovery and validation
when a reduction is present. Returns a [DecodedSolution](#decodedsolution).
`DecodeError` covers wrong argument types, mismatched/invalid kernel candidates,
failed lifting, and source decoder exceptions. Source validation can also return
`feasible=False` or `None` without raising; successful decoding does not imply
source feasibility or optimality.

Decoding an in-memory compiled object has no separate license feature. Loading a
reduced-problem artifact first requires `reduce` authorization because loading
reconstructs the reduction. Direct-UDG loading and decoding need no license.

## Configuration

### ReductionConfig

`rk.ReductionConfig(source_preprocessing=False, reduction_simplification=False)`
accepts two strict booleans; other types raise `InputError`.

| Field | Default | Effect when `True` |
|---|---|---|
| `source_preprocessing` | `False` | Permits optional route-specific cleanup, variable fixing, merging, anchors and tighter bounds. |
| `reduction_simplification` | `False` | Eliminates isolated intermediate QUBO variables and records fixed bits/constants for recovery. |

These controls are independent of graph simplification. Required input validation,
constraint encoding, representation conversion, constant bookkeeping and layout
always run. Neither flag enables general degree-one/degree-two QUBO elimination or
specialized optimization searches. See [reduction semantics](reductions.md#reduction-and-simplification-boundaries).

### SimplificationConfig and Budget

```text
rk.SimplificationConfig(strategy=RydSAS(), algorithms=(),
                        budget=Budget(), replay_budget=Budget())
rk.Budget(wall_seconds=60, cpu_seconds=60, memory_mib=1024, certificate_mib=64)
rk.AlgorithmConfig(id: str, parameters: Mapping[str, int] = {})
```

The defaults shown as objects/mappings are freshly constructed per configuration.

| `SimplificationConfig` field | Type / default | Meaning |
|---|---|---|
| `strategy` | `KaMIS` or `RydSAS`; `RydSAS()` | Selects algorithms and scheduling policy. |
| `algorithms` | `tuple[AlgorithmConfig, ...]`; `()` | Parameter overrides for selected algorithms. Empty means default parameters, **not** no algorithms. |
| `budget` | `Budget()` | Search and step-verification limits. |
| `replay_budget` | `Budget()` | Additional final independent-replay limits; also defaults to 60 seconds wall/CPU. |

| `Budget` field | Default | Unit and scope |
|---|---|---|
| `wall_seconds` | `60` | Elapsed wall seconds for the bounded phase. |
| `cpu_seconds` | `60` | Process CPU seconds. |
| `memory_mib` | `1024` | Process memory limit in MiB, not only graph allocations. |
| `certificate_mib` | `64` | Certificate size limit in MiB. |

All budget fields must be nonnegative integers; booleans/floats are rejected.
Zero is a zero allowance, not unlimited. An exhausted search budget can return a
replayed prefix; an insufficient replay budget raises `VerificationError`.
Checks are cooperative, so these are not hard process termination guarantees.
Solver time limits are separate. The defaults and accounting here describe
one-shot `compile`/`simplify`.

`AlgorithmConfig.id` is required. `parameters` maps parameter names to integers;
omitted keys use catalog defaults. Unknown IDs/keys, booleans, out-of-range values,
duplicate overrides, and overrides for algorithms absent from the strategy raise
`InputError`. Discover exact defaults and inclusive bounds:

```python
import rydkit as rk

for algorithm in rk.list_simplification_algorithms():
    print(algorithm.id, algorithm.description, algorithm.rule_ids,
          algorithm.uses_internal_solving)
    for parameter in algorithm.parameters:
        print(parameter.name, parameter.default, parameter.minimum, parameter.maximum)

config = rk.SimplificationConfig(
    strategy=rk.RydSAS(("builtin.zero", "builtin.heavy_vertex_exact")),
    algorithms=(rk.AlgorithmConfig(
        "builtin.heavy_vertex_exact", {"max_neighborhood_vertices": 8}
    ),),
    budget=rk.Budget(wall_seconds=60, cpu_seconds=60),
    replay_budget=rk.Budget(wall_seconds=5, cpu_seconds=5),
)
```

### KaMIS and RydSAS

`rk.KaMIS(algorithms=...)` and `rk.RydSAS(algorithms=..., ...)` both default to all
31 registered candidate algorithms. `algorithms` must be a tuple of unique,
known IDs. KaMIS normalizes their priority order; RydSAS schedules selected work
adaptively. To retain the input kernel, explicitly use `rk.KaMIS(())` or
`rk.RydSAS(())`.

The complete RydSAS tuning fields are below. Real-valued controls accept finite
`int`/`float` values, excluding booleans; integer controls require `int`, excluding
booleans. Invalid settings raise `InputError`.

| Field | Default | Meaning / allowed values |
|---|---|---|
| `algorithms` | All 31 IDs | Selected algorithm tuple. |
| `segment_seconds` | `5.0` | Positive segment duration. |
| `call_limits_seconds` | `(30.0, 60.0, 120.0)` | Nonempty tuple of positive, strictly increasing call limits in seconds. |
| `cheap_algorithms` | See below | Unique known algorithm IDs for inexpensive closure work. |
| `exploration_seconds` | `0.15` | Positive initial exploration allowance. |
| `continuation_growth` | `2.0` | Continuation growth factor, greater than `1`. |
| `max_search_seconds` | `8.0` | Maximum search slice; at least `exploration_seconds`. |
| `round_fraction` | `0.5` | Round budget fraction in `(0, 1]`. |
| `exploration_slots` | `2` | Exploration slots per round; integer in `[1, 64]`. |
| `reward_slots` | `2` | Reward slots per round; integer in `[1, 64]`. |
| `score_alpha` | `0.5` | Score smoothing fraction in `(0, 1]`. |
| `max_item_restarts` | `8` | Per-item restart limit; integer in `[1, 64]`. |
| `item_budget_multiplier` | `3.0` | Positive multiplier for per-item cost ceilings. |
| `first_call_seconds` | `0.5` | Positive first-call allowance. |
| `bridge_call_seconds` | `0.45` | Positive bridge search allowance; at most `max_search_seconds`. |
| `bridge_rule_seconds` | `3.0` | Positive per-rule bridge allowance. |
| `bridge_max_degree` | `12` | Bridge degree bound; integer in `[1, 4096]`. |
| `bridge_sample_vertices` | `96` | Bridge sample size; integer in `[1, 4096]`. |
| `bridge_min_roots` | `2` | Minimum bridge roots; integer in `[1, 4096]`, no greater than `bridge_sample_vertices`. |
| `conditional_call_seconds` | `0.15` | Positive conditional-call allowance. |
| `conditional_rule_seconds` | `0.6` | Positive conditional-rule allowance. |
| `unconfined_max_degree` | `8` | Unconfined degree bound; integer in `[1, 4096]`. |
| `closure_credit_weight` | `0.5` | Closure credit weight in `(0, 1]`. |
| `unproductive_rule_seconds` | `0.9` | Positive exploration allowance for an unproductive rule. |
| `productive_rule_seconds` | `4.0` | Productive-rule allowance; at least `unproductive_rule_seconds`. |
| `productive_budget_fraction` | `0.25` | Productive-rule budget fraction in `(0, 1]`. |

The default `cheap_algorithms` tuple is `("builtin.zero", "builtin.degree_one_fold",
"builtin.triangle_fold", "builtin.simplicial_weight_transfer", "builtin.domination",
"builtin.heavy_vertex")`. These tuning values do not replace the enclosing
`Budget`. For policy behavior, see [simplification policies](policies.md).

### Solver configuration

```python
from rydkit.solvers import ScipSolver, CpSatSolver, ExactSolver

scip = ScipSolver(time_limit_seconds=10, num_workers=1, random_seed=0)
cp_sat = CpSatSolver(time_limit_seconds=10, num_workers=1, random_seed=0)
exact = ExactSolver(max_vertices=24, time_limit_seconds=10)
```

All constructor arguments are keyword-only. SCIP and CP-SAT accept a finite,
nonnegative numeric time limit (seconds), a positive int32 `num_workers` and a
nonnegative int32 `random_seed`. Booleans are rejected. `ExactSolver` requires
nonnegative integers for both limits; `max_vertices` only applies to this backend.
Invalid options raise `SolverError`.

For SCIP, modeling, solving and any integer optimality recheck share the time
budget. A zero budget returns `unknown` without a candidate, not an unlimited run.
Candidate checking still completes. Reduced integer objective coefficients must
sum to at most `2**53 - 1`; unsupported ranges return `error`. For sums above
`10**8`, an `optimal` result additionally requires the independent integer check
or the exact total-weight upper bound. Failed/incomplete optimality rechecks retain
the checked SCIP candidate with `feasible`. Ordinary-range `optimal` remains a
numerical solver status, not a formal optimality certificate. Details and diagnostic
fields are in the [solver guide](solvers.md).

## Return objects

### ReductionResult

Produced by `reduce`; pass the complete object to `simplify` so recovery context
is retained. Its public fields are:

| Field | Type | Meaning |
|---|---|---|
| `source` | `Problem` | Original source problem. |
| `graph` | `UDGInstance` | Constructed graph before coordinate scaling, with `radius`, `nodes`, `edges`, `metadata`. Nodes expose `id`, `x`, `y`, `weight`; edges expose `u`, `v`. This is not an `rk.UDG`. |
| `route_id` | `str` | Resolved route ID. |
| `route_status` | `str` | Route maturity, currently `"experimental"`; not a solver or feasibility status. |
| `coordinate_scale` | `int` | Recorded uniform geometry scale. |
| `config` | `ReductionConfig` | Actual reduction controls used. |
| `pipeline` | `PipelineResult` | Route-specific intermediate models and decoder context. Preserve it with the result; it is not a kernel or source solution. |
| `adapted` | `ReductionGraph` | Exact scaled graph and ID mapping. `to_wire_graph()` returns a fresh v3 graph dictionary; `to_json_bytes()` returns its JSON bytes. `source_to_agent` maps source IDs to integer delivery IDs; `agent_to_source` reverses it. |

Exported graph IDs are numeric strings, assigned from source node order starting
at `"1"`. Do not assume they equal source IDs. Do not mutate nested source/pipeline
records between reduction and simplification; the SDK checks their consistency.
To save a recoverable result, simplify it (optionally with an empty strategy) and
save the resulting `CompiledProblem`; graph export alone omits recovery context.

### CompiledProblem

Created by `compile`, `simplify` or `CompiledProblem.load(path)`; direct construction
raises `TypeError`. Public properties are detached views of retained artifact data.

| Field/property | Type | Meaning |
|---|---|---|
| `kernel` | `KernelView` | Active graph with current weights, ready for a solver. |
| `original_graph` | `UDG` | Adapted, scaled graph before simplification, using delivery IDs. For a source problem, this is its reduced UDG. |
| `offset` | `Fraction` | Optimal-value shift from kernel to original UDG; not necessarily the exact gain for every feasible candidate and not a general source-objective conversion. |
| `source` | `Problem` or `UDG` | Detached original input, before adaptation/scaling. |
| `reduction` | `ReductionResult` or `None` | Detached reduction context, or `None` for a direct UDG. |
| `reduction_config` | `ReductionConfig` or `None` | Recorded controls, or `None` for a direct UDG. |
| `certificate` | `dict[str, Any]` | V3 simplification certificate with `kind`, `schema_version`, `steps`. |
| `statistics` | `dict[str, Any]` | Simplification, replay and stop diagnostics described below. |
| `stop_reason` | `str` | One of the stop reasons below. |

| `stop_reason` | Interpretation |
|---|---|
| `fixed_point` | Scheduler reports no applicable simplification under its coverage contract. |
| `requested_stop` | Requested-stop label supported by the artifact format; do not infer a fixed point. |
| `incomplete_coverage` | Selected work did not establish full fixed-point coverage. |
| `empty_kernel` | No active vertices remain. |
| `resource_limit` | A resource limit stopped search; inspect termination details. |
| `cancelled` | Caller cancellation stopped search. |
| `candidate_rejected` | A proposed step was rejected; only the accepted prefix is returned. |

None of these labels is a source feasibility or solver optimality result. Every
returned compiled object has passed final replay. One algorithm reporting no
progress is not sufficient to claim a global fixed point.

`statistics` includes `original_vertices`, `remaining_vertices`, `accepted_steps`
(integers), `simplification_seconds`, `replay_seconds` (durations),
`peak_process_memory_bytes`, `replay_peak_process_memory_bytes` (memory readings),
`candidate_rejection` (diagnostic text, empty when no candidate was rejected) and `replay_budget` (the four
budget fields). One-shot results also contain `simplification` (strategy,
scheduler version, passes, algorithm order and per-algorithm statistics) and
`termination` (reason, contributing causes, shared limits, limited algorithms,
note, measured wall/CPU time and their budgets). These diagnostics are not a
proof of optimality; use `stop_reason` as the top-level outcome and inspect the
details to distinguish wall, CPU, memory and certificate limits.

### KernelView and KernelSolution

| Object | Field | Type / meaning |
|---|---|---|
| `KernelView` | `state_id` | `str`; state identity required by a candidate. |
| | `graph` | `UDG`; active vertices and current (possibly transformed) weights. |
| | `vertex_ids` | `tuple[str, ...]`; canonical order corresponding to `graph.vertices`. |
| `KernelSolution` | `state_id` | `str`; copy from the matching kernel, never from an unrelated artifact. |
| | `vertices` | `tuple[str, ...]`; selected delivery IDs, not source IDs. |

`rk.KernelSolution(state_id, vertices)` requires both arguments. It accepts a
tuple or list and stores a tuple. State and vertex IDs use canonical unsigned
64-bit decimal strings (no sign or leading zeros, except `"0"`). Selected vertex
IDs must be strictly increasing in numeric order; selecting a subsequence of
`kernel.vertex_ids` preserves that order. Malformed IDs, duplicates, unsorted
selections and invalid types raise `InputError`. Construction only checks the solution's
format; membership in the kernel and independence are checked during decoding.
An empty selection is valid. State identity alone is not a globally unique
problem identifier: retain the matching compiled artifact.

### SolveResult

| Field/property | Type | Meaning |
|---|---|---|
| `status` | `str` | One of the six statuses below. |
| `solution` | `KernelSolution` or `None` | Checked kernel candidate when available. |
| `objective_value` | `Fraction` or `None` | Exact selected **kernel** weight, present exactly when a candidate is present. |
| `elapsed_seconds` | `float` | Solver-call elapsed time; not total reduction/simplification time. |
| `reason` | `str` | Nonempty explanation, such as `time_limit` or `max_vertices`. |
| `diagnostics` | `dict[str, object]` or `None` | Backend-specific versions, parameters, timings and numerical/optimality checks. |
| `has_solution` | `bool` | Equivalent to `solution is not None`. |

| `status` | Candidate | Meaning |
|---|---|---|
| `optimal` | Required | Backend reports optimal under its contract; source recovery still needs checking. |
| `feasible` | Required | Feasible kernel candidate; optimality not established. |
| `timeout` | May be present | Time limit reached (used by `ExactSolver`, which can retain an incumbent). |
| `skipped` | Absent | Solve skipped, e.g. exact backend's vertex limit exceeded. |
| `unknown` | Absent | No candidate/conclusion, e.g. SCIP time budget exhausted. |
| `error` | Absent | Backend failure, unsupported numerical range or failed candidate check. |

Check `solution` even when status is `timeout`; do not decode `None`. No status
in this table is a claim that the source problem is infeasible. For the built-in
SCIP backend, the statuses are `optimal`, `feasible`, `unknown` and `error`.

### DecodedSolution

| Field | Type | Meaning |
|---|---|---|
| `solution` | `object` | Direct UDG: tuple of original vertex IDs. Reduction: problem-specific solution object, with fields described in the [input reference](problems.md). |
| `objective_value` | `object` | Direct UDG: exact `Fraction` weight. Reduction: source objective when feasibility is established; may be `None`, including for decision problems. |
| `feasible` | `bool` or `None` | `True`: source constraints satisfied; `False`: recovered candidate fails source feasibility; `None`: not established. |
| `validation_results` | `tuple[ValidationResult, ...]` | Source-validation records; empty for a direct UDG after successful kernel recovery. |

Each validation record has `validator_name: str`, `passed: bool | None`,
`status: ValidationStatus`, `message: str`, `details: dict[str, object]` and
`metadata: dict[str, object]`. `status.value` is `passed`, `failed`, `skipped`,
`unknown` or `error`; `passed` is respectively `True`, `False`, or `None` for the
last three. For decision problems, validator success may only establish a
well-formed recovered assignment: inspect top-level `feasible` as well.

Use `decoded.objective_value` for source comparisons. A nonoptimal kernel candidate
can gain extra weight during lifting, and source recovery can apply its own
objective conversion. `compiled.offset + result.objective_value` is therefore not
a replacement for decoding. None of these fields certifies source optimality.

## Handle each outcome separately

After installation, set `RYDKIT_LICENSE_FILE` to a license covering the distribution
and required features. This complete source-problem example uses all three
features (`reduce`, `simplify`, `solve`):

```python
import rydkit as rk

problem = rk.Problem(
    "maximum_clique",
    {"nodes": [{"id": "a", "weight": 2}, {"id": "b", "weight": 1}],
     "edges": [["a", "b"]]},
)
reduced = rk.reduce(
    problem, route="maximum_clique/wmis_v1|udg", coordinate_scale=1,
    reduction=rk.ReductionConfig(),
)
compiled = rk.simplify(reduced, config=rk.SimplificationConfig())
# Equivalent one-shot form:
# compiled = rk.compile(problem, route="maximum_clique/wmis_v1|udg",
#                       coordinate_scale=1, reduction=rk.ReductionConfig(),
#                       simplification=rk.SimplificationConfig())
print("reduction status:", reduced.route_status)
print("simplification stop:", compiled.stop_reason)

result = rk.solve(compiled.kernel)
print("solver status:", result.status, result.reason)
if result.solution is None:
    raise RuntimeError(f"No kernel candidate: {result.status}: {result.reason}")
decoded = rk.decode(compiled, result.solution)
print("source feasibility:", decoded.feasible)
print("source objective:", decoded.objective_value)
for validation in decoded.validation_results:
    print(validation.validator_name, validation.status.value, validation.message)
if decoded.feasible is not True:
    raise RuntimeError("Recovered source feasibility was not established")
```

For an existing UDG, start with simplification (only `simplify` and `solve`
features are needed):

```python
import rydkit as rk

graph = rk.UDG(1, (rk.Vertex("a", 0, 0, 2), rk.Vertex("b", 1, 0, 1)))
compiled = rk.simplify(graph)
result = rk.solve(compiled.kernel)
if result.solution is None:
    raise RuntimeError(f"{result.status}: {result.reason}")
decoded = rk.decode(compiled, result.solution)
assert decoded.feasible is True
print(result.status, decoded.solution, decoded.objective_value)
```

A timeout is not evidence of source infeasibility. A candidate alone is not an
optimality certificate. Report reduction status, simplification verification,
solver status and decoded source feasibility separately.

## Saving and external candidates

All `path` arguments below accept `str` or `pathlib.Path`; save/export methods
return `None`. Use different paths for different artifact kinds.

| Method | Contract |
|---|---|
| `compiled.save(path)` | Saves kernel, certificate, statistics, original input and recovery context as a v3 compiled artifact. |
| `rk.CompiledProblem.load(path)` | Returns a verified `CompiledProblem`; reconstructs the context and independently replays the certificate. Reduced-problem loading reruns reduction and requires `reduce` authorization. |
| `compiled.export_kernel(path)` | Exports a certified-kernel v3 artifact for external integration; does not replace saving the full compiled context. |
| `candidate.wire()` | Returns a v3 kernel-solution dictionary with `kind`, `schema_version`, `state_id`, `vertices`. |
| `candidate.save(path)` / `rk.KernelSolution.load(path)` | Saves/loads the strict v3 candidate format; loading validates format, not feasibility for a particular kernel. |
| `result.report()` | Returns a v3 solve-report dictionary: `kind`, `schema_version`, `diagnostics`, `status`, `has_solution`, `objective_value`, `elapsed_seconds`, `reason`. It does not embed the candidate. |
| `result.save_report(path)` | Saves that report; save `result.solution` separately when present. There is no `SolveResult.load` method. |

`report()["objective_value"]` is `None` or a tagged `Fraction` with string
`numerator` and `denominator`. It is not the in-memory `Fraction` object.
`DecodedSolution` has no `save`/`load` method; the CLI's decoded JSON uses tagged
domain objects (`type`/`fields`), tuples (`type`/`items`) and mappings
(`type`/`entries`). Full file contracts are in the [v3 schema reference](../schemas/README.md).
Older `v1`, `v2`, `sdk-v1` and `sdk-v2` artifacts are rejected; regenerate them.

For an external bit string, use `compiled.kernel.vertex_ids` order and check its
length. This complete example retains a two-vertex kernel and decodes an external
selection without invoking a solver:

```python
from pathlib import Path
from tempfile import TemporaryDirectory
import rydkit as rk

graph = rk.UDG(1, (rk.Vertex("a", 0, 0, 2), rk.Vertex("b", 1, 0, 1)))
compiled = rk.simplify(graph, config=rk.SimplificationConfig(strategy=rk.KaMIS(())))
with TemporaryDirectory() as directory:
    directory = Path(directory)
    compiled.save(directory / "compiled.json")
    compiled.export_kernel(directory / "kernel.json")
    restored = rk.CompiledProblem.load(directory / "compiled.json")
    bits = "10"  # The external solver selects the first exported vertex.
    if len(bits) != len(restored.kernel.vertex_ids) or set(bits) - {"0", "1"}:
        raise ValueError("Expected one binary digit per kernel vertex")
    selected = tuple(v for v, bit in zip(restored.kernel.vertex_ids, bits, strict=True)
                     if bit == "1")
    candidate = rk.KernelSolution(restored.kernel.state_id, selected)
    candidate.save(directory / "solution.json")
    decoded = rk.decode(restored, rk.KernelSolution.load(directory / "solution.json"))
    assert decoded.feasible is True
    print(decoded.solution, decoded.objective_value)  # ('a',), 2
```

Keep a candidate paired with its original compiled artifact. Never relabel another
kernel's candidate to make it appear compatible. Saved artifacts may contain
original inputs and recovery context; review them before sharing in public issues.
Additional scripts: [external solutions](../../examples/external_solution.py),
[end-to-end save/load](../../examples/end_to_end.py), [direct UDG](../../examples/direct_udg.py).

## Errors

SDK-specific exceptions derive from `rk.SDKError`. All below are exported as
`rk.<Name>` except `LicenseError`, imported from `rydkit.licensing`.

| Exception | Typical cause / operation |
|---|---|
| `InputError` | Invalid problem, graph constructor arguments, reduction/simplification configuration or candidate format. |
| `RouteError` | Requested route unavailable for the source problem in `reduce`/`compile`. |
| `ReductionError` | Reduction could not produce its target in `reduce`/`compile`. |
| `GeometryError` | Lossy/out-of-range geometry, changed graph context or adaptation failure in `reduce`/`compile`/`simplify`. |
| `VerificationError` | Step/state integrity or independent final replay failure; no compiled result is returned. |
| `DecodeError` | Invalid/mismatched candidate, failed lifting or source decoding. Source infeasibility can instead be a returned `feasible=False`. |
| `SolverError` | Invalid solver limits/kernel, unavailable backend/dependency; runtime failures can instead be returned as `SolveResult(status="error", ...)`. |
| `SerializationError` | Invalid, incompatible or inconsistent artifact; compiled loading wraps reconstruction/replay failures, including authorization failure, in this error. |
| `UnsupportedPlatformError` | Required process resource accounting is unavailable. |
| `LicenseError` | Missing, unreadable, invalid, expired, not-yet-active, wrong-machine, wrong-version or insufficient-feature license at a protected entry point. |

File operations can also raise ordinary filesystem errors such as `OSError`.
Wrong Python call syntax (missing/unknown keywords or extra positional arguments)
raises `TypeError`. Callback/custom solver exceptions are not guaranteed to be
converted to `SDKError`. Catch exceptions around calls and separately inspect
returned statuses/feasibility; neither mechanism replaces the other. Do not bypass
validation or edit signed license payloads when retrying.
