# Synchronous timing

Timing is off by default. Observation changes neither the mathematical result nor budget decisions. Use either collector or both together. Call snapshot() after leaving the with block to obtain a detached, JSON-serializable copy. Its `schema_version` is the string "1".

```python
import rydkit as rk

with rk.capture_timings() as totals, rk.capture_intervals(limit=10_000) as spans:
    graph = rk.UDG(1, (rk.Vertex("a", 0, 0, 0), rk.Vertex("b", 2, 0, 2)))
    compiled = rk.simplify(graph)

timings = totals.snapshot()
intervals = spans.snapshot()
print(timings["phases"])
print(intervals["complete"], len(intervals["intervals"]))
```

## Cumulative phase times

`capture_timings()` uses the scope `synchronous_sdk_phase_bodies` and recognizes three phases.

- `candidate_generation` covers candidate generation.
- `step_verification` covers verification of individual steps.
- `independent_replay` includes independent replay during artifact loading.

A snapshot records total `wall_seconds` and `cpu_seconds`, calls and exclusive wall/process CPU time for each phase, plus `other_wall_seconds` and other_cpu_seconds. Nested phases deduct child time. Nested collectors of the same kind measure independently and the inner window counts as other work in the outer collector. Input preparation, integrity handling, I/O and API overhead count as other work when outside a phase and belong to the phase when inside it.

## Bounded exclusive intervals

`capture_intervals(limit=100_000)` uses the scope `synchronous_sdk_exclusive_intervals`. Capacity is an integer from 1 through 100,000. It records the three phases above plus `source_validation`, `artifact_io` and `authorization`. Source validation hooks cover public UDG/Vertex construction boundaries, with partial coverage of input parsing. Persistence spans include artifact I/O and associated integrity handling, measuring the entire boundary.

The snapshot contains `monotonic_origin`, total `wall_seconds`, limit, complete, `dropped_intervals` and two collections.

- `intervals` contains phase, start_seconds and end_seconds relative to the origin.
- `phases` contains call counts and total exclusive `wall_seconds` per label. There are no CPU intervals.

Nested phases split the enclosing phase into disjoint intervals. A nested interval collector pauses the outer phase. One call may therefore produce several intervals. At capacity, aggregation continues, further raw intervals are dropped and complete becomes False. Unfinished phases also mark coverage incomplete. complete=True concerns retention of labeled intervals, and unlabeled portions of the window can still exist.

`rk.timing_phase(name)` accepts one of the five labels for a caller’s synchronous boundary. Cumulative timing recognizes only the original three. For example, `artifact_io` within `candidate_generation` is deducted by the interval collector but included in cumulative candidate time. Avoid summing the two outputs or assuming their like-named durations coincide.

In the licensed wheel, the `authorization` interval measures time spent on authorization for a protected call. End-to-end wall time includes this interval. Both collectors exclude this interval from the enclosing mathematical
phase's exclusive time. Wall-clock budgets that have already started continue to run.

## Interpreting measurements

Monotonic timestamps have no Unix epoch. Before aggregating processes, confirm a common machine boot, clock domain and operation ownership. An arbitrary wall-clock anchor cannot establish absolute time. Process CPU is local to the process. Threads, subprocesses and concurrent async work lie outside the synchronous contract. Threads do not automatically inherit the collector.

Exceptions propagate. Killing the process can leave no complete snapshot. Disabled timing means unknown duration. Output omits inputs, filenames, certificates and credentials.
