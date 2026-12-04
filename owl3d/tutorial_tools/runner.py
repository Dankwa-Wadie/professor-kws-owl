"""Shared episode runner: cues are (voice line, action). Paces each cue to its voice-over and logs timings."""
import sys, time, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import *
from bl import _as, _using
DRY = '--dry' in sys.argv
FALLBACKS, SCRIPTED = [], []
TF = '/Volumes/Samsung_ssd/Demo_kws/owl3d/tutorial_files/'
def note(t): hud(note=t)
def menu(path, code, kind='VIEW_3D'):
    """Scripted menu command, shown on screen with its menu path."""
    hud(key=path); note('menu command (scripted)'); SCRIPTED.append(path); time.sleep(0.6)
    q(ex=f"run({kind!r}, lambda: ({code}))"); time.sleep(0.5)
def setv(label, code):
    """Scripted field value, labelled."""
    hud(key=label); note('value set (scripted)'); SCRIPTED.append(label); time.sleep(0.5); q(ex=code); time.sleep(0.6)
def ensure(ok, fix, what):
    if q(ok): return True
    FALLBACKS.append(what); note(f'set by script: {what}'); q(ex=fix); time.sleep(0.4); return False
def real_key(label, ch, mods='', ok=None, fix=None, what=None):
    key(label, ch, mods)
    if ok: time.sleep(0.3); ensure(ok, fix, what or label)
def numpad(label, n, mods=''):
    """Numpad keys via key codes (work on laptops too, since they're synthetic)."""
    codes = {0: 82, 1: 83, 2: 84, 3: 85, 4: 86, 5: 87, 6: 88, 7: 89, 8: 91, 9: 92, '.': 65}
    hud(key=label, note=''); time.sleep(0.3); _as(f'key code {codes[n]}{_using(mods)}'); time.sleep(0.4)
def main(ep, cues, chapters):
    d = f'{D}/ep{ep}'
    lines = [c[0] for c in cues]
    if '--lines' in sys.argv:
        json.dump(lines, open(f'{d}/vo/lines.json', 'w'), indent=1); print(len(lines), 'lines'); return
    only = [a for a in sys.argv[1:] if a.isdigit()]
    VO = json.load(open(f'{d}/vo/durs.json')) if not DRY else [0] * len(cues)
    assert len(VO) == len(cues), 'regenerate voice-over: line count changed'
    LOG = []; T0 = time.time()
    for i, (_, fn) in enumerate(cues):
        if only and str(i) not in only and not (i < int(only[0])): continue
        if i in chapters: hud(chapter=chapters[i])
        t = time.time() - T0; LOG.append({'i': i, 'name': fn.__name__, 't': round(t, 2)})
        try: fn()
        except Exception as e: LOG[-1]['err'] = repr(e)[:400]; print('ERR', i, fn.__name__, repr(e)[:400], flush=True)
        try: hud(key=''); note('')
        except Exception as e: print('HUD ERR', e)
        rest = T0 + t + VO[i] + 0.7 - time.time()
        if rest > 0: time.sleep(rest)
        print('cue', i, fn.__name__, round(time.time() - T0 - t, 1), flush=True)
    json.dump({'T0': T0, 'log': LOG, 'fallbacks': FALLBACKS, 'scripted': SCRIPTED}, open(f'{d}/' + ('dry.json' if DRY else 'run.json'), 'w'), indent=1)
    print('FALLBACKS', FALLBACKS)
