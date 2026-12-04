#!/bin/zsh
cd ${0:a:h}; TF=/Volumes/Samsung_ssd/Demo_kws/owl3d/tutorial_files; S=/Volumes/Samsung_ssd/Demo_kws/owl3d/out/tutorial/series
./record_ep.sh 3 $TF/owl_part1.blend && python3 mux_ep.py ep3 $S/part3_body_and_cards.mp4
./record_ep.sh 4 $TF/owl_part3.blend && python3 mux_ep.py ep4 $S/part4_face_glasses_pencil.mp4
./launch_ep.sh $TF/owl_part4.blend && python3 ep5.py --dry > ep5/dry2.log 2>&1; kill $(cat pid)
./record_ep.sh 6 $TF/owl_part5.blend && python3 mux_ep.py ep6 $S/part6_swoop_flight.mp4
grep -h FALLBACKS ep3/run.log ep4/run.log ep5/dry2.log ep6/run.log
echo ALLDONE
