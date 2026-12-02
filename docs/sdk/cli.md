# CLI and agent guide

Complete [binary installation and offline authorization](../install.md) and set `RYDKIT_LICENSE_FILE` before protected operations.

[Documentation](../README.md) · [Home](../../README.md)

The CLI runs noninteractively and exchanges JSON files. Use it for staged workflows, shell scripts
and agents; use the Python API when you need in-memory objects, direct UDG simplification
or preflight. CLI `compile` performs both reduction and simplification.

## Invocation and discovery

Install from the [home page](../../README.md#installation). In Bash, set `RYDKIT_PREFIX` to the
actual `rydkit` prefix returned by `conda env list`, then define:

```bash
rydkit_cli() { conda run -n rydkit "$RYDKIT_PREFIX/bin/python" -m rydkit "$@"; }
rydkit_cli --version
rydkit_cli --help
rydkit_cli compile --help
rydkit_cli solve --help
rydkit_cli decode --help
rydkit_cli problems
rydkit_cli routes maximum_clique
rydkit_cli algorithms
rydkit_cli rules
```

Installation also provides a `rydkit` console command. The explicit interpreter invocation above
avoids selecting a different Python installation through `PATH`. The function is a local shell
convenience, not an additional SDK command.

| Command | Output on standard output |
|---|---|
| `fingerprint` | Device registration JSON for a [private trial request](../trial.md#machine-fingerprint) |
| `problems` | JSON array of source problem descriptors |
| `routes PROBLEM` | JSON array of routes for that problem |
| `algorithms` | JSON array of candidate algorithms and their parameter metadata |
| `rules` | JSON array of independent verification rules |
| `compile` | JSON object with `stop_reason` and `statistics` |
| `solve` | JSON solve report, including when its status is `error` |
| `decode` | JSON decoded result, also written to `--output` |

`--help` and `--version` output plain text. Handled command failures normally print a diagnostic
to standard error instead of a JSON result. Keep stdout and stderr separate; wrapper or backend
diagnostics must not be treated as result records. For solving, use the explicit `--report` file
as the machine-readable record of a completed call.

## Complete workflow and parameters

The following Bash example includes the source input, a fresh output directory, compilation,
solving, report checks and decoding. Set `RYDKIT_PREFIX` as described above.
`set -e` stops the example when a command or result check fails. It requires no `jq`.

```bash
set -e
rydkit_cli() { conda run -n rydkit "$RYDKIT_PREFIX/bin/python" -m rydkit "$@"; }
RYDKIT_RUN=$(mktemp -d)
cat > "$RYDKIT_RUN/source.json" <<'JSON'
{"nodes": [{"id": "a"}, {"id": "b"}], "edges": [["a", "b"]]}
JSON

rydkit_cli routes maximum_clique
rydkit_cli compile --problem maximum_clique \
  --input "$RYDKIT_RUN/source.json" \
  --route 'maximum_clique/wmis_v1|udg' \
  --output "$RYDKIT_RUN/compiled.json" --kernel-out "$RYDKIT_RUN/kernel.json"
rydkit_cli solve --compiled "$RYDKIT_RUN/compiled.json" \
  --output "$RYDKIT_RUN/solution.json" --report "$RYDKIT_RUN/report.json"
conda run -n rydkit "$RYDKIT_PREFIX/bin/python" -c \
  'import json, sys; r=json.load(open(sys.argv[1])); print(r["status"], r["reason"]); sys.exit(0 if r["has_solution"] is True else 1)' \
  "$RYDKIT_RUN/report.json"
rydkit_cli decode --compiled "$RYDKIT_RUN/compiled.json" \
  --solution "$RYDKIT_RUN/solution.json" --output "$RYDKIT_RUN/decoded.json"
conda run -n rydkit "$RYDKIT_PREFIX/bin/python" -c \
  'import json, sys; r=json.load(open(sys.argv[1])); print(r["feasible"], r["objective_value"]); sys.exit(0 if r["feasible"] is True else 1)' \
  "$RYDKIT_RUN/decoded.json"
```

The recovered maximum clique has objective `2`. `RYDKIT_RUN` retains the input and all artifacts.
A zero exit code alone does not establish that a candidate exists or is optimal: check
`has_solution` before decoding and `feasible` afterwards.

The [maximum clique field table](problems.md#graph-selection) documents `nodes`, `edges` and the default vertex weight used above.
For fields, JSON examples and decoded solutions across 22 common problem types, use the [input guide index](problems.md#find-a-model).
The [complete catalog](problem-catalog.md) lists routes and input limits for all 58 problem types.
Quote route IDs such as `'maximum_clique/wmis_v1|udg'` because the
literal `|` belongs to the route name. Discover routes rather than inventing IDs.

| Command | Required arguments | Optional arguments and defaults |
|---|---|---|
| `compile` | `--problem`, `--input`, `--route`, `--output` | `--kernel-out`; `--coordinate-scale 1`; `--strategy RydSAS` (`RydSAS` or `KaMIS`); `--algorithms ID [ID ...]`; `--algorithm-parameters FILE`; `--simplification-seconds 60`; `--replay-seconds 60` |
| `solve` | `--compiled`, `--output` | `--report`; `--solver scip` (`scip`, `cp-sat`, `exact`); `--time-limit-seconds 10`; `--num-workers 1`; `--random-seed 0`; `--max-vertices 24` |
| `decode` | `--compiled`, `--solution`, `--output` | None |

`compile` accepts `--source-preprocessing` / `--no-source-preprocessing` and
`--reduction-simplification` / `--no-reduction-simplification`, both disabled by
default. The first controls optional source shrinking; the second enables only
QUBO isolated-variable minimization. UDG simplification remains independent.

`--max-vertices` applies only to `exact`; worker count and random seed configure SCIP or CP-SAT.
CLI time options accept integers. Simplification and replay have separate budgets; each sets
both wall and CPU limits for its stage. Solver time is a separate budget. These are cooperative
limits, not a hard deadline for the entire process. Set an outer process timeout for automation.
See [policies](policies.md) and [solver behavior](solvers.md).

Without `--algorithms`, all default algorithms are selected. With it, supply one or more IDs;
KaMIS normalizes their execution order to its fixed priority. `--algorithm-parameters` reads a
JSON object mapping selected algorithm IDs to parameter objects. Use `algorithms` to discover
names and limits. The CLI cannot express the Python API's empty algorithm tuple.

## Files and JSON contracts

| File | Producer and consumer | Format |
|---|---|---|
| `source.json` | Caller → `compile --input` | Source problem payload; selected by `--problem` |
| `compiled.json` | `compile --output` → `solve/decode --compiled` | [Compiled problem, v3](../schemas/v3/compiled-problem.schema.json); contains recovery context |
| `kernel.json` | `compile --kernel-out` → external integration | [Certified kernel, v3](../schemas/v3/certified-kernel.schema.json); retain its matching compiled artifact |
| `solution.json` | `solve --output` or external adapter → `decode --solution` | [Kernel solution, v3](../schemas/v3/kernel-solution.schema.json) |
| `report.json` | `solve --report` → caller | [Solve report, v3](../schemas/v3/solve-report.schema.json); not a candidate |
| `decoded.json` | `decode --output` → caller | [Decoded result, v3](../schemas/v3/decoded-problem-solution.schema.json) |

Create output parent directories first. Input and output paths within a command must be distinct,
including aliases of the same file. Existing output files can be replaced. Writes are atomic per
file, not a transaction over all files: a later write failure can leave an earlier artifact saved.
When a solve produces no candidate, it does not write or remove `--output`; an old candidate may
remain. Use a fresh directory per attempt and inspect that attempt's report before decoding.

A report's `objective_value` describes the **kernel** candidate. It is `null` without a candidate;
otherwise it is exact, for example:

```json
{"type": "Fraction", "numerator": "2", "denominator": "1"}
```

Decoded `solution`, `objective_value` and `validation_results` use the SDK's tagged JSON encoding.
A tuple is encoded as `{"type":"tuple","items":[...]}`; do not assume solutions are plain arrays
or exact objectives are floating-point numbers. `feasible` is a JSON boolean or `null`.
Use the decoded objective for the original problem; adding an offset to the kernel objective
is not a general substitute for decoding. See [API contracts](api.md).

## Status, errors and automation

| Exit code | Meaning |
|---|---|
| `0` | Command completed; for `solve`, this includes non-error statuses without a candidate |
| `1` | Solver report status `error`, output write failure, or another handled SDK/system failure |
| `2` | Argument parsing, input, route, geometry, decoding, serialization or solver exception handled as a usage/data error |

Exit codes describe execution, not mathematical conclusions. A process killed by an outer timeout
may have neither a CLI-defined exit code nor a complete report. Decode can finish with code `0`
even when the recovered source candidate is infeasible or feasibility is undetermined.

| Solve `status` | Candidate handling |
|---|---|
| `optimal` | Candidate present; solver reports optimality within its documented checks |
| `feasible` | Candidate present; optimality not established |
| `timeout` | May have a candidate; inspect `has_solution` |
| `unknown`, `skipped` | No candidate; inspect `reason` and `diagnostics` |
| `error` | No candidate; CLI returns `1` |

An agent should follow this sequence:

1. Record version, arguments and source input; allocate a fresh directory for each attempt.
2. Discover the problem and route; compile and retain `stop_reason`, `statistics` and artifacts.
3. Solve with explicit time, seed and worker settings; capture exit code, stdout and stderr separately.
4. On failure or missing report, retain diagnostics and stop that attempt. Otherwise inspect the
   current report's `status`, `reason`, `diagnostics` and `has_solution`.
5. Decode only a candidate from that run, paired with its original compiled artifact. An empty
   vertex selection can be a valid candidate; `has_solution` is the check, not vertex count.
6. Require `feasible is True` before describing the source candidate as feasible. Report solver
   status and decoded objective separately; inspect `validation_results` for source checks.

For subprocess integrations, pass arguments as an array (for example, `[python_path, "-m",
"rydkit", "routes", "maximum_clique"]`) rather than assembling a shell command. Use an explicit
working directory and a timeout; retain logs when retrying with a larger budget. Simplification
verification, experimental reduction status, solver optimality and source feasibility remain
separate claims. CLI success is not a formal optimality certificate.

## External candidates and Python boundaries

`compile --kernel-out` exports the kernel. An external candidate must use that kernel's state ID
and active vertex IDs. The CLI accepts a serialized `KernelSolution` in `decode --solution`;
it has no command to import a raw bit string.

For a bit string returned by an external solver, save it as `bits.txt` in the same run directory.
Its order must match `compiled.kernel.vertex_ids`. Save the following as `import_bits.py`:

```python
import sys
from pathlib import Path

import rydkit as rk

run = Path(sys.argv[1])
compiled = rk.CompiledProblem.load(run / "compiled.json")
bits = (run / "bits.txt").read_text().strip()
if set(bits) - {"0", "1"} or len(bits) != len(compiled.kernel.vertex_ids):
    raise ValueError("Expected one binary digit per kernel vertex")
selected = tuple(
    vertex for vertex, bit in zip(compiled.kernel.vertex_ids, bits, strict=True) if bit == "1"
)
rk.KernelSolution(compiled.kernel.state_id, selected).save(run / "external-solution.json")
```

Then, in the Bash session used for the complete workflow above:

```bash
conda run -n rydkit "$RYDKIT_PREFIX/bin/python" import_bits.py "$RYDKIT_RUN"
rydkit_cli decode --compiled "$RYDKIT_RUN/compiled.json" \
  --solution "$RYDKIT_RUN/external-solution.json" --output "$RYDKIT_RUN/external-decoded.json"
```

Serialization alone does not verify independence or feasibility; decode checks the candidate,
restores the source solution and reports feasibility. Inspect `external-decoded.json` as above.
Do not relabel a candidate from another kernel with the current state ID.
See the [external-solution example](../../examples/external_solution.py) for a complete demonstration.

Direct UDG simplification uses `rk.simplify`; size estimation uses [preflight](preflight.md).
These currently require the Python API and do not have corresponding CLI subcommands.
