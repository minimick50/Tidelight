#!/bin/bash
# pad.sh <folder of the game>   the game in a window on Linux, played with a controller that Linux takes for a real one (pad.py): what a Steam Deck gives a game.
# Only for the computers GitHub lends out: it needs the right to make one (/dev/uinput).
HERE=$(cd "$(dirname "$0")" && pwd); cd "$1" || exit 1; W=$PWD/../test_work/pad; mkdir -p "$W"; W=$(cd "$W" && pwd); export PAD_ASKS=$W/asks.txt XDG_DATA_HOME=$W SteamDeck=1; rm -f "$PAD_ASKS"
sudo modprobe uinput 2> /dev/null || { sudo apt-get install -y -q "linux-modules-extra-$(uname -r)" > /dev/null 2>&1; sudo modprobe uinput; }
[ -e /dev/uinput ] || { echo "::warning title=A controller::this computer cannot make one up"; exit 0; }
sudo python3 "$HERE/pad.py" "$PAD_ASKS" > "$W/pad.txt" 2>&1 &
sleep 3; sudo chmod a+rw /dev/input/event* /dev/input/js* 2> /dev/null; ls -l /dev/input | tail -8
timeout -k 10 600 ./Tidelight.x86_64 --audio-driver Dummy --resolution 1280x800 -- --test-deck=real --gfx=0 > "$W/log.txt" 2>&1; RC=$?
echo end >> "$PAD_ASKS"; sleep 1; cat "$W/pad.txt"; grep -vE "^Vulkan|^Godot|^$" "$W/log.txt" | head -60 | cut -c1-240
GOOD=$(grep -c "^    *ok  " "$W/log.txt"); BAD=$(grep -E "FAIL|SCRIPT ERROR" "$W/log.txt" | head -4 | cut -c1-200 | tr '\n' ';'); SHOOK=$(grep -c "^rumble, " "$W/pad.txt")
if [ -z "$BAD" ] && [ $RC -eq 0 ] && [ "$GOOD" -ge 12 ] && [ "$SHOOK" -gt 0 ]; then echo "::notice title=A controller::$GOOD things done with it, all good, and it was made to rumble $SHOOK times"; else echo "::error title=A controller::ended with $RC, $GOOD good, rumbled $SHOOK times. $BAD $(tail -2 "$W/pad.txt" | tr '\n' ';')"; exit 1; fi
