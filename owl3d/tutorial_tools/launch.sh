#!/bin/zsh
# Fresh lesson Blender, sized to the screen, frontmost. Targets the lesson process by PID only.
D=${0:a:h}; cd $D; rm -f ready cmd.json res.json; cp -f owl_lesson_src.blend owl_lesson.blend
/Applications/Blender.app/Contents/MacOS/Blender owl_lesson.blend --python server.py > blender.log 2>&1 &
PID=$!; echo $PID > pid
for i in $(seq 80); do [ -f ready ] && break; sleep 0.25; done
sleep 1.5
osascript -e "tell application \"System Events\" to tell (first process whose unix id is $PID) to set frontmost to true" \
          -e "tell application \"System Events\" to tell (first process whose unix id is $PID) to set position of window 1 to {0, 32}" \
          -e "tell application \"System Events\" to tell (first process whose unix id is $PID) to set size of window 1 to {1512, 950}"
sleep 1
