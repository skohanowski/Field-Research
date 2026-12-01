#!/usr/bin/env bash
# run_pool.sh : runs batches D, D2, E through one 4-wide pool, in order. E jobs start only before E_CUTOFF; everything is killed at HARD_END.
D=<think-matrix>
P="cpp-allergies cpp-queen-attack java-palindrome-products python-hangman rust-decimal rust-word-count"
E_CUTOFF=$(date -u -d '2026-12-01 06:15:00' +%s); HARD_END=$(date -u -d '2026-12-01 06:23:00' +%s)
jobs=()
for s in 1 2; do for p in $P; do jobs+=("D $p $s"); done; done
for p in $P; do jobs+=("D2 $p 0"); done
for p in $P; do jobs+=("E $p 1"); done
printf '%s\n' "${jobs[@]}" | xargs -P 4 -L 1 bash -c '
b=$0; p=$1; s=$2; now=$(date -u +%s)
[ "$b" = E ] && [ $now -ge '"$E_CUTOFF"' ] && { echo "SKIPPED $b $p $s (after cutoff)"; exit 0; }
[ $now -ge '"$HARD_END"' ] && { echo "SKIPPED $b $p $s (hard end)"; exit 0; }
case $b in
 D)  K="{\"temperature\":1.0,\"top_p\":0.95,\"top_k\":20,\"min_p\":0,\"seed\":$s,\"chat_template_kwargs\":{\"reasoning_effort\":\"medium\"}}"; O=D/$p.s$s;;
 D2) K="{\"temperature\":0,\"top_p\":0.95,\"top_k\":20,\"min_p\":0.05,\"chat_template_kwargs\":{\"reasoning_effort\":\"medium\"}}"; O=D2/$p;;
 E)  K="{\"temperature\":0.7,\"top_p\":0.8,\"top_k\":20,\"min_p\":0,\"seed\":$s,\"chat_template_kwargs\":{\"reasoning_effort\":\"medium\"}}"; O=E/$p.s$s;;
esac
echo "$(date -u +%T) START $b $p $s"
timeout $(( '"$HARD_END"' - now )) python3 '"$D"'/diag/stream_client2.py '"$D"'/prompts/aider-$p.json '"$D"'/diag/runs/$O --max-tokens 9000 --kwargs "$K" > '"$D"'/diag/runs/$b.$p.$s.out 2>&1
echo "$(date -u +%T) END $b $p $s rc=$?"
'
