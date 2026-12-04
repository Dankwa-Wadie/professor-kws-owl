# GIMP driver: bridge queries + window helpers. Mouse/keyboard helpers come from bl.py.
import json, os, time, uuid, subprocess
GD = os.path.dirname(os.path.abspath(__file__)) + '/gimp'
def gq(evalexpr=None, ex=''):
    i = uuid.uuid4().hex
    json.dump({'id': i, 'eval': evalexpr, 'exec': ex}, open(GD + '/cmd.tmp', 'w')); os.replace(GD + '/cmd.tmp', GD + '/cmd.json')
    for _ in range(600):
        time.sleep(0.03)
        if os.path.exists(GD + '/res.json'):
            try: r = json.load(open(GD + '/res.json'))
            except Exception: continue
            if r.get('id') == i:
                os.remove(GD + '/res.json')
                if not r['ok']: raise RuntimeError(r['err'])
                return r['val']
    raise TimeoutError(evalexpr or ex)
def gpid(): return open(GD + '/pid').read().strip()
def gsys(cmd): subprocess.run(['osascript', '-e', f'tell application "System Events" to tell (first process whose unix id is {gpid()}) to {cmd}'], check=True)
def gwindows(): return subprocess.run(['osascript', '-e', f'tell application "System Events" to get name of every window of (first process whose unix id is {gpid()})'], capture_output=True, text=True).stdout.strip()
import numpy as np, cv2
def calib(ref_path, lo=0.15, hi=1.3):
    """Locate image on screen by masked template match. Returns (x0, y0, s): screen = x0 + px*s."""
    subprocess.run(['screencapture', '-x', '-R0,32,1512,950', GD + '/calib.png'])
    im = cv2.imread(GD + '/calib.png'); im = cv2.resize(im, (1512, 950), interpolation=cv2.INTER_AREA).astype(np.float32)
    R = cv2.imread(ref_path, cv2.IMREAD_UNCHANGED) if isinstance(ref_path, str) else ref_path; best = None
    def scales():
        yield from np.arange(lo, hi, 0.01 if hi - lo < 0.2 else 0.02)
    for s in list(scales()) + [None]:
        if s is None: break
        w, h = int(R.shape[1] * s), int(R.shape[0] * s)
        if w < 20 or w >= 1512 or h >= 950: continue
        t = cv2.resize(R, (w, h), interpolation=cv2.INTER_AREA); m = (t[:, :, 3] > 250).astype(np.float32)
        if m.sum() < 50: continue
        r = cv2.matchTemplate(im, t[:, :, :3].astype(np.float32), cv2.TM_SQDIFF, mask=np.dstack([m] * 3))
        mn, _, loc, _ = cv2.minMaxLoc(r); v = mn / m.sum()
        if best is None or v < best[0]: best = (v, loc[0], loc[1] + 32, s * 1.0)
    c = best[3]
    for s in np.arange(c - 0.02, c + 0.02, 0.0025):
        w, h = int(R.shape[1] * s), int(R.shape[0] * s)
        t = cv2.resize(R, (w, h), interpolation=cv2.INTER_AREA); m = (t[:, :, 3] > 250).astype(np.float32)
        r = cv2.matchTemplate(im, t[:, :, :3].astype(np.float32), cv2.TM_SQDIFF, mask=np.dstack([m] * 3))
        mn, _, loc, _ = cv2.minMaxLoc(r); v = mn / m.sum()
        if v < best[0]: best = (v, loc[0], loc[1] + 32, s * 1.0)
    v, x0, y0, s = best; return x0, y0, s, v
def lasso(pts, step=5, dt=0.012):
    """Freehand drag through pts (screen), interpolated every `step` points so GIMP gets a smooth path."""
    from bl import cc, move
    dense = []
    for (a, b) in zip(pts, pts[1:]):
        n = max(1, int(np.hypot(b[0] - a[0], b[1] - a[1]) / step))
        dense += [(round(a[0] + (b[0] - a[0]) * i / n), round(a[1] + (b[1] - a[1]) * i / n)) for i in range(n)]
    dense.append(pts[-1])
    x, y = dense[0]; move(x, y, 350); cc(f'dd:{x},{y}'); time.sleep(0.1)
    for i in range(0, len(dense), 3):
        cc(*[f'dm:{x},{y}' for x, y in dense[i:i + 3]]); time.sleep(dt)
    x, y = dense[-1]; cc(f'du:{x},{y}')
def to_scr(cal, P): x0, y0, s = cal[:3]; return [(round(x0 + px * s), round(y0 + py * s)) for px, py in P]

CANVAS = (1017, 793)   # GIMP canvas size in screen points with this window layout
def fit_scale(w, h): return min(CANVAS[0] / w, CANVAS[1] / h)
