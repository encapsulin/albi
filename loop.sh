#!/bin/sh

count=20
while [ "$count" -gt 0 ]; do
    ./run.sh
    count=$((count - 1))
    echo "=== Run $count ==="
done