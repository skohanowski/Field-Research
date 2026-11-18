#!/bin/bash
# classify_run.sh RUN MTP(on|off) OUTCOME REASON   -- the evidence + status rules of run_llama.sh (moved here so they can be tested on synthetic files).
#   Appends the section "What the server log and the result rows show" to RUN/run_notes.md and prints two lines: "OUTCOME=<ok|partial|failed|skipped>" and "REASON=<text>".
#   A run that arrives as failed/skipped/partial stays so; only an ok run can be downgraded to partial. Notes come from server.log, result rows and the memory sampler, never from the requested flags.
# classify_run.sh --mtp-active RUN   -- right after the server is healthy: rc 0 = the log shows the sidecar loaded + speculative context initialized + draft-mtp added and no MTP error line; rc 1 = not (prints the counts and error lines).
# Memory record (owner decision 2026-11-18, replaces the spill rule): NO automatic pass/fail on memory. Every run (base and MTP) records VRAM used and GTT used per card (sysfs mem_info_vram_used / mem_info_gtt_used):
#   once before launch (vram_before.txt) and in every 30 s sampler line. run_notes.md gets pre-start and peak per card and the line "memory record: complete" or "memory record: incomplete (reason)" (sampler-coverage check).
#   An incomplete record does not change the status. The report puts the MTP figures beside the same-night base run of the same backend; a reader judges them.
# Status rule: an MTP run is ok when the log shows the MTP draft context created AND drafted and accepted tokens are above zero (and the run was otherwise ok); context created with zero drafts = partial; a load failure (incl. out of memory) = failed (decided by run_llama.sh).
source "$(dirname "$(readlink -f "$0")")/common.sh"
cnt(){ local n; n=$(grep -a -c -E "$1" "$2" 2>/dev/null || true); echo "${n:-0}"; }
if [ "${1:-}" = --mtp-active ]; then
  R=${2:?}; L=$R/server.log
  nm=$(cnt "adding speculative implementation 'draft-mtp'" "$L"); nl=$(grep -a -c -F "loading draft model '$SIDECAR'" "$L" 2>/dev/null || true); nl=${nl:-0}; nc=$(cnt "speculative decoding context initialized" "$L")
  rj=$(grep -a -E "failed to create MTP context|failed to load draft model|failed to initialize speculative|doesn.t contain MTP layers" "$L" 2>/dev/null | head -2 | cut -c1-200)
  echo "draft-mtp init lines=$nm, sidecar load lines=$nl, context initialized lines=$nc, log: $rj"
  [ "$nm" != 0 ] && [ "$nl" != 0 ] && [ "$nc" != 0 ] && [ -z "$rj" ] && exit 0 || exit 1
fi
[ $# = 4 ] || { echo "usage: classify_run.sh RUN on|off OUTCOME REASON | --mtp-active RUN" >&2; exit 2; }
RUN=$1; MTP=$2; OUTCOME=$3; REASON=$4
[[ "$MTP" =~ ^(on|off)$ ]] || { echo "bad MTP '$MTP'" >&2; exit 2; }
note(){ echo "$*" >> "$RUN/run_notes.md"; }
nini=0 nld=0 nerr=0 nany=0 nctx=0 nst="" ctx=no rows_tot=0 rows_pos=0 drafted=0 accepted=0 rowtxt="no rows" noffl="" noffshort=0 nbuf="" nhost=0
if [ -f "$RUN/server.log" ]; then
  nini=$(cnt "adding speculative implementation 'draft-mtp'" "$RUN/server.log")
  nld=$(grep -a -c -F "loading draft model '$SIDECAR'" "$RUN/server.log" 2>/dev/null || true); nld=${nld:-0}
  nany=$(cnt "adding speculative implementation|creating MTP draft context|loading draft model|speculative decoding context initialized" "$RUN/server.log")
  nerr=$(cnt "failed to create MTP context|failed to load draft model|failed to initialize speculative|doesn.t contain MTP layers|exiting due to model loading error" "$RUN/server.log")
  nst=$(grep -a -E "statistics +draft-mtp" "$RUN/server.log" | tail -1 | cut -c1-300)
  nctx=$(cnt "speculative decoding context initialized" "$RUN/server.log")
  # layer offload counts: a record only (they read full with -ngl 99 even when memory is placed elsewhere); no effect on the status
  noffl=$(grep -a -E "load_tensors: offloaded [0-9]+/[0-9]+ layers" "$RUN/server.log" | sed 's/^[^ ]* [A-Z] //' | tr '\n' ';' | cut -c1-400)
  noffshort=$(grep -a -E "load_tensors: offloaded [0-9]+/[0-9]+ layers" "$RUN/server.log" | awk '{for(i=1;i<=NF;i++) if($i=="offloaded"){split($(i+1),a,"/"); if(a[1]!=a[2]) c++}} END{print c+0}')
  nhost=$(grep -a -E "_Host .*buffer size = [0-9.]+ MiB" "$RUN/server.log" | sed -E 's/.*buffer size = ([0-9.]+) MiB.*/\1/' | awk '{s+=$1} END{printf "%.0f", s}')
  nbuf=$(grep -a -E "(model buffer size|KV buffer size|compute buffer size) =" "$RUN/server.log" | sed 's/^[^ ]* [A-Z] //' | tr '\n' ';' | cut -c1-1500)
  # the MTP draft context counts as created only if the sidecar was loaded, the server says the speculative context was initialized, draft-mtp was added, and no error line exists
  [ "$nld" -gt 0 ] && [ "$nctx" -gt 0 ] && [ "$nini" -gt 0 ] && [ "$nerr" = 0 ] && ctx=yes
fi
ln=$(python3 -I - "$RUN" 2>&1 <<'PY'
import glob, json, os, sys
tot = pos = dr = ac = 0; per = []
def n(v): return isinstance(v, (int, float)) and not isinstance(v, bool) and v > 0
for p in sorted(glob.glob(os.path.join(sys.argv[1], 'cells', '*', 'bench.jsonl'))):
    t = q = 0
    for l in open(p):
        if not l.strip(): continue
        try: r = json.loads(l)
        except Exception: continue
        t += 1
        d, a = r.get('draft_n'), r.get('draft_n_accepted')
        if n(d): q += 1; dr += d
        if n(a): ac += a
    tot += t; pos += q; per.append('%s %d/%d' % (os.path.basename(os.path.dirname(p)), q, t))
print('%d %d %d %d %s' % (tot, pos, dr, ac, '; '.join(per) if per else 'no rows'))
PY
) || ln="0 0 0 0 unavailable (row count failed)"
read -r rows_tot rows_pos drafted accepted rowtxt <<<"$ln"
[[ "$rows_tot" =~ ^[0-9]+$ ]] || { rows_tot=0; rows_pos=0; drafted=0; accepted=0; rowtxt="unavailable ($ln)"; }
# ---- memory record: VRAM and GTT per card, pre-start level vs peak over the sampler lines. Output: line 1 "complete|incomplete|<reason>", line 2 vram text, line 3 gtt text, line 4 sampler text. Never decides a status.
MR=$(python3 -I - "$RUN" "$COVER_S" 2>&1 <<'PY'
import os, re, sys
run, cov = sys.argv[1], int(sys.argv[2])
KINDS = ('vram', 'gtt')
def vals(s):
    f = s.split()
    return [int(x) for x in f] if f and all(x.isdigit() for x in f) else None
reasons = []
def bad(r):
    if r not in reasons: reasons.append(r)
try:
    pre = {k: None for k in KINDS}; peak = {k: None for k in KINDS}
    p = os.path.join(run, 'vram_before.txt')
    if os.path.isfile(p):
        for l in open(p, errors='replace'):
            for k in KINDS:
                if l.startswith('%s_mb_sysfs=' % k): pre[k] = vals(l.split('=', 1)[1].strip())
    else: bad('no vram_before.txt')
    for k in KINDS:
        if not pre[k]: bad('no usable pre-start %s value' % k.upper())
        else: peak[k] = list(pre[k])
    n = ok200 = 0; els = []; badn = {k: 0 for k in KINDS}; noel = 0
    sp = os.path.join(run, 'sampler.log')
    if not os.path.isfile(sp): bad('no sampler.log')
    else:
        for l in open(sp, errors='replace'):
            if 'health=' not in l: continue
            n += 1
            for k in KINDS:
                m = re.search(r'\b%s_mb_sysfs="([^"]*)"' % k, l)
                v = vals(m.group(1)) if m else None
                if v is None or (pre[k] and len(v) != len(pre[k])) or (peak[k] and len(v) != len(peak[k])): badn[k] += 1; continue
                peak[k] = v if peak[k] is None else [max(a, b) for a, b in zip(peak[k], v)]
            e = re.search(r'\bel_s=(\d+)\b', l)
            if e: els.append(int(e.group(1)))
            else: noel += 1
            if re.search(r'health=200\b', l): ok200 += 1
        for k in KINDS:
            if badn[k]: bad('%d sample(s) without a valid %s value' % (badn[k], k.upper()))
        if noel: bad('%d sample(s) without el_s time' % noel)
        if n == 0: bad('no sampler samples')
        elif ok200 == 0: bad('%d samples but none taken while the server was healthy' % n)
    end = None; le = None
    try: le = float(open(os.path.join(run, 'launch_epoch.txt')).read().strip())
    except Exception: bad('no usable launch_epoch.txt (cannot check sampler coverage)')
    stp = os.path.join(run, 'stopping')
    if not os.path.isfile(stp): bad('no stopping marker (cannot check sampler coverage of the run)')
    elif le is not None: end = os.path.getmtime(stp) - le
    gap = 0
    if els and not noel:
        if els[0] > cov: bad('first sample at %d s after launch (> %d s): sampler started late' % (els[0], cov))
        gap = max([b - a for a, b in zip(els, els[1:])] or [0])
        if gap > cov or any(b < a for a, b in zip(els, els[1:])): bad('sampler gap of %d s between samples (> %d s) or times not increasing' % (gap, cov))
        if end is not None and end - els[-1] > cov: bad('last sample at %d s but the server stop was at %.0f s (> %d s): sampler stopped before the run ended' % (els[-1], end, cov))
    def txt(k): return 'pre-start MiB per card=%s; peak MiB per card=%s' % (pre[k] if pre[k] else 'unavailable', peak[k] if peak[k] else 'unavailable')
    print('%s|%s' % ('incomplete' if reasons else 'complete', '; '.join(reasons[:5])))
    print('VRAM used: ' + txt('vram')); print('GTT used: ' + txt('gtt'))
    print('sampler: %d samples (%d healthy), coverage %s s of %s s, max gap %d s' % (n, ok200, ('%d..%d' % (els[0], els[-1])) if els else 'none', ('%.0f' % end) if end is not None else 'unknown', gap))
except Exception as e:
    print('incomplete|memory record check error: %s' % e); print('VRAM used: unavailable'); print('GTT used: unavailable'); print('sampler: unavailable')
PY
) || MR=$'incomplete|memory record check failed to run\nVRAM used: unavailable\nGTT used: unavailable\nsampler: unavailable'
mstate=$(sed -n 1p <<<"$MR"); mreason=${mstate#*|}; mstate=${mstate%%|*}
case $mstate in complete|incomplete) ;; *) mstate=incomplete; mreason="unparsable memory record output: $(oneline <<<"$MR")";; esac
if [ "$mstate" = complete ]; then MEMLINE="memory record: complete"; else MEMLINE="memory record: incomplete (${mreason:-reason not given})"; fi
if [ -f "$RUN/server.log" ]; then
  note ""; note "## What the server log and the result rows show (counts, not the request)"
  note "- flags requested: spec=$([ "$MTP" = on ] && echo "draft-mtp, -md $SIDECAR" || echo "none (no speculative flags)")"
  note "- server.log: 'adding speculative implementation draft-mtp' lines=$nini; 'loading draft model <sidecar>' lines=$nld; 'speculative decoding context initialized' lines=$nctx; MTP error lines (failed to create MTP context / failed to load draft model / no MTP layers / loading error)=$nerr; any speculative/draft init line=$nany"
  note "- MTP draft context created (derived: sidecar loaded AND context initialized AND draft-mtp added AND no error line): $ctx"
  note "- layer offload lines in server.log: ${noffl:-none}; lines with offloaded < total=$noffshort (a record only; no effect on the status)"
  note "- buffers in server.log (model/KV/compute per device, the memory the run actually used): ${nbuf:-none}"
  note "- host (pinned system memory) buffers logged by the server, summed: ${nhost:-0} MiB (a record for reading the GTT figures below; not a rule; the base runs show what the target model alone pins)"
  note "- last server statistics line: ${nst:-none}"
  note "- result rows (cells/*/bench.jsonl): $rows_tot rows, $rows_pos with draft_n > 0, drafted tokens sum=$drafted, accepted tokens sum=$accepted ($rowtxt)"
fi
note ""; note "## Memory record (amdgpu sysfs mem_info_vram_used / mem_info_gtt_used per card, MiB, PCI order; read before launch and every 30 s; no pass/fail rule, no effect on the status; compare with the same-night base run of the same backend)"
note "- $(sed -n 2p <<<"$MR")"; note "- $(sed -n 3p <<<"$MR")"; note "- $(sed -n 4p <<<"$MR")"
note "$MEMLINE"
if [ "$MTP" = on ]; then
  if [ "$OUTCOME" = ok ]; then
    if [ "$ctx" != yes ]; then OUTCOME=partial; REASON="cells complete but the server log does not show a created MTP draft context (sidecar loaded=$nld, initialized=$nctx, draft-mtp added=$nini, errors=$nerr); $REASON"
    elif [ "$drafted" -le 0 ] || [ "$accepted" -le 0 ]; then OUTCOME=partial; REASON="MTP draft context created but drafted=$drafted accepted=$accepted (both must be above zero); $REASON"
    else REASON="$REASON; MTP verified from log and rows: draft context created, drafted=$drafted accepted=$accepted"; fi
  fi
else
  if [ "$OUTCOME" = ok ] && { [ "$nany" -gt 0 ] || [ "$drafted" -gt 0 ]; }; then OUTCOME=partial; REASON="base run is not clean: speculative lines in server.log=$nany, drafted tokens in rows=$drafted; $REASON"; fi
fi
echo "OUTCOME=$OUTCOME"; echo "REASON=$(oneline <<<"$REASON")"; echo "MEMREC=${MEMLINE#memory record: }"
