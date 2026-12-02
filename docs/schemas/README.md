# Saved-artifact schemas

[Documentation](../README.md) · [CLI](../sdk/cli.md)

See [compatibility](../compatibility.md) for the distribution version, SDK version, artifact schema, context.contract and migration checks.

These eight files cover the CLI artifact formats and all of their schema dependencies.
All artifact envelopes now use `schema_version="v3"`; the schema files live together
in `v3/`. Schema versions are separate from the SDK package version.

| Artifact | Format | Schema |
|---|---|---|
| Compiled problem | v3 | [compiled-problem](v3/compiled-problem.schema.json) |
| Solve report | v3 | [solve-report](v3/solve-report.schema.json) |
| Decoded result | v3 | [decoded-problem-solution](v3/decoded-problem-solution.schema.json) |
| Certified kernel | v3 | [certified-kernel](v3/certified-kernel.schema.json) |
| Certificate | v3 | [certificate](v3/certificate.schema.json) |
| Graph | v3 | [graph](v3/graph.schema.json) |
| Kernel candidate | v3 | [kernel-solution](v3/kernel-solution.schema.json) |
| Shared definitions | v3 directory | [common](v3/common.schema.json) |

Keep all eight files together so their relative references resolve. Shared definitions
are schema dependencies and do not have an artifact `schema_version` of their own.
The nested `context.contract` still distinguishes reduction-configuration semantics
(`v1`/`v2`); timing and benchmark formats retain independent versions.

## Migration and binary compatibility

The v3 SDK rejects earlier `v1`, `v2`, `sdk-v1` and `sdk-v2` artifact inputs. Regenerate
saved graphs, compiled artifacts, certificates and candidates with a v3-capable build;
ordinary source-problem inputs such as a `nodes`/`edges` JSON object are unchanged.
Graph export is now `to_wire_graph()`, replacing `to_v1_graph()`. Renaming a directory
or changing a version string alone does not validate or migrate an artifact.

The locally prepared `0.1.0.dev0+licensed.3` binary implements this v3 contract.
The eight public schemas match the corresponding files in the wheel; the wheel also
includes four logical-graph schemas used internally by the SDK.
See [installation and availability](../install.md).

Schema validation checks structure. It does not replace SDK loading, independent
verification or source-problem feasibility checks.
