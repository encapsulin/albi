#!/bin/sh

LOCK_FILE="/tmp/loop.sh.lock"
exec 9>"$LOCK_FILE"
if ! flock -n 9; then
    echo "App is already running. Exiting."
    exit 1
fi
START=$(date +%s)

git pull

python3 -m market.market_main is_market_ok
if [ $? -eq 0 ]; then
    echo "Market OK"
else
    echo "***Market FAIL"
#    ./libs/tele.py send_msg "market fail $(hostname)"
    sleep 1
    python3 libs/my_screen.py my_screen_capture
    sleep 1
    ./libs/tele.py send_img "market fail $(hostname)"

    python3 -m teleport.teleport main
    python3 -m travel.main_travel go road_market
fi

python3 -m market.market_main main
python3 -m travel.main_travel go road_farm
python3 -m farm.main_farm main
python3 -m teleport.teleport main
python3 -m travel.main_travel go road_market

ELAPSED=$(($(date +%s) - START))
MINUTES=$((ELAPSED / 60))
SECS=$((ELAPSED % 60))
printf "Execution time: %02d:%02d (mm:ss)\n" "$MINUTES" "$SECS"


#sleep 2
#python3 libs/my_screen.py my_screen_capture
#./libs/tele.py send_img "run finish $(hostname)"
#./libs/tele.py send_msg "run finish $(hostname)"
