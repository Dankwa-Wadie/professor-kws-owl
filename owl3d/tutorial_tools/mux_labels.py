"""Mux an episode recorded outside Blender: VO lines at cue starts + key/note labels (logged by the script) burnt in.
Usage: mux_labels.py <epdir> <out.mp4>"""
import json, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont
D, OUT = sys.argv[1], sys.argv[2]
r = json.load(open(f'{D}/run.json')); t0 = float(open(f'{D}/rec_t0.txt').read())
LAT = 0.6
off = r['T0'] - t0 - LAT
dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'{D}/raw.mp4']))
W, H = 1781, 1080   # recording scaled to this, padded to 1920
FONT = '/System/Library/Fonts/Avenir Next.ttc'
os.makedirs(f'{D}/lab', exist_ok=True)
def card(text, size, fg, i, kind):
    f = ImageFont.truetype(FONT, size, index=2 if kind == 'key' else 5)
    l, t, rr, b = f.getbbox(text); w, h = rr - l + 44, b - t + 26
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 14, fill=(17, 17, 17, 215)); d.text((22 - l, 13 - t), text, font=f, fill=fg)
    p = f'{D}/lab/{kind}{i:03d}.png'; im.save(p); return p, w, h
# key labels: shown until the next key label, max 3 s; notes: until the next note
items, keys, notes = [], [e for e in r['labels'] if e['key'] is not None], [e for e in r['labels'] if e['note'] is not None]
for lst, kind in ((keys, 'key'), (notes, 'note')):
    for i, e in enumerate(lst):
        txt = e[kind]
        if not txt: continue
        a = e['t'] + off; b = lst[i + 1]['t'] + off if i + 1 < len(lst) else a + 3
        if kind == 'key': b = min(b, a + 3.0)
        p, w, h = card(txt, 40 if kind == 'key' else 24, (255, 255, 255) if kind == 'key' else (240, 200, 150), i, kind)
        y = H - 150 if kind == 'key' else H - 74
        items.append((p, (1920 - w) // 2, y, max(0, a), b))
starts = [l['t'] + off + 0.25 for l in r['log']]
ins = ['-i', f'{D}/raw.mp4'] + sum([['-i', f'{D}/vo/v{i:02d}.wav'] for i in range(len(starts))], []) + sum([['-i', p] for p, *_ in items], [])
na = len(starts)
fc = f'[0:v]scale={W}:{H}:flags=lanczos,pad=1920:1080:(ow-iw)/2:0:color=0x111111[v0];'
for k, (p, x, y, a, b) in enumerate(items):
    fc += f"[v{k}][{1 + na + k}:v]overlay={x}:{y}:enable='between(t,{a:.2f},{b:.2f})'[v{k + 1}];"
fc += f'[v{len(items)}]fade=in:d=0.6,fade=out:st={dur - 0.8}:d=0.8,format=yuv420p[v];'
fc += ''.join(f'[{i + 1}:a]adelay={int(max(0, s) * 1000)}:all=1[a{i}];' for i, s in enumerate(starts))
fc += ''.join(f'[a{i}]' for i in range(na)) + f'amix=inputs={na}:normalize=0,apad,atrim=0:{dur}[aud]'
subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', fc, '-map', '[v]', '-map', '[aud]',
                '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-movflags', '+faststart', OUT], check=True)
vd = json.load(open(f'{D}/vo/durs.json'))
over = [(i, round(starts[i] + vd[i] - starts[i + 1], 2)) for i in range(na - 1) if starts[i] + vd[i] > starts[i + 1]]
print('OUT', OUT, round(dur, 1), 's; labels', len(items), '; overlapping lines:', over)
