#!/bin/sh

LOCK_FILE="/tmp/loop.sh.lock"
exec 9>"$LOCK_FILE"
if ! flock -n 9; then
    echo "App is already running. Exiting."
    exit 1
fi
START=$(date +%s)

git pull

python3 -m market.main_market main
if [ $? -eq 0 ]; then
    echo "Function returned True"
else
    echo "Function returned False"
    python3 -m teleport.teleport main
    python3 -m market.main_market if_login
    python3 -m travel.main_travel go road_market
fi
python3 -m travel.main_travel go road_stagborne_nut2
python3 -m farm.main_farm main
python3 -m teleport.teleport main
python3 -m market.main_market if_login
python3 -m travel.main_travel go road_market

ELAPSED=$(($(date +%s) - START))
MINUTES=$((ELAPSED / 60))
SECS=$((ELAPSED % 60))
printf "Execution time: %02d:%02d (mm:ss)\n" "$MINUTES" "$SECS"

#./libs/tele.py send_image "run.sh complete $(hostname)"
sleep 2
python3 libs/my_screen.py my_screen_capture
./libs/tele.py send_image "$(hostname)" "/tmp/predict.png"
