"""Simplify, solve and decode a direct UDG with the default configuration."""

import rydkit as rk


def main() -> None:
    graph = rk.UDG(
        1,
        tuple(
            rk.Vertex(name, x, y, weight)
            for name, x, y, weight in (
                ("a", 0, 0, 1),
                ("b", 1, 0, 1),
                ("c", 1, 1, 1),
                ("d", 0, 1, 1),
                ("e", 3, 0, 2),
                ("f", 4, 0, 1),
            )
        ),
    )
    compiled = rk.simplify(graph)
    result = rk.solve(compiled.kernel)
    if result.solution is None:
        raise RuntimeError(result.reason)
    decoded = rk.decode(compiled, result.solution)
    if decoded.feasible is not True or decoded.objective_value != 4:
        raise RuntimeError("Unexpected direct-UDG solution")
    print(result.status, decoded.solution, decoded.objective_value)


if __name__ == "__main__":
    main()
