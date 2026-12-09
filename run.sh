#!/bin/sh

LOCK_FILE="/tmp/loop.sh.lock"
exec 9>"$LOCK_FILE"
if ! flock -n 9; then
    echo "loop is already running. Exiting."
    exit 1
fi
echo "loop started..."
START=$(date +%s)

git pull

sh ./run_farm.sh
sh ./run_sell.sh

ELAPSED=$(($(date +%s) - START))
MINUTES=$((ELAPSED / 60))
SECS=$((ELAPSED % 60))
printf "Execution time: %02d:%02d (mm:ss)\n" "$MINUTES" "$SECS"
