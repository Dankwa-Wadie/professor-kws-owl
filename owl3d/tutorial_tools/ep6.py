"""Episode 6: the swoop shot — open-wing flight cards, the card swap, the sparkle. Starts from owl_part5.blend."""
import ep5
from ep5 import *
SAVE6 = TF + 'owl_part6_swoop.blend'
SCR6 = json.load(open(D + '/ep6/scripts.json')); ep5.SCR.update(SCR6)
OB = json.load(open(D + '/swoop_objs.json'))
CHK = {'clear.py': "bpy.context.scene.frame_end==248", 'flight.py': "bool(bpy.data.objects['OWL_root'].animation_data)",
       'wings.py': "bool(bpy.data.objects['WSH_L'].animation_data)", 'swap.py': "bool(bpy.data.objects['OWL_flyL'].animation_data)",
       'sparkle.py': "bool(bpy.data.objects['FX_sparkle'].animation_data)", 'face.py': "bool(bpy.data.objects['OWL_lid_L'].animation_data)"}

def run6(name, label):
    q(ex=f"t=bpy.data.texts.get({name!r}) or bpy.data.texts.new({name!r}); t.from_string({SCR6[name]!r})\n"
         f"for a in bpy.context.window.screen.areas:\n    if a.type=='TEXT_EDITOR': a.spaces.active.text=t; a.spaces.active.show_line_numbers=True; a.spaces.active.font_size=16")
    hud(key=f'Text > New  ·  {name}  ·  paste'); note('script pasted (scripted)'); SCRIPTED.append(f'paste {name}'); time.sleep(4)
    x, y = area_center('TEXT_EDITOR'); move(x - 80, y - 40, 300); time.sleep(0.3); click(x, y, 400); time.sleep(0.5)
    real_key(f'Alt P  ·  run script  ·  {label}', 'p', 'alt', ok=CHK[name], fix=f"exec(bpy.data.texts[{name!r}].as_string())", what=f'run {name}')
    time.sleep(1)
def fly_card(n, f, wsh):
    V = OB[n]['verts']; xs = [v[0] for v in V]; zs = [v[2] for v in V]
    h = round(max(zs) - min(zs), 4); c = ((max(xs) + min(xs)) / 2, V[0][1], (max(zs) + min(zs)) / 2)
    menu(f'File > Import > Images as Planes  ·  {f}.png  ·  height {h} m',
         f"bpy.ops.image.import_as_mesh_planes(files=[{{'name':'{f}.png'}}], directory={REFD!r}, relative=True, shader='SHADELESS', size_mode='ABSOLUTE', height={h}, align_axis='-Y')")
    q(ex=f"o=bpy.context.object; o.name={n!r}; bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)")
    # same card material as the others (Emission + Transparent, Dithered)
    ep3.CP[n] = {'M': [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]], 'origin': [0, 0, 0], 'h': h}
    q(ex=f"""o=bpy.data.objects[{n!r}]; m=o.active_material; m.name={n!r}; nt=m.node_tree; img=next(x for x in nt.nodes if x.type=='TEX_IMAGE').image
nt.nodes.clear(); t=nt.nodes.new('ShaderNodeTexImage'); t.image=img; t.extension='CLIP'; e=nt.nodes.new('ShaderNodeEmission'); tr=nt.nodes.new('ShaderNodeBsdfTransparent')
mx=nt.nodes.new('ShaderNodeMixShader'); out=nt.nodes.new('ShaderNodeOutputMaterial'); L=nt.links.new
L(t.outputs['Color'],e.inputs['Color']); L(t.outputs['Alpha'],mx.inputs[0]); L(tr.outputs[0],mx.inputs[1]); L(e.outputs[0],mx.inputs[2]); L(mx.outputs[0],out.inputs['Surface']); m.surface_render_method='DITHERED'""")
    hud(key=f'Ctrl P  ·  parent to {wsh}, sitting on the shoulder'); note('parented & placed (scripted)'); SCRIPTED.append(f'parent {n}')
    q(ex=f"from mathutils import Matrix\no=bpy.data.objects[{n!r}]; o.parent=bpy.data.objects[{wsh!r}]; o.matrix_parent_inverse=Matrix.Identity(4); o.matrix_basis=Matrix.Translation({c!r})")
    time.sleep(1.5)

def intro(): time.sleep(0.5)
def save_as():
    menu('File > Save As  ·  owl_part6_swoop.blend', f"bpy.ops.wm.save_as_mainfile(filepath={SAVE6!r})"); time.sleep(0.5)
    tab('Scripting'); ensure("bpy.context.window.workspace.name=='Scripting'", "bpy.context.window.workspace=bpy.data.workspaces['Scripting']", 'Scripting workspace')
    run6('clear.py', 'clear keys · 248 frames')
    q(ex="bpy.context.scene.frame_set(1); [setattr(bpy.data.objects[n],'scale',(1,1,1)) for n in ('OWL_root',)]; bpy.data.objects['OWL_root'].location=(0,0,0); bpy.data.objects['OWL_root'].rotation_euler=(0,0,0)")
    for n in ('WSH_L', 'WSH_R'): q(ex=f"bpy.data.objects[{n!r}].rotation_euler.y=0")
    q(ex="bpy.data.objects['WSH_R'].location=(0.46,-0.33,0.95); o=bpy.data.objects['OWL_mouthOpen']; o.hide_viewport=o.hide_render=True; [setattr(bpy.data.objects[n].scale,'z',0) for n in ('OWL_lid_L','OWL_lid_R')]")
def back_layout():
    tab('Layout'); ensure("bpy.context.window.workspace.name=='Layout'", "bpy.context.window.workspace=bpy.data.workspaces['Layout']", 'Layout workspace')
    x, y = vc(); move(x + 200, y); numpad('Numpad 1  ·  front view', 1)
    q(ex="[o.select_set(o.name.startswith('OWL_')) for o in bpy.context.view_layer.objects]")
    x, y = vc(); move(x, y); numpad('Numpad .  ·  frame the owl', '.'); q(ex="[o.select_set(False) for o in bpy.context.view_layer.objects]")
def fly_l(): fly_card('OWL_flyL', 'flyL', 'WSH_L')
def fly_r(): fly_card('OWL_flyR', 'flyR', 'WSH_R')
def empty_wing():
    q(ex="[o.select_set(o.name=='OWL_wingR2d') for o in bpy.context.view_layer.objects]; bpy.context.view_layer.objects.active=bpy.data.objects['OWL_wingR2d']")
    away(); real_key('Shift D  ·  duplicate the right wing card', 'd', 'shift'); time.sleep(0.3); kc('return'); time.sleep(0.5)
    ensure("any(o.name.startswith('OWL_wingR2d.') for o in bpy.data.objects)", "o=bpy.data.objects['OWL_wingR2d'].copy(); bpy.context.collection.objects.link(o)", 'duplicate')
    q(ex="o=[o for o in bpy.data.objects if o.name.startswith('OWL_wingR2d.')][0]; o.name='OWL_wingR2d_empty'")
    setv('Material: copy, Image Texture > Open  ·  wingR2d_empty.png', f"o=bpy.data.objects['OWL_wingR2d_empty']; m=o.active_material.copy(); m.name='OWL_wingR2d_empty'; o.active_material=m\n"
         f"t=next(x for x in m.node_tree.nodes if x.type=='TEX_IMAGE'); t.image=bpy.data.images.load({REFD + 'wingR2d_empty.png'!r}); t.image.filepath=bpy.path.relpath(t.image.filepath)")
    time.sleep(1.5)
def sparkle():
    q(ex="bpy.context.scene.cursor.location=(0.736,-0.8,1.196)")
    menu('Images as Planes  ·  sparkle.png  ·  height 0.35 m', f"bpy.ops.image.import_as_mesh_planes(files=[{{'name':'sparkle.png'}}], directory={REFD!r}, relative=True, shader='SHADELESS', size_mode='ABSOLUTE', height=0.35, align_axis='-Y')")
    q(ex="o=bpy.context.object; o.name='FX_sparkle'; bpy.ops.object.transform_apply(location=False, rotation=True, scale=False); o.location=(0.736,-0.8,1.196); bpy.context.scene.cursor.location=(0,0,0)")
    menu('Object Constraints > Add > Track To', "bpy.ops.object.constraint_add(type='TRACK_TO')")
    q(ex="[setattr(a.spaces.active,'context','CONSTRAINT') for a in bpy.context.window.screen.areas if a.type=='PROPERTIES']")
    setv('Target: Camera · Track Axis -Y · Up Z', "c=bpy.context.object.constraints[-1]; c.target=bpy.data.objects['Camera']; c.track_axis='TRACK_NEGATIVE_Y'; c.up_axis='UP_Z'")
    parent(['FX_sparkle'], 'OWL_root', 'sparkle, then OWL_root')
def scripting(): tab('Scripting'); ensure("bpy.context.window.workspace.name=='Scripting'", "bpy.context.window.workspace=bpy.data.workspaces['Scripting']", 'Scripting workspace'); run6('flight.py', 'swoop in')
def wings6(): run6('wings.py', 'flap & wave')
def swap(): run6('swap.py', 'card swap')
def spark(): run6('sparkle.py', 'sparkle')
def face(): run6('face.py', 'blinks & lip sync')
def play():
    tab('Layout'); ensure("bpy.context.window.workspace.name=='Layout'", "bpy.context.window.workspace=bpy.data.workspaces['Layout']", 'Layout workspace')
    q(ex="[o.select_set(False) for o in bpy.context.view_layer.objects]; bpy.context.scene.frame_set(1)")
    x, y = vc(); move(x + 200, y); numpad('Numpad 0  ·  camera view', 0)
    ensure("ov()['area'].spaces.active.region_3d.view_perspective=='CAMERA'", "ov()['area'].spaces.active.region_3d.view_perspective='CAMERA'", 'camera view')
    real_key('Space  ·  play', 'space'); time.sleep(8.5); real_key('Space  ·  stop', 'space'); q(ex="bpy.context.scene.frame_set(1)")
def play2(): real_key('Space  ·  play again', 'space'); time.sleep(4); real_key('Space  ·  stop', 'space'); q(ex="bpy.context.scene.frame_set(72)")
def save():
    away(); real_key('Cmd S  ·  save', 's', 'cmd'); time.sleep(0.8)
    ensure("not bpy.data.is_dirty", "bpy.ops.wm.save_mainfile()", 'save')
def outro(): time.sleep(0.5)

CUES = [
 ("Welcome to part six: the swoop, the opening shot of the video. The owl flies in with its wings spread open, lands, and the pencil appears with a sparkle. We start from the rigged owl from part five.", intro),
 ("Each shot is its own copy of the owl file. Save it as part six swoop. In the Scripting workspace, clear the keys from the last shot and set the length to two hundred forty eight frames.", save_as),
 ("Back in Layout. The folded wing cards don't look like flying, so we add painted wings spread wide open.", back_layout),
 ("Import fly L as a card, with the same material as the others. Parent it to the left shoulder empty, so it flaps with the same rig.", fly_l),
 ("And fly R on the right shoulder.", fly_r),
 ("The pencil should only appear after landing. Duplicate the right wing card and swap its image for a version of the wing with no pencil.", empty_wing),
 ("Now the sparkle: a small card next to the pencil, with a Track To constraint to the camera, so it always faces us. Parent it to the root.", sparkle),
 ("In the Scripting workspace, the flight: the root swoops in from the side on a curve, lands at frame thirty eight with a squash, and settles into small hops.", scripting),
 ("The wings flap fast in flight, then the left one waves. The right shoulder also moves, to tuck the wing in after landing.", wings6),
 ("The card swap. Hide is an on-off value, so each card snaps on or off. The open wings show until frame forty two, then the folded wings take over, first without the pencil. At frame sixty two, the wing with the pencil replaces it.", swap),
 ("The sparkle pops from nothing at frame sixty eight, grows past full size, and shrinks away by seventy eight.", spark),
 ("And blinks and lip sync for this shot, the same way as in part five.", face),
 ("Look through the camera and play.", play),
 ("Watch the landing again: the wings fold, and the pencil appears with the sparkle.", play2),
 ("Save with command S.", save),
 ("In the last part, we make the close-up shot with the camera move and the logo, set up the render, and render the frames.", outro),
]
CHAPTERS = {0: 'Part 6 · Swoop: flight cards', 7: 'Part 6 · Swoop: animation'}
if __name__ == '__main__': main(6, CUES, CHAPTERS)
