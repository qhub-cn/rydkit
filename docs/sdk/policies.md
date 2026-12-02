# Simplification policies

`SimplificationConfig()` defaults to `RydSAS()`. Both `KaMIS()` and `RydSAS()` enable all 31 current candidate algorithms. Query `list_simplification_algorithms()` for identifiers, parameter limits and corresponding verification rules. The independent verifier supports 30 current rules.

```python
import rydkit as rk

config = rk.SimplificationConfig(
    strategy=rk.RydSAS(),
    budget=rk.Budget(wall_seconds=60, cpu_seconds=60),
    replay_budget=rk.Budget(wall_seconds=5, cpu_seconds=5),
)
```

An empty algorithm tuple retains the input kernel. Select algorithms with `KaMIS(("builtin.zero",))` or `RydSAS(("builtin.zero",))`. Overrides must refer to selected algorithms; duplicates, unknown identifiers and out-of-range values are rejected.

KaMIS applies normalized rule priorities. RydSAS protects inexpensive closure work while scheduling bounded exploration by observed gain and cost. Each accepted proposal is checked transactionally; the final certificate is independently replayed from the original graph.

Wall time, process CPU, process memory, certificate size and cancellation have distinct stop diagnostics. A single algorithm finding no progress is not a global fixed point. Exhausted budgets return only an independently replayed prefix; failed replay raises an error.

In one-shot `simplify` / `compile`, `budget` covers search and step verification;
`replay_budget` is additional. Solver budgets are separate from simplification budgets.

Policies run through `simplify` / `compile`. Retired policies and their saved statistics are rejected.
