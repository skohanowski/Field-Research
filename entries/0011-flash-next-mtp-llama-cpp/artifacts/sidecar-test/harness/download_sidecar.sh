#!/bin/bash
# download_sidecar.sh --dry-run | --execute | --verify
# Fetches the Flash-Next MTP head (self-contained Q4_K_M, 2786204800 B) from the PUBLIC repo unsloth/Qwen3.8-Flash-Next-GGUF, path MTP/mtp-Qwen3.8-Flash-Next-Q4_K_M.gguf, anonymously, into $ON/models/ (never $MODEL_ROOT).
# Anonymous: curl -q (ignores any .curlrc), no Authorization header, no token, no netrc; HF_TOKEN and credential files are never read.
# The sha256 and size are taken from the live Hugging Face file listing (LFS oid) AND compared with the values pinned in common.sh; any mismatch (listing vs pinned, size, or sha256 of the file) aborts, and a bad .part is removed by its exact path.
# Exit: 0 present and verified; 2 usage/environment; 3 listing unreadable or differs from pinned; 4 size/sha256 mismatch (aborts the night: run_all does not start any run); 5 download failed.
source "$(dirname "$(readlink -f "$0")")/common.sh"
MODE=${1:-}; [ $# = 1 ] && case $MODE in --dry-run|--execute|--verify) true;; *) false;; esac || { echo "usage: download_sidecar.sh --dry-run | --execute | --verify"; exit 2; }
REPO=unsloth/Qwen3.8-Flash-Next-GGUF; RPATH=MTP/$SIDECAR_FILE
LIST_URL=https://huggingface.co/api/models/$REPO/tree/main/MTP
FILE_URL=https://huggingface.co/$REPO/resolve/main/$RPATH
PART=$SIDECAR.part; STAMP=$SIDECAR.verified
live_listing(){ curl -q -fsS -m 60 "$LIST_URL" | python3 -I -c '
import json, sys
want = sys.argv[1]
for x in json.load(sys.stdin):
    if x.get("path") == want:
        print(x.get("size"), (x.get("lfs") or {}).get("oid")); sys.exit(0)
sys.exit(1)' "$RPATH"; }
check_file(){ # $1 = file; compares size and sha256 with the pinned values (which were compared with the live listing before); 0 ok, 4 mismatch
  local sz sh; sz=$(stat -c %s "$1"); [ "$sz" = "$SIDECAR_BYTES" ] || { echo "SIZE MISMATCH: $1 is $sz B, expected $SIDECAR_BYTES"; return 4; }
  sh=$(sha256sum "$1" | cut -d' ' -f1); [ "$sh" = "$SIDECAR_SHA256" ] || { echo "SHA256 MISMATCH: $1 is $sh, expected $SIDECAR_SHA256"; return 4; }
  echo "verified: $1 $sz B sha256 $sh"; }
L=$(live_listing); lrc=$?
if [ $lrc != 0 ] || [ -z "$L" ]; then
  [ "$MODE" = --dry-run ] && echo "[dry-run] live listing NOT readable now ($LIST_URL): a real run would abort (exit 3)" || { echo "ABORT: cannot read the Hugging Face listing $LIST_URL (curl/parse rc=$lrc)"; exit 3; }
  L="unreadable unreadable"
fi
LS=${L%% *}; LH=${L##* }
if [ "$MODE" = --dry-run ]; then
  echo "[dry-run] download_sidecar: repo $REPO file $RPATH -> $SIDECAR (anonymous curl -q -fL -C - into $PART, then size + sha256 check, then rename; no token)"
  echo "[dry-run] live listing: size=$LS sha256(lfs oid)=$LH ; pinned: size=$SIDECAR_BYTES sha256=$SIDECAR_SHA256 ; $([ "$LS" = "$SIDECAR_BYTES" ] && [ "$LH" = "$SIDECAR_SHA256" ] && echo 'MATCH' || echo 'DIFFERENT OR UNREADABLE (a real run would abort, exit 3)')"
  echo "[dry-run] target dir $(dirname "$SIDECAR") free: $(df -B1G --output=avail "$(dirname "$SIDECAR")" | tail -1 | tr -d ' ') GiB (needs >= 6)"
  echo "[dry-run] file now: $([ -f "$SIDECAR" ] && stat -c '%s B' "$SIDECAR" || echo 'not downloaded (nothing is downloaded in a dry run)')"
  exit 0
fi
[ "$LS" = "$SIDECAR_BYTES" ] && [ "$LH" = "$SIDECAR_SHA256" ] || { echo "ABORT: live Hugging Face listing (size=$LS sha256=$LH) differs from the pinned values (size=$SIDECAR_BYTES sha256=$SIDECAR_SHA256)"; exit 3; }
mkdir -p "$(dirname "$SIDECAR")"
if [ -f "$SIDECAR" ]; then
  check_file "$SIDECAR" && { echo "$(ts) sha256 $SIDECAR_SHA256 size $SIDECAR_BYTES" > "$STAMP"; exit 0; }
  echo "ABORT: existing $SIDECAR does not match (left in place for inspection)"; exit 4
fi
[ "$MODE" = --verify ] && { echo "sidecar not present: $SIDECAR"; exit 2; }
avail=$(df -B1 --output=avail "$(dirname "$SIDECAR")" | tail -1 | tr -d ' ')
[ "$avail" -ge 6000000000 ] || { echo "ABORT: less than 6 GB free in $(dirname "$SIDECAR")"; exit 2; }
echo "$(ts) downloading $FILE_URL (anonymous) -> $PART"
curl -q -fL --retry 3 --retry-delay 10 -C - -o "$PART" "$FILE_URL" || { echo "ABORT: download failed ($PART kept for a resume)"; exit 5; }
check_file "$PART"; crc=$?
if [ $crc != 0 ]; then rm -f -- "$PART"; echo "ABORT: bad download removed ($PART)"; exit 4; fi
mv -f -- "$PART" "$SIDECAR" && echo "$(ts) sha256 $SIDECAR_SHA256 size $SIDECAR_BYTES" > "$STAMP" && echo "downloaded and verified: $SIDECAR"
