import subprocess, json
from PIL import Image, ImageDraw, ImageFont
import os; S=os.path.join(os.path.dirname(os.path.abspath(__file__)),'work'); os.makedirs(S,exist_ok=True); V='/Volumes/Samsung_ssd/Demo_kws/owl3d/out/tutorial/series/'
F='/System/Library/Fonts/Supplemental/Arial Black.ttf'; FR='/System/Library/Fonts/Supplemental/Arial Bold.ttf'
C=[('part1_setup_and_reference',72,3.2,'PART 1','Reference drawing in Blender'),
   ('part2_cutting_cards_in_gimp',32,3.2,'PART 2','Cutting the cards in GIMP'),
   ('part3_body_and_cards',168,2.4,'PART 3','A simple 3D body…'),
   ('part3_body_and_cards',303,2.4,'PART 3','…with painted cards on top'),
   ('part4_face_glasses_pencil',55,3.2,'PART 4','Eyes, blinks, glasses, pencil'),
   ('part5_rig_and_animation',66,3.2,'PART 5','A rig of empties'),
   ('part6_swoop_flight',126.5,3.2,'PART 6','The swoop flight'),
   ('part7_closeup_logo_render',93.5,3.2,'PART 7','Close-up, logo & render'),
   ('part8a_cut_cards_in_gimp',46,3.2,'PART 8','App screens from screenshots'),
   ('part8b_cut_shot_in_blender',153.0,3.2,'PART 8','The cut shot')]
def label(i,k,t):
    im=Image.new('RGBA',(1920,1080),(0,0,0,0)); d=ImageDraw.Draw(im)
    f1=ImageFont.truetype(F,40); f2=ImageFont.truetype(FR,44)
    w1=d.textlength(k,font=f1); w2=d.textlength(t,font=f2)
    d.rounded_rectangle((60,70,60+w1+40,135),radius=10,fill=(255,122,26)); d.text((80,76),k,font=f1,fill=(24,20,17))
    d.rounded_rectangle((60+w1+52,70,60+w1+52+w2+40,135),radius=10,fill=(20,17,14,230)); d.text((60+w1+72,77),t,font=f2,fill=(255,255,255))
    im.save(f'{S}/lab{i}.png')
for i,(p,t,d,k,txt) in enumerate(C):
    label(i,k,txt)
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-t',str(d),'-i',V+p+'.mp4','-i',f'{S}/lab{i}.png','-filter_complex','[0:v]fps=30,format=yuv420p,setsar=1[b];[b][1:v]overlay=0:0,format=yuv420p','-an','-c:v','libx264','-crf','18','-preset','fast',f'{S}/c{i}.mp4'],check=True)
json.dump([c[2] for c in C],open(S+'/durs.json','w'))
