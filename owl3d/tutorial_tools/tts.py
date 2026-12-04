import sys, json, numpy as np, soundfile as sf
from kokoro import KPipeline
lines = json.load(open(sys.argv[1])); out = sys.argv[2]
p = KPipeline(lang_code='b')
voice = 0.7 * p.load_voice('bm_george') + 0.3 * p.load_voice('am_puck')
for i, text in enumerate(lines):
    audio = np.concatenate([np.asarray(a) for _, _, a in p(text, voice=voice, speed=1.1)])
    sf.write(f'{out}/v{i:02d}.wav', audio, 24000); print(i, round(len(audio) / 24000, 2), flush=True)
