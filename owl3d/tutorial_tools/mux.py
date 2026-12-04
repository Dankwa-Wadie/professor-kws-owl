# Place each VO line at its cue start in the screen recording; fit to 1920x1080.
import json, subprocess, sys
D = sys.argv[1] if len(sys.argv) > 1 else '.'
OUT = '/Volumes/Samsung_ssd/Demo_kws/owl3d/out/tutorial/professor_kws_inside_blender.mp4'
r = json.load(open(f'{D}/run.json')); t0 = float(open(f'{D}/rec_t0.txt').read())
LAT = 0.6   # ffmpeg capture starts ~0.6 s after rec_t0 is stamped
starts = [l['t'] + r['T0'] - t0 - LAT + 0.25 for l in r['log']]
dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'{D}/lesson_raw.mp4']))
ins = ['-i', f'{D}/lesson_raw.mp4']
for i in range(len(starts)): ins += ['-i', f'{D}/vo/v{i:02d}.wav']
mix = ''.join(f'[{i+1}:a]adelay={int(max(0, s) * 1000)}:all=1[a{i}];' for i, s in enumerate(starts))
mix += ''.join(f'[a{i}]' for i in range(len(starts))) + f'amix=inputs={len(starts)}:normalize=0,apad,atrim=0:{dur}[aud]'
vf = f'[0:v]scale=1781:1080:flags=lanczos,pad=1920:1080:(ow-iw)/2:0:color=0x111111,fade=in:d=0.6,fade=out:st={dur-0.8}:d=0.8,format=yuv420p[v]'
subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', vf + ';' + mix, '-map', '[v]', '-map', '[aud]',
                '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-movflags', '+faststart', OUT], check=True)
# overlap check: a VO line must end before the next starts
vd = json.load(open(f'{D}/vo/durs.json'))
over = [(i, round(starts[i] + vd[i] - starts[i + 1], 2)) for i in range(len(starts) - 1) if starts[i] + vd[i] > starts[i + 1]]
print('OUT', OUT, round(dur, 1), 's; overlapping lines:', over)
