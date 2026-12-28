#!/bin/sh

TODAY=$(date +%Y%m%d)

for dir in */; do
    [ -d "$dir" ] || continue

    dirname=${dir%/}

    if [ "$dirname" != "$TODAY" ]; then
        echo "Removing: $dirname"
#        rm -rf -- "$dirname"
    fi
done