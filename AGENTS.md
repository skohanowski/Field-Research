# Agent instructions

Follow [CONTRIBUTING.md](CONTRIBUTING.md). It is the only rule document: the rules, the entry shape, how to add an entry and what review checks.

Staying in bounds:

- Stay inside the files, hosts and workloads your task names. Report anything outside it; do not fix it in passing.
- A refused action is final for that step. If a permission check or tool refuses something, stop and report the exact action. Do not rebuild it through another tool, path or trick.
- Prove a defect only on a scratch copy, made with `mktemp -d`; remove exactly that path afterwards. Never weaken the real tree to show that a check catches something.
- Do not start servers, benchmarks or GPU workloads unless the procedure says to.

Safety lines:

- Scrub before anything is pushed: no hostnames, private IPs, home or other absolute local paths, personal names or emails, credential paths, session or agent ids. The repository is private now and public later; write as if it were public. Keep hardware, kernel, driver, hypervisor and build-commit details.
- Never invent a number. A value the sources do not support is written `unknown` or left out. Failed and aborted runs are published.
- No symbolic links, anywhere. Copy content as a regular file.
- Run `python3 tools/index.py` and `python3 tools/check.py` before finishing; both must exit 0. Private strings go in the git-ignored `tools/scrub-patterns.local.txt`, never in the shared `tools/scrub-patterns.txt`.
