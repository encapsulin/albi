#!/bin/sh

TARGET="/opt/albi/albi/log"
YESTERDAY=$(date -d "yesterday" +%Y%m%d)

cd "$TARGET" || exit 1

if [ -d "$YESTERDAY" ]; then
    echo "Removing: $TARGET/$YESTERDAY"
    # rm -rf -- "$YESTERDAY"
else
    echo "Directory not found: $TARGET/$YESTERDAY"
fi