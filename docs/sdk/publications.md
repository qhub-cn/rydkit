# Project papers and algorithm references

[Documentation](../README.md)

## Citing this project

Beijing Zhongke Liangshu Technology Co., Ltd. *Rydkit (Rydberg Toolkit)* (0.1.0b1+licensed.4) [software]. Beijing, China. [Project repository](https://github.com/qhub-cn/rydkit).

Use the distribution version reported by `python -m rydkit --version`. For documentation or figures, also record the documentation commit from `git rev-parse HEAD`. Machine-readable metadata is in [CITATION.cff](../../CITATION.cff).

Project papers on reductions and graph simplification are in preparation. Author lists, titles, links and corresponding software versions will be added when public.

| Topic | Current public material |
|---|---|
| Problem reductions | [Interface and usage limits](reductions.md) |
| Graph simplification | [Configuration and result handling](simplification.md) |

## Algorithm references

- **Logical reductions.** Some routes draw on the constructions and proofs in CodingThrust's [Problem Reductions collection](https://codingthrust.github.io/problem-reductions/reductions.pdf).
- **Ising encodings.** Andrew Lucas gives formulations for partitioning, covering and satisfiability problems in [Ising formulations of many NP problems](https://arxiv.org/abs/1302.5843).
- **Unit disk graph encodings.** Minh-Thi Nguyen et al. map general-graph weighted independent set and QUBO problems to weighted independent set on unit disk graphs in [Quantum optimization with arbitrary connectivity using Rydberg atom arrays](https://arxiv.org/abs/2209.03965).
- **Simplification scheduling.** The KaMIS [scheduling references](simplification.md#scheduling-references) identify the paper and implementation for incremental reductions.
