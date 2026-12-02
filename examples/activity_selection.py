"""Select compatible activities; explicitly preflight, retry, and decode.

Run with --output-dir pointing to a new directory. See docs/sdk/from-your-problem.md.
"""

import argparse
from dataclasses import asdict
from importlib.metadata import version
from itertools import combinations
import json
from pathlib import Path

import rydkit as rk
from rydkit.solvers import ScipSolver


# Half-open intervals [start, end), in hours. Scores are additive business values.
ACTIVITIES = {
    "A": (9, 11, 8),
    "B": (10, 12, 6),
    "C": (11, 13, 5),
    "D": (12, 14, 4),
    "E": (14, 15, 3),
}
ROUTE = "maximum_clique/wmis_v1|udg"
SCALE = 1


def compatible(a: str, b: str) -> bool:
    start_a, end_a, _ = ACTIVITIES[a]
    start_b, end_b, _ = ACTIVITIES[b]
    return end_a <= start_b or end_b <= start_a


def make_problem() -> rk.Problem:
    return rk.Problem(
        "maximum_clique",
        {
            "nodes": [
                {"id": name, "weight": score}
                for name, (_, _, score) in ACTIVITIES.items()
            ],
            # Clique edges mean compatibility, not conflict.
            "edges": [[a, b] for a, b in combinations(ACTIVITIES, 2) if compatible(a, b)],
        },
    )


def save_json(path: Path, data: object) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main(output: Path) -> None:
    # A new directory keeps this run's reports and candidates together.
    output.mkdir(parents=True, exist_ok=False)
    problem = make_problem()
    reduction = rk.ReductionConfig(
        source_preprocessing=False, reduction_simplification=False,
    )
    save_json(output / "run.json", {
        "distribution_version": version("rydkit"),
        "sdk_version": rk.__version__,
        "activities": ACTIVITIES,
        "route": ROUTE,
        "coordinate_scale": SCALE,
        "reduction": asdict(reduction),
    })

    # Deliberately fail a conservative bound, without constructing a graph.
    tight = rk.preflight(
        problem, route=ROUTE, coordinate_scale=SCALE, reduction=reduction,
        limits=rk.PreflightLimits(max_vertices=20),
    )
    save_json(output / "preflight-tight.json", asdict(tight))
    print("tight preflight:", tight.status, tight.reasons)
    if tight.status != "LIMIT_EXCEEDED":
        raise RuntimeError("Expected the tutorial's 20-vertex preflight failure")

    # This tiny example fits our revised local allowance; all other ceilings remain.
    report = rk.preflight(
        problem, route=ROUTE, coordinate_scale=SCALE, reduction=reduction,
        limits=rk.PreflightLimits(max_vertices=64, max_edges=256, max_graph_bytes=65536),
    )
    save_json(output / "preflight.json", asdict(report))
    print("preflight:", report.status, "vertices <=", report.vertices_upper_bound,
          "edges <=", report.edges_upper_bound)
    if report.status != "READY":
        raise RuntimeError((report.status, report.reasons))

    reduced = rk.reduce(
        problem, route=ROUTE, coordinate_scale=SCALE, reduction=reduction,
    )
    print("UDG:", len(reduced.graph.nodes), "vertices,", len(reduced.graph.edges), "edges")
    config = rk.SimplificationConfig(
        budget=rk.Budget(wall_seconds=5, cpu_seconds=5),
        replay_budget=rk.Budget(wall_seconds=2, cpu_seconds=2),
    )
    # Pass the full reduction result, retaining its decoding context and scale.
    compiled = rk.simplify(reduced, config=config)
    compiled.save(output / "compiled.json")
    save_json(output / "simplification-config.json", asdict(config))
    print("kernel:", len(compiled.kernel.vertex_ids), "stop:", compiled.stop_reason)

    # A deterministic no-candidate exercise: zero is not an unlimited budget.
    first = rk.solve(compiled.kernel, solver=ScipSolver(time_limit_seconds=0))
    first.save_report(output / "solve-zero.json")
    print("first solve:", first.status, first.reason)
    if first.status != "unknown" or first.solution is not None:
        raise RuntimeError("Expected unknown without a candidate at zero budget")

    # Reuse the saved compilation. This starts a new solve, not a resumed search.
    loaded = rk.CompiledProblem.load(output / "compiled.json")
    result = rk.solve(loaded.kernel, solver=ScipSolver(time_limit_seconds=10))
    result.save_report(output / "solve.json")
    print("retry:", result.status, result.reason)
    if result.solution is None:
        print("No candidate; keep compiled.json and inspect solve.json before retrying.")
        return

    result.solution.save(output / "kernel-solution.json")
    # Decode can also raise: preserve the artifacts and inspect the route contract.
    decoded = rk.decode(loaded, result.solution)
    print("source feasible:", decoded.feasible, "source score:", decoded.objective_value)
    if decoded.feasible is not True:
        raise RuntimeError("Candidate does not satisfy the source problem")
    selected = decoded.solution.selected_objects
    if len(set(selected)) != len(selected) or not set(selected) <= set(ACTIVITIES):
        raise RuntimeError("Invalid activity IDs")
    if not all(compatible(a, b) for a, b in combinations(selected, 2)):
        raise RuntimeError("Business check failed: overlapping activities")
    score = sum(ACTIVITIES[name][2] for name in selected)
    if score != decoded.objective_value:
        raise RuntimeError("Business check failed: score mismatch")
    save_json(output / "business-result.json", {
        "solver_status": result.status,
        "source_feasible": decoded.feasible,
        "selected_activities": list(selected),
        "score": score,
    })
    for name in sorted(selected, key=lambda item: ACTIVITIES[item][0]):
        start, end, value = ACTIVITIES[name]
        print(f"{name}: {start:02d}:00–{end:02d}:00, score {value}")
    print("business score:", score)
    # A feasible candidate is useful; do not label it source-optimal from status alone.


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True, help="new artifact directory")
    main(parser.parse_args().output_dir)
