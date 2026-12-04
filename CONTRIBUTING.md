# Contributing

This is the only rule document. Humans and agents follow the same rules. The aim: field test results on what worked and what did not, short enough to read in five minutes and honest enough to trust.

## Rules

1. An entry answers one practical question with one contributor's runs, in `entries/<NNNN>-<slug>/`. When it merges, it takes the next free number; numbers are never reused, and entries are cited by number.
2. A run on another machine, by another contributor, or a reproduction is a new entry that links back. Nobody edits another contributor's entry except by adding a dated line under Corrections.
3. The README has the required front matter and the sections Takeaway, Setup, Results and Sources, in that order, with optional What went wrong, How we know and Corrections.
4. The Takeaway comes first and states, in two or three sentences, what worked, what failed and what to do, then one `Confidence:` line.
5. Every figure names its source file in the entry. "Not published" is allowed only when the raw file no longer exists or cannot be scrubbed, and those words stay visible in the source cell.
6. Failed, aborted and planned-but-skipped runs appear in Results, each with a reason. Cells nobody planned are left out, in the README and in results.jsonl alike.
7. A cause that was not established is written as observed counts, never as a mechanism.
8. Each configuration records hardware profile, GPUs used, kernel, GPU driver and runtime, hypervisor and engine build commit (`unknown` where not captured). An environment captured after the run carries its capture date.
9. Every figure carries its unit. Memory is in GiB (bytes divided by 1024 cubed) and its results.jsonl keys end in `_gib`.
10. results.jsonl has one JSON object per line, with the entry number as a four-digit string in an `entry` field.
11. Nothing private is committed: hostnames, private IPs, home or other absolute local paths, personal names or emails, credential paths, session or agent ids, symbolic links. `python3 tools/check.py` must pass, and a person or agent reads every file before merge.
12. Once merged, a figure changes only through a dated line under Corrections.
13. Every findings file (FINDINGS.md and each file under `findings/`) states only what its linked entries support, and every clause links to the entry that supports it. A scope is whatever question a group of entries answers; each findings file states its scope in its first lines, and an entry may be linked from more than one findings file.

Why: the rules exist so a reader can tell what was measured, on what, by whom, and how far to trust it. A figure without a source file cannot be checked; a failure left out makes the rest look better than it was; a cause stated without evidence gets copied as fact. No number is ever invented: a value the sources do not support is written `unknown` or left out.

Guidance, never a review finding: forensic detail (probe letters, counter semantics, timings to the second) belongs in `runs/` or `artifacts/`, not in the README body. Prose is concise and expository, in the register of a white paper. Use the cell names in [method/README.md](method/README.md) when they fit; otherwise explain the name in Setup.

## Layout of an entry

```
entries/<NNNN>-<slug>/
  README.md        the entry (below)
  procedure.md     optional: commands to reproduce, one section per configuration
  artifacts/       optional: evidence that belongs to no single run
  runs/<YYYY-MM-DD>-<label>/   run.md, environment.md, results.jsonl, artifacts/
```

The folder date is the UTC date the run started. Scripts take paths, ports and model names from variables or arguments, never hard-coded local paths.

## Shape of the README

Front matter, all required except `formerly`: `title`, `date` (UTC date of first activity), `outcome` (`worked`, `partial`, `failed` or `unresolved`), `hardware` (a name from `hardware/`, or a list), `tags`, `summary` (one sentence with the result and the workaround; INDEX.md shows it). `formerly` lists old ids and is for migration only.

Body: `## Takeaway` (ends with the `Confidence:` line), `## Setup` (one row per configuration), `## Results` (one row per configuration and scenario: figures with units, status `worked`, `failed`, `aborted` or `not-run` with a reason, and a source file with the cell name for a results.jsonl), `## Sources`. Optional: `## What went wrong`, `## How we know`, `## Corrections`.

A miniature (shortened; real entries carry every row):

```markdown
---
title: Flash-Next on llama.cpp HIP under concurrent load, SDMA on and off
date: 2026-11-09
outcome: partial
hardware: v620x2-vm
tags: [qwen3.8-flash-next, llama.cpp, hip, sdma, stall, aider]
summary: With SDMA at its default (on), 2 of 3 fresh four-slot servers hung on a cold four-stream call and the third completed it; with HSA_ENABLE_SDMA=0, 2 of 2 completed nine such calls each; the cause is not established.
---

## Takeaway
On this rig, set `HSA_ENABLE_SDMA=0` when serving Flash-Next with llama.cpp HIP to several clients at once. With SDMA on, 2 of 3 fresh servers hung on their first cold four-stream call and the third completed it; with it off, 2 of 2 completed nine such calls each ([0008](../0008-flash-next-backends-compared/) has the later matrix). The cause is not established.
Confidence: one operator, one session per arm, every figure unverified.

## Setup
| label | engine, build | model | differs | GPUs used | kernel / driver / runtime | env captured |
|---|---|---|---|---|---|---|
| sdma-on | llama.cpp HIP, 6ef57cca0 | Flash-Next UD-IQ3_XXS | HSA_ENABLE_SDMA unset (inferred) | 2 | see environment.md | none at run time |
| sdma-off | llama.cpp HIP, 6ef57cca0 | same | HSA_ENABLE_SDMA=0 | 2 | see environment.md | none at run time |
Common flags: `-ngl 99 --split-mode layer`, 4 slots.

## Results
| config | scenario | figures | status | source |
|---|---|---|---|---|
| sdma-on | x4_cold, 3 fresh servers | 2 of 3 servers hung; the third completed the call | failed: hung (2), worked (1) | runs/2026-11-09-stall-on/results.jsonl (x4_cold) |
| sdma-off | x4_cold x9, 2 servers | 9 of 9 calls completed on each server | worked | runs/2026-11-09-stall-off/results.jsonl (x4_cold) |

## Sources
run.md and results.jsonl of each run folder; commands in [procedure.md](procedure.md).
```

## Adding an entry

1. Pick the next free number: one more than the highest folder in `entries/`. Name the folder `<NNNN>-<slug>` (lowercase, digits, hyphens).
2. Capture the environment at run time: `tools/capture_environment.sh > entries/<NNNN>-<slug>/runs/<run>/environment.md`. If the capture is made later, say so with its date.
3. Write the README in the shape above. Every figure gets a source cell; every failure and abort gets a row.
4. Write results.jsonl with the entry number in `entry`. If the machine is new, add `hardware/<name>.md` with capture dates.
5. Run `python3 tools/index.py`, then `python3 tools/check.py`. Both must exit 0. Private strings (a real hostname, a name) go in the git-ignored `tools/scrub-patterns.local.txt`, never in the shared list.
6. Read every file you add, including logs and artifacts, as if the repository were public. Then add a line to the findings file whose scope it falls in if the entry changes what to use or avoid.

## What review checks

Blocking (medium and above):

- Facts: every number in Takeaway, Results and the findings files matches its named source, with the right unit. An after-the-fact environment is not stated as run-time fact.
- Failures: no failure, abort, failed start or differing control is left out.
- Causes: nothing beyond the evidence; unestablished causes appear as counts.
- Sources: no figure lacks one; "not published" appears only under rule 5.
- Publication safety: `tools/check.py` passes and a reader of every file finds nothing private.
- Findings files: every clause is supported by the entry it links.

Not checked: slug and title wording, citation granularity, run folder internals beyond the three files, the number of runs, the order of optional sections, README length, wording and style.
