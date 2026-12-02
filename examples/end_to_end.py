"""Compile a maximum-clique problem, save/load it, solve the kernel and decode."""

from pathlib import Path
from tempfile import TemporaryDirectory

import rydkit as rk


def main() -> None:
    problem = rk.Problem(
        "maximum_clique",
        {"nodes": [{"id": "a"}, {"id": "b"}], "edges": [["a", "b"]]},
    )
    compiled = rk.compile(problem, route="maximum_clique/wmis_v1|udg")

    # The saved file retains the reduction context, kernel and certificate.
    with TemporaryDirectory() as folder:
        path = Path(folder) / "compiled.json"
        compiled.save(path)
        loaded = rk.CompiledProblem.load(path)
        result = rk.solve(loaded.kernel)
        if result.solution is None:
            raise RuntimeError(result.reason)
        decoded = rk.decode(loaded, result.solution)

    if decoded.feasible is not True or decoded.objective_value != 2:
        raise RuntimeError("Unexpected trial example result")

    print("status:", result.status)
    print("feasible:", decoded.feasible, "objective:", decoded.objective_value)


if __name__ == "__main__":
    main()
