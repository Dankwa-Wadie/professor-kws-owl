"""16:9 teaser: demo hook, title card, one labelled clip per part (clips.py), 'Watch the full course' end card, demo music.
Run order: blender ... render_owl.py, then python3 clips.py, then python3 teaser_wide.py."""
import json, subprocess, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'work'); R = '/Volumes/Samsung_ssd/Demo_kws/'
V = R + 'owl3d/out/tutorial/series/'; B = R + 'brag-output/brag.mp4'; M = R + 'brag-output/work/music.wav'
F = '/System/Library/Fonts/Supplemental/Arial Black.ttf'; FB = '/System/Library/Fonts/Supplemental/Arial Bold.ttf'
W, H = 1920, 1080
bg = Image.new('RGB', (W, H), (24, 20, 17)); g = Image.new('L', (W, H), 0); ImageDraw.Draw(g).ellipse((150, 150, 1050, 1150), fill=150); g = g.filter(ImageFilter.GaussianBlur(170))
bg.paste(Image.new('RGB', (W, H), (200, 95, 20)), (0, 0), g); bg.save(S + '/bg.png')
def layer(name, lines):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for t, font, sz, c, y in lines:
        f = ImageFont.truetype(font, sz); d.text((1014, y + 4), t, font=f, fill=(0, 0, 0, 180)); d.text((1010, y), t, font=f, fill=c)
    im.save(f'{S}/{name}.png')
layer('tz_t1', [('Watch the', F, 96, (255, 255, 255), 330), ('full course', F, 96, (255, 140, 40), 440)])
layer('tz_t2', [('Build this owl from scratch', FB, 48, (255, 255, 255), 590), ('Blender + GIMP  ·  8 parts', FB, 36, (220, 210, 200), 670)])
im = bg.copy(); d = ImageDraw.Draw(im)
for t, font, sz, c, y in (('How we built him', F, 110, (255, 255, 255), 400), ('from scratch · Blender + GIMP', FB, 56, (255, 140, 40), 560)):
    f = ImageFont.truetype(font, sz); d.text(((W - d.textlength(t, font=f)) / 2, y), t, font=f, fill=c)
im.save(S + '/tz_card.png')
# end card: owl render over the glow, text fades in
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-framerate', '30', '-t', '9', '-i', S + '/bg.png', '-framerate', '30', '-i', S + '/f/%04d.png',
    '-loop', '1', '-framerate', '30', '-t', '9', '-i', S + '/tz_t1.png', '-loop', '1', '-framerate', '30', '-t', '9', '-i', S + '/tz_t2.png', '-ss', '74.09', '-t', '9', '-i', M, '-filter_complex',
    '[1:v]tpad=stop_mode=clone:stop_duration=4,setpts=PTS-STARTPTS[o];[0:v][o]overlay=-420:0[b];[2:v]format=rgba,fade=in:st=3.2:d=0.7:alpha=1[t1];[3:v]format=rgba,fade=in:st=4.2:d=0.7:alpha=1[t2];'
    '[b][t1]overlay[c];[c][t2]overlay,fade=out:st=8.2:d=0.8,format=yuv420p,setsar=1[v];[4:a]afade=in:st=0:d=0.6,afade=out:st=7.6:d=1.4,aformat=sample_rates=48000:channel_layouts=stereo[a]',
    '-map', '[v]', '-map', '[a]', '-t', '9', '-r', '30', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', S + '/tz_end.mp4'], check=True)
N = 'fps=30,format=yuv420p,setsar=1,settb=1/30'
ins = ['-ss', '0.5', '-t', '3.5', '-i', B, '-loop', '1', '-framerate', '30', '-t', '2.2', '-i', S + '/tz_card.png']; durs = [3.5, 2.2]
for i, d in enumerate(json.load(open(S + '/durs.json'))): ins += ['-i', f'{S}/c{i}.mp4']; durs.append(d)
ins += ['-i', S + '/tz_end.mp4']; durs.append(9)
X = 0.3; fc = [f'[{i}:v]{N}[v{i}]' for i in range(len(durs))]; acc = durs[0]; prev = 'v0'
for i in range(1, len(durs)):
    fc.append(f'[{prev}][v{i}]xfade=transition=fade:duration={X}:offset={round(acc - X, 3)}[x{i}]'); prev = f'x{i}'; acc += durs[i] - X
total = round(acc, 3); k = len(durs); fc.append(f'[{prev}]fade=in:st=0:d=0.3[v]')
ins += ['-ss', '0', '-t', str(total - 9 + 0.8), '-i', M]
fc.append(f'[{k}:a]aformat=sample_rates=48000:channel_layouts=stereo[m1];[{k-1}:a]aformat=sample_rates=48000:channel_layouts=stereo[m2];[m1][m2]acrossfade=d=0.8,afade=in:st=0:d=0.3[a]')
subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]', '-t', str(total), '-c:v', 'libx264', '-crf', '19', '-pix_fmt', 'yuv420p', '-r', '30',
    '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2', '-movflags', '+faststart', V + 'professor_kws_teaser.mp4'], check=True)
print('teaser', total)
