# User-facing workflow

[Documentation](../README.md) · [Binary installation](../install.md)

This page describes public interfaces, not the private module structure or build process.

1. Create a `Problem` or supply an existing `UDG`.
2. `reduce` selects an experimental route and constructs a UDG.
3. `simplify` validates accepted transformations and produces a kernel with recovery context.
4. `solve` produces a candidate, or an external solver supplies one.
5. `decode` checks the candidate and recovers the original problem solution.

`compile` combines reduction and simplification. Keep the full compiled artifact alongside
its exported kernel and candidate. Do not mix candidates from different kernel states.
See [API](api.md), [CLI](cli.md) and [external solutions](usage.md).

The engine executes locally as native extensions. Authorization is checked locally using
the separately issued signed license; no private service is required for computation.
See the [feature permissions](../install.md#authorization).

The repository contains selected guides, diagrams and data summaries, not a complete
research reproduction bundle. Core code, private proof files, signing keys and customer
licenses are not included. JSON schemas document artifact formats; they are not algorithm
implementations or mathematical correctness certificates.

Record reduction status, simplification verification, solver status and source feasibility separately. See [reductions](reductions.md), [simplification](simplification.md), [solvers](solvers.md) and [data scope](../../assets/readme/README.md).
