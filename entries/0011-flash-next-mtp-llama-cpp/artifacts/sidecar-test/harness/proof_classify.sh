#!/bin/bash
# proof_classify.sh -- proves the status logic and the memory record of classify_run.sh on a SCRATCH COPY (mktemp -d) with synthetic files; touches nothing else. Output: classification_proof.txt
# Each case states the expected OUTCOME and the expected memory-record state; the script prints PASS/FAIL per case and exits non-zero on any FAIL.
HERE=$(dirname "$(readlink -f "$0")"); T=$(mktemp -d) || exit 1
cp "$HERE/classify_run.sh" "$HERE/common.sh" "$T/"
SC=$(bash -c "source $T/common.sh; echo \$SIDECAR")
FAILS=0
mk(){ # mk NAME PRE_GTT SAMPLES(semicolon list "el health vram0 vram1 gtt0 gtt1") STOP_EL ; builds $T/NAME
  local stop=$4 d=$T/$1; mkdir -p "$d/cells/c1"; echo 1000000000.0 > "$d/launch_epoch.txt"
  printf 'vram_mb_sysfs=16 16\ngtt_mb_sysfs=%s\n' "$2" > "$d/vram_before.txt"
  : > "$d/sampler.log"; local s; IFS=';' read -ra A <<<"$3"
  for s in "${A[@]}"; do set -- $s; echo "t=00:00:00 el_s=$1 health=$2 rss_kb=1 memavail_kb=1 vram_mb_sysfs=\"$3 $4\" gtt_mb_sysfs=\"$5 $6\" power_w=\"1 1\"" >> "$d/sampler.log"; done
  touch -d "@$((1000000000 + stop))" "$d/stopping"; }
log(){ printf "%s\n" "load_tensors: offloaded 49/49 layers to GPU" "Vulkan_Host model buffer size = 497.32 MiB" > "$T/$1/server.log"
  [ "$2" = mtp ] && printf "%s\n" "loading draft model '$SC'" "adding speculative implementation 'draft-mtp'" "speculative decoding context initialized" >> "$T/$1/server.log"
  [ "$2" = err ] && printf "%s\n" "loading draft model '$SC'" "failed to load draft model" >> "$T/$1/server.log"; true; }
rows(){ echo "{\"draft_n\": $2, \"draft_n_accepted\": $3}" > "$T/$1/cells/c1/bench.jsonl"; }
GOOD="30 200 100 100 12 12;60 200 29000 29500 600 14;90 200 30500 30600 1020 14;120 200 30000 30000 1020 14"   # el health vram0 vram1 gtt0 gtt1
run(){ # run NAME MTP INCOMING EXPECT_OUTCOME EXPECT_MEM(complete|incomplete) DESCRIPTION
  local out outc mem notes; echo "case: $6"; out=$("$T/classify_run.sh" "$T/$1" "$2" "$3" "incoming reason" 2>&1 | cut -c1-500); echo "$out"
  outc=$(sed -n 's/^OUTCOME=//p' <<<"$out"); mem=$(sed -n 's/^MEMREC=//p' <<<"$out"); notes=$(grep -a -E '^(- VRAM used|- GTT used|- sampler|memory record:)' "$T/$1/run_notes.md" | cut -c1-300)
  echo "run_notes.md memory lines:"; echo "$notes"
  if [ "$outc" = "$4" ] && [ "${mem%% *}" = "$5" ] && grep -q -x "memory record: ${mem}" "$T/$1/run_notes.md"; then echo "PASS (outcome $outc, memory record ${mem%% *})"; else echo "FAIL (expected outcome $4 and memory record $5; got outcome '$outc', memrec '$mem')"; FAILS=$((FAILS+1)); fi; echo; }
{
echo "classification proof, run $(date -u +%FT%TZ) on a scratch copy ($T): classify_run.sh + common.sh, synthetic launch_epoch/vram_before/sampler/server.log/bench.jsonl/stopping. COVER_S=$(bash -c "source $T/common.sh; echo \$COVER_S"). No memory threshold exists any more."
mk ok "12 12" "$GOOD" 130; log ok mtp; rows ok 30 20; run ok on ok ok complete "ok: MTP context created, drafted 30 accepted 20, memory record complete"
mk zero "12 12" "$GOOD" 130; log zero mtp; rows zero 0 0; run zero on ok partial complete "zero drafts: context created, drafted 0 accepted 0 -> partial"
mk zacc "12 12" "$GOOD" 130; log zacc mtp; rows zacc 30 0; run zacc on ok partial complete "drafted 30 but accepted 0 -> partial"
mk lf "12 12" "$GOOD" 130; log lf err; rows lf 0 0; run lf on failed failed complete "load failure incl. out of memory (run_llama.sh passes failed) -> stays failed"
mk lfnomem "" "" 130; rm -f "$T/lfnomem/stopping" "$T/lfnomem/sampler.log" "$T/lfnomem/vram_before.txt" "$T/lfnomem/launch_epoch.txt"; log lfnomem err; run lfnomem on failed failed incomplete "load failure with no memory files at all -> failed, record incomplete"
mk incomp "12 12" "30 200 100 100 12 12;60 200 100 100 unavailable;90 200 100 100 20 14" 130; sed -i 's/gtt_mb_sysfs="unavailable "/gtt_mb_sysfs="unavailable"/' "$T/incomp/sampler.log"; log incomp mtp; rows incomp 30 20; run incomp on ok ok incomplete "incomplete memory record (one sample without GTT value), drafts present -> still ok, incomplete line visible"
mk incomp2 "12 12" "30 503 100 100 12 12;60 200 100 100 20 14" 4000; log incomp2 mtp; rows incomp2 30 20; run incomp2 on ok ok incomplete "sampler died after 60 s of a 4000 s run, drafts present -> ok, incomplete line"
mk big "12 12" "30 200 100 100 12 12;60 200 100 100 9000 14;90 200 100 100 9000 14;120 200 100 100 9000 14" 130; log big mtp; rows big 30 20; run big on ok ok complete "huge GTT rise (9 GB) with drafts -> still ok (no memory threshold), peak reported"
mk base "12 12" "30 200 100 100 12 12;60 200 100 100 3500 14;90 200 100 100 3500 14;120 200 100 100 3500 14" 130; log base none; rows base 0 0; run base off ok ok complete "base run: ok, memory recorded"
mk basespec "12 12" "$GOOD" 130; log basespec mtp; rows basespec 30 20; run basespec off ok partial complete "base run showing speculative lines/drafts -> partial (unchanged rule)"
mk novram "12 12" "$GOOD" 130; sed -i 's/ vram_mb_sysfs="[^"]*"//' "$T/novram/sampler.log"; log novram mtp; rows novram 30 20; run novram on ok ok incomplete "sampler lines without VRAM field -> ok, record incomplete"
mk nopre "" "$GOOD" 130; log nopre mtp; rows nopre 30 20; run nopre on ok ok incomplete "no pre-start GTT value -> ok, record incomplete"
mk nostop "12 12" "$GOOD" 130; rm -f "$T/nostop/stopping"; log nostop mtp; rows nostop 30 20; run nostop on ok ok incomplete "no stopping marker -> ok, record incomplete"
mk gap "12 12" "30 200 100 100 12 12;60 200 100 100 20 14;1500 200 100 100 20 14;1530 200 100 100 20 14" 1560; log gap mtp; rows gap 30 20; run gap on ok ok incomplete "sampler stuck 1440 s mid-run -> ok, record incomplete"
mk late "12 12" "600 200 100 100 12 12;630 200 100 100 20 14" 660; log late mtp; rows late 30 20; run late on ok ok incomplete "sampler started 600 s after launch -> ok, record incomplete"
mk full "12 12" "$(seq -s';' 30 30 3000 | sed 's/\([0-9]*\)/\1 200 100 100 1020 14/g')" 3010; log full mtp; rows full 30 20; run full on ok ok complete "long run, 100 samples, full coverage -> ok, complete"
echo "TOTAL FAILS: $FAILS"
} > "$HERE/classification_proof.txt" 2>&1
rm -rf -- "$T"
tail -1 "$HERE/classification_proof.txt"; grep -c '^PASS' "$HERE/classification_proof.txt"; [ $FAILS = 0 ]
