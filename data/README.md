# RydSAS simplification benchmark

[Download the dataset (ZIP)](RydSAS_16routes_640instances_UDG.zip) · [Dataset license](LICENSE)

The ZIP contains the 640 unit disk graphs (UDGs) used in the historical RydSAS simplification benchmark and its instance manifest. Each of 16 source problems contributes one reduction route and 10 graphs per size group (`n1000`, `n3000`, `n5000`, `n7000`). Size groups are target sizes. Use `original_vertices` for each graph's actual vertex count. [Historical results](../docs/sdk/simplification.md)

**Run one graph.** Install the SDK and set `RYDKIT_LICENSE_FILE` to your offline license file. From the repository root, run the command below using your SDK environment. The example reads the ZIP directly, simplifies the graph, solves the kernel and decodes any candidate back to the input UDG. [SDK setup](../docs/install.md) · [Example script](../examples/run_rydkit_dataset.py)

```sh
python examples/run_rydkit_dataset.py data/RydSAS_16routes_640instances_UDG.zip --scale n1000 --limit 1
```

The script creates `rydkit-results.csv`. For another run, choose a new file with `--output`. Compare `historical_kernel_vertices` and `kernel_vertices` in the same row. The example defaults to 60 seconds for simplification and 10 seconds for a single SCIP solve. The published KaMIS comparison and five-run SCIP timings used separate historical protocols.

**Manifest.** Each row of `retained-instances.csv` identifies one graph. Split `instance_id` at `--` into problem, route, scale and sample to locate `data/<problem>/<route>/<scale>/<sample>.udg.json` inside the ZIP. The fields are listed below.

| Fields | Meaning |
|---|---|
| `instance_id`, `problem`, `problem_label`, `model`, `route_label`, `scale` | Instance ID, problem name and display label, reduction model, route label and size group |
| `original_vertices`, `kernel_vertices`, `vertex_reduction_pct` | Input vertex count, historical RydSAS kernel vertex count and percentage removed |
| `simplification_seconds`, `replay_seconds`, `simplification_time_seconds`, `worker_elapsed_seconds` | Historical timings in seconds for simplification, replay, the simplification workflow and the worker |
| `input_sha256` | Historical input fingerprint |

**Use and citation.** You may run local noncommercial evaluations and publish your results. Prior written permission is required for redistribution or commercial use. When citing the dataset, give the project author, dataset title and repository commit, for example “Beijing Zhongke Liangshu Technology Co., Ltd. (2026). *RydSAS simplification benchmark, 16 routes and 640 UDGs*. qhub-cn/rydkit, commit `<commit>`.” For SDK results, also report the SDK version and time budgets. [Data license](LICENSE) · [Project citation](../CITATION.cff)
