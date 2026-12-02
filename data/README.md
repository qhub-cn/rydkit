# RydSAS simplification benchmark · RydSAS 简化评测数据

[English](#english) · [中文](#中文) · [ZIP](RydSAS_16routes_640instances_UDG.zip) · [License / 数据许可](LICENSE)

## English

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

## 中文

压缩包收录历史 RydSAS 简化实验使用的 640 张单位圆盘图（UDG）和实例清单。16 类源问题各保留一条规约路线，每条路线在 n1000、n3000、n5000、n7000 四个规模组中各有 10 张图。规模组表示目标规模，每张图的实际顶点数见 `original_vertices`。[历史简化结果](../docs/sdk/simplification.zh-CN.md)

**运行一张图。** 安装 SDK，将 `RYDKIT_LICENSE_FILE` 指向离线授权文件，然后在 SDK 环境中从仓库根目录运行以下命令。脚本直接读取 ZIP，简化原图，求解简化核，并将得到的候选解还原到输入 UDG。[安装与授权](../docs/install.md) · [示例脚本](../examples/run_rydkit_dataset.py)

```sh
python examples/run_rydkit_dataset.py data/RydSAS_16routes_640instances_UDG.zip --scale n1000 --limit 1
```

脚本新建 `rydkit-results.csv`。再次运行时，用 `--output` 指定新的输出文件。按行比较 `historical_kernel_vertices`（历史核顶点数）和 `kernel_vertices`（本次核顶点数）。默认每图简化预算为 60 秒，随后用 SCIP 求解一次，预算为 10 秒。已发表在仓库中的 KaMIS 对照和五次 SCIP 计时采用各自的历史实验流程。

**清单字段。** `retained-instances.csv` 每行对应一张图。`instance_id` 按 `--` 分成问题、路线、规模组和样本名，对应包内的 `data/<问题>/<路线>/<规模组>/<样本名>.udg.json`。

- `problem`、`problem_label`、`model`、`route_label` 和 `scale` 标明源问题、显示名称、规约模型、路线名称和规模组。
- `original_vertices`、`kernel_vertices` 和 `vertex_reduction_pct` 分别是原图顶点数、历史 RydSAS 核顶点数和顶点缩减百分比。
- `simplification_seconds`、`replay_seconds`、`simplification_time_seconds` 和 `worker_elapsed_seconds` 分别记录历史简化、重放、简化流程和工作进程耗时，单位为秒。`input_sha256` 是历史输入文件的指纹。

**使用与引用。** 允许在本地开展非商业评测并发表结果。再分发或商用须事先取得书面许可。引用时请注明 Beijing Zhongke Liangshu Technology Co., Ltd.（2026）、数据集名称“RydSAS 简化评测数据（16 条路线，640 张 UDG）”和仓库提交号。发表 SDK 评测结果时，建议同时报告 SDK 版本与时间预算。[数据许可](LICENSE) · [项目引用信息](../CITATION.cff)
