# The default SCIP solver

The standard workflow reduces the problem, simplifies its graph with `RydSAS`, solves the kernel with SCIP and checks and recovers the candidate in Python. An existing UDG starts at simplification. Choosing `KaMIS` leaves the solver selection independent. Use compile for reduction and simplification, solve for the kernel and decode for recovery.

The standard installation includes `ortools>=9.12,<10` and calls SCIP through OR-Tools MPSolver. No separate SCIP executable is required. The backend loads on demand. A missing dependency or an OR-Tools build without SCIP raises an explicit error.

## Python and CLI

`rk.solve(compiled.kernel)` defaults to `ScipSolver(time_limit_seconds=10, num_workers=1, random_seed=0)`. To allow more time, supply a solver explicitly.

```python
import rydkit as rk
from rydkit.solvers import ScipSolver

compiled = rk.CompiledProblem.load("compiled.json")
result = rk.solve(compiled.kernel, solver=ScipSolver(time_limit_seconds=60))
result.save_report("report.json")
if result.solution is not None:
    result.solution.save("solution.json")
    decoded = rk.decode(compiled, result.solution)
    print(result.status, decoded.feasible, decoded.objective_value)
```

See the [end-to-end](../../examples/end_to_end.py) and [direct UDG](../../examples/direct_udg.py) examples. The CLI also defaults to SCIP. The following command is equivalent to specifying `--solver scip`.

```bash
python -m rydkit solve --compiled compiled.json --time-limit-seconds 60 \
  --output solution.json --report report.json
```

The defaults for `--num-workers` and `--random-seed` are 1 and 0. `--max-vertices` applies only to `--solver exact`. Python callers can pass an `ExactSolver` or `CpSatSolver` from rydkit.solvers.

## Model, budget and checks

One binary variable selects each vertex. Adjacent vertices cannot both be selected. The objective maximizes total selected weight. Adjacency uses exact coordinates and includes distances equal to the radius. Rational weights are converted to integers and divided by their common factor. The reduced coefficients must sum to at most `2**53 - 1`. The report records the conversion unit and `objective_value` retains exact kernel weight units.

Zero gap limits still allow floating-point comparison tolerances. For coefficient sum S, SCIP sets `numerics/epsilon` to `min(1e-12, 0.01 / max(1, S))` to distinguish close weights. LP feasibility and dual tolerances retain their supported settings to avoid backend tolerance fallback. Inputs exceeding the coefficient limit return an error before search. See the [SCIP numerical FAQ](https://www.scipopt.org/scip/doc/html/FAQ.php).

When `S > 10**8` and SCIP reports optimal, CP-SAT independently asks whether an independent set can improve the incumbent by at least one integer unit. It rebuilds the graph with integer constraints, independently of SCIP’s edge cache, bound and floating-point gap. An infeasible improvement confirms optimality. A better candidate or an incomplete recheck retains the validated SCIP candidate with feasible and reason `optimality_disproved` or `optimality_not_verified`, respectively. A candidate attaining total graph weight is confirmed directly by that exact upper bound.

Time limits must be finite and nonnegative. Worker count is a positive int32 and seed a nonnegative int32. Modeling, SCIP and the integer recheck each receive the remaining shared budget. A zero budget, exhaustion during modeling or less than one millisecond remaining returns unknown without a candidate. Relative and absolute gaps are zero and the LP uses one thread. `Budget` checks are cooperative and candidate validation completes. A hard deadline requires external supervision.

| Status | Interpretation |
|---|---|
| `optimal` | SCIP reported optimal and the candidate passed exact checks, including the independent recheck when required. |
| `feasible` | Checked candidate available, optimality unresolved. |
| `unknown` | No candidate. Inspect the reason and diagnostics. Source feasibility remains open. |
| `error` | Backend error, unsupported range or failed candidate check. No candidate. |

Candidate validation recomputes independence and exact weight and checks the binary values and objective returned by SCIP. Python replays simplification certificates and recovers the source solution. Ordinary-range optimal is a numerical solver status. The large-integer recheck does not generate a formal proof certificate.

The v3 report records SCIP/OR-Tools versions, parameters, kernel fingerprint, raw status and separate modeling, solve, candidate-check and integer-recheck times. Read `optimality_check` for the method and outcome and the top-level status for the final result. `raw_status` preserves SCIP’s answer. Floating-point best bounds are diagnostic. Kernel candidates use strict v3. With no candidate the CLI leaves any previous solution file in place. Read `has_solution` from this run’s report. An error exits with 1, while a feasible or unknown run can exit with 0.

Lifting a nonoptimal feasible v3 kernel candidate can add nonnegative gain. Compare the recovered original graph or source objective from decode. Adding the kernel weight to the offset can give a different value. See the [API](api.md).
