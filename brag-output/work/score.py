"""Music bed for the KWS demo: warm, hopeful, study-friendly. C major, 96 bpm, e-piano + bass + soft drums + pad."""
from sfx.score_kit import bed, chords, hz
from sfx.synth import pad, envelope
TIMELINE = "timeline.json"; OUT = "music.wav"; TARGET_LUFS = -16.0; SEED = 7
CH = chords("Cmaj9:C3 E3 G3 B3 D4/C2", "Am9:A2 C3 E3 G3 B3/A1", "Fmaj7:F2 A2 C3 E3 A3/F1", "G6:G2 B2 D3 E3 B3/G1")
MOTIF = [(0.5, hz("E5")), (1.5, hz("G5")), (2.5, hz("D5"))]
def score(mix, tl):
    d = tl["duration"]
    l, r, low, dr = bed(d, 96, CH, MOTIF, motif_voice="blip", kicks=(0, 2.5), snares=(1, 3), hats=8, swing=0.08, keys_vel=0.7, keys_lp=3400, drums_from=2)
    mix.put_stereo(0, l, r, 0.14); mix.put(0, low, 0.13); mix.put(0, dr, 0.045)
    bar = 4 * 60 / 96
    ch = [(0.12 + b * bar, CH[b % 4][0][:4]) for b in range(int(d / bar) + 1)]
    pl, pr = pad(d, ch, volume=envelope([(0, 0), (1.5, 1), (d - 2.5, 1), (d, 0)]), detune=0.7, tremolo=0.15, xfade=0.5)
    mix.put_stereo(0, pl, pr, 0.07)
