# Rebuilds mix.wav for the composition timeline (keep in sync with S in composition/index.html)
import json, subprocess
R='/Volumes/Samsung_ssd/Demo_kws/'; VO=R+'assets/vo/'; B=R+'owl3d/out/blender/'
cues=[(B+'swoop_mix.wav',0),(VO+'s2.wav',8.567),(B+'cut_sfx.wav',14.267),(VO+'s3.wav',14.267)]
a=18.267
for i,d in enumerate([7.4,6.95,6.3,6.95,5.725]): cues.append((VO+f'st{i+1}.wav',a+0.6)); a+=d+2.0
cues+= [(VO+'s7.wav',a+0.3),(VO+'s8.wav',a+7)]; dur=round(a+7+9+5.5,3)
json.dump({'duration':dur},open('timeline.json','w'))
# subprocess.run(['python3','/Users/dankwawadie/.claude/skills/cutaway/run_sfx.py','score.py'],check=True,capture_output=True)
args=['ffmpeg','-nostdin','-loglevel','error','-y','-i','music.wav']; f=[]
for k,(p,t) in enumerate(cues):
    args+=['-i',p]; f.append(f'[{k+1}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={int(t*1000)}:all=1[v{k}]')
n=len(cues)
f.append(''.join(f'[v{k}]' for k in range(n))+f'amix=inputs={n}:normalize=0:duration=longest,apad=whole_dur={dur},asplit[vo][sc]')
f.append('[0:a]aresample=48000[m];[m][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350[md]')
f.append(f'[md][vo]amix=inputs=2:normalize=0:duration=first,atrim=0:{dur},loudnorm=I=-14:TP=-2[out]')
subprocess.run(args+['-filter_complex',';'.join(f),'-map','[out]','-ar','48000','mix.wav'],check=True)
print('mix', dur)
