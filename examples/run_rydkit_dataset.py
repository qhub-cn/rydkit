#!/usr/bin/env python3
"""用已获得离线授权的 rydkit 运行 RydSAS 数据集中的历史 UDG。"""

import argparse
import csv
import io
import json
import os
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from importlib.metadata import version
from pathlib import Path
from zipfile import BadZipFile, ZipFile

FIELDS = (
    "instance_id", "problem", "route", "scale", "original_vertices",
    "historical_kernel_vertices", "kernel_vertices", "simplify_stop",
    "simplify_seconds", "solver", "solver_status", "solver_reason", "solve_seconds",
    "decoded_feasible", "decoded_weight", "selected_original_ids",
    "outcome", "error_stage", "error",
)


def positive_int(value):
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("参数必须为正整数")
    return number


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path, help="精简数据包 data/RydSAS_16routes_640instances_UDG.zip 的路径")
    parser.add_argument("--license", type=Path, help="授权文件，默认使用 RYDKIT_LICENSE_FILE")
    parser.add_argument("--output", type=Path, default=Path("rydkit-results.csv"),
                        help="新建的结果 CSV（默认 rydkit-results.csv）")
    parser.add_argument("--problem", help="清单中的历史问题名，例如 3sat 或 set_cover")
    parser.add_argument("--scale", choices=("n1000", "n3000", "n5000", "n7000"))
    parser.add_argument("--limit", type=positive_int, help="按清单顺序取前 N 个匹配实例")
    parser.add_argument("--jobs", type=positive_int, default=1, help="并行实例数，默认 1")
    parser.add_argument("--solver", choices=("scip", "cp-sat"), default="scip")
    parser.add_argument("--simplify-seconds", type=positive_int, default=60,
                        help="每图简化阶段的墙钟和 CPU 预算，默认 60 秒")
    parser.add_argument("--solve-seconds", type=positive_int, default=10,
                        help="每图求解预算，默认 10 秒")
    return parser.parse_args()


def select_instances(args):
    with ZipFile(args.dataset) as archive:
        with archive.open("retained-instances.csv") as data:
            manifest = csv.DictReader(io.TextIOWrapper(data, encoding="utf-8-sig"))
            rows = [item for item in manifest
                    if (not args.problem or item["problem"] == args.problem)
                    and (not args.scale or item["scale"] == args.scale)]
    if not rows:
        raise ValueError("清单没有符合筛选条件的实例，请核对 --problem 和 --scale")
    return rows[:args.limit]


def run_instance(item, args):
    import rydkit as rk
    from rydkit.licensing import LicenseError
    from rydkit.solvers import CpSatSolver, ScipSolver

    instance_id = item["instance_id"]
    row = dict(instance_id=instance_id, problem=item["problem"], scale=item["scale"],
               original_vertices=item["original_vertices"], solver=args.solver,
               historical_kernel_vertices=item["kernel_vertices"])
    stage = "load"
    try:
        problem, route, scale, sample = instance_id.split("--")
        row["route"] = route
        member = f"data/{problem}/{route}/{scale}/{sample}.udg.json"
        with ZipFile(args.dataset) as archive:
            raw = archive.read(member)
        data = json.loads(raw)
        if data["kind"] != "udg_graph" or data["schema_version"] not in ("v1", "v3"):
            raise ValueError("无法识别的 UDG 格式")
        if len(data["vertices"]) != int(item["original_vertices"]):
            raise ValueError("顶点数与清单不符")
        # 直接保留历史图的半径、ID 和精确十进制值，跳过历史源问题路线。
        graph = rk.UDG(data["radius"], tuple(rk.Vertex(**v) for v in data["vertices"]))

        stage = "simplify"
        budget = rk.Budget(wall_seconds=args.simplify_seconds, cpu_seconds=args.simplify_seconds)
        start = time.monotonic()
        compiled = rk.simplify(graph, config=rk.SimplificationConfig(budget=budget))
        row["simplify_seconds"] = round(time.monotonic() - start, 4)
        kernel = compiled.kernel
        row.update(kernel_vertices=len(kernel.vertex_ids), simplify_stop=compiled.stop_reason)

        stage = "solve"
        solver_type = ScipSolver if args.solver == "scip" else CpSatSolver
        solver = solver_type(time_limit_seconds=args.solve_seconds, num_workers=1)
        start = time.monotonic()
        result = rk.solve(kernel, solver=solver)
        row.update(solver_status=result.status, solver_reason=result.reason,
                   solve_seconds=round(time.monotonic() - start, 4))
        if result.status == "error":
            raise RuntimeError(result.reason)
        if result.solution is None:
            row["outcome"] = "no_candidate"
            return row

        stage = "decode"
        decoded = rk.decode(compiled, result.solution)
        row["decoded_feasible"] = decoded.feasible
        if decoded.feasible is not True:
            raise ValueError("候选解未通过原图可行性检查")
        row.update(outcome="decoded", decoded_weight=str(decoded.objective_value),
                   selected_original_ids=json.dumps(decoded.solution, separators=(",", ":")))
    except LicenseError as exc:
        row.update(outcome="license_error", error_stage=stage, error=str(exc))
    except Exception as exc:
        row.update(outcome="error", error_stage=stage, error=f"{type(exc).__name__}: {exc}")
    return row


def run_batch(items, args):
    # 首张图同时验证授权，避免因授权无效启动整批计算。
    first = run_instance(items[0], args)
    yield first
    if first["outcome"] == "license_error" or len(items) == 1:
        return
    if args.jobs == 1:
        for item in items[1:]:
            yield run_instance(item, args)
    else:
        with ProcessPoolExecutor(max_workers=min(args.jobs, len(items) - 1)) as pool:
            yield from pool.map(partial(run_instance, args=args), items[1:])


def main():
    args = parse_args()
    if args.license:
        os.environ["RYDKIT_LICENSE_FILE"] = str(args.license.resolve())
    if not os.environ.get("RYDKIT_LICENSE_FILE"):
        raise ValueError("请传入 --license 或设置 RYDKIT_LICENSE_FILE")
    sdk_version = version("rydkit")
    items = select_instances(args)
    counts = Counter()
    print(f"rydkit {sdk_version} | {len(items)} 张图 | {args.solver} | "
          f"简化 {args.simplify_seconds}s，求解 {args.solve_seconds}s | {args.output}", flush=True)
    with args.output.open("x", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, FIELDS)
        writer.writeheader()
        for index, row in enumerate(run_batch(items, args), 1):
            writer.writerow(row)
            stream.flush()
            counts[row["outcome"]] += 1
            if row["outcome"] in ("error", "license_error"):
                print(f"{row['instance_id']} [{row['error_stage']}] {row['error']}", file=sys.stderr)
            if index == 1 or index % 10 == 0 or index == len(items):
                print(f"[{index}/{len(items)}] {dict(counts)}", flush=True)
            if row["outcome"] == "license_error":
                break
    return 1 if counts["error"] or counts["license_error"] else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except FileExistsError as exc:
        sys.exit(f"文件已存在，请用 --output 指定新的 CSV 路径：{exc.filename}")
    except (BadZipFile, ImportError, KeyError, OSError, ValueError) as exc:
        sys.exit(f"运行失败：{exc}")
