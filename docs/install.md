# Binary installation and offline authorization

[Documentation](README.md) · [Project home](../README.md)

[Request a trial](trial.md) · [Acceptance examples](trial.md#acceptance)

[Compatibility and troubleshooting](compatibility.md) explains the distribution, SDK and artifact versions and gives diagnostic commands.

## Availability

The experimental version is **`0.1.0b1+licensed.4`**. It is delivered privately by
the publisher and is not published as a GitHub Release. The earlier `v0.1.0.dev0` Release was
withdrawn. Obtain the delivery files and a signed
customer license separately from the publisher; cloning this repository supplies neither.

Keep the four delivery files together.

- `rydkit-0.1.0b1+licensed.4-cp311-cp311-linux_x86_64.whl`
- `constraints-linux-cp311.txt`
- `INSTALL.txt`
- `SHA256SUMS`

Verify the delivery files against a trusted copy of the publisher’s `SHA256SUMS` before installing.

## Artifact format compatibility

This build uses the [v3 artifact contract](schemas/README.md) and includes only v3
schemas. Graph export is `to_wire_graph()`. Earlier `v1`, `v2`, `sdk-v1` and `sdk-v2`
saved artifacts are rejected; regenerate them with this build. Ordinary source-problem
inputs such as `nodes`/`edges` JSON are unchanged.

When upgrading, obtain a license that explicitly covers `0.1.0b1+licensed.4`.

## Supported platform

- CPython **3.11**, Linux **x86_64** only; no Python 3.12+, Windows, macOS or ARM claim.
- Tested on Ubuntu 24.04.2 LTS, glibc 2.39, CPython 3.11.16 only.
- Not a manylinux wheel; compatibility with older Linux systems is unverified.
- Core modules are native extensions. There is no engine source or source build fallback here.

## Install

Use an isolated environment outside a source checkout. Skip creation if the intended
`rydkit` environment already exists. Replace the prefix with the output of `conda env list`;
confirm `sys.executable` is inside it and `sys.prefix` equals it before installing.
Set the package directory and customer-license path to your actual locations.

```bash
conda create -n rydkit python=3.11 pip -y
conda env list
RYDKIT_PREFIX=/absolute/path/to/envs/rydkit
conda run -n rydkit "$RYDKIT_PREFIX/bin/python" -c "import sys; print(sys.executable, sys.prefix)"
RYDKIT_PACKAGE_DIR=/absolute/path/to/licensed-package
(cd "$RYDKIT_PACKAGE_DIR" && sha256sum --check SHA256SUMS)
conda run -n rydkit "$RYDKIT_PREFIX/bin/python" -m pip install --only-binary=:all: \
  --constraint "$RYDKIT_PACKAGE_DIR/constraints-linux-cp311.txt" \
  "$RYDKIT_PACKAGE_DIR/rydkit-0.1.0b1+licensed.4-cp311-cp311-linux_x86_64.whl"
conda run -n rydkit "$RYDKIT_PREFIX/bin/python" -m pip check
conda run -n rydkit "$RYDKIT_PREFIX/bin/python" -m rydkit fingerprint > registration.json
# Send registration.json privately and wait for the matching license.
export RYDKIT_LICENSE_FILE=/absolute/path/to/customer-license.json
conda run -n rydkit "$RYDKIT_PREFIX/bin/python" -m rydkit --version
```

Runtime dependencies, including NumPy, NetworkX, OR-Tools and cryptography, are installed
separately under the supplied constraints. `--only-binary=:all:` rejects source builds.
If a dependency wheel is unavailable for your platform, stop rather than compiling it as
an unsupported workaround. Fully disconnected installation also requires a separately
prepared dependency wheelhouse; offline authorization alone does not make pip offline.

## Authorization

Set `RYDKIT_LICENSE_FILE` in each shell or service environment that runs the SDK.
The license must explicitly cover **`0.1.0b1+licensed.4`** and the required features.

| Operation | Required features |
|---|---|
| `rk.reduce` | `reduce` |
| `rk.simplify` | `simplify` |
| `rk.compile`, CLI `compile` | `reduce`, `simplify` |
| `rk.solve(kernel)` | `solve` |
| Load a reduced-problem artifact, including CLI `solve/decode --compiled` | `reduce`; CLI `solve` also needs `solve` |
| Import, catalogs, independent verification, direct-UDG artifact loading/decoding | No license required |

Missing, modified, wrong-version, expired, not-yet-active, wrong-machine or insufficient-feature
licenses reject protected calls. Loading a reduced-problem artifact rebuilds the reduction and
therefore requires `reduce`, even when the final operation is decoding.
`--version` and catalog queries are not tests that your license enables computation.
To check a fully authorized workflow, run an example from the repository root:

```bash
conda run -n rydkit "$RYDKIT_PREFIX/bin/python" examples/end_to_end.py
```

If a protected call fails, check the license path, distribution version and granted
features with the publisher. Do not edit the signed payload or post the license in an issue.
Keep customer licenses out of Git, logs and shared screenshots.

The default trial is seven days. The publisher can set another period or issue a renewal for
the same registration. Contact the publisher for a replacement when moving to a different machine. Follow the
[private registration procedure](trial.md#machine-fingerprint) and keep credentials out of logs.

### Clock recovery

If authorization reports a clock error, correct the system time. If recovery is still required, run the following commands with the Python interpreter used for the SDK.

~~~bash
python -m rydkit license-recovery request > reset-request.json
# Email the request privately to the publisher. Apply the credential returned by the publisher.
python -m rydkit license-recovery apply reset.json
~~~

Technical authorization does not replace the terms in [LICENSE](../LICENSE).

## Versions and results

CLI and distribution metadata report `0.1.0b1+licensed.4`. `rydkit.__version__`
remains `0.1.0.dev0` for saved-artifact compatibility; it is not the licensing version.
Historical plots in the documentation are not benchmarks of this licensed binary.
Report reduction status, simplification verification, solver status and original-problem
feasibility separately. Regression tests do not establish a general mathematical proof.
