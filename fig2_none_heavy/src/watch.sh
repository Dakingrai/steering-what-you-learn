#!/bin/bash
# Check the given jobs every 20 min: one line per check in PROGRESS.md. Exits (waking the session) when any job's state
# changes, when all have ended, or when a running job's log has been silent for 45 min. Usage: bash src/watch.sh <jobid> [...]
cd "$(dirname "$0")/.."; IDS=$(IFS=,; echo "$*")
states() { sacct -n -X -j "$IDS" -o jobid,state%20 2>/dev/null | awk '{print $1"="$2}' | paste -sd' '; }
first=$(states); n=0
while true; do
    now=$(states); msg=""; hung=""
    for j in "$@"; do
        [[ "$now" == *"$j=RUNNING"* ]] || continue
        log=$(ls -t logs/*-"$j".out 2>/dev/null | head -1); [[ -n "$log" ]] || continue
        age=$(( ($(date +%s) - $(stat -c %Y "$log")) / 60 ))
        loss=$(tr '\r' '\n' < "$log" | grep -aoE "Step [0-9]+: loss = [^,]+, batch_loss = [^,]+" | tail -1)
        last=$(tr '\r' '\n' < "$log" | grep -a . | tail -1 | tr -dc '[:print:]' | cut -c1-90)
        ck=$(grep -acE "Saved checkpoint to" "$log"); gpu=$(tail -10 "logs/gpu-$j.csv" 2>/dev/null | awk -F', ' '{u+=$3; m=$4; n++} END{if(n) printf "%.0f%% util, %s MiB", u/n, m}')
        msg+=" | $j: ${loss:-no training loss line}; checkpoints $ck; gpu ${gpu:-n/a}; log ${age} min old; last '$last'"
        grep -aqE "loss = (nan|inf)" "$log" && hung="$j non-finite loss"
        (( age >= 45 )) && hung="$j silent for $age min"
    done
    if (( n % 20 == 0 )) || [[ "$now" != "$first" || -n "$hung" ]]; then
        echo "- check $(date '+%m-%d %H:%M'): $now; scratch free $(df -h /scratch | awk 'END{print $4}')$msg" >> PROGRESS.md
    fi
    if [[ -n "$hung" ]]; then echo "PROBLEM $hung"; echo "$now$msg"; exit 0; fi
    if [[ -n "$now" && "$now" != "$first" ]]; then echo "STATE CHANGE: $first -> $now$msg"; exit 0; fi
    n=$((n + 1)); sleep 60
done
