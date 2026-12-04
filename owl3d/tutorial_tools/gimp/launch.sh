#!/bin/zsh
# Fresh GIMP with its own config dir (no personal prefs/recent files), bridge running, window placed.
D=${0:a:h}; cd $D; rm -f ready quit cmd.json res.json
export BT_DIR=${D:h} GIMP3_DIRECTORY=$D/cfg
/Applications/GIMP.app/Contents/MacOS/gimp --no-splash --batch-interpreter=python-fu-eval -b "exec(open('$D/bridge.py').read())" "$@" > gimp.log 2>&1 &
PID=$!; echo $PID > pid
for i in $(seq 200); do [ -f ready ] && break; sleep 0.25; done
sleep 3
osascript -e "tell application \"System Events\" to tell (first process whose unix id is $PID) to set frontmost to true" \
          -e "tell application \"System Events\" to tell (first process whose unix id is $PID) to set position of (first window whose name does not start with \"Welcome\") to {0, 32}" \
          -e "tell application \"System Events\" to tell (first process whose unix id is $PID) to set size of (first window whose name does not start with \"Welcome\") to {1512, 950}"
sleep 1
