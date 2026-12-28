#!/bin/sh

count=${1:-2}
case $count in
    ''|*[!0-9]*)
        echo "Usage: $0 [non-negative integer count]" >&2
        exit 2
        ;;
esac

while [ "${count#0}" != "$count" ]; do
    count=${count#0}
done
if [ -z "$count" ]; then
    count=1
fi

#./libs/tele.py send_msg "$(hostname) loop start"
sleep 1
python3 libs/my_screen.py my_screen_capture
sleep 1
./libs/tele.py send_img "$(hostname) loop start "

while [ "$count" -gt 0 ]; do
    ./run.sh
    count=$((count - 1))
    echo "=== Run $count ==="
done

#./libs/tele.py send_msg "$(hostname) loop done"
#./libs/tele.py send_image "$(hostname) loop done" "/tmp/predict.png"
sleep 1
python3 libs/my_screen.py my_screen_capture
sleep 1
./libs/tele.py send_img "loop finish $(hostname)"
