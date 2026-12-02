# Reduction preflight

For a worked workflow with an explicit `READY` gate, a limit failure and a retry,
see [the activity selection tutorial](from-your-problem.md).

`rydkit.preflight(problem, route=..., coordinate_scale=..., reduction=..., limits=...)` estimates the
first four public routes without constructing any WMIS/QUBO target graph, UDG,
gadget inventory, or solver result. The existing source parser/validator is reused.

This is an explicit Python API. Neither `reduce` nor `compile` calls it
automatically, and the CLI has no preflight subcommand. A caller that requires
preflight must gate construction on `READY`, using the same source, route and
coordinate scale and reduction configuration. Other supported construction routes may return `UNSUPPORTED`
because they do not yet have a versioned estimator.

`READY` means the conservative graph bounds and sufficient numeric conditions fit
the declared limits. It does not certify the experimental reduction, source
feasibility, decoder acceptance, or optimality. Other statuses block construction:
`INVALID`, `UNSUPPORTED`, `UNESTIMABLE`, and `LIMIT_EXCEEDED`. A bound exceeding a
limit does not prove the actual graph exceeds it; the estimator may be conservative.

The estimators are versioned as `first-routes-v5`. This version bounds the spacing
between QUBO components, including the two states retained for every isolated
variable. It also retains the zero-weight WMIS vertices and separated-component
bound introduced in v3. Reports retain the route's
`experimental` status and include dimensions, numeric bounds, checks, reasons,
estimator version, SDK version, and the limits actually used. The caller records
its SDK commit and product configuration alongside the report.

| Route | Vertices (upper bound) | Edges (upper bound) |
|---|---|---|
| vertex_cover/wmis_v1\|udg | p+4C-e | 14C-3e |
| maximum_clique/wmis_v1\|udg | p+4C-e | 14C-3e |
| set_cover/udg_v1 | 4mn-I+2n | 6mn-3I+4m max(n-1,0)+4 max(m-1,0)n+4n |
| binary_ilp_equality/qubo_v1\|udg | n+4C+b | 14C+2b |

For graph selection, `p` counts nonnegative vertices, `C=p(p-1)/2`, and `e` counts
edges of the retained induced WMIS (the retained source complement for clique).
The WMIS intermediate edge bound additionally counts all original vertices before
negative-weight normalization. Off-diagonal cells have at most six clique
edges and four conflicts per adjacent cell pair. Graph coordinates are bounded
by `2p` before scale, including gaps between disconnected components. Ancilla weight delta includes the absolute weights of all
source vertices, including removed vertices, exactly as the construction does.

For set cover, `m` counts sets, `n` elements, and `I` incidences. Adjacent ports
have at most four conflicts and each boundary vertex at most two. Weights are at
most `m+2`; coordinate magnitude is at most `15 max(m,n)/11` for nonempty graphs.
The uniform coordinate scale must be positive and divisible by 11; weights are
not scaled. Costs are not supported by the source schema for this route.

For ILP, `n` includes every supplied variable and any auxiliary bits introduced by
the caller. `C=n(n-1)/2`; the conservative boundary allowance `b` is 0 for n=0,
1 for n=1, and 2n-2 otherwise. Every isolated variable has an additional zero-state
vertex; since `b>=n` for n>=2, the displayed vertex/edge bounds cover every partition
into interaction components.
With `lambda=1+sum(abs(weights))` and `L_r=sum_i abs(A_ri)`,

```
Q1 <= sum(abs(weights)) + lambda * sum_r (L_r^2 + 2 abs(rhs_r) L_r)
abs(constant) <= lambda * sum_r rhs_r^2 + (Q1 if reduction_simplification else 0)
max emitted weight <= (2n+2)(Q1+1)
PITCH = 27/20; SIDE = 3/5
max coordinate magnitude <= 0                        for n=0
                         <= (n-1)*(SIDE+2)+SIDE      for n>=1
                         (before coordinate scale)
```

A component with `s` variables has width at most `(s-1)*PITCH+SIDE`; singleton
components have width `SIDE`. Adjacent components are separated by 2 units, and
`PITCH <= SIDE+2`, so the all-singleton arrangement bounds every component split.
The radius is checked separately: for one variable its scaled radius exceeds the
coordinate bound.

The coefficient bound uses triangle inequalities for the squared equality
penalty and does not allocate a quadratic matrix. All source weights being exact
five-decimal values is sufficient for target weight precision. A binary float
such as `0.1` is not rounded; if the sufficient proof fails, ILP returns
`UNESTIMABLE`, while graph selection can identify an emitted unrepresentable
weight and returns `INVALID`. Cancellation/worker supervision remains the caller's
responsibility, including source parsing before preflight.

V3 graph bytes are bounded by `256*(V+1)` after the SDK scalar and vertex limits
are enforced. This covers the canonical numeric delivery IDs, bounded decimal
strings, JSON syntax, radius, and header. It bounds graph JSON only, not full
pipeline/decoder context or certificates. Original integer fields are checked
against the codec's 40-character signed integer representation limit. Execution
and artifact serialization still need independent CPU, memory, byte, and deadline
limits. No result should be reported as certified merely because preflight passed.

## Preflight limits

`PreflightLimits` can tighten the SDK graph limits and source byte/scan allowances.
Defaults are 16,384 vertices, 2,000,000 edges, 64 MiB graph JSON, 64 MiB source
input, absolute scalar bound 1,000,000,000, and 1,000,000 estimator terms.
The term allowance can be configured up to 1,000,000,000; the other defaults are
also their supported ceilings. Invalid limit objects raise `InputError`.
If scanning source terms would exceed `max_estimator_terms`, the report is
`UNESTIMABLE` with no graph bounds, and construction must remain blocked.

## Example

```python
import rydkit as rk

problem = rk.Problem(
    "vertex_cover",
    {
        "nodes": [{"id": "a"}, {"id": "b"}],
        "edges": [["a", "b"]],
    },
)
route = "vertex_cover/wmis_v1|udg"
report = rk.preflight(problem, route=route)
if report.status == "READY":
    reduced = rk.reduce(problem, route=route)
else:
    raise RuntimeError((report.status, report.reasons))
```

Reports include `reduction_config`; graph bounds remain conservative bounds of the
unreduced model, even when isolation is enabled.

Reports are frozen dataclasses and can be recorded with `dataclasses.asdict` and
`json.dumps`; no `save` method is provided. Caller type/limit configuration errors
can raise `InputError`; source, route or scale validation failures are generally
reported as `INVALID` with explicit reasons.
