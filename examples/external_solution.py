"""Import an external bit string for a kernel and recover original vertex IDs."""

from pathlib import Path
from tempfile import TemporaryDirectory

import rydkit as rk


def main() -> None:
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

    # Stand-in for an external result, in compiled.kernel.vertex_ids order.
    bits = "1010"
    if set(bits) - {"0", "1"}:
        raise ValueError("Expected a binary string")
    selected = tuple(
        vertex for vertex, bit in zip(compiled.kernel.vertex_ids, bits, strict=True) if bit == "1"
    )
    candidate = rk.KernelSolution(compiled.kernel.state_id, selected)

    # Keep this compiled artifact with its exported kernel and returned candidate.
    with TemporaryDirectory() as folder:
        compiled.save(Path(folder) / "compiled.json")
        compiled.export_kernel(Path(folder) / "kernel.json")
        path = Path(folder) / "solution.json"
        candidate.save(path)
        loaded = rk.CompiledProblem.load(Path(folder) / "compiled.json")
        decoded = rk.decode(loaded, rk.KernelSolution.load(path))

    if decoded.feasible is not True or decoded.objective_value != 4:
        raise RuntimeError("Unexpected trial example result")

    print("vertices:", decoded.solution)
    print("feasible:", decoded.feasible, "objective:", decoded.objective_value)


if __name__ == "__main__":
    main()
