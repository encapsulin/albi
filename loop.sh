#!/bin/sh

count=10
while [ "$count" -gt 0 ]; do
    ./run.sh
    count=$((count - 1))
    echo "=== Run $count ==="
done