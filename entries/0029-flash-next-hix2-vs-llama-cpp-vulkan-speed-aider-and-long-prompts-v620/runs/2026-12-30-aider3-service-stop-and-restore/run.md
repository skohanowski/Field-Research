# Run 2026-12-30-aider3-service-stop-and-restore

## Failures and gaps first

No cell failed, was aborted or was not run among the 2 rows of this folder. The planned environment step `S1.env` was not reached (state not-reached in artifacts/steps.tsv, no reason recorded).

## What this run is

- Label `window-service`, harness label of the GPU window (feasibility study of Qwen3.8-Flash-Next on hix2, two V620; one harness folder and one window per export, the tag is in the folder name). Planned steps of this run: S1.stop, S1.env.

## Names

| name | meaning |
|---|---|
| `service_stop_and_drain` | stop of the Flash-Next service before the window, with memory and per-card VRAM read before the stop and after the drain (artifacts/S1_state.txt) |
| `service_restore` | restore of the service at the end of the window and its checks (artifacts/RESTORE_STATUS.txt, artifacts/restore.log) |

## Cells

| cell | status | key figures | source |
|---|---|---|---|
| `service_stop_and_drain` | worked | none | artifacts/S1_state.txt, state/steps |
| `service_restore` | worked | service_down_s 4873 | artifacts/RESTORE_STATUS.txt, artifacts/stops.log |

## Not established

- No cause is stated for any failure above; the counts and the raw files are what this run offers. A cause that was not established stays unestablished.
- Order of cells and sessions was not randomised; server uptime, page-cache state and position in the sequence are confounded with the configuration.
- Harness review status is not in these files; the person who writes the README states it.

## Scrubbing

Home paths became `$HOME`, other absolute local paths `<path>`, the host name `<host>`, the user name `<user>`, the loopback address `localhost`, other IP addresses `<ip>`; the repository's scrub pattern files were applied. Nothing else was edited.
