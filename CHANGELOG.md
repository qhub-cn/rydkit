# Changelog

Licensed builds are delivered privately to approved trial users; they are not published as GitHub Releases.

## 0.1.0b1+licensed.4 — 2026-12-02

- The wheel now provides `rydkit fingerprint` in place of the standalone script. On the target machine, run `rydkit fingerprint > registration.json` and send the file privately to the publisher to request a license covering this beta.
- If a clock error persists after correcting the system time, use the new `rydkit license-recovery request` and `rydkit license-recovery apply` commands. Follow the [clock recovery instructions](docs/install.md#clock-recovery).
- Existing v3 artifacts remain compatible. When upgrading from v1, v2, sdk-v1 or sdk-v2, regenerate saved artifacts from the original source input and generate new candidates for the resulting kernels.
- Timing reports now expose an `authorization` interval for protected calls. End-to-end wall time includes this interval. The enclosing computation phase excludes it from its exclusive time.

## 0.1.0.dev0+licensed.3 — 2026-12-01

- Saved artifacts now use schema v3. The public schema files and installation instructions cover this format.
- Reject earlier saved-artifact formats; regenerate them with this build. Graph export is `to_wire_graph()`.
- Request a trial license covering this distribution version before upgrading.

## 0.1.0.dev0+licensed.2 — 2026-12-01

- Add authorized-trial requests, private delivery instructions and feedback templates.
- Add offline trial start/expiry times and optional machine binding.
- Add a standalone machine-fingerprint script and expected-result checks in trial examples.
- Clarify that loading reduced-problem artifacts needs reduction authorization.
- The CLI reports the licensed distribution version. The saved-artifact format is unchanged from licensed.1.

## 0.1.0.dev0+licensed.1 — 2026-12-01

- Document binary installation and offline signed feature authorization.
- Add selected user guides, linked figures, sanitized data tables and artifact schemas.
- Withdraw the earlier `0.1.0.dev0` GitHub Release.

## 0.1.0.dev0 — Withdrawn experimental binary preview — 2026-12-01

- Add English and Chinese project introductions and availability information.
- Document user-facing reduction, simplification, Python API and CLI workflows.
- Include three interface examples for direct UDG input, end-to-end use and external solutions.
- Record paper status without placeholder citations or unverified publication claims.
- Provide a native wheel for evaluation on Ubuntu 24.04 x86_64 and CPython 3.11, with dependency constraints and checksums.
- No engine source, proof document or full research reproduction bundle is released in this snapshot.
