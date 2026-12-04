# Driver helpers: talk to Blender, move the real mouse and keyboard.
import json, os, subprocess, time, uuid
D = os.path.dirname(os.path.abspath(__file__))
def q(evalexpr=None, ex=''):
    i = uuid.uuid4().hex; tmp = D + '/cmd.tmp'
    json.dump({'id': i, 'eval': evalexpr, 'exec': ex}, open(tmp, 'w')); os.replace(tmp, D + '/cmd.json')
    for _ in range(400):
        time.sleep(0.03)
        if os.path.exists(D + '/res.json'):
            try: r = json.load(open(D + '/res.json'))
            except Exception: continue
            if r.get('id') == i:
                os.remove(D + '/res.json')
                if not r['ok']: raise RuntimeError(r['err'])
                return r['val']
    raise TimeoutError(evalexpr or ex)
def cc(*a): subprocess.run(['cliclick', *a], check=True)
SCALE = 2.0; SCREEN_H = 982
def win(): return q('(lambda w:(w.x,w.y,w.width,w.height))(bpy.context.window_manager.windows[0])')
def area(kind, biggest=True):
    a = q(f"sorted([(a.x,a.y,a.width,a.height) for a in bpy.context.window.screen.areas if a.type=='{kind}'], key=lambda t:-t[2]*t[3])")
    return a[0] if a else None
def to_screen(px, py):
    wx, wy, ww, wh = win()
    return round(wx + px / SCALE), round(SCREEN_H - wy - py / SCALE)
def area_center(kind):
    x, y, w, h = area(kind); return to_screen(x + w / 2, y + h / 2)
def move(x, y, ms=450): cc('-e', str(ms), f'm:{x},{y}')
def click(x, y, ms=450): move(x, y, ms); time.sleep(0.15); cc(f'c:{x},{y}')
def hud(key=None, chapter=None, note=None):
    ex = ''
    if key is not None: ex += f"HUD['key']={key!r};HUD['key_t']=time.time();"
    if chapter is not None: ex += f"HUD['chapter']={chapter!r};"
    if note is not None: ex += f"HUD['note']={note!r};"
    q(ex=ex)
KEYMAP = {'F3': 'f3', 'Enter': 'return', 'Esc': 'esc', 'Tab': 'tab', 'Space': 'space'}
def press(label, keys, mods=()):
    """Show label in HUD, then press real keys. keys: list of cliclick kp names or ('t', text)."""
    hud(key=label); time.sleep(0.35)
    for m in mods: cc(f'kd:{m}')
    for k in keys:
        if isinstance(k, tuple): cc('-w', '45', f't:{k[1]}')
        else: cc(f'kp:{k}')
        time.sleep(0.08)
    for m in mods: cc(f'ku:{m}')
def f3(text, label=None):
    hud(key=label or f'F3  >  "{text}"'); time.sleep(0.35)
    cc('kd:ctrl,alt,shift'); cc('t:f'); cc('ku:ctrl,alt,shift'); time.sleep(0.6); cc('-w', '55', f't:{text}'); time.sleep(0.9); cc('kp:return'); time.sleep(0.4)
TABS = {'Texture Paint': 558, 'Layout': 280, 'Modeling': 340, 'Sculpting': 408, 'Shading': 633, 'Animation': 699, 'Scripting': 1028}
def tab(name): hud(key=f'{name} workspace'); click(TABS[name], 78); time.sleep(0.8)
PROPS_X = 1260
def shot(name): subprocess.run(['screencapture', '-x', '-R0,65,1512,917', D + '/' + name])
def region(kind, rtype='WINDOW'):
    return q(f"sorted([(r.x,r.y,r.width,r.height) for a in bpy.context.window.screen.areas if a.type=='{kind}' for r in a.regions if r.type=='{rtype}'], key=lambda t:-t[2]*t[3])[0]")
def obj_screen(name):
    px = q(f"""(lambda: (lambda a: (lambda r, rv: (lambda p: (r.x + p.x, r.y + p.y) if p else None)(
        __import__('bpy_extras.view3d_utils', fromlist=['x']).location_3d_to_region_2d(r, rv, bpy.data.objects['{name}'].matrix_world.translation)))(
        [r for r in a.regions if r.type=='WINDOW'][0], a.spaces.active.region_3d))(
        max([a for a in bpy.context.window.screen.areas if a.type=='VIEW_3D'], key=lambda a:a.width*a.height)))()""")
    return to_screen(*px)
def frame_x(frame, kind='DOPESHEET_EDITOR'):
    v = q(f"""(lambda a: (lambda r: (r.x + r.view2d.view_to_region({frame}, 0, clip=False)[0], r.y + r.height - 22))(
        [r for r in a.regions if r.type=='WINDOW'][0]))(
        max([a for a in bpy.context.window.screen.areas if a.type=='{kind}'], key=lambda a:a.width*a.height))""")
    return to_screen(*v)
def key(label, ch, mods=None):
    hud(key=label); time.sleep(0.3)
    if mods: cc(f'kd:{mods}')
    if len(ch) == 1 or ch.startswith(('0', '-', '.')): cc('-w', '60', f't:{ch}')
    else: cc(f'kp:{ch}')
    if mods: cc(f'ku:{mods}')
    time.sleep(0.25)
def typ(s): cc('-w', '70', f't:{s}')
def mode(): return q('bpy.context.mode')
def sel(): return q('[o.name for o in bpy.context.selected_objects]')

# --- keyboard via System Events (cliclick special keys don't reach Blender) ---
KC = {'return': 36, 'esc': 53, 'tab': 48, 'space': 49, 'left': 123, 'right': 124, 'down': 125, 'up': 126,
      'home': 115, 'delete': 51, 'fwd-delete': 117, 'f3': 99, 'f12': 111}
MODS = {'shift': 'shift down', 'ctrl': 'control down', 'alt': 'option down', 'cmd': 'command down'}
def _as(cmd): subprocess.run(['osascript', '-e', f'tell application "System Events" to {cmd}'], check=True)
def _using(mods): return (' using {' + ', '.join(MODS[m] for m in mods.split(',')) + '}') if mods else ''
def kc(name, mods=''): _as(f'key code {KC[name]}{_using(mods)}')
def ks(text, mods=''):
    t = text.replace('\\', '\\\\').replace('"', '\\"'); _as(f'keystroke "{t}"{_using(mods)}')
def typ(s):
    for ch in s: ks(ch); time.sleep(0.035)
def key(label, ch, mods=''):
    hud(key=label, note=''); time.sleep(0.3)
    if ch in KC: kc(ch, mods)
    else: ks(ch, mods)
    time.sleep(0.25)
def f3(text, label=None, pick=0):
    hud(key=label or f'F3  >  "{text}"'); time.sleep(0.3)
    ks('f', 'ctrl,alt,shift'); time.sleep(0.6); typ(text); time.sleep(0.7)
    for _ in range(pick): kc('down'); time.sleep(0.15)
    kc('return'); time.sleep(0.5)
def select_named(name, at=None):
    x, y = at or area_center('VIEW_3D')
    move(x + 250, y - 150, 300); key('Alt A', 'a', 'alt')
    f3('Select Pattern'); time.sleep(0.4); typ(name); kc('return'); time.sleep(0.4)
    move(x - 200, y + 120, 350); time.sleep(0.5)   # leaving the redo popup closes it
def drag(pts, ms=900, mods=''):
    if mods: _as(f'key down {{{", ".join(MODS[m] for m in mods.split(","))}}}') if False else None
    x0, y0 = pts[0]; move(x0, y0, 300); cc(f'dd:{x0},{y0}')
    for (x, y) in pts[1:]: cc('-e', str(ms // max(1, len(pts) - 1)), f'dm:{x},{y}')
    x1, y1 = pts[-1]; cc(f'du:{x1},{y1}')
PIE = {'sculpt': (0, 115), 'object': (-170, 0), 'edit': (170, 0)}
def mode_pie(which):
    x, y = area_center('VIEW_3D'); x -= 200; y += 60
    move(x, y, 300); key('Ctrl Tab', 'tab', 'ctrl'); time.sleep(0.6)
    dx, dy = PIE[which]; click(x + dx, y + dy, 350); time.sleep(0.7)
def drag_mod(pts, mods, ms=900):
    for m in mods.split(','): _as(f'key down {m if m != "ctrl" else "control"}' if m != 'alt' else 'key down option')
    try: drag(pts, ms)
    finally:
        for m in mods.split(','): _as(f'key up {m if m != "ctrl" else "control"}' if m != 'alt' else 'key up option')
def goto_frame(n, kind='DOPESHEET_EDITOR'):
    x, y = frame_x(n, kind); hud(key=f'frame {n}'); click(x, y, 350); time.sleep(0.3)
def w2s(x, y, z):
    px = q(f"""(lambda a: (lambda r, rv: (lambda p: (r.x + p.x, r.y + p.y))(
        __import__('bpy_extras.view3d_utils', fromlist=['x']).location_3d_to_region_2d(r, rv, ({x},{y},{z}))))(
        [r for r in a.regions if r.type=='WINDOW'][0], a.spaces.active.region_3d))(
        max([a for a in bpy.context.window.screen.areas if a.type=='VIEW_3D'], key=lambda a:a.width*a.height))""")
    return to_screen(*px)
def shift_click(x, y):
    move(x, y, 400); _as('key down shift'); time.sleep(0.1); cc(f'c:{x},{y}'); time.sleep(0.1); _as('key up shift')
def rclick(x, y): cc(f'rc:{x},{y}')
# --- self-checking versions ---
def last_op(): return q("(len(bpy.context.window_manager.operators), bpy.context.window_manager.operators[-1].bl_idname if bpy.context.window_manager.operators else '')")
def typ(s):
    for ch in s: ks(ch); time.sleep(0.05)
def f3(text, label=None, pick=0, tries=2):
    for attempt in range(tries):
        before = last_op()
        hud(key=label or f'F3  >  "{text}"'); time.sleep(0.3)
        ks('f', 'ctrl,alt,shift'); time.sleep(0.9); typ(text); time.sleep(0.9)
        for _ in range(pick): kc('down'); time.sleep(0.15)
        kc('return'); time.sleep(0.7)
        if last_op() != before: return True
        kc('esc'); time.sleep(0.3); kc('esc'); time.sleep(0.3)
    print('F3 FAILED', text, flush=True); return False
def select_named(name, at=None):
    import fnmatch
    x, y = at or area_center('VIEW_3D')
    for attempt in range(2):
        move(x + 250, y - 150, 300); key('Alt A', 'a', 'alt')
        if f3('Select Pattern'):
            time.sleep(0.5); typ(name); time.sleep(0.3); kc('return'); time.sleep(0.5)
        move(x - 200, y + 120, 350); time.sleep(0.6)
        got = sel(); want = q(f"[o.name for o in bpy.context.view_layer.objects if __import__('fnmatch').fnmatchcase(o.name, {name!r}) and o.visible_get()]")
        if got and set(got) == set(want): return True
        kc('esc'); time.sleep(0.3)
    print('SELECT FAILED', name, got, flush=True); return False
