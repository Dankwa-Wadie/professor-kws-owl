"""Episode 8a: making the cut-shot cards in GIMP — note pages from the PDF, app screens cropped from screenshots."""
import sys, time, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import cc, move, click, ks, kc, _as, drag
from gd import *
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); E = D + '/ep8g'
DRY = '--dry' in sys.argv
TF = '/Volumes/Samsung_ssd/Demo_kws/owl3d/tutorial_files/'
OUT = TF + 'cut/'
LABELS, FALLBACKS, SCRIPTED = [], [], []
T0 = [0]
def lab(key=None, note=None):
    LABELS.append({'t': round(time.time() - T0[0], 2), 'key': key, 'note': note})
def key(label, ch, mods=''):
    lab(key=label); time.sleep(0.3); (kc if ch in ('return', 'esc', 'tab') else ks)(ch, mods); time.sleep(0.35)
def scripted(label, ex):
    lab(key=label, note='scripted'); SCRIPTED.append(label); time.sleep(0.5); gq(ex=ex); time.sleep(1.2); lab(note='')
def ensure(ok, fix, what):
    if gq(ok): return True
    FALLBACKS.append(what); lab(note=f'set by script: {what}'); gq(ex=fix); time.sleep(0.4); return False
CENTER = (724, 533)
PDF = '/Volumes/Samsung_ssd/Demo_kws/assets/BIOL101_Week3.pdf'
CAPS = '/Volumes/Samsung_ssd/Demo_kws/assets/captures/'
CROPS = [('live', '15_live_intro.jpg', 866, 174, 381, 284), ('board', '16_live_speaking_whiteboard.jpg', 43, 168, 796, 501),
         ('chat', '03_chat_answer_p3.jpg', 290, 150, 590, 290), ('quiz', '05_quiz_question.jpg', 45, 155, 837, 548),
         ('flash', '09_flashcard_front.jpg', 365, 168, 560, 402)]
TOP = "max(Gimp.get_images(), key=lambda i: i.get_id())"
def nimg(): return gq('len(Gimp.get_images())')
def fit(): key('Shift Cmd J  ·  fit image in window', 'j', 'shift,cmd'); time.sleep(0.8)
def scr(w, h, x, y):
    s = fit_scale(w, h); return round(CENTER[0] - w * s / 2 + x * s), round(CENTER[1] - h * s / 2 + y * s)
def export(fname):
    scripted(f'File > Export As  ·  cut/{fname}', f"img={TOP}; Gimp.file_save(Gimp.RunMode.NONINTERACTIVE, img, Gio.File.new_for_path({OUT + fname!r}), None); img.clean_all()")
def close():
    n = nimg(); gsys('set frontmost to true'); gsys('perform action "AXRaise" of (first window whose name ends with "– GIMP")'); time.sleep(0.4); key('Cmd W  ·  close', 'w', 'cmd'); time.sleep(1.2)
    ensure(f'len(Gimp.get_images())<{n}', "[x for x in (Gimp.Display.get_by_id(i) for i in range(1,300)) if x][-1].delete()", 'close image')

def intro(): lab(note='GIMP 3 · free from gimp.org'); time.sleep(2)
def open_pdf():
    scripted('File > Open  ·  BIOL101_Week3.pdf  ·  Width 496, Height 702 · pages as layers',
             f"""pr=Gimp.get_pdb().lookup_procedure("file-pdf-load"); c=pr.create_config(); c.set_property("run-mode", Gimp.RunMode.NONINTERACTIVE); c.set_property("file", Gio.File.new_for_path({PDF!r})); c.set_property("width",496); c.set_property("height",702)
Gimp.Display.new(pr.run(c).index(1))""")
    time.sleep(1); fit()
def pages():
    for n in (1, 2, 3, 4):
        scripted(f'Layers: show only page {n}', f"img={TOP}\nfor l in img.get_layers(): l.set_visible(l.get_name()=={str(n)!r})")
        time.sleep(0.6); export(f'page-{n}.png'); time.sleep(0.4)
    close()
def crop_one(i):
    name, f, x, y, w, h = CROPS[i]
    scripted(f'File > Open  ·  captures/{f}', f"Gimp.Display.new(Gimp.file_load(Gimp.RunMode.NONINTERACTIVE, Gio.File.new_for_path({CAPS + f!r})))")
    time.sleep(0.8); fit(); key('R  ·  Rectangle Select', 'r')
    W, H = 1291, 806
    lab(key=f'drag around the {name} panel'); drag([scr(W, H, x, y), scr(W, H, x + w, y + h)], 1300); time.sleep(0.5)
    scripted(f'Tool Options  ·  Position {x}, {y}  ·  Size {w} × {h}', f"{TOP}.select_rectangle(Gimp.ChannelOps.REPLACE, {x}, {y}, {w}, {h})")
    scripted('Image > Crop to Selection', f"img={TOP}; img.crop({w}, {h}, {x}, {y}); Gimp.displays_flush()")
    time.sleep(0.6); fit(); export(f'{name}.png'); close()
def live(): crop_one(0)
def board(): crop_one(1)
def chat(): crop_one(2)
def quiz(): crop_one(3)
def flash(): crop_one(4)
def outro(): time.sleep(0.5)

CUES = [
 ("Before the Blender part of the cut shot, we make its cards in GIMP. Two kinds: the lecture note pages, and the app screens they turn into.", intro),
 ("The note pages come straight from the lecture notes PDF. Open it in GIMP, and in the import dialog set the width to four ninety six and the height to seven oh two pixels, and import the pages as layers.", open_pdf),
 ("Each page becomes its own image: show just that page's layer and export it as a PNG, page one to page four, into the cut folder.", pages),
 ("The app screens are crops of screenshots of the app. Open the live lecture screenshot, take the Rectangle Select tool, and drag around the professor panel. In the tool options, type the exact position and size. Then Image, Crop to Selection, and export it as live dot P N G.", live),
 ("The whiteboard from the live lecture screenshot: the same steps.", board),
 ("The chat answer.", chat),
 ("The quiz question.", quiz),
 ("And the flashcard. That's all nine cut images, ready for Blender.", flash),
 ("Next, the cut shot in its own Blender file.", outro),
]
if __name__ == '__main__':
    only = [a for a in sys.argv[1:] if a.isdigit()]
    VO = json.load(open(E + '/vo/durs.json')) if not DRY and os.path.exists(E + '/vo/durs.json') else [0] * len(CUES)
    if '--lines' in sys.argv: json.dump([c[0] for c in CUES], open(E + '/vo/lines.json', 'w'), indent=1); sys.exit()
    gsys('set frontmost to true'); time.sleep(0.5)
    LOG = []; T0[0] = time.time()
    for i, (_, fn) in enumerate(CUES):
        if only and str(i) not in only and not (i < int(only[0])): continue
        t = time.time() - T0[0]; LOG.append({'i': i, 'name': fn.__name__, 't': round(t, 2)})
        try: fn()
        except Exception as e: LOG[-1]['err'] = repr(e)[:400]; print('ERR', i, fn.__name__, repr(e)[:400], flush=True)
        lab(key='', note='')
        rest = T0[0] + t + VO[i] + 0.7 - time.time()
        if rest > 0: time.sleep(rest)
        print('cue', i, fn.__name__, round(time.time() - T0[0] - t, 1), flush=True)
    json.dump({'T0': T0[0], 'log': LOG, 'labels': LABELS, 'fallbacks': FALLBACKS, 'scripted': SCRIPTED}, open(E + ('/dry.json' if DRY else '/run.json'), 'w'), indent=1)
    print('FALLBACKS', FALLBACKS)
