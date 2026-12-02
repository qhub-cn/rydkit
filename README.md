# Rydkit

[<img src="https://polyformproject.org/strict.png" height="20" alt=""> PolyForm Strict 1.0.0](LICENSE) · [<img src="https://s3.dualstack.us-east-2.amazonaws.com/pythondotorg-assets/media/community/logos/python-logo-only.png" height="20" alt=""> CPython 3.11](docs/install.md)

**English** · [简体中文](README.zh-CN.md)

[Overview](#overview) · [Quick start](#quick-start) · [Results](#selected-results) · [Papers](docs/sdk/publications.md) · [Documentation](#documentation) · [Citation](#citation)

## Overview

![Rydkit — Rydberg Toolkit: model, reduce, simplify, solve with built-in or external candidates, and recover](assets/readme/rydkit-hero-v5.png)

**Problem reductions and verified graph simplification for neutral-atom optimization.**

Rydkit (Rydberg Toolkit) is a Python toolkit that connects combinatorial optimization problems to maximum-weight
independent set (MWIS) models on unit disk graphs (UDGs). Start from a source problem or an
existing UDG, simplify it, solve the resulting kernel, and recover a candidate for the original problem.
Use the built-in solvers or import a candidate from an external solver.

## Quick start

[Request an authorized trial](docs/trial.md) · [Acceptance examples](docs/trial.md#acceptance)

### Installation

Install the experimental **binary wheel with an offline signed license**, not source code.
Version `0.1.0b1+licensed.4` targets **CPython 3.11 / Linux x86_64** and has only been
validated on Ubuntu 24.04.2 (glibc 2.39). It is not a manylinux or cross-platform release.

Obtain the wheel, `constraints-linux-cp311.txt`, `INSTALL.txt` and `SHA256SUMS` from the
publisher, plus a separately issued customer license covering this version. The package is
delivered privately after a [trial request](docs/trial.md) is approved; it is not published
as a GitHub Release. Cloning this repository does not download the wheel or grant authorization.

Skip environment creation if `rydkit` already exists. Replace `RYDKIT_PREFIX` with the
prefix reported by `conda env list` and confirm the interpreter paths before installing.
Set `RYDKIT_PACKAGE_DIR` to the folder containing the four delivery files.

```bash
conda create -n rydkit python=3.11 pip -y
conda env list
RYDKIT_PREFIX=/absolute/path/to/envs/rydkit
conda run -n rydkit "$RYDKIT_PREFIX/bin/python" -c "import sys; print(sys.executable, sys.prefix)"
RYDKIT_PACKAGE_DIR=/absolute/path/to/licensed-package
(cd "$RYDKIT_PACKAGE_DIR" && sha256sum --check SHA256SUMS)
conda run -n rydkit "$RYDKIT_PREFIX/bin/python" -m pip install --only-binary=:all: \
  --constraint "$RYDKIT_PACKAGE_DIR/constraints-linux-cp311.txt" \
  "$RYDKIT_PACKAGE_DIR/rydkit-0.1.0b1+licensed.4-cp311-cp311-linux_x86_64.whl"
conda run -n rydkit "$RYDKIT_PREFIX/bin/python" -m pip check
conda run -n rydkit "$RYDKIT_PREFIX/bin/python" -m rydkit fingerprint > registration.json
# Send the registration privately; continue after receiving the matching license.
export RYDKIT_LICENSE_FILE=/absolute/path/to/customer-license.json
conda run -n rydkit "$RYDKIT_PREFIX/bin/python" -m rydkit --version
```

`compile` requires `reduce` and `simplify` authorization; the built-in solver also requires
`solve`. License checks run locally without an authorization server. Dependencies may still
need network access during installation. See the [installation and authorization guide](docs/install.md).

After the acceptance examples, [model your own scheduling problem](docs/sdk/from-your-problem.md), choose a route, check its size and interpret the recovered schedule.

### End-to-end example

The following example solves a maximum-clique problem with two adjacent vertices. `compile` performs reduction and simplification, `solve` uses SCIP to solve the kernel by default, and `decode` recovers the source solution and checks feasibility.

```python
import rydkit as rk

problem = rk.Problem(
    "maximum_clique",
    {
        "nodes": [{"id": "a"}, {"id": "b"}],
        "edges": [["a", "b"]],
    },
)

compiled = rk.compile(
    problem,
    route="maximum_clique/wmis_v1|udg",
)
result = rk.solve(compiled.kernel)

if result.solution is None:
    raise RuntimeError(result.reason)

decoded = rk.decode(compiled, result.solution)
print("status:", result.status)
print("feasible:", decoded.feasible, "objective:", decoded.objective_value)
```

The maximum clique is `{a, b}`, and the output is `status: optimal` and `feasible: True objective: 2`. The example simplifies the graph with RydSAS (Rydberg Graph Simplification via Adaptive Scheduling), solves it with SCIP and verifies the result in Python. The standard installation includes OR-Tools; the default solve budget is 10 seconds with one thread. Large-integer objectives receive an integer optimality recheck with CP-SAT; see the [SCIP guide](docs/sdk/solvers.md).

To run the stages separately, save `compiled` and load it later for solving or decoding:

```python
compiled.save("compiled.json")
loaded = rk.CompiledProblem.load("compiled.json")
```

The complete script, including saving and loading, is available in the [end-to-end example](examples/end_to_end.py).

### Importing external solutions

An external solver returns a vertex selection on the kernel. The following example uses a bit string to represent an external result and enables only the heavy-vertex rule. The cycle `a—b—c—d—a` remains in the kernel, while the separate edge `e—f` is simplified; decoding restores the selected original vertex.

```python
import rydkit as rk

graph = rk.UDG(
    1,
    (
        rk.Vertex("a", 0, 0, 1),
        rk.Vertex("b", 1, 0, 1),
        rk.Vertex("c", 1, 1, 1),
        rk.Vertex("d", 0, 1, 1),
        rk.Vertex("e", 3, 0, 2),
        rk.Vertex("f", 4, 0, 1),
    ),
)
compiled = rk.simplify(
    graph,
    config=rk.SimplificationConfig(strategy=rk.RydSAS(("builtin.heavy_vertex",))),
)

# The bit string follows compiled.kernel.vertex_ids order; this example selects a and c.
bits = "1010"
if set(bits) - {"0", "1"}:
    raise ValueError("Expected a binary string")
selected = tuple(
    vertex for vertex, bit in zip(compiled.kernel.vertex_ids, bits, strict=True) if bit == "1"
)
candidate = rk.KernelSolution(compiled.kernel.state_id, selected)
decoded = rk.decode(compiled, candidate)
print("vertices:", decoded.solution)
print("feasible:", decoded.feasible, "objective:", decoded.objective_value)
```

The recovered original vertices are `('a', 'c', 'e')`, with total weight `4`. The external bit string follows the exported kernel's vertex order. `decode` checks the candidate and restores original IDs and weights. For integration, use `compiled.export_kernel(...)` to export the kernel and save the matching `compiled` artifact; candidate file handling is shown in the [external-solution example](examples/external_solution.py).

### CLI quick start

The CLI supports `compile → solve → decode` workflows with JSON files for scripts and agents.
Using the environment path from installation:

```bash
conda run -n rydkit "$RYDKIT_PREFIX/bin/python" -m rydkit --help
```

See the [CLI guide](docs/sdk/cli.md) for a complete example, parameters and result checks.

## Selected results

Figures summarize historical experiments, not new measurements of the licensed binary; see [data scope](assets/readme/README.md).

### Reduction coverage

**58 problem types and 75 complete UDG routes** connect source modeling, geometric construction
and solution recovery. Routes use general-graph WMIS, QUBO or dedicated geometry, retaining
intermediate models, variable mappings and objective offsets. Exact geometry adaptation uses explicit
scaling; decoding restores source candidates and checks their feasibility.

| Route family | Complete routes | Construction |
|---|---:|---|
| WMIS | 10 | Source problem → General-graph MWIS → UDG |
| QUBO | 53 | Source problem → QUBO → UDG |
| Dedicated geometry | 12 | Source problem → Geometric components → UDG |

See the [reduction guide](docs/sdk/reductions.md)
for supported problems, route selection and input restrictions.

### Simplification and downstream solving

The following experiments compare KaMIS and RydSAS simplification and measure the effect of RydSAS preprocessing on subsequent SCIP solving time. Results use **16 source-problem categories from the historical test set, with one retained route per problem**. When both WMIS and QUBO routes are available, WMIS is retained; other problems keep their existing route. This gives 10 WMIS, 5 QUBO and 1 Direct Grid route, with 10 graphs per problem in each size group.

#### Simplification effectiveness and cost

The benchmark covered **640 graphs** in four size groups (n1000, n3000, n5000 and n7000). The overall vertex reduction rate rose from **23.50% with the project's KaMIS scheduler to 30.14% with RydSAS**, a gain of **6.64 percentage points**. Mean simplification time fell from **54.40 to 23.86 seconds per graph**. Total simplification time fell by **56.15%**.

![Simplification results for 16 problems and 640 graphs: KaMIS and RydSAS vertex reduction rates and mean workflow times across four size groups](assets/readme/reduction-performance-en.png)

Both configurations use the same 31 algorithm entries, rule parameters and Python verifier, with a 60-second simplification budget per graph. Vertex reduction is calculated from pooled counts as `1 − total kernel vertices / total original vertices`. Simplification time covers the full recorded run, including search, graph updates, verification and associated overhead. See the [summary by size](assets/readme/reduction/by-scale.csv), [summary by problem](assets/readme/reduction/by-problem.csv) and [statistical definitions](assets/readme/reduction/summary.json).

To evaluate your SDK on the same inputs, run the example on a graph and compare its kernel vertex count with the historical value in the manifest. [640 UDGs and manifest (ZIP)](data/RydSAS_16routes_640instances_UDG.zip) · [Example script](examples/run_rydkit_dataset.py) · [Instructions and data terms](data/README.md#english)

#### Solving performance

The SCIP experiment used the same routes and **160 paired n1000 instances**, with 10 pairs per problem class. In each of five runs per instance, SCIP solved the original graph and the RydSAS kernel generated in that run using identical settings.

1. **Prepare paired inputs**: retain the original UDG, generate its RydSAS kernel and independently replay the certificate. Save the certificate and recovery context.
2. **Use the same formulation and solver settings**: binary variables select vertices, adjacent vertices are mutually exclusive, and the objective maximizes selected vertex weight. Both configurations call SCIP through OR-Tools with identical parameters.
3. **Verify and recover**: check candidate independence and exact weights in Python. Lift the kernel candidate to the original graph, then decode the source solution and check feasibility.

Solve-stage timing covers model construction, the SCIP call and candidate checks. Simplification, certificate replay, solution recovery and additional optimality checks are timed separately. All 1,600 SCIP calls returned `OPTIMAL`. The SDK reported a final status of `optimal` in all five runs for 140 original graphs and 141 kernels.

For each instance, we took the median of the five solve-stage times separately for the original graph and its kernel. The curves count instances whose median time was at or below each threshold.

![Cumulative SCIP completions on n1000: 35 original-graph instances and 77 RydSAS-kernel instances completed within 10 seconds](assets/readme/scip-n1000-cumulative-en.png)

Within **10 seconds**, SCIP solved **35 original graphs and 77 kernels**, or **2.20 times** as many instances after simplification. Within **30 seconds**, the count rose from **105 to 125**.

![Per-instance solving-time reduction on n1000, with a median of 37.28%](assets/readme/scip-n1000-median-reduction-en.png)

The **median per-instance solve-time reduction was 37.28%**. Of the **160 pairs**, **139 (86.88%)** solved faster after simplification.

Each reduction is calculated as (original time − kernel time) / original time × 100%. The box spans the 25th–75th percentiles, the line inside marks the median, points represent individual instances, and whiskers show the observed range.

See the [graph simplification guide](docs/sdk/simplification.md) for scheduling, verification and solution recovery.

## Documentation

| Task | Guide or example |
|---|---|
| Browse all guides | [Documentation index](docs/README.md) |
| Check compatibility and troubleshoot failures | [Version and troubleshooting tables](docs/compatibility.md) |
| Use the CLI from scripts or agents | [CLI guide](docs/sdk/cli.md) |
| Select a problem and reduction route | [Reduction guide](docs/sdk/reductions.md) |
| Start directly from a UDG | [Complete UDG example](examples/direct_udg.py) |
| Configure simplification and solver budgets | [Policies](docs/sdk/policies.md) · [Solvers](docs/sdk/solvers.md) |
| Import external candidates | [Guide](docs/sdk/usage.md) · [Complete example](examples/external_solution.py) |
| Inspect API contracts and numeric inputs | [API reference](docs/sdk/api.md) |
| Check construction size before reduction | [Preflight](docs/sdk/preflight.md) |
| Understand the workflow | [Workflow overview](docs/sdk/architecture.md) |
| Report an issue | [Feedback guide](CONTRIBUTING.md) · [Security policy](SECURITY.md) |

Graph inputs use integers, `Fraction` values or exact decimal strings; coordinates, radius and weights
are evaluated exactly. See [graph inputs](docs/sdk/api.md#graph-inputs) for precision requirements and
[preflight limits](docs/sdk/preflight.md#preflight-limits) for vertex, edge, byte and scalar bounds.
The [artifact format index](docs/schemas/README.md) links each saved artifact to its JSON Schema.

## Citation

Beijing Zhongke Liangshu Technology Co., Ltd. *Rydkit (Rydberg Toolkit)* (0.1.0b1+licensed.4) [software]. Beijing, China. [Project repository](https://github.com/qhub-cn/rydkit).

Use the distribution version reported by `python -m rydkit --version`. For documentation or figures, also record the documentation commit from `git rev-parse HEAD`. Machine-readable metadata is in [CITATION.cff](CITATION.cff). See [project papers and references](docs/sdk/publications.md) for publication status.

## License

Copyright © 2026 Beijing Zhongke Liangshu Technology Co., Ltd., the licensor.

This repository provides documentation, examples and evaluation data. The core engine is distributed
separately as a closed-source binary. The [PolyForm Strict 1.0.0](LICENSE) terms apply to
the SDK source code and binary distributions. They do not restrict scripts you write
yourself to call the SDK, and you may copy and adapt the files in `examples/` and
`scripts/` as starting points for those scripts.

The graphs and manifest are available for local noncommercial evaluation and publication of evaluation results. Redistribution and commercial use require prior written permission. [Dataset license](data/LICENSE)

Obtain any additional authorization required for your use from the publisher.
An offline license file is a technical authorization mechanism, not a commercial contract.
For license inquiries, email [miaoran@qhub.cn](mailto:miaoran@qhub.cn); do not post license files in issues.
