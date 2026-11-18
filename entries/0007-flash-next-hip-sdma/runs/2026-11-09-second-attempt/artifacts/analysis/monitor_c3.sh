# Copy of the 30 s monitoring loop that ran beside the server in both aider runs (paths scrubbed: VRAM_CMD is the command below). Not run for the stall experiments E1 to E2b.
#!/bin/bash
# usage: monitor_c3.sh OUT PID CELLDIR -- every 30 s until pid dies. Pure reads (plus sudo amd-smi / dmesg). No kill rule.
# Also accumulates SVM-failure timestamps (svm_ts.txt) and other kernel lines since launch so the dmesg ring wrap cannot hide them.
OUT=${1:?}; PID=${2:?}; D=${3:?}; BASE=$(cat $D/svm_base.txt); SDA0=$(cat $D/sda_base.txt); LAST=$BASE
LE=$(cat $D/launch_epoch.txt); : > $D/svm_ts.txt; : > $D/dmesg_other_since_launch.txt
exec >> "$OUT" 2>&1
while kill -0 "$PID" 2>/dev/null; do
  T=$D/.dm.$$; sudo -n dmesg > $T 2>/dev/null
  awk -F'[][]' -v L=$LAST '/SVM mapping failed/ {x=$2; gsub(/ /,"",x); if (x+0>L) printf "%.6f\n", x}' $T >> $D/svm_ts.txt
  awk -F'[][]' -v L=$LAST '!/SVM mapping failed/ {x=$2; gsub(/ /,"",x); if (x+0>L) print}' $T >> $D/dmesg_other_since_launch.txt
  NL=$(awk -F'[][]' '{x=$2; gsub(/ /,"",x); if (x+0>m) m=x+0} END{printf "%.6f", m}' $T); [ -n "$NL" ] && LAST=$NL
  head -1 $T | cut -c1-40 > $D/dmesg_first_line_latest.txt; wc -l < $T > $D/dmesg_lines_latest.txt; rm -f $T
  SVM=$(wc -l < $D/svm_ts.txt)
  H=$(curl -s -o /dev/null -m 3 -w %{http_code} localhost:8400/health)
  RSS=$(awk '/VmRSS/{print $2}' /proc/$PID/status 2>/dev/null); RF=$(awk '/RssFile/{print $2}' /proc/$PID/status 2>/dev/null)
  MA=$(awk '/^MemAvailable/{print $2}' /proc/meminfo); CA=$(awk '/^Cached/{print $2}' /proc/meminfo)
  SDA=$(awk '$3=="sda"{print $6}' /proc/diskstats)
  V=$($VRAM_CMD)
  echo "t=$(date -u +%T) el_s=$(awk -v n=$(date +%s.%N) -v l=$LE 'BEGIN{printf "%.0f", n-l}') health=$H rss_kb=$RSS rssfile_kb=$RF memavail_kb=$MA cached_kb=$CA sda_read_B_cum=$((SDA*512)) sda_read_B_since_launch=$(( (SDA-SDA0)*512 )) vram_mb_g0_g1_w_g0_g1=\"$V\" svm_so_far=$SVM"
  sleep 30
done
