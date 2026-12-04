"""Episode 2: cutting the painted cards in GIMP. Real mouse/keyboard; exports scripted + labelled. Labels burnt in at mux."""
import sys, time, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import cc, move, click, ks, kc, _as
from gd import *
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); E = D + '/ep2'
DRY = '--dry' in sys.argv
TF = '/Volumes/Samsung_ssd/Demo_kws/owl3d/tutorial_files/'
OUT = TF + 'ref/'
REFD = '/Volumes/Samsung_ssd/Demo_kws/owl3d/ref/'      # original cards, used only to find them on screen
POLY = json.load(open(E + '/polys.json')); CARDS = json.load(open(E + '/cards.json'))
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
CAL = {}
ORIGIN = {}            # top-left of each pasted cut, in reference pixels
CENTER = (724, 533)    # canvas centre in screen points
import cv2
REFIMG = cv2.imread(REFD + 'mascot-wave.png', cv2.IMREAD_UNCHANGED)
def cal(card='mascot-wave'):
    """Screen mapping of the image currently shown (fit to window). Template = reference pixels under the card's mask."""
    if card == 'mascot-wave':
        CAL[card] = calib(REFIMG, 0.83, 0.91) + ((0, 0),); print('cal', card, CAL[card], flush=True); return CAL[card]
    w, h = gq('(lambda i: (i.get_width(), i.get_height()))(max(Gimp.get_images(), key=lambda i: i.get_id()))')
    s = fit_scale(w, h); CAL[card] = (CENTER[0] - w * s / 2, CENTER[1] - h * s / 2, s, ORIGIN[card])   # fitted image is centred
    print('cal', card, CAL[card], flush=True); return CAL[card]
def rscr(card, rx, ry):
    """Reference-image coords -> screen, for a display showing `card` (whose top-left sits at CARDS[card] in the reference)."""
    x0, y0, s = CAL[card][:3]; ox, oy = CAL[card][-1]
    return round(x0 + (rx - ox) * s), round(y0 + (ry - oy) * s)
def nimg(): return gq('len(Gimp.get_images())')
def sel_bounds(): return gq('Gimp.Selection.bounds(min(Gimp.get_images(), key=lambda i: i.get_id()))')
def cut(name, label=None):
    """Lasso every outline of `name` on the reference (Shift adds), then copy and paste as a new image."""
    polys = POLY[name]
    key('F  ·  Free Select tool', 'f')
    for i, P in enumerate(polys):
        lab(key=label or f'Free Select: trace the {name[:-2] if name.endswith("2d") else name}' if i == 0 else 'Shift + drag: add the next piece')
        if i: _as('key down shift')
        try: lasso([rscr('mascot-wave', *p) for p in P + [P[0]]], step=7)
        finally:
            if i: _as('key up shift')
        time.sleep(0.4); kc('return'); time.sleep(0.5)
    ensure('not Gimp.Selection.is_empty(min(Gimp.get_images(), key=lambda i: i.get_id()))',
           f"min(Gimp.get_images(), key=lambda i: i.get_id()).select_polygon(Gimp.ChannelOps.REPLACE, {[c for p in POLY[name][0] for c in p]})", f'select {name}')
    b = gq('Gimp.Selection.bounds(min(Gimp.get_images(), key=lambda i: i.get_id()))'); ORIGIN[name] = (b[2], b[3])
    n = nimg(); key('Cmd C  ·  copy', 'c', 'cmd'); key('Shift Cmd V  ·  Paste as New Image', 'v', 'shift,cmd'); time.sleep(1)
    ensure(f'len(Gimp.get_images())>{n}', "Gimp.edit_copy([min(Gimp.get_images(), key=lambda i: i.get_id()).get_layers()[0]]); Gimp.Display.new(Gimp.edit_paste_as_new_image())", f'paste {name}')
def export(fname, close=True):
    scripted(f'File > Export As  ·  {fname}',
             f"img=max(Gimp.get_images(), key=lambda i: i.get_id()); Gimp.file_save(Gimp.RunMode.NONINTERACTIVE, img, Gio.File.new_for_path({OUT + fname!r}), None); img.clean_all()")
    if close:
        n = nimg(); time.sleep(0.6); key('Cmd W  ·  close', 'w', 'cmd'); time.sleep(0.8)
        ensure(f'len(Gimp.get_images())<{n}', "max(Gimp.get_images(), key=lambda i: i.get_id()).delete()", 'close image')
def pick(card, rx, ry, what):
    key('O  ·  Color Picker', 'o'); x, y = rscr(card, rx, ry); lab(key=f'click  ·  pick {what}'); click(x, y, 400); time.sleep(0.4)
    key('P  ·  back to the Paintbrush', 'p')
def fit(): key('Shift Cmd J  ·  fit image in window', 'j', 'shift,cmd'); time.sleep(0.8)
def strokes(card, paths, step=14):
    for P in paths: lasso([rscr(card, *p) for p in P], step=step, dt=0.03); time.sleep(0.4)
    time.sleep(1.5)   # let GIMP finish rendering before the next command
def spiral(cx, cy, r, turns=3):
    import math
    return [(cx + r * (1 - k / (turns * 12)) * math.cos(k * math.pi / 6), cy + r * (1 - k / (turns * 12)) * math.sin(k * math.pi / 6)) for k in range(turns * 12)]

# ---------------- cues ----------------
def intro(): lab(note='GIMP 3 · free from gimp.org'); time.sleep(2)
def open_ref():
    lab(key='File > Open  ·  ref/mascot-wave.png', note='opened at launch'); time.sleep(1.5); fit(); cal()
def tools():
    move(*rscr('mascot-wave', 400, 450), 500); key('F  ·  Free Select tool', 'f')
    ensure("True", "", 'tool'); time.sleep(1)
def wing_l(): cut('wingL2d', 'Free Select: drag around the waving wing')
def wing_l_export(): export('wingL2d.png')
def wing_r(): cut('wingR2d', 'Free Select: the pencil wing'); export('wingR2d.png')
def scarf(): cut('scarf2d', 'Free Select: the scarf'); export('scarf2d.png')
def tufts(): cut('top2d', 'Free Select: the head top & ear tufts'); export('top2d.png')
def feet(): cut('feet2d', 'Free Select: both feet'); export('feet2d.png')
def belly():
    cut('belly2d', 'Free Select: the belly'); fit(); cal('belly2d')
    key('P  ·  Paintbrush', 'p'); scripted('Brush: Hardness 100, size 40', "Gimp.context_set_brush(Gimp.Brush.get_by_name('2. Hardness 100')); Gimp.context_set_brush_size(40)")
    scripted('Layers: Lock alpha  ·  paint stays inside the shape', "max(Gimp.get_images(), key=lambda i: i.get_id()).get_layers()[0].set_lock_alpha(True)")
    pick('belly2d', 455, 600, 'the cream colour')
def belly_paint():
    lab(key='paint over the scarf tail')
    strokes('belly2d', [[(x, 492), (x, 668)] for x in range(508, 576, 11)] + [[(395, 491), (575, 491)]])
    export('belly2d.png')
def face():
    cut('face2d', 'Free Select: the whole face disc'); fit(); cal('face2d'); export('face2d.png', close=False)
def face_eyes():
    key('D, then X  ·  white foreground', 'd'); ks('x'); time.sleep(0.3)
    key('P  ·  Paintbrush', 'p'); scripted('Brush: Hardness 100, size 26', "Gimp.context_set_brush(Gimp.Brush.get_by_name('2. Hardness 100')); Gimp.context_set_brush_size(26)")
    lab(key='paint the eyes out')
    strokes('face2d', [spiral(361, 255, 33), spiral(532, 248, 33)])
def face_beak():
    pick('face2d', 449, 280, 'the beak orange')
    lab(key='close the beak'); strokes('face2d', [[(418 + dx, 296), (418 + dx, 342)] for dx in range(0, 66, 10)])
    export('face_base.png')
def iris():
    key('E  ·  Ellipse Select', 'e')
    for nm in ('iris_L', 'iris_R'):
        x, y, w, h, _ = CARDS[nm]; a, b = rscr('mascot-wave', x, y), rscr('mascot-wave', x + w, y + h)
        lab(key=f'drag a circle around the {"left" if nm.endswith("L") else "right"} iris'); lasso([a, b], step=10); time.sleep(0.4)
        n = nimg(); key('Cmd C', 'c', 'cmd'); key('Shift Cmd V  ·  Paste as New Image', 'v', 'shift,cmd'); time.sleep(1)
        ensure(f'len(Gimp.get_images())>{n}', "Gimp.edit_copy([min(Gimp.get_images(), key=lambda i: i.get_id()).get_layers()[0]]); Gimp.Display.new(Gimp.edit_paste_as_new_image())", f'paste {nm}')
        export(nm + '.png')
def mouth(): key('F  ·  Free Select', 'f'); cut('mouth_open', 'Free Select: the open mouth'); export('mouth_open.png')
def lid():
    scripted('File > New  ·  94 x 94, transparent', "img=Gimp.Image.new(94,94,Gimp.ImageBaseType.RGB); l=Gimp.Layer.new(img,'lid',94,94,Gimp.ImageType.RGBA_IMAGE,100,Gimp.LayerMode.NORMAL); img.insert_layer(l,None,0); Gimp.Display.new(img)")
    time.sleep(1); fit()
    key('E  ·  Ellipse Select', 'e')
    cx, cy, half = 725, 533, int(fit_scale(94, 94) * 47) - 2   # fitted image is centred in the canvas
    lab(key='Shift-drag: a perfect circle'); _as('key down shift')
    try: lasso([(cx - half, cy - half), (cx + half, cy + half)], step=12)
    finally: _as('key up shift')
    ensure('not Gimp.Selection.is_empty(max(Gimp.get_images(), key=lambda i: i.get_id()))', "max(Gimp.get_images(), key=lambda i: i.get_id()).select_ellipse(Gimp.ChannelOps.REPLACE,0,0,94,94)", 'lid circle')
    scripted('Foreground colour  ·  feather beige #EBDCC5', "from gi.repository import Gegl; Gimp.context_set_foreground(Gegl.Color.new('#EBDCC5'))")
    key('Cmd ,  ·  Fill with FG colour', ',', 'cmd'); time.sleep(0.6)
    ensure("max(Gimp.get_images(), key=lambda i: i.get_id()).get_layers()[0].get_pixel(47,47).get_rgba()[3] > 0.5", "max(Gimp.get_images(), key=lambda i: i.get_id()).get_layers()[0].edit_fill(Gimp.FillType.FOREGROUND)", 'fill lid')
    export('lid.png')
def outro(): time.sleep(0.5)

CUES = [
 ("Welcome to part two. Our owl is a three D body with flat painted cards on top: wings, scarf, ear tufts, feet, belly and face. In this part we cut those cards out of the drawing in GIMP, which is free. You can follow along in any image editor that has a lasso selection and layers.", intro),
 ("Open the front drawing, mascot wave dot P N G, from your ref folder. Press shift command J, or shift control J, to fit it in the window. Notice the checkerboard: the background is already transparent, which keeps every card's edges clean.", open_ref),
 ("Press F for the Free Select tool. You can click points, or just hold the mouse and drag, like a lasso.", tools),
 ("Start with the waving wing. Drag around its outline. Where the wing meets the body, cut straight down; the body will hide that edge later. When you're back at the start, press Enter to make the selection.", wing_l),
 ("Copy with command C, then paste it as a new image with shift command V. Export it as wing L two D dot P N G into the ref folder, and close it. That's one card done. The rest follow the same rhythm: select, copy, paste as new, export.", wing_l_export),
 ("The pencil wing next. Include the whole pencil, since the pencil card moves with the hand.", wing_r),
 ("Now the scarf, including its long tail. The tail gets its own card so it can face the camera when the owl turns.", scarf),
 ("The top of the head with both ear tufts. There are three separate pieces here, so hold shift as you start each new one to add it to the selection.", tufts),
 ("Both feet, again with shift to add the second one.", feet),
 ("The belly needs a little cleanup, because the scarf tail hangs across it. Select it, paste it as a new image, and pick the Paintbrush with P. Command-click on the belly to pick its cream colour.", belly),
 ("Paint over the tail. I locked the layer's alpha first, so the paint stays inside the belly shape. It doesn't need to be perfect: the scarf card sits in front of the belly, so this area is mostly hidden. It just mustn't show a hole when the scarf swings.", belly_paint),
 ("Now the most important card: the face. Lasso the whole face disc, paste it as a new image, and export it once as it is. Then we'll make a version without eyes or mouth, so the owl can blink and talk.", face),
 ("Press D for the default colours and X to swap them, so white is in front. Then paint the eyes out completely. The irises and lids will be separate cards, laid over these white eyes.", face_eyes),
 ("Command-click the beak to pick its orange, and paint the mouth closed. Export this as face base. The open mouth becomes a card we can switch on and off for each word.", face_beak),
 ("For the irises, use the Ellipse Select tool, E. Drag a box around each iris, copy, paste as new, and export them as iris L and iris R.", iris),
 ("Now cut out the open mouth from the original drawing with the Free Select tool, and export it as mouth open.", mouth),
 ("The eyelid isn't in the drawing at all, so we paint it. Make a new ninety four by ninety four pixel transparent image. Hold shift while dragging an ellipse to get a perfect circle, set the colour to the feather beige, and fill it with command comma.", lid),
 ("That's every card. Your ref folder now holds wings, scarf, tufts, feet, belly, the face, irises, a lid and the open mouth. In part three we go back to Blender and build the three D body that sits behind them.", outro),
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
