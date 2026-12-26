#!/bin/bash
# window.sh <folder of the game>   opens the game in a real window on Windows (or on Linux: GAME=./Tidelight.x86_64) and takes three pictures of it: does it draw at all? And does it close as it should, from an island too?
# These computers have no graphics card. Windows then draws with its own stand-in, very slowly: this says nothing about speed.
cd "$1" || exit 1; export MSYS_NO_PATHCONV=1 MSYS2_ARG_CONV_EXCL='*'
W=$PWD/../test_work/window; mkdir -p "$W"; W=$(cd "$W" && pwd); path() { if command -v cygpath > /dev/null; then cygpath -m "$1"; else echo "$1"; fi; }; GAME=${GAME:-./Tidelight.exe}; [ "$GAME" = ./Tidelight.exe ] || SOUND="--audio-driver Dummy"
export APPDATA=$(path "$W") LOCALAPPDATA=$(path "$W") SHOT_DIR=$(path "$W")/ XDG_DATA_HOME=$W
timeout -k 10 900 $GAME $SOUND --resolution 1280x720 -- "--test-shoot=home=12,towers;wait=1;snap=day;dusk=1,0;wait=0.2;snap=night;isle=reef,20;wait=0.5;snap=island" --gfx=0 > "$W/log.txt" 2>&1; RC=$?
[ "$(wc -c < "$W/log.txt")" -gt 200 ] || cat "$W"/Godot/app_userdata/Tidelight/logs/godot.log >> "$W/log.txt" 2> /dev/null
head -60 "$W/log.txt" | cut -c1-240
SAID=$(grep "^picture" "$W/log.txt" | tr -d '\r' | tr '\n' ';')
if [ "$(grep -c "^picture.*drawn" "$W/log.txt")" -eq 3 ] && [ $RC -eq 0 ]; then echo "::notice title=The game in a window::$SAID"; else echo "::error title=The game in a window::ended with $RC. $SAID Last: $(grep "^step" "$W/log.txt" | tail -1 | tr -d '\r' | cut -c1-80). $(grep -m4 -E "ERROR|WARNING" "$W/log.txt" | cut -c1-200 | tr '\n\r' '| ')"; exit 1; fi
