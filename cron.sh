SHA_REMOTE=$(curl -s https://api.github.com/repos/encapsulin/albi/commits |  jq -r '.[0].sha')
echo $SHA_REMOTE
SHA_LOCAL=$(git rev-parse HEAD)
echo $SHA_LOCAL
if [ "$SHA_LOCAL" = "$SHA_REMOTE" ]; then
    echo "Repository is up to date"
else
    echo "NEW UPDATES available"
    git pull
fi

python3 -m farm.farm_main

python3 -m libs.go_home
