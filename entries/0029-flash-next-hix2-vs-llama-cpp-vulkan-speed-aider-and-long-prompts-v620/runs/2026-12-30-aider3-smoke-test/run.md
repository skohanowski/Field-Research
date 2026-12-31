# Run 2026-12-30-aider3-smoke-test

## Failures and gaps first

No cell failed, was aborted or was not run among the 1 rows of this folder.

## What this run is

- Label `hix2-tests`, harness label of the GPU window (feasibility study of Qwen3.8-Flash-Next on hix2, two V620; one harness folder and one window per export, the tag is in the folder name). Planned steps of this run: S2.smoke.
- Times (UTC), from the harness's run-time record: start 2026-12-30T19:30:15Z, stop 2026-12-30T19:30:16Z, 0.6 s.
- Kernel GPU events in the interval: 0 (artifacts/kernel_events.txt).

## Names

| name | meaning |
|---|---|
| `test_smoke` | hix2's `smoke` test subcommand without a server, judged by the harness's parser (rc 0, at least one [PASS] line and no FAIL, SKIP or error line) |

## Cells

| cell | status | key figures | source |
|---|---|---|---|
| `test_smoke` | worked | dur_s 1.0 | artifacts/tests/S2.smoke.json, artifacts/tests/S2.smoke.out |

## Not established

- No cause is stated for any failure above; the counts and the raw files are what this run offers. A cause that was not established stays unestablished.
- Order of cells and sessions was not randomised; server uptime, page-cache state and position in the sequence are confounded with the configuration.
- Harness review status is not in these files; the person who writes the README states it.

## Scrubbing

Home paths became `$HOME`, other absolute local paths `<path>`, the host name `<host>`, the user name `<user>`, the loopback address `localhost`, other IP addresses `<ip>`; the repository's scrub pattern files were applied. Nothing else was edited.
