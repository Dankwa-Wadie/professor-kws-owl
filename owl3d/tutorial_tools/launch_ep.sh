#!/bin/zsh
# Usage: launch_ep.sh new | <file.blend>. Factory settings so the UI matches a fresh install.
D=${0:a:h}; cd $D; rm -f ready cmd.json res.json
export BT_DIR=$D
if [ "$1" = new ]; then ARGS=(--factory-startup); else ARGS=(--factory-startup "$1"); fi
/Applications/Blender.app/Contents/MacOS/Blender $ARGS --python server.py > blender.log 2>&1 &
PID=$!; echo $PID > pid
for i in $(seq 80); do [ -f ready ] && break; sleep 0.25; done
sleep 1.5
osascript -e "tell application \"System Events\" to tell (first process whose unix id is $PID) to set frontmost to true" \
          -e "tell application \"System Events\" to tell (first process whose unix id is $PID) to set position of window 1 to {0, 32}" \
          -e "tell application \"System Events\" to tell (first process whose unix id is $PID) to set size of window 1 to {1512, 950}"
sleep 1
