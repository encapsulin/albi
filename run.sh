#!/bin/bash

LOCK_FILE="/tmp/loop.sh.lock"
exec 200>"$LOCK_FILE"
if ! flock -n 200; then
    echo "loop is already running. Exiting."
    exit 1
fi
echo "loop started..."
SECONDS=0

git pull

sh ./run_farm.sh
sh ./run_sell.sh

MINUTES=$((SECONDS / 60))
SECS=$((SECONDS % 60))
printf "Execution time: %02d:%02d (mm:ss)\n" "$MINUTES" "$SECS"
