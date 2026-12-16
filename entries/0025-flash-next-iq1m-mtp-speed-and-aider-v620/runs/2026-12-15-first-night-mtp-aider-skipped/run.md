# Run 2026-12-15-first-night-mtp-aider-skipped

- Harness labels `fn-iq1m-mtp-t07` and `fn-iq1m-mtp-t10` of the first-night harness. Planned and not run: no server was launched.
- Reason (`artifacts/status-mtp-t07.txt`, `artifacts/status-mtp-t10.txt`, written 2026-12-15T03:25:29Z): the harness rule that the MTP aider arms run only if the MTP speed arm ended `ok`; that arm ended `partial`.
- They were run in the rerun, after the watchdog fix: see `2026-12-15-rerun-mtp-aider-t07` and `2026-12-15-rerun-mtp-aider-t10`.
