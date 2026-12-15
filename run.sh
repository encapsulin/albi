#!/bin/sh

LOCK_FILE="/tmp/loop.sh.lock"
exec 9>"$LOCK_FILE"
if ! flock -n 9; then
    echo "loop is already running. Exiting."
    exit 1
fi
START=$(date +%s)

git pull

python3 -m market.main_market main
python3 -m travel.main_travel go road_stagborne_fox
python3 -m farm.main_farm main
python3 -m travel.main_travel go_home
python3 -m market.main_market if_login
python3 -m travel.main_travel go road_market

ELAPSED=$(($(date +%s) - START))
MINUTES=$((ELAPSED / 60))
SECS=$((ELAPSED % 60))
printf "Execution time: %02d:%02d (mm:ss)\n" "$MINUTES" "$SECS"
