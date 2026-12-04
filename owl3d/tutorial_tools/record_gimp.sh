#!/bin/zsh
# Usage: record_gimp.sh <N>  — fresh GIMP with the reference open, record screen, run epN.py.
D=${0:a:h}; cd $D; N=$1
touch gimp/quit; sleep 1; kill $(cat gimp/pid) 2>/dev/null; sleep 2; rm -f gimp/quit
./gimp/launch.sh /Volumes/Samsung_ssd/Demo_kws/owl3d/tutorial_files/ref/mascot-wave.png
python3 -c "import time;print(time.time())" > ep$N/rec_t0.txt
ffmpeg -v error -y -f avfoundation -pixel_format nv12 -framerate 30 -capture_cursor 1 -capture_mouse_clicks 1 -i "5:none" \
  -vf "crop=3024:1834:0:130" -c:v libx264 -crf 20 -preset veryfast ep$N/raw.mp4 > ep$N/ffmpeg.log 2>&1 &
FF=$!
sleep 1
python3 ep$N.py > ep$N/run.log 2>&1
sleep 2; kill -INT $FF; wait $FF
touch gimp/quit; sleep 1; kill $(cat gimp/pid) 2>/dev/null
echo DONE
