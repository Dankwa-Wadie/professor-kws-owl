# Runs inside GIMP via python-fu-eval: polls cmd.json, exec/evals with the GIMP API, writes res.json.
import json, os, time, traceback
import gi
gi.require_version('Gimp', '3.0'); from gi.repository import Gimp, Gio, GLib
D = os.environ['BT_DIR'] + '/gimp'
G = {'Gimp': Gimp, 'Gio': Gio, 'GLib': GLib, 'json': json, 'os': os}
open(D + '/ready', 'w').write('1')
while not os.path.exists(D + '/quit'):
    p = D + '/cmd.json'
    if os.path.exists(p):
        try: c = json.load(open(p)); os.remove(p)
        except Exception: time.sleep(0.03); continue
        try:
            exec(c.get('exec', ''), G); v = eval(c['eval'], G) if c.get('eval') else None
            r = {'id': c['id'], 'ok': True, 'val': v if isinstance(v, (int, float, str, list, tuple, dict, type(None))) else str(v)}
        except Exception:
            r = {'id': c['id'], 'ok': False, 'err': traceback.format_exc()}
        json.dump(r, open(D + '/res.tmp', 'w'), default=str); os.replace(D + '/res.tmp', D + '/res.json')
        Gimp.displays_flush()
    time.sleep(0.03)
