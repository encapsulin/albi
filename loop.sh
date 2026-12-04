if pgrep -f "loop.sh" > /dev/null; then
    echo "Script is already running. Exiting."
    exit 1
fi

git pull

python3 -m travel.main_travel go_farm_point

python3 -m farm.farm_main

python3 -m libs.go_home

python3 -m travel.main_travel go_market
python3 -m market.main_market
python3 -m travel.main_travel quit_market