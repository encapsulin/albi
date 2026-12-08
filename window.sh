#sudo apt install wmctrl xdotool
#wmctrl -lG | grep -i "Albion Online Client"
xdotool search --name "Albion Online Client" | while read -r id; do
    eval "$(xdotool getwindowgeometry --shell "$id")"

    jq -n \
        --argjson x "$X" \
        --argjson y "$Y" \
        --argjson w "$WIDTH" \
        --argjson h "$HEIGHT" \
        '{x:$x, y:$y, w:$w, h:$h}' > window.json
done

wmctrl -lG | grep -i "Albion Online Client" | \
awk '{
    printf "{\"x\":%d,\"y\":%d,\"w\":%d,\"h\":%d}\n", $3,$4,$5,$6
}' > window2.json
