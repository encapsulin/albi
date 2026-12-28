#!/bin/sh

TARGET="/opt/albi/albi/log"
TODAY=$(date +%Y%m%d)

cd "$TARGET" || exit 1

for dir in */; do
    [ -d "$dir" ] || continue

    dirname=${dir%/}

    if [ "$dirname" != "$TODAY" ]; then
        echo "Removing: $TARGET/$dirname"
#        rm -rf -- "$dirname"
    fi
done