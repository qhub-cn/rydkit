# Figure and data scope

These are selected figures and aggregate or per-instance tables linked by the public
guides. They describe historical experiments, not a fresh benchmark of the offline-licensed
binary. No performance gain from compilation or authorization is claimed.

The 640 input UDGs and instance manifest used for the simplification comparison are available for local noncommercial evaluation. The example runs an installed SDK on those graphs. Reproducing the complete historical experiments also requires the original generators, internal scripts, logs and proofs, which are outside this collection. [Dataset and usage](../../data/README.md#english) · [Data license](../../data/LICENSE)

In `reduction/instances-by-problem.csv`, the private server `source_path` column has
been removed. Numerical measurements, instance identifiers and existing hashes are retained.
Those hashes identify historical inputs or result records. The tables retain the
original measurements.

Example JSON/SVG pairs in [reduction examples](../../docs/sdk/reduction-examples/)
illustrate particular instances; they do not establish correctness for all inputs.
Report reduction status, simplification verification, solver status and original-problem
feasibility separately. See [reductions](../../docs/sdk/reductions.md) and
[simplification](../../docs/sdk/simplification.md).
