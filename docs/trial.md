# Authorized SDK trial

[Documentation](README.md) · [Installation](install.md) · [Feedback](../CONTRIBUTING.md)

Rydkit is publicly presented here; its engine is delivered separately as a closed-source SDK.
You may test protected features after the publisher approves your request and issues a license.

## Request

Open a [trial request](https://github.com/qhub-cn/rydkit/issues/new?template=trial-request.md).
The repository maintainer reviews it and replies in the issue. Private steps — delivery, machine
fingerprints, license files and contact details — are handled by email at
[miaoran@qhub.cn](mailto:miaoran@qhub.cn); you may also send the whole request to that address
instead of opening a public issue. Include intended use, problem type and size, features, duration, OS, CPU architecture and Python version. Organization is optional. Keep licenses, fingerprints, private inputs and personal contact details out of the public issue.

Supported trial platform: **Ubuntu 24.04 x86_64 with CPython 3.11**. The binary is a
Linux x86_64 wheel, validated on Ubuntu 24.04.2 / glibc 2.39 only; other Linux versions,
Windows, macOS, ARM and other Python versions are not currently supported for this trial.

## Machine fingerprint

After approval, install the wheel on the target machine. Use the account that will run the SDK.
Before setting a license path, save the registration request:

~~~bash
conda run -n rydkit "$RYDKIT_PREFIX/bin/python" -m rydkit fingerprint > registration.json
~~~

Email the registration file privately to [miaoran@qhub.cn](mailto:miaoran@qhub.cn). It identifies the registered device for issuance, renewal and recovery. When moving to a different machine, register it and request a replacement license.

## Delivery and authorization

After approval, the publisher privately delivers:

1. The versioned wheel, dependency constraints, INSTALL.txt and SHA256SUMS.
2. A separately signed customer-license.json matching the binary version and approved features.
3. The agreed start and expiry times in UTC, and the registered device binding.

| Requested operation | Required features |
|---|---|
| Reduce a source problem | reduce |
| Simplify a graph | simplify |
| Compile | reduce + simplify |
| Built-in solve | solve; loading a reduced-problem artifact also needs reduce |
| Full compile → solve → decode trial | reduce + simplify + solve |

Follow the [installation guide](install.md) for the **0.1.0b1+licensed.4** wheel. It accepts
RKL-1 licenses and retains v3 saved-artifact compatibility. On upgrade, register the target machine
and request a matching license. Trials default to seven days. Contact the publisher privately for renewal.
Expiry is exclusive. Calls starting at expiry are refused, and existing computations can finish.

## Acceptance

Run these examples from the repository root after installation and authorization:

~~~bash
conda run -n rydkit "$RYDKIT_PREFIX/bin/python" examples/direct_udg.py
conda run -n rydkit "$RYDKIT_PREFIX/bin/python" examples/end_to_end.py
conda run -n rydkit "$RYDKIT_PREFIX/bin/python" examples/external_solution.py
~~~

| Example | Required features | Expected result |
|---|---|---|
| direct_udg.py | simplify + solve | Feasible independent set, original objective 4 |
| end_to_end.py | reduce + simplify + solve | feasible: True, objective: 2 |
| external_solution.py | simplify | feasible: True, objective: 4 |

Loading a reduced-problem artifact reconstructs its reduction and needs reduce permission, including
CLI solve/decode. Direct-UDG loading and decoding do not need that feature.

Each example raises an error if feasibility or the expected objective is wrong. Different optimal
vertex selections are allowed. These examples check that the installation and licensed workflow
work on small inputs; they are not a proof of general correctness or a performance benchmark.
If you have only reduce or solve permission, request an agreed feature-specific test input from
the publisher rather than running a workflow that requires additional features.

## Renewal and feedback

For expiry, machine changes or additional features, reply in the original request issue or email [miaoran@qhub.cn](mailto:miaoran@qhub.cn).
The publisher reviews and issues a replacement license; editing the signed file invalidates it.
When reporting a bug, use the [feedback template](https://github.com/qhub-cn/rydkit/issues/new?template=bug-report.md)
and include the version, environment, minimal safe input, expected output and actual error. Report solver status separately from source feasibility.
