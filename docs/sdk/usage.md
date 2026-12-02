# External solutions and more usage

Complete [binary installation and offline authorization](../install.md) and set `RYDKIT_LICENSE_FILE` before protected operations.

[Documentation](../README.md)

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

The recovered original vertices are `('a', 'c', 'e')`, with total weight `4`. The external bit string follows the exported kernel's vertex order. `decode` checks the candidate and restores original IDs and weights. For integration, use `compiled.export_kernel(...)` to export the kernel and save the matching `compiled` artifact; candidate file handling is shown in the [external-solution example](../../examples/external_solution.py).

## More usage

For an existing UDG, call `rk.simplify(graph)` and then solve with `rk.solve(compiled.kernel)`; see the [direct UDG example](../../examples/direct_udg.py). The CLI `solve` command also defaults to SCIP. Select other backends with `--solver cp-sat` or `--solver exact`; in Python, specify the solver through `rk.solve(..., solver=...)`. See the [API](api.md).

In the installation and subsequent commands, `python` means the interpreter in the `rydkit` environment, which can be invoked with `conda run -n rydkit "$RYDKIT_PREFIX/bin/python"`. See [Problem reductions](reductions.md) for catalog and route queries. View the complete CLI options with:

```bash
python -m rydkit --help
```

See the [CLI and agent guide](cli.md) for the complete file workflow, JSON output and automation contracts.
