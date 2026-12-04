# Runs inside Blender: polls cmd.json, evals Python, writes res.json. Also draws an on-screen HUD.
import bpy, blf, json, os, time, traceback
D = os.environ.get('BT_DIR') or os.path.dirname(bpy.data.filepath)
CMD, RES = D + '/cmd.json', D + '/res.json'
HUD = {'chapter': '', 'key': '', 'note': '', 'key_t': 0}
bpy.context.preferences.use_preferences_save = False
G = {'bpy': bpy, 'HUD': HUD, 'time': time}
def poll():
    if os.path.exists(CMD):
        try:
            c = json.load(open(CMD)); os.remove(CMD)
        except Exception:
            return 0.03
        try:
            exec(c.get('exec', ''), G); v = eval(c['eval'], G) if c.get('eval') else None
            r = {'id': c['id'], 'ok': True, 'val': v if isinstance(v, (int, float, str, list, tuple, dict, type(None))) else bool(v)}
        except Exception:
            r = {'id': c['id'], 'ok': False, 'err': traceback.format_exc()}
        json.dump(r, open(RES + '.tmp', 'w'), default=str); os.replace(RES + '.tmp', RES)
        for w in bpy.context.window_manager.windows:
            for a in w.screen.areas: a.tag_redraw()
    return 0.03
def draw():
    r = bpy.context.region; s = bpy.context.preferences.system.ui_scale
    fid = 0
    if HUD['chapter']:
        blf.size(fid, 20 * s); blf.color(fid, 0.97, 0.53, 0.18, 1); cw = blf.dimensions(fid, HUD['chapter'])[0]; blf.position(fid, (r.width - cw) / 2, r.height - 36 * s, 0); blf.draw(fid, HUD['chapter'])
    if HUD['key'] and time.time() - HUD['key_t'] < 2.5:
        blf.size(fid, 30 * s); w, h = blf.dimensions(fid, HUD['key'])
        blf.color(fid, 1, 1, 1, 1); blf.position(fid, (r.width - w) / 2, 70 * s, 0); blf.draw(fid, HUD['key'])
    if HUD['note']:
        blf.size(fid, 15 * s); blf.color(fid, 0.85, 0.8, 0.7, 1); nw = blf.dimensions(fid, HUD['note'])[0]; blf.position(fid, (r.width - nw) / 2, 40 * s, 0); blf.draw(fid, HUD['note'])
HANDLES = []
for sp in (bpy.types.SpaceView3D, bpy.types.SpaceGraphEditor, bpy.types.SpaceDopeSheetEditor, bpy.types.SpaceNodeEditor, bpy.types.SpaceTextEditor):
    HANDLES.append((sp, sp.draw_handler_add(draw, (), 'WINDOW', 'POST_PIXEL')))
G['HANDLES'] = HANDLES
bpy.app.timers.register(poll, persistent=True)
open(D + '/ready', 'w').write('1')
# Session-only: macOS swallows synthetic F3, so bind menu search to F13 too (addon keyconfig, not saved).
_kc = bpy.context.window_manager.keyconfigs.addon
_km = _kc.keymaps.new(name='Window', space_type='EMPTY')
_km.keymap_items.new('wm.search_menu', 'F', 'PRESS', ctrl=True, alt=True, shift=True)
_t = bpy.data.texts.new('lipsync.py')
_t.write('''import bpy, json
# Key the open-mouth card from Kokoro word timings: [word, start, end] in seconds.
FPS, OFFSET = 30, 1
m = bpy.data.objects['OWL_mouthOpen']
words = json.load(open('/Volumes/Samsung_ssd/Demo_kws/assets/vo/s1.json'))
m.animation_data_clear()

def key(hidden, f):
    m.hide_render = m.hide_viewport = hidden
    m.keyframe_insert('hide_render', frame=f)
    m.keyframe_insert('hide_viewport', frame=f)

key(True, 1)
for _, start, end in words:
    a = OFFSET + round(start * FPS)
    b = OFFSET + max(round(end * FPS), round(start * FPS) + 2)
    key(False, a); key(True, b)
print('keyed', len(words), 'words')
''')
for _a in bpy.context.window.screen.areas:
    if _a.type == 'VIEW_3D': _a.spaces.active.show_region_ui = False
def ov(kind='VIEW_3D'):
    w = bpy.context.window_manager.windows[0]
    a = max([a for a in w.screen.areas if a.type == kind], key=lambda a: a.width * a.height)
    return dict(window=w, screen=w.screen, area=a, region=[r for r in a.regions if r.type == 'WINDOW'][0])
def run(kind, fn):
    with bpy.context.temp_override(**ov(kind)): return fn()
G.update(ov=ov, run=run)

for _s in bpy.data.screens:
    for _a in _s.areas:
        if _a.type == 'VIEW_3D': _a.spaces.active.shading.type = 'MATERIAL'

for _s in bpy.data.screens:
    for _a in _s.areas:
        if _a.type == 'FILE_BROWSER': _a.type = 'OUTLINER'
