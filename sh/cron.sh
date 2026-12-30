#!/bin/sh

TARGET="/opt/albi/albi/log"
YESTERDAY=$(date -d "yesterday" +%Y%m%d)

cd "$TARGET" || exit 1

if [ -d "$YESTERDAY" ]; then
    echo "rm -rf -- $TARGET/$YESTERDAY"
    rm -rf -- "$TARGET/$YESTERDAY"
else
    echo "Directory not found: $TARGET/$YESTERDAY"
fi