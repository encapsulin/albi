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
python3 -m travel.main_travel go_birchcopse
python3 -m travel.main_travel go_farm_point2
python3 -m farm.main_farm main 100
python3 -m travel.main_travel go_market
python3 -m market.main_market main

MINUTES=$((SECONDS / 60))
SECS=$((SECONDS % 60))
printf "Execution time: %02d:%02d (mm:ss)\n" "$MINUTES" "$SECS"
