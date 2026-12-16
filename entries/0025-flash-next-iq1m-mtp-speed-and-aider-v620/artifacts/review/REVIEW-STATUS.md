# Review status of the two test harnesses

This is a summary of private review records, not the raw records.

- Run 1 (first night): the harness's independent gate did not conclude. An earlier independent gate found defects, they were fixed, and the independent re-gate gave no verdict. The owner waived the re-gate and the run started with those fixes unverified. This is not a PASS.
- Rerun: the harness is run 1's with four differences: the watchdog port (`watch.sh`, line 16, see FIX-R2.md), the arm list cut from six to four, deadlines one day later, and a `PASS` drafting-proof line of a stage that did not end ok replaced by `INCOMPLETE_COVERAGE` (run 1 keeps the `PASS`). It did not pass its independent gate: it failed repeated independent re-gates in the same area. The last one found one medium defect and ran without its planned supporting investigators, so its coverage was incomplete. The owner accepted that defect and the run went ahead. This is not a PASS.
- The accepted defect: in the rerun's harness there is a short interval between writing a stage's `drafting_proof.txt` and replacing its `PASS` word, in which an interruption can leave a `PASS` on disk. No stage that ran was affected.
- Rule for reading results: for any interrupted or non-ok stage, `drafting_proof.txt` (and the `DRAFTING_PROOF=` text in `stage_status.txt`) is not evidence. Use the stage word and reason.
