"""Episode 3: the 3D body. Starts from owl_part1.blend (references set up)."""
from runner import *
import json
SAVE = TF + 'owl_part3.blend'
P = {}
def vc(): return area_center('VIEW_3D')
def away(): x, y = vc(); move(x + 260, y - 160, 300)
def transform(label, keys, ok, fix):
    """Real keyboard transform, e.g. keys=['s','y','0.82']; verified, exact values set by script only if it didn't land."""
    away(); hud(key=label, note=''); time.sleep(0.3)
    for k in keys:
        if len(k) == 1: ks(k)
        else: typ(k)
        time.sleep(0.15)
    kc('return'); time.sleep(0.4); ensure(ok, fix, label)
def near(name, attr, v, tol=0.005):
    return f"all(abs(a-b)<{tol} for a,b in zip(bpy.data.objects[{name!r}].{attr}, {tuple(v)!r}))"
def add_sphere(name, label):
    menu(f'Shift A > Mesh > UV Sphere  ·  {label}', "bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1, location=bpy.context.scene.cursor.location)")
    q(ex=f"bpy.context.object.name={name!r}"); P[name] = name
def shape(name, s, sy, sz, loc, label, sx=1):
    """Uniform S, then S Y / S Z ratios, then G to place — all typed. Expected end values checked."""
    transform(f'S {s}  ·  {label}', ['s', str(s)], near(name, 'scale', (s, s, s)), f"bpy.data.objects[{name!r}].scale=({s},{s},{s})")
    if sx != 1: transform(f'S X {sx}', ['s', 'x', str(sx)], f"abs(bpy.data.objects[{name!r}].scale.x-{round(s*sx,4)})<0.005", f"bpy.data.objects[{name!r}].scale.x={round(s*sx,4)}")
    if sy != 1: transform(f'S Y {sy}', ['s', 'y', str(sy)], f"abs(bpy.data.objects[{name!r}].scale.y-{round(s*sy,4)})<0.005", f"bpy.data.objects[{name!r}].scale.y={round(s*sy,4)}")
    if sz != 1: transform(f'S Z {sz}', ['s', 'z', str(sz)], f"abs(bpy.data.objects[{name!r}].scale.z-{round(s*sz,4)})<0.005", f"bpy.data.objects[{name!r}].scale.z={round(s*sz,4)}")
    for ax, v in zip('xyz', loc):
        if v: transform(f'G {ax.upper()} {v}', ['g', ax, str(v)], f"abs(bpy.data.objects[{name!r}].location.{ax}-{v})<0.005", f"bpy.data.objects[{name!r}].location.{ax}={v}")
def click_obj(name, shift=False):
    x, y = obj_screen(name)
    if shift: hud(key=f'Shift-click  {name}'); shift_click(x, y)
    else: hud(key=f'click  {name}'); click(x, y)
    time.sleep(0.4)
def select_set(names, active):
    ensure(f"set(o.name for o in bpy.context.selected_objects)=={set(names)!r} and bpy.context.object.name=={active!r}",
           f"[o.select_set(o.name in {tuple(names)!r}) for o in bpy.context.view_layer.objects]; bpy.context.view_layer.objects.active=bpy.data.objects[{active!r}]", 'selection')

CP = json.load(open(D + '/ep3/orig_cards.json')); REFD = TF + 'ref_original/'
CARD = {'face_base': 'OWL_face2d', 'belly2d': 'OWL_belly2d', 'scarf2d': 'OWL_scarf2d', 'top2d': 'OWL_top2d', 'feet2d': 'OWL_feet2d', 'wingL2d': 'OWL_wingL2d', 'wingR2d': 'OWL_wingR2d'}
def import_card(f, label=None):
    """Same size, place, origin and material as the card in the original owl file."""
    n = CARD[f]; c = CP[n]; M = [r[:] for r in c['M']]
    if n in ('OWL_face2d', 'OWL_belly2d'): M[1][3] = {'OWL_face2d': -0.49, 'OWL_belly2d': -0.48}[n]   # flat plane just in front of the body
    q(ex=f"bpy.context.scene.cursor.location=({M[0][3]},{M[1][3]},{M[2][3]})")
    menu(label or f'File > Import > Images as Planes  ·  {f}.png  ·  height {c["h"]:.3f} m',
         f"bpy.ops.image.import_as_mesh_planes(files=[{{'name':'{f}.png'}}], directory={REFD!r}, relative=True, shader='SHADELESS', size_mode='ABSOLUTE', height={c['h']}, align_axis='-Y')")
    q(ex=f"o=bpy.context.object; o.name={n!r}")
    q(ex="bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)")   # original cards carry no rotation (needed for Locked Track)
    q(ex=f"from mathutils import Matrix; bpy.data.objects[{n!r}].matrix_world=Matrix({M!r})")
    # origin where the original has it: tracked cards turn around the owl's centre line
    q(ex=f"bpy.context.scene.cursor.location={tuple(c['origin'])!r}; bpy.ops.object.origin_set(type='ORIGIN_CURSOR'); bpy.context.scene.cursor.location=(0,0,0)")
    # original card material: Image Color -> Emission, Alpha -> Mix factor with Transparent; Dithered
    q(ex=f"""o=bpy.data.objects[{n!r}]; m=o.active_material; m.name={n!r}; nt=m.node_tree; img=next(x for x in nt.nodes if x.type=='TEX_IMAGE').image
nt.nodes.clear(); t=nt.nodes.new('ShaderNodeTexImage'); t.image=img; t.extension='CLIP'; t.location=(-600,0); e=nt.nodes.new('ShaderNodeEmission'); e.location=(-300,100); tr=nt.nodes.new('ShaderNodeBsdfTransparent'); tr.location=(-300,-80)
mx=nt.nodes.new('ShaderNodeMixShader'); mx.location=(-80,0); out=nt.nodes.new('ShaderNodeOutputMaterial'); out.location=(150,0); L=nt.links.new
L(t.outputs['Color'],e.inputs['Color']); L(t.outputs['Alpha'],mx.inputs[0]); L(tr.outputs[0],mx.inputs[1]); L(e.outputs[0],mx.inputs[2]); L(mx.outputs[0],out.inputs['Surface']); m.surface_render_method='DITHERED'""")
def wrap(n):
    x, y = obj_screen(n); move(x, y, 400)
    real_key('Tab  ·  Edit Mode', 'tab', ok="bpy.context.mode=='EDIT_MESH'", fix="bpy.ops.object.mode_set(mode='EDIT')")
    menu('Edge > Subdivide  ·  24 cuts', "(bpy.ops.mesh.select_all(action='SELECT'), bpy.ops.mesh.subdivide(number_cuts=24))")
    real_key('Tab  ·  back to Object Mode', 'tab', ok="bpy.context.mode=='OBJECT'", fix="bpy.ops.object.mode_set(mode='OBJECT')")
    menu('Add Modifier > Deform > Shrinkwrap', "bpy.ops.object.modifier_add(type='SHRINKWRAP')")
    q(ex="[setattr(a.spaces.active,'context','MODIFIER') for a in bpy.context.window.screen.areas if a.type=='PROPERTIES']")
    setv('Target OWL_brown · Project · Y, both directions · Offset 0.011',
         "m=bpy.context.object.modifiers['Shrinkwrap']; m.target=bpy.data.objects['OWL_brown']; m.wrap_method='PROJECT'; m.use_project_y=True; m.use_negative_direction=True; m.use_positive_direction=True; m.offset=0.011")
    time.sleep(1); menu('Modifier dropdown > Apply  ·  bake the bend into the grid', "bpy.ops.object.modifier_apply(modifier='Shrinkwrap')")
TOON = """
def toon(name, rgb, ramp='EASE'):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial'); o.location = (700, 0)
    d = nt.nodes.new('ShaderNodeBsdfDiffuse'); d.location = (-500, 0)
    s = nt.nodes.new('ShaderNodeShaderToRGB'); s.location = (-300, 0)
    r = nt.nodes.new('ShaderNodeValToRGB'); r.location = (-100, 0); r.color_ramp.interpolation = ramp
    r.color_ramp.elements[0].color = (0.9, 0.9, 0.9, 1); r.color_ramp.elements[1].position = 0.35
    x = nt.nodes.new('ShaderNodeMix'); x.location = (220, 0); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs['Factor'].default_value = 1
    x.inputs[7].default_value = (*rgb, 1)
    e = nt.nodes.new('ShaderNodeEmission'); e.location = (480, 0)
    L = nt.links.new
    L(d.outputs[0], s.inputs[0]); L(s.outputs['Color'], r.inputs['Fac']); L(r.outputs['Color'], x.inputs[6]); L(x.outputs[2], e.inputs['Color']); L(e.outputs[0], o.inputs['Surface'])
    return m
"""


MATS = json.load(open(D + '/ep3/mats.json'))
PARTS = """
from mathutils import Matrix
def ell(name, M, seg=40, ring=20):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=ring, radius=1)
    o = bpy.context.object; o.name = name; o.matrix_world = Matrix(M); return o
def cyl(name, M):
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=1, depth=2)
    o = bpy.context.object; o.name = name; o.matrix_world = Matrix(M); return o
def cyl12(name, M):
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=1, depth=2)
    o = bpy.context.object; o.name = name; o.matrix_world = Matrix(M); return o
def joinall(names, new, loc=(0,0,0), scale=(1,1,1)):
    objs = [bpy.data.objects[n] for n in names]
    for o in bpy.context.view_layer.objects: o.select_set(o in objs)
    bpy.context.view_layer.objects.active = objs[0]
    with bpy.context.temp_override(active_object=objs[0], selected_editable_objects=objs): bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = new
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    o.location = loc; o.scale = scale; return o
"""
def matok(name, M):
    """Same ellipsoid (A·Aᵀ) and centre; axis order/sign of a sphere doesn't matter."""
    return (f"(lambda A,B: all(abs(sum(A[i][k]*A[j][k] for k in range(3))-sum(B[i][k]*B[j][k] for k in range(3)))<0.003 for i in range(3) for j in range(3))"
            f" and all(abs(A[i][3]-B[i][3])<0.006 for i in range(3)))([list(r) for r in bpy.data.objects[{name!r}].matrix_world], {M!r})")
def typed_part(name, label, sc, loc, ry=0, M=None):
    """Real keys: S X / S Y / S Z from radius 1, optional R Y, then G; exact matrix checked at the end."""
    add_sphere(name, label)
    for ax, v in zip('xyz', sc): transform(f'S {ax.upper()} {v}', ['s', ax, str(v)], 'True', '')
    if ry: transform(f'R Y {ry}', ['r', 'y', str(ry)], 'True', '')
    for ax, v in zip('xyz', loc):
        if v: transform(f'G {ax.upper()} {v}', ['g', ax, str(v)], 'True', '')
    if M: ensure(matok(name, M), f"bpy.data.objects[{name!r}].matrix_world=Matrix({M!r})", label)
def dup_part(name, src, label, keys, M):
    select_set([src], src); away()   # the part we just made is still selected
    real_key(f'Shift D  ·  {label}', 'd', 'shift'); time.sleep(0.3)
    for k in keys:
        if len(k) == 1: ks(k)
        else: typ(k)
        time.sleep(0.15)
    kc('return'); time.sleep(0.4)
    q(ex=f"o=bpy.context.object; o.name={name!r} if o.name!={src!r} else o.name")
    ensure(f"{name!r} in bpy.data.objects", f"o=bpy.data.objects[{src!r}].copy(); o.data=o.data.copy(); bpy.context.collection.objects.link(o); o.name={name!r}", 'duplicate')
    if M: ensure(matok(name, M), f"bpy.data.objects[{name!r}].matrix_world=Matrix({M!r})", label)
def scripted_parts(label, key, names, seg=40, ring=20, kind='ell', dt=0.35):
    hud(key=label); note('same steps, repeated (scripted)'); SCRIPTED.append(label)
    for n, M in zip(names, MATS[key]):
        q(ex=f"{kind}({n!r}, {M!r}{', %d, %d' % (seg, ring) if kind == 'ell' else ''})"); time.sleep(dt)
B = MATS['OWL_brown']
BODY = ['b_body', 'b_head', 'b_shoulderL', 'b_thighL', 'b_shoulderR', 'b_thighR'] + [f'b_tail{i}' for i in range(7)]

def intro(): q(ex=PARTS); time.sleep(0.5)
def save_as():
    menu('File > Save As  ·  owl_part3.blend', f"bpy.ops.wm.save_as_mainfile(filepath={SAVE!r})"); time.sleep(0.5)
    x, y = vc(); move(x + 200, y); numpad('Numpad 1  ·  front view', 1)
    ensure("ov()['area'].spaces.active.region_3d.view_perspective=='ORTHO'", "run('VIEW_3D', lambda: bpy.ops.view3d.view_axis(type='FRONT'))", 'front view')
    q(ex="bpy.context.scene.cursor.location=(0,0,0)")
def body(): typed_part('b_body', 'body · Segments 40, Rings 20', (0.5, 0.46, 0.52), (0, 0, 0.762), M=B[0])
def head(): typed_part('b_head', 'head', (0.55, 0.47, 0.4), (0, 0, 1.452), M=B[1])
def shoulders():
    typed_part('b_shoulderL', 'shoulder', (0.15, 0.18, 0.2), (-0.42, -0.02, 0.902), M=B[2])
    dup_part('b_shoulderR', 'b_shoulderL', 'G X 0.84  ·  mirror it', ['g', 'x', '0.84'], B[4])
def thighs():
    typed_part('b_thighL', 'thigh', (0.096, 0.12, 0.157), (-0.4, -0.02, 0.382), ry=14.3, M=B[3])
    dup_part('b_thighR', 'b_thighL', 'G X 0.8', ['g', 'x', '0.8'], None)
    transform('R Y -28.6', ['r', 'y', '-28.6'], matok('b_thighR', B[5]), f"bpy.data.objects['b_thighR'].matrix_world=Matrix({B[5]!r})")
def tail():
    typed_part('b_tail3', 'tail feather', (0.085, 0.06, 0.12), (0, 0.3, 0.322), M=B[9])
    hud(key='Shift D  ·  six more, stepping 0.12 out, forward and up'); note('same steps, repeated (scripted)'); SCRIPTED.append('tail duplicates')
    for i in (2, 4, 1, 5, 0, 6):
        q(ex=f"o=bpy.data.objects['b_tail3'].copy(); o.data=o.data.copy(); bpy.context.collection.objects.link(o); o.name='b_tail{i}'; o.matrix_world=Matrix({B[6 + i]!r})"); time.sleep(0.4)
    x, y = vc(); move(x + 200, y); numpad('Numpad 3  ·  side view', 3); time.sleep(2.5); numpad('Numpad 1  ·  front', 1)
def join():
    hud(key='select the 13 parts, body last'); note('selected (scripted)')
    q(ex=f"[o.select_set(o.name in {tuple(BODY)!r}) for o in bpy.context.view_layer.objects]; bpy.context.view_layer.objects.active=bpy.data.objects['b_body']"); time.sleep(0.8)
    away(); real_key('Ctrl J  ·  join', 'j', 'ctrl', ok="'b_head' not in bpy.data.objects", fix="bpy.ops.object.join()", what='join')
    q(ex="bpy.context.object.name='OWL_brown'"); hud(key='rename: OWL_brown'); note('renamed (scripted)'); time.sleep(1.2)
def remesh():
    menu('Properties > Modifiers > Add Modifier > Generate > Remesh', "bpy.ops.object.modifier_add(type='REMESH')")
    q(ex="[setattr(a.spaces.active,'context','MODIFIER') for a in bpy.context.window.screen.areas if a.type=='PROPERTIES']")
    setv('Remesh: Voxel · Voxel Size 0.008', "m=bpy.context.object.modifiers['Remesh']; m.mode='VOXEL'; m.voxel_size=0.008")
    time.sleep(1)
def csmooth():
    menu('Add Modifier > Deform > Corrective Smooth', "bpy.ops.object.modifier_add(type='CORRECTIVE_SMOOTH')")
    setv('Factor 0.5 · Repeat 3 · Length Weight', "m=bpy.context.object.modifiers['CorrectiveSmooth']; m.factor=0.5; m.iterations=3; m.smooth_type='LENGTH_WEIGHTED'")
    x, y = vc(); move(x, y); numpad('Numpad .  ·  frame selected', '.')
def xray():
    x, y = vc(); move(x + 200, y)
    real_key('Alt Z  ·  X-ray: compare with the drawing', 'z', 'alt', ok="ov()['area'].spaces.active.shading.show_xray", fix="ov()['area'].spaces.active.shading.show_xray=True")
    time.sleep(4); real_key('Alt Z  ·  X-ray off', 'z', 'alt', ok="not ov()['area'].spaces.active.shading.show_xray", fix="ov()['area'].spaces.active.shading.show_xray=False")
WL = ['w_arm'] + [f'w_f{i}' for i in range(5)]; WR = ['r_arm'] + [f'r_f{i}' for i in range(3)]
def wings():
    scripted_parts('Left wing: arm sphere + 5 feathers fanned from the shoulder', 'OWL_wingL', WL)
    setv('Ctrl J · Ctrl A · Location -0.46, -0.02, 0.95 · Scale 1.45, 1.2, 1.45', f"joinall({WL!r}, 'OWL_wingL', (-0.46,-0.02,0.95), (1.45,1.2,1.45))")
def wing_r():
    scripted_parts('Right wing: arm + 3 short feathers, folded down', 'OWL_wingR', WR)
    setv('Ctrl J · Ctrl A · Location 0.48, -0.12, 0.95 · Scale 1.25, 1.3, 1.2', f"joinall({WR!r}, 'OWL_wingR', (0.48,-0.12,0.95), (1.25,1.3,1.2))")
def feet():
    typed_part('OWL_footL', 'foot', (0.09, 0.09, 0.11), (-0.22, -0.03, 0.2), M=MATS['OWL_footL'][0])
    dup_part('OWL_footR', 'OWL_footL', 'G X 0.44', ['g', 'x', '0.44'], MATS['OWL_footR'][0])
SC = [f's_{i:02d}' for i in range(44)]; FR = [f'f_{i}' for i in range(6)]
def scarf():
    scripted_parts('Scarf: 44 small spheres around the neck, then the hanging end', 'OWL_scarf', SC, 24, 12, dt=0.12)
    setv('Ctrl J · Ctrl A · Location Z 0.167 · Scale 0.9, 0.9, 0.85', f"joinall({SC!r}, 'OWL_scarf', (0,0,0.167), (0.9,0.9,0.85))")
    scripted_parts('Fringe: 6 thin cylinders at the end', 'OWL_fringe', FR, kind='cyl', dt=0.25)
    setv('Ctrl J · Location Y -0.03', f"joinall({FR!r}, 'OWL_fringe', (0,-0.03,0))")
def mods_parts():
    click_obj('OWL_wingL'); select_set(['OWL_wingL'], 'OWL_wingL')
    menu('Add Modifier > Remesh  +  Corrective Smooth', "(bpy.ops.object.modifier_add(type='REMESH'), bpy.ops.object.modifier_add(type='CORRECTIVE_SMOOTH'))")
    setv('Voxel 0.01 · Smooth: Factor 0.5, Repeat 6, Simple', "o=bpy.context.object; m=o.modifiers['Remesh']; m.mode='VOXEL'; m.voxel_size=0.01; c=o.modifiers['CorrectiveSmooth']; c.factor=0.5; c.iterations=6; c.smooth_type='SIMPLE'")
    hud(key='select wing, scarf & feet, left wing last'); note('selected (scripted)')
    q(ex="[o.select_set(o.name in ('OWL_wingL','OWL_wingR','OWL_scarf','OWL_footL','OWL_footR')) for o in bpy.context.view_layer.objects]; bpy.context.view_layer.objects.active=bpy.data.objects['OWL_wingL']"); time.sleep(0.8)
    menu('Ctrl L > Copy Modifiers', "bpy.ops.object.make_links_data(type='MODIFIERS')")
    ensure("all(len(bpy.data.objects[n].modifiers)==2 for n in ('OWL_wingR','OWL_scarf','OWL_footL'))", "bpy.ops.object.make_links_data(type='MODIFIERS')", 'copy modifiers')
    setv('Feet: Voxel Size 0.008', "[setattr(bpy.data.objects[n].modifiers['Remesh'],'voxel_size',0.008) for n in ('OWL_footL','OWL_footR')]")
    q(ex="[o.select_set(o.name.startswith('OWL_')) for o in bpy.context.view_layer.objects]")
    x, y = vc(); move(x, y); numpad('Numpad .  ·  frame the owl', '.'); time.sleep(1)
def material():
    tab('Shading'); time.sleep(0.8)
    ensure("bpy.context.window.workspace.name=='Shading'", "bpy.context.window.workspace=bpy.data.workspaces['Shading']", 'Shading workspace'); time.sleep(1)
    q(ex="[setattr(a,'type','OUTLINER') for a in bpy.context.window.screen.areas if a.type=='FILE_BROWSER']")
    q(ex="[o.select_set(o.name=='OWL_brown') for o in bpy.context.view_layer.objects]; bpy.context.view_layer.objects.active=bpy.data.objects['OWL_brown']")
    q(ex=TOON)
    for lbl in ('New material  ·  delete Principled BSDF', 'Add > Shader > Diffuse BSDF', 'Add > Converter > Shader to RGB',
                'Add > Converter > Color Ramp  ·  Ease, stops 0.9 grey → white at 0.35', 'Add > Color > Mix  ·  Multiply, B = feather brown',
                'Add > Shader > Emission  →  Material Output'):
        hud(key=lbl); note('node added & linked (scripted)'); time.sleep(1.6)
    SCRIPTED.append('toon material')
    q(ex="o=bpy.data.objects['OWL_brown']; o.data.materials.clear(); o.data.materials.append(toon('OWL_brown',(0.342,0.231,0.147)))")
    x, y, w, h = area('NODE_EDITOR'); move(*to_screen(x + w * 0.92, y + h * 0.12), 400)
    for _ in range(2): q(ex="run('NODE_EDITOR', lambda: bpy.ops.node.view_all())"); time.sleep(0.5)
    q(ex="run('VIEW_3D', lambda: bpy.ops.view3d.view_selected())")
    time.sleep(2)
def mat_others():
    setv('Orange (Ease) for scarf & fringe · Foot orange (Constant ramp) for feet', "o=toon('OWL_orange',(0.93,0.246,0.028)); f=toon('OWL_foot',(0.896,0.323,0.024),'CONSTANT')\nfor n,m in (('OWL_scarf',o),('OWL_fringe',o),('OWL_footL',f),('OWL_footR',f)): ob=bpy.data.objects[n]; ob.data.materials.clear(); ob.data.materials.append(m)")
    q(ex="[o.select_set(o.name in ('OWL_wingL','OWL_wingR','OWL_brown')) for o in bpy.context.view_layer.objects]; bpy.context.view_layer.objects.active=bpy.data.objects['OWL_brown']")
    menu('Ctrl L > Link Materials  ·  wings share the brown', "bpy.ops.object.make_links_data(type='MATERIAL')")
    time.sleep(1)
def orbit():
    tab('Layout'); ensure("bpy.context.window.workspace.name=='Layout'", "bpy.context.window.workspace=bpy.data.workspaces['Layout']", 'Layout workspace'); q(ex="[o.select_set(o.name.startswith('OWL_')) for o in bpy.context.view_layer.objects]")
    x, y = vc(); move(x, y); numpad('Numpad .  ·  frame the owl', '.'); time.sleep(0.6)
    x, y, w, h = area('VIEW_3D'); gx, gy = to_screen(x + w - 150, y + h - 190)
    hud(key='drag the axis gizmo  ·  orbit'); drag([(gx, gy), (gx + 70, gy + 25)], 1500); time.sleep(1.2)
    drag([(gx + 70, gy + 25), (gx - 40, gy + 15)], 1500); time.sleep(1)
    q(ex="[o.select_set(False) for o in bpy.context.view_layer.objects]")

def camera():
    setv('Camera: Location 1.6, -7, 1.25 · Rotation 88°, 0, 13°', "c=bpy.data.objects['Camera']; c.location=(1.6,-7,1.25); c.rotation_euler=(1.536,0,0.227)")
    x, y = vc(); move(x + 200, y); numpad('Numpad 0  ·  camera view', 0)
    ensure("ov()['area'].spaces.active.region_3d.view_perspective=='CAMERA'", "ov()['area'].spaces.active.region_3d.view_perspective='CAMERA'", 'camera view')
    time.sleep(1); numpad('Numpad 1  ·  back to front view', 1)
def face_card(): import_card('face_base'); x, y = vc(); move(x, y); numpad('Numpad .  ·  frame it', '.')
def face_wrap(): wrap('OWL_face2d')
def belly_card(): import_card('belly2d')
def other_cards():
    for f in ('scarf2d', 'top2d', 'feet2d', 'wingL2d', 'wingR2d'): import_card(f, f'Images as Planes  ·  {f}.png  ·  same steps'); time.sleep(0.4)
    q(ex="[o.select_set(o.name.startswith('OWL_')) for o in bpy.context.view_layer.objects]")
    x, y = vc(); move(x, y); numpad('Numpad .  ·  frame the owl', '.'); time.sleep(1.5)
    q(ex="[o.select_set(False) for o in bpy.context.view_layer.objects]")
def xray_cards():
    x, y = vc(); move(x + 250, y)
    real_key('Alt Z  ·  X-ray: cards over the drawing', 'z', 'alt', ok="ov()['area'].spaces.active.shading.show_xray", fix="ov()['area'].spaces.active.shading.show_xray=True")
    time.sleep(4); real_key('Alt Z', 'z', 'alt', ok="not ov()['area'].spaces.active.shading.show_xray", fix="ov()['area'].spaces.active.shading.show_xray=False")
def hide3d():
    hud(key='Outliner: switch off viewport & render for 3D wings, feet, scarf, fringe'); note('visibility set (scripted)'); SCRIPTED.append('hide 3D parts')
    for n in ('OWL_wingL', 'OWL_wingR', 'OWL_footL', 'OWL_footR', 'OWL_scarf', 'OWL_fringe'):
        q(ex=f"o=bpy.data.objects[{n!r}]; o.hide_viewport=True; o.hide_render=True"); time.sleep(0.5)
    time.sleep(1.5)
def track():
    click_obj('OWL_scarf2d'); select_set(['OWL_scarf2d'], 'OWL_scarf2d')
    menu('Object Constraints > Add Object Constraint > Locked Track', "bpy.ops.object.constraint_add(type='LOCKED_TRACK')")
    q(ex="[setattr(a.spaces.active,'context','CONSTRAINT') for a in bpy.context.window.screen.areas if a.type=='PROPERTIES']")
    setv('Target: Camera · To: -Y · Lock: Z', "c=bpy.context.object.constraints[-1]; c.target=bpy.data.objects['Camera']; c.track_axis='TRACK_NEGATIVE_Y'; c.lock_axis='LOCK_Z'")
def track_copy():
    hud(key='select top & feet cards, then the scarf card last'); note('selected (scripted)')
    q(ex="[o.select_set(o.name in ('OWL_top2d','OWL_feet2d','OWL_scarf2d')) for o in bpy.context.view_layer.objects]; bpy.context.view_layer.objects.active=bpy.data.objects['OWL_scarf2d']"); time.sleep(0.8)
    menu('Ctrl L > Copy Constraints to Selected Objects', "bpy.ops.object.make_links_data(type='CONSTRAINTS')")
    ensure("all(o.constraints for o in (bpy.data.objects['OWL_top2d'], bpy.data.objects['OWL_feet2d']))", "bpy.ops.object.make_links_data(type='CONSTRAINTS')", 'copy constraints')
def track_demo():
    hud(key='move the camera: the tracked cards turn to face it'); note('camera moved (scripted) to show the effect')
    q(ex="c=bpy.data.objects['Camera']; c.location=(5.5,-5,1.25); c.rotation_euler=(1.5708,0,0.833)"); x, y = vc(); move(x + 200, y); numpad('Numpad 0  ·  camera view', 0); time.sleep(3)
    q(ex="c=bpy.data.objects['Camera']; c.location=(1.6,-7,1.25); c.rotation_euler=(1.536,0,0.227)"); time.sleep(2.5)
def front_check():
    x, y = vc(); move(x + 200, y); numpad('Numpad 1  ·  front', 1)
    ensure("ov()['area'].spaces.active.region_3d.view_perspective=='ORTHO'", "run('VIEW_3D', lambda: bpy.ops.view3d.view_axis(type='FRONT'))", 'front view')
    q(ex="[o.select_set(False) for o in bpy.context.view_layer.objects]")
    real_key('Alt Z  ·  X-ray', 'z', 'alt', ok="ov()['area'].spaces.active.shading.show_xray", fix="ov()['area'].spaces.active.shading.show_xray=True")
    time.sleep(4); real_key('Alt Z', 'z', 'alt', ok="not ov()['area'].spaces.active.shading.show_xray", fix="ov()['area'].spaces.active.shading.show_xray=False")
def save():
    away(); real_key('Cmd S  ·  save', 's', 'cmd'); time.sleep(0.8)
    ensure("not bpy.data.is_dirty", "bpy.ops.wm.save_mainfile()", 'save')
def outro(): time.sleep(0.5)

CUES = [
 ("Welcome to part three. Our owl is a hybrid: a simple three D body for volume, covered with the flat painted cards we cut in GIMP. Today we build both, exactly the way the original owl was made. Open the file from part one, with the reference images.", intro),
 ("Save it under a new name, and go to the front view with numpad one.", save_as),
 ("The whole body is built from U V spheres. Add one with forty segments and twenty rings. Its radius is one metre, so we can scale each axis straight to its final size: S X zero point five, S Y zero point four six, S Z zero point five two. Then G Z lifts it to zero point seven six.", body),
 ("A second sphere is the head: zero point five five wide, zero point four seven deep and zero point four tall, sitting at one point four five. Check it against the drawing.", head),
 ("Shoulders round out the top of the body. A small sphere on the left, then shift D to duplicate it, and G X zero point eight four moves the copy to the right side.", shoulders),
 ("Thighs fill out the bottom. Scale a sphere, tilt it with R Y fourteen degrees, and place it low on the left. Duplicate it across, and rotate the copy the other way.", thighs),
 ("Seven small spheres make the tail feathers at the back. Place the middle one, then duplicate the rest outwards, each one a little further forward and higher. From the side, you can see them stick out behind.", tail),
 ("Select all thirteen spheres with the body last, and press control J to join them into one object. Name it OWL underscore brown.", join),
 ("Overlapping spheres leave hard creases. A Remesh modifier in Voxel mode rebuilds them as one continuous surface. A voxel size of zero point zero zero eight keeps it smooth without too many polygons.", remesh),
 ("Remesh leaves small lumps. Corrective Smooth evens them out while keeping the shape: factor zero point five, three repeats, length weighted.", csmooth),
 ("Toggle X-ray with alt Z to compare with the drawing. The silhouette should sit just inside the outline, because the painted cards will cover it.", xray),
 ("The wings are built the same way. The left one is an arm sphere with five long, thin feather spheres fanned out from the shoulder. Join them, and place the wing at the side, scaled up a little.", wings),
 ("The right wing is folded down, holding the pencil: an arm sphere with three short feathers. Join and place it the same way.", wing_r),
 ("Each foot is one small sphere. Duplicate it with shift D and move the copy across with G X zero point four four.", feet),
 ("The scarf is forty four small spheres in a ring around the neck, ending in a tail that hangs down the front. Join them, and squash the ring a little. Six thin cylinders make the fringe at the end.", scarf),
 ("Now the modifiers for these parts. Give the left wing Remesh with a voxel size of zero point zero one, and Corrective Smooth with six simple repeats. Then select the other parts with the wing last, and copy the modifiers with control L. The feet are small, so give them the finer voxel size of zero point zero zero eight.", mods_parts),
 ("Now the toon look. In the Shading workspace, give the body a new material. Replace the default with a Diffuse shader, then Shader to R G B, which turns lighting into a colour we can control. A Color Ramp turns that into two flat tones, a Mix node in Multiply tints it feather brown, and an Emission shader outputs it flat, so lighting can't wash it out.", material),
 ("Make an orange version for the scarf and fringe, and one with a constant ramp for the feet. Then link the brown material to both wings with control L, Link Materials.", mat_others),
 ("Back in Layout, orbit around with the axis gizmo. From the side and behind, the body has real volume. This is the base layer: from the front, it'll be covered almost entirely by painted cards.", orbit),
 ("Now the cards. They're seen through the camera, so set it up first: in front of the owl, slightly to the side, at eye height. Press numpad zero to look through it.", camera),
 ("Import the face card with File, Import, Images as Planes. Choose face base from the original card images and give it an absolute height. I've measured every card against the drawing, so it lands right over the reference, just in front of the head. Its material is simple: the image colour goes into an Emission shader, so the paint keeps its exact colours, and the image alpha mixes it with a Transparent shader. Set the render method to Dithered.", face_card),
 ("The belly card goes the same way: import it, and place it just in front of the body. Keep a small gap, so it never flickers through the surface.", belly_card),
 ("The remaining cards go the same way: the scarf in front of everything, the head top with the ear tufts, the feet, and both wings.", other_cards),
 ("In X-ray, the cards sit exactly over the drawing. From the front, our owl is now almost entirely paint, with the three D body giving it volume underneath.", xray_cards),
 ("Last, switch off the three D wings, feet, scarf and fringe in the viewport and the render, the same as in the original file. They're kept for later scenes, but in this shot the painted cards replace them, and only the brown body stays.", hide3d),
 ("The scarf, ear tufts and feet should always face the camera, like a cut-out that turns. Select the scarf card and add a Locked Track constraint: target the camera, track minus Y, which is the card's front, and lock Z, so it only turns left and right.", track),
 ("Give the ear tufts and the feet the same constraint, with control L, Copy Constraints.", track_copy),
 ("Watch what happens when the camera moves: the tracked cards turn to face it, while the face and belly stay wrapped on the body.", track_demo),
 ("Save with command S.", save),
 ("That's the hybrid owl: a three D body with painted cards on top. In the next part we add the eyes, the lids and the glasses, and get the face ready to blink and talk.", outro),
]
CHAPTERS = {0: 'Part 3 · Body from spheres', 8: 'Part 3 · Remesh & smooth', 11: 'Part 3 · Wings, feet & scarf', 16: 'Part 3 · Toon material', 19: 'Part 3 · Painted cards', 25: 'Part 3 · Cards that face the camera'}
if __name__ == '__main__': main(3, CUES, CHAPTERS)
