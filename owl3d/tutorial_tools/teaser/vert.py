import json, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os; S=os.path.join(os.path.dirname(os.path.abspath(__file__)),'work'); os.makedirs(S,exist_ok=True); V='/Volumes/Samsung_ssd/Demo_kws/owl3d/out/tutorial/series/'
F='/System/Library/Fonts/Supplemental/Arial Black.ttf'; FB='/System/Library/Fonts/Supplemental/Arial Bold.ttf'
M='/Volumes/Samsung_ssd/Demo_kws/brag-output/work/music.wav'
fmt=sys.argv[1]; W=1080; H={'v':1920,'p':1350}[fmt]; HOOK={'v':'brag_v.mp4','p':'brag_p.mp4'}[fmt]
ORG=(255,122,26); DK=(24,20,17); P=f'{S}/{fmt}_'
if fmt=='v': box=1080; by=420; L=dict(t1=(96,150),t2=(46,280),k=(64,1560),txt=(52,1690))
else: box=1000; by=150; L=dict(t1=(64,22),t2=(0,0),k=(44,1178),txt=(40,1250))
def ctext(d,t,font,sz,y,c,x0=None):
    f=ImageFont.truetype(font,sz); w=d.textlength(t,font=f); x=(W-w)/2 if x0 is None else x0; d.text((x+3,y+3),t,font=f,fill=(0,0,0)); d.text((x,y),t,font=f,fill=c)
def warm():
    bg=Image.new('RGB',(W,H),DK); g=Image.new('L',(W,H),0); ImageDraw.Draw(g).ellipse((-200,H*0.2,1280,H*0.9),fill=140); g=g.filter(ImageFilter.GaussianBlur(200))
    bg.paste(Image.new('RGB',(W,H),(200,95,20)),(0,0),g); return bg
C=eval(open(os.path.dirname(os.path.abspath(__file__))+'/clips.py').read().split('C=')[1].split('\ndef label')[0])
N='fps=30,format=yuv420p,setsar=1,settb=1/30'
for i,(p,t,d,k,txt) in enumerate(C):
    fr=warm(); dd=ImageDraw.Draw(fr)
    if fmt=='v': ctext(dd,'BUILD THIS OWL',F,*L['t1'][:1],L['t1'][1],(255,255,255)); ctext(dd,'from scratch · Blender + GIMP',FB,L['t2'][0],L['t2'][1],(255,140,40))
    else: ctext(dd,'BUILD THIS OWL  ·  from scratch',F,52,40,(255,255,255))
    f1=ImageFont.truetype(F,L['k'][0]); w=dd.textlength(k,font=f1)
    if fmt=='v':
        dd.rounded_rectangle(((W-w)/2-30,L['k'][1],(W+w)/2+30,L['k'][1]+L['k'][0]+26),radius=14,fill=ORG); dd.text(((W-w)/2,L['k'][1]+6),k,font=f1,fill=DK); ctext(dd,txt,FB,*L['txt'][:1],L['txt'][1],(255,255,255))
    else:
        f2=ImageFont.truetype(FB,40); w2=dd.textlength(txt,font=f2); x=(W-(w+60+24+w2))/2; y=by+box+28
        dd.rounded_rectangle((x,y,x+w+40,y+64),radius=12,fill=ORG); dd.text((x+20,y+6),k,font=f1,fill=DK); dd.text((x+w+64+3,y+11+3),txt,font=f2,fill=(0,0,0)); dd.text((x+w+64,y+11),txt,font=f2,fill=(255,255,255))
    x0=(W-box)//2; dd.rectangle((x0-4,by-4,x0+box+4,by+box+4),fill=ORG); fr.save(f'{P}f{i}.png')
    cx=400+(1080-box)//2
    subprocess.run(['ffmpeg','-v','error','-y','-loop','1','-framerate','30','-t',str(d),'-i',f'{P}f{i}.png','-ss',str(t),'-t',str(d),'-i',V+p+'.mp4','-filter_complex',f'[1:v]crop={box}:{box}:{cx}:{(1080-box)//2},fps=30[c];[0:v][c]overlay={x0}:{by},format=yuv420p,setsar=1','-an','-t',str(d),'-c:v','libx264','-crf','18','-preset','fast',f'{P}c{i}.mp4'],check=True)
im=warm(); d=ImageDraw.Draw(im); c=H/2
ctext(d,'How we built him',F,96,c-150,(255,255,255)); ctext(d,'from scratch',FB,60,c,(255,140,40)); ctext(d,'Blender + GIMP',FB,60,c+80,(255,140,40)); im.save(P+'card.png')
warm().save(P+'bg.png')
oy={'v':300,'p':-40}[fmt]; ty={'v':1260,'p':975}[fmt]
t1=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(t1); ctext(d,'Watch the full course',F,80,ty,(255,255,255)); t1.save(P+'t1.png')
t2=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(t2); ctext(d,'Build this owl from scratch',FB,50,ty+120,(255,140,40)); ctext(d,'Blender + GIMP · 8 parts · link below',FB,40,ty+190,(220,210,200)); t2.save(P+'t2.png')
subprocess.run(['ffmpeg','-v','error','-y','-loop','1','-framerate','30','-t','9','-i',P+'bg.png','-framerate','30','-i',S+'/f/%04d.png','-loop','1','-framerate','30','-t','9','-i',P+'t1.png','-loop','1','-framerate','30','-t','9','-i',P+'t2.png','-filter_complex',
 f'[1:v]crop=1080:1080:420:0,tpad=stop_mode=clone:stop_duration=4,setpts=PTS-STARTPTS[o];[0:v][o]overlay=0:{oy}[b];[2:v]format=rgba,fade=in:st=3.2:d=0.7:alpha=1[a1];[3:v]format=rgba,fade=in:st=4.2:d=0.7:alpha=1[a2];[b][a1]overlay[c];[c][a2]overlay,format=yuv420p,setsar=1',
 '-t','9','-r','30','-c:v','libx264','-crf','18','-preset','fast',P+'end.mp4'],check=True)
durs=[3.5,2.2]+[c[2] for c in C]+[9]; srcs=[['-ss','0.5','-t','3.5','-i','/Volumes/Samsung_ssd/Demo_kws/brag-output/'+HOOK],['-loop','1','-framerate','30','-t','2.2','-i',P+'card.png']]+[['-i',f'{P}c{i}.mp4'] for i in range(len(C))]+[['-i',P+'end.mp4']]
ins=[a for s in srcs for a in s]; X=0.3; fc=[f'[{i}:v]scale={W}:{H},{N}[v{i}]' for i in range(len(durs))]; acc=durs[0]; prev='v0'
for i in range(1,len(durs)): fc.append(f'[{prev}][v{i}]xfade=transition=fade:duration={X}:offset={round(acc-X,3)}[x{i}]'); prev=f'x{i}'; acc+=durs[i]-X
total=round(acc,3); k=len(durs)
fc.append(f'[{prev}]fade=in:st=0:d=0.3,fade=out:st={total-0.8}:d=0.8[v]')
ins+=['-ss','0','-t',str(total-9+0.8),'-i',M,'-ss','74.09','-t','9','-i',M]
fc.append(f'[{k}:a][{k+1}:a]acrossfade=d=0.8,afade=in:st=0:d=0.3,afade=out:st={total-1.4}:d=1.4,aformat=sample_rates=48000:channel_layouts=stereo[a]')
out=V+{'v':'professor_kws_teaser_vertical.mp4','p':'professor_kws_teaser_4x5.mp4'}[fmt]
subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',';'.join(fc),'-map','[v]','-map','[a]','-t',str(total),'-c:v','libx264','-crf','19','-preset','medium','-pix_fmt','yuv420p','-r','30','-c:a','aac','-b:a','192k','-ar','48000','-ac','2','-movflags','+faststart',out],check=True)
print(out,total)
