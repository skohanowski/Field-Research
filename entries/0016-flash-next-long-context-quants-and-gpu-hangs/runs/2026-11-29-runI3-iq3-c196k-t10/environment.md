# Environment

Not captured at run time for this run. The run shares the boot of the capture in
`../2026-11-29-run1-iq3-a0/environment.md` (2026-11-29T18:17:23Z): the guard baseline in
`artifacts/invariants.txt` names the same boot. Between that capture and this run the amdgpu module was
reloaded by hand three times (about 18:50Z, 20:25Z and 21:03:59-21:04:08Z on 2026-11-29); the last reload set
`lockup_timeout=2000,10000,2000,2000`. Values read at this run's launch are in `artifacts/invariants.txt`
(binary sha256, llama.cpp commit, device list, server properties). Anything else is assumed, not shown, to
match the run 1 capture.
