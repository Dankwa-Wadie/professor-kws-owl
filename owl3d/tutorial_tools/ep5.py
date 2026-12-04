"""Episode 5: the rig of empties, then the wave, fly-in, blinks and lip sync. Starts from owl_part4.blend."""
import ep3
from ep3 import *
SAVE5 = TF + 'owl_part5.blend'
SCR = json.load(open(D + '/ep5/scripts.json'))
WING_CARDS = ('OWL_wingL2d', 'OWL_wingR2d')

def empty(name, loc, label):
    q(ex=f"bpy.context.scene.cursor.location={loc!r}")
    menu(f'Shift A > Empty > Plain Axes  ·  {label}', "bpy.ops.object.empty_add(type='PLAIN_AXES', radius=0.1, location=bpy.context.scene.cursor.location)")
    q(ex=f"bpy.context.object.name={name!r}; bpy.context.scene.cursor.location=(0,0,0)")
    hud(key=f'rename: {name}'); note('renamed (scripted)'); time.sleep(0.8)
WDEF = "W=lambda x: (W(x.parent) @ x.matrix_parent_inverse @ x.matrix_basis) if x.parent else x.matrix_basis.copy()"
def parent(children, par, label):
    hud(key=label); note('selected (scripted)')
    q(ex=f"{WDEF}\nbpy.app.driver_namespace['_w0']={{n: W(bpy.data.objects[n]).copy() for n in {tuple(children)!r}}}")
    q(ex=f"[o.select_set(o.name in {tuple(children) + (par,)!r}) for o in bpy.context.view_layer.objects]; bpy.context.view_layer.objects.active=bpy.data.objects[{par!r}]"); time.sleep(0.8)
    menu('Ctrl P > Object (Keep Transform)', "bpy.ops.object.parent_set(type='OBJECT', keep_transform=True)")
    ensure(f"all(bpy.data.objects[n].parent and bpy.data.objects[n].parent.name=={par!r} for n in {tuple(children)!r})",
           f"bpy.ops.object.parent_set(type='OBJECT', keep_transform=True)", 'parent')
    # as in the original: parent inverse taken from the parent's un-tracked pose, so camera tracking turns the children with it
    q(ex=f"{WDEF}\np=bpy.data.objects[{par!r}]; w0=bpy.app.driver_namespace['_w0']\n"
         f"for n in {tuple(children)!r}:\n    c=bpy.data.objects[n]; c.parent=p; c.matrix_parent_inverse=W(p).inverted(); c.matrix_basis=w0[n]")
def run_script(name, label):
    """Paste the script into the Text Editor, then Alt P with the mouse over it."""
    q(ex=f"t=bpy.data.texts.get({name!r}) or bpy.data.texts.new({name!r}); t.from_string({SCR[name]!r})\n"
         f"for a in bpy.context.window.screen.areas:\n    if a.type=='TEXT_EDITOR': a.spaces.active.text=t; a.spaces.active.show_line_numbers=True")
    hud(key=f'Text > New  ·  {name}  ·  paste'); note('script pasted (scripted)'); SCRIPTED.append(f'paste {name}'); time.sleep(4)
    x, y = area_center('TEXT_EDITOR'); move(x - 80, y - 40, 300); time.sleep(0.3); click(x, y, 400); time.sleep(0.5)
    chk = {'wave.py': "bool(bpy.data.objects['WSH_L'].animation_data)", 'hop.py': "bool(bpy.data.objects['OWL_root'].animation_data)",
           'blink.py': "bool(bpy.data.objects['OWL_lid_L'].animation_data)", 'lipsync.py': "bool(bpy.data.objects['OWL_mouthOpen'].animation_data)"}[name]
    real_key(f'Alt P  ·  run script  ·  {label}', 'p', 'alt', ok=chk, fix=f"exec(bpy.data.texts[{name!r}].as_string())", what=f'run {name}')
    time.sleep(1)

def intro(): time.sleep(0.5)
def save_as():
    menu('File > Save As  ·  owl_part5.blend', f"bpy.ops.wm.save_as_mainfile(filepath={SAVE5!r})"); time.sleep(0.5)
    x, y = vc(); move(x + 200, y); numpad('Numpad 1  ·  front view', 1)
    q(ex="[o.select_set(o.name.startswith('OWL_')) for o in bpy.context.view_layer.objects]")
    x, y = vc(); move(x, y); numpad('Numpad .  ·  frame the owl', '.'); q(ex="[o.select_set(False) for o in bpy.context.view_layer.objects]")
def root():
    empty('OWL_root', (0, 0, 0), 'at the origin, between the feet')
def parent_root():
    kids = q("[o.name for o in bpy.data.objects if o.name.startswith('OWL_') and o.name not in ('OWL_root','OWL_wingL2d','OWL_wingR2d')]")
    parent(kids, 'OWL_root', 'select every owl part except the wing cards, OWL_root last')
def wbb():
    empty('WBB_L', (0, 0, 0.95), 'at shoulder height, Z 0.95')
    menu('Object Constraints > Add > Locked Track', "bpy.ops.object.constraint_add(type='LOCKED_TRACK')")
    q(ex="[setattr(a.spaces.active,'context','CONSTRAINT') for a in bpy.context.window.screen.areas if a.type=='PROPERTIES']")
    setv('Target: Camera · To: -Y · Lock: Z', "c=bpy.context.object.constraints[-1]; c.target=bpy.data.objects['Camera']; c.track_axis='TRACK_NEGATIVE_Y'; c.lock_axis='LOCK_Z'")
    away(); real_key('Shift D  ·  duplicate', 'd', 'shift'); time.sleep(0.3); kc('return'); time.sleep(0.4)
    ensure("any(o.name.startswith('WBB_L.') for o in bpy.data.objects)", "o=bpy.data.objects['WBB_L'].copy(); bpy.context.collection.objects.link(o)", 'duplicate')
    q(ex="o=[o for o in bpy.data.objects if o.name.startswith('WBB_L.')][0]; o.name='WBB_R'")
    hud(key='rename: WBB_R'); note('renamed (scripted)'); time.sleep(0.8)
    parent(['WBB_L', 'WBB_R'], 'OWL_root', 'select WBB_L, WBB_R, then OWL_root')
def wsh():
    empty('WSH_L', (-0.46, -0.33, 0.95), 'left shoulder: X -0.46, Y -0.33')
    transform('R Y -5.7  ·  match the drawing', ['r', 'y', '-5.73'], "abs(bpy.data.objects['WSH_L'].rotation_euler.y+0.1)<0.003", "bpy.data.objects['WSH_L'].rotation_euler.y=-0.1")
    empty('WSH_R', (0.46, -0.33, 0.95), 'right shoulder: X 0.46')
    parent(['WSH_L'], 'WBB_L', 'WSH_L, then WBB_L'); parent(['WSH_R'], 'WBB_R', 'WSH_R, then WBB_R')
def wing_parent():
    parent(['OWL_wingL2d'], 'WSH_L', 'wing card L, then WSH_L'); parent(['OWL_wingR2d'], 'WSH_R', 'wing card R, then WSH_R')
def wave_test():
    q(ex="[o.select_set(o.name=='WSH_L') for o in bpy.context.view_layer.objects]; bpy.context.view_layer.objects.active=bpy.data.objects['WSH_L']")
    transform('R Y 30  ·  the wing swings from the shoulder', ['r', 'y', '30'], 'True', ''); time.sleep(2)
    transform('R Y -30  ·  back', ['r', 'y', '-30'], 'True', ''); time.sleep(0.3)
    ensure("abs(bpy.data.objects['WSH_L'].rotation_euler.y+0.1)<0.003", "bpy.data.objects['WSH_L'].rotation_euler.y=-0.1", 'undo')
def frames():
    setv('Output · Frame End 176  ·  30 fps', "bpy.context.scene.frame_start=1; bpy.context.scene.frame_end=176; bpy.context.scene.render.fps=30")
    tab('Scripting'); ensure("bpy.context.window.workspace.name=='Scripting'", "bpy.context.window.workspace=bpy.data.workspaces['Scripting']", 'Scripting workspace')
def wave(): run_script('wave.py', 'wave')
def hop(): run_script('hop.py', 'fly in & hops')
def blink(): run_script('blink.py', 'blinks')
def lipsync(): run_script('lipsync.py', 'lip sync')
def play():
    tab('Layout'); ensure("bpy.context.window.workspace.name=='Layout'", "bpy.context.window.workspace=bpy.data.workspaces['Layout']", 'Layout workspace')
    q(ex="[o.select_set(False) for o in bpy.context.view_layer.objects]; bpy.context.scene.frame_set(1)")
    x, y = vc(); move(x + 200, y); numpad('Numpad 0  ·  camera view', 0)
    ensure("ov()['area'].spaces.active.region_3d.view_perspective=='CAMERA'", "ov()['area'].spaces.active.region_3d.view_perspective='CAMERA'", 'camera view')
    real_key('Space  ·  play', 'space'); time.sleep(6.5); real_key('Space  ·  stop', 'space')
    q(ex="bpy.context.scene.frame_set(1)"); time.sleep(0.5)
def play2():
    real_key('Space  ·  play again', 'space'); time.sleep(6.2); real_key('Space  ·  stop', 'space')
    q(ex="bpy.context.scene.frame_set(120)")
def save():
    away(); real_key('Cmd S  ·  save', 's', 'cmd'); time.sleep(0.8)
    ensure("not bpy.data.is_dirty", "bpy.ops.wm.save_mainfile()", 'save')
def outro(): time.sleep(0.5)

CUES = [
 ("Welcome to part five. Our owl gets a rig and its animation. There are no bones: just a few empties. Open the file from part four.", intro),
 ("Save it as part five, and frame the owl in the front view.", save_as),
 ("First, the root. Add an empty, plain axes, at the origin between the feet, and name it OWL underscore root. Moving, turning or scaling it moves the whole owl.", root),
 ("Select every owl part except the two wing cards, then the root last, and press control P, Object, Keep Transform.", parent_root),
 ("The wings need two empties each. First the billboard: an empty at shoulder height, zero point nine five, with a Locked Track to the camera, minus Y, lock Z, like the cards. Duplicate it for the right side, and parent both to the root.", wbb),
 ("Then the shoulder joints, children of the billboards: one at minus zero point four six on X and minus zero point three three on Y, turned slightly to match the drawing, and one on the right. Because the parent always faces the camera, rotating a shoulder reads as a wave in the drawing's own plane, whatever the camera angle.", wsh),
 ("Parent each wing card to its shoulder.", wing_parent),
 ("Test it: rotate the left shoulder on Y, and the wing swings from the shoulder. Rotate it back.", wave_test),
 ("The shot is one hundred seventy six frames at thirty frames per second. For the keys, we'll use small scripts in the Scripting workspace, so every value is exact and easy to change.", frames),
 ("The wave: the left shoulder alternates between two angles every five frames, three swings a second. The right wing, holding the pencil, swings gently for the first two seconds. Paste the script, and run it with alt P.", wave),
 ("The entrance: the root flies in from the side, lands at frame sixty two with a quick squash and stretch, then does small hops.", hop),
 ("Blinks: the lids go from zero to one and back, two frames apart, at frames ninety two and one fifty. One blink every couple of seconds feels natural.", blink),
 ("Lip sync: the open mouth card is shown while a word is spoken, and hidden between words. The frames come from the voice-over's word timings. Because hide is an on-off value, the mouth snaps open and shut, which suits a cartoon beak.", lipsync),
 ("Back in Layout, look through the camera, and press space to play.", play),
 ("The owl flies in, lands, waves, blinks and talks. Once more.", play2),
 ("Save with command S.", save),
 ("In the last part, we set up the close-up camera move and the logo, and render the final video.", outro),
]
CHAPTERS = {0: 'Part 5 · Rig of empties', 8: 'Part 5 · Animation'}
if __name__ == '__main__': main(5, CUES, CHAPTERS)
