# Version compatibility and troubleshooting

[Documentation](README.md) · [Installation and authorization](install.md) · [Artifact schemas](schemas/README.md) · [CLI](sdk/cli.md)

This page covers the experimental distribution **`0.1.0b1+licensed.4`**. On upgrade, check the package, license, artifact format and runtime together. Each version below identifies a different part of the system.

## Compatibility

| Where to check | Current value | Meaning for upgrades |
|---|---|---|
| CLI --version or importlib.metadata.version("rydkit") | 0.1.0b1+licensed.4 | Distribution identifier required by the license. Register for an RKL-1 license when upgrading. Updating the docs or cloning the repository leaves the installed wheel untouched. |
| rydkit.__version__ and compiled sdk_version | 0.1.0.dev0 | SDK serialization identifier retained for compatibility. Insufficient to identify a licensed build. |
| Outer artifact `schema_version` | v3 | Graphs, compiled artifacts, certificates, certified kernels, candidates, solve reports and decoded results use v3. Regenerate v1, v2, sdk-v1 and sdk-v2 artifacts from source input and obtain candidates for their new kernels. Ordinary source JSON is unaffected. |
| Inner context.contract | v1 or v2 | Identifies reduction semantics. v2 records reduction_config. Historical v1 means `source_preprocessing`=True and `reduction_simplification`=False. The v3 envelope permits both. Preserve the inner version. |
| Wheel and runtime | CPython 3.11, Linux x86_64 | Validated only on Ubuntu 24.04.2 with glibc 2.39 and CPython 3.11.16. This wheel has no manylinux tag or public engine build fallback. Older Linux, Python 3.12+, Windows, macOS and ARM have no compatibility commitment. |

Use to_wire_graph() in place of to_v1_graph(). Editing version strings, directory names or candidate `state_id` does not migrate data. Schema validation checks structure. Separately load the artifact, replay its certificate, check the candidate and verify source feasibility. Timing, benchmark and preflight estimator versions are independent. See [artifacts](schemas/README.md), [reduction configuration](sdk/reductions.md) and [historical v3 artifact build notes](releases/v0.1.0.dev0+licensed.3.md).

## Troubleshooting

The checks below are numbered for reference. Set up the environment first and use paths from the current run.

| Symptom | Likely cause | Check | Action |
|---|---|---|---|
| `LicenseError` on protected calls, sometimes wrapped in `SerializationError` on load | License missing, modified, inactive, expired, or wrong version, feature or machine | [D1](#d1), [D2](#d2) and the local cause | Set `RYDKIT_LICENSE_FILE` for the running process and confirm the version and features with the publisher. Compile needs reduce and simplify. Loading a reduced artifact needs reduce even for decode. Solve also needs solve permission. Request reissue as needed. A successful version query does not exercise these features. |
| Wheel rejected, native import fails, or `UnsupportedPlatformError` | ABI, CPU, runtime library or process resource accounting mismatch | [D1](#d1), starting with the SDK-independent probe | Use the supported runtime and supplied constraints. Check the target host. Renaming wheels or ignoring tags cannot make a compatible binary. Verify older Linux separately. |
| `GeometryError` for precision/range, or `InputError` on a float | Adapted coordinates/radius or original weights exceed five exact decimal places or magnitude 1,000,000,000 | [D4](#d4), [numeric input reference](sdk/api.md#graph-inputs) | Use integers, Fraction or exact decimal strings. A positive integer scale changes coordinates and radius together and may exceed the magnitude ceiling. Weights stay unscaled. Avoid rounding. For solver range failures see [solver diagnostics](sdk/solvers.md). |
| `SerializationError` loading a saved file | Old envelope, wrong kind, inconsistent contents or wrapped authorization/replay failure | [D3](#d3), [D1](#d1) and the exception cause | Recompile old artifacts from source, re-export the kernel and generate matching candidates. For v3, inspect permission, integrity and replay. |
| Solve exits 0 but no new candidate, or an old solution.json remains | unknown, skipped, timeout without candidate or exhausted budget. The CLI preserves old candidate files when no new candidate exists. | [D5](#d5) | Use a fresh output directory per run. Decode only with this run’s `has_solution`=true. Use reason to adjust time, exact solver vertex limit or backend. Investigate error diagnostics. An empty selection can be valid. |
| `VerificationError` on final replay, no compiled result | Replay budget exhausted or step/state integrity failed | [D6](#d6) and this run’s stderr/exception | On confirmed budget exhaustion, increase replay_budget/--replay-seconds or reduce simplification work. Investigate integrity failures. Keep replay enabled. |

## Diagnostic commands

Use conda env list to locate the installed `rydkit` environment prefix. Substitute the path and confirm the interpreter. These Bash functions abbreviate the explicit interpreter invocation and require no jq.

```bash
conda env list
RYDKIT_PREFIX=/absolute/path/to/envs/rydkit
conda run -n rydkit "$RYDKIT_PREFIX/bin/python" -c \
  'import sys; print(sys.executable, sys.prefix); assert sys.prefix == sys.argv[1]' "$RYDKIT_PREFIX"
rk_python() { conda run -n rydkit "$RYDKIT_PREFIX/bin/python" "$@"; }
rydkit_cli() { rk_python -m rydkit "$@"; }
```

<a id="d1"></a>
### D1 — Versions and runtime

The first command inspects platform and distribution metadata without importing the SDK. Use it even when import fails.

```bash
rk_python -c 'import sys, platform; from importlib.metadata import version; print("python:", sys.version); print("executable:", sys.executable); print("prefix:", sys.prefix); print("platform:", platform.system(), platform.machine(), platform.libc_ver()); print("distribution:", version("rydkit"))'
rydkit_cli --version
rk_python -c 'import rydkit as rk; print("sdk_version:", rk.__version__); print("module:", rk.__file__)'
```

On a version mismatch, check the wheel and constraints against the [installation guide](install.md). If the module path unexpectedly points to a source tree, inspect the working directory, environment and PYTHONPATH.

<a id="d2"></a>
### D2 — License path and clock

This probe only tests whether the process is configured with a readable file. It prints no contents and does not check the signature or permissions. Ask the publisher to check version, features, UTC validity and machine binding for the failing operation.

```bash
if [ -n "${RYDKIT_LICENSE_FILE:-}" ] && [ -r "$RYDKIT_LICENSE_FILE" ]; then
  printf '%s\n' 'license file: configured and readable'
else
  printf '%s\n' 'license file: unset or unreadable'
fi
date -u '+%Y-%m-%dT%H:%M:%SZ'
```

<a id="d3"></a>
### D3 — JSON artifact header

```bash
rk_python -c 'import json, sys; d=json.load(open(sys.argv[1])); print({k: d.get(k) for k in ("kind", "schema_version", "sdk_version")}); c=d.get("context"); print("context.contract:", c.get("contract") if isinstance(c, dict) else None)' compiled.json
```

Use the same command on other JSON artifacts such as solution.json. Interpret missing fields according to the file kind. Ordinary source input has no artifact version. The probe reads only selected metadata without loading the SDK artifact, replaying a certificate or displaying source data and recovery context.

<a id="d4"></a>
### D4 — Numeric and construction preflight

The command checks source JSON for maximum_clique. For another problem, replace the kind, route and scale. Match the actual reduction settings. This example uses default settings and scale 1.

```bash
rk_python -c 'import json, sys, rydkit as rk; p=rk.Problem(sys.argv[1], json.load(open(sys.argv[2]))); r=rk.preflight(p, route=sys.argv[3], coordinate_scale=int(sys.argv[4])); print(r.status); print(r.reasons)' \
  maximum_clique source.json 'maximum_clique/wmis_v1|udg' 1
```

[Preflight](sdk/preflight.md) is a Python API for the listed routes. `UNSUPPORTED` can mean no estimator. `UNESTIMABLE` can mean numeric validity could not be proved. For direct UDGs see [coordinate scaling](sdk/api.md#coordinate-scaling).

<a id="d5"></a>
### D5 — Current solve report

```bash
rk_python -c 'import json, sys; r=json.load(open(sys.argv[1])); print({k: r.get(k) for k in ("status", "reason", "diagnostics", "has_solution")}); sys.exit(0 if r.get("has_solution") is True else 1)' report.json
```

Read the report from this solve --report invocation. Stop if the command fails or the report is missing. A nonzero exit from this check means no confirmed current candidate. Source feasibility remains open. See the [CLI workflow](sdk/cli.md).

<a id="d6"></a>
### D6 — Replay budgets

```bash
rydkit_cli compile --help
rk_python -c 'import rydkit as rk; c=rk.SimplificationConfig(); print("search:", c.budget); print("replay:", c.replay_budget)'
```

The second command shows defaults. Check the caller’s actual settings too. Search and replay each default to 60 seconds of wall and CPU. `Budget` also limits memory and certificate size. Zero allows no work. For confirmed replay time exhaustion, retry compile with a fresh output path and e.g. --replay-seconds 120, or use `rk.SimplificationConfig(replay_budget=rk.Budget(wall_seconds=120, cpu_seconds=120))`. Search exhaustion can yield a replayed prefix. Replay failure yields no compiled result. These are cooperative budgets. See [Budget](sdk/api.md#simplificationconfig-and-budget).

For [feedback](../CONTRIBUTING.md), give the version, platform, failing operation and a minimal non-confidential example. Omit licenses, full artifacts and unreviewed debug logs.
