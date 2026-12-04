#!/bin/zsh
D=${0:a:h}; cd $D
./launch.sh
python3 -c "import time;print(time.time())" > rec_t0.txt
ffmpeg -v error -y -f avfoundation -pixel_format nv12 -framerate 30 -capture_cursor 1 -capture_mouse_clicks 1 -i "5:none" \
  -vf "crop=3024:1834:0:130" -c:v libx264 -crf 20 -preset veryfast lesson_raw.mp4 > ffmpeg.log 2>&1 &
FF=$!
sleep 1
python3 lesson2.py > run.log 2>&1
sleep 2; kill -INT $FF; wait $FF
kill $(cat pid) 2>/dev/null
echo DONE
