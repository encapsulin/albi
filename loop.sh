if pgrep -f "loop.sh" > /dev/null; then
    echo "Script is already running. Exiting."
    exit 1
fi

git pull

python3 -m travel.main_travel go_birchcopse
python3 -m travel.main_travel go_farm_point

python3 -m farm.farm_main main 100
#python3 -m libs.go_home

python3 -m travel.main_travel go_market_in
python3 -m market.main_market main
#python3 -m travel.main_travel go_market_out