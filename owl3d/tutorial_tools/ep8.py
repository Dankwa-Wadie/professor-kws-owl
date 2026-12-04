"""Episode 8: the cut shot, in its own new Blender file — five note pages fly out of a stack and turn into app screens."""
import ep6
from ep6 import *
SAVE8 = TF + 'cut_part8.blend'
CUTD = TF + 'cut/'
DATA = json.load(open(D + '/ep8/data.json')); CARDS = DATA['cards']
ep6.SCR6.update(DATA['scripts'])
ep6.CHK.update({'clear.py': "bpy.context.scene.frame_end==120", 'fly.py': "bool(bpy.data.objects['CARD_0'].animation_data)",
                'swap.py': "bool(bpy.data.objects['APP_0'].animation_data)", 'camera.py': "bool(bpy.data.objects['CUT_cam'].animation_data)"})
FLAT = """def flat(o, rgb=None):
    m = o.active_material if (o.active_material and rgb is None) else bpy.data.materials.new(o.name)
    o.data.materials.clear(); o.data.materials.append(m); m.use_nodes = True; nt = m.node_tree
    img = next((x.image for x in nt.nodes if x.type == 'TEX_IMAGE'), None); nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission'); out = nt.nodes.new('ShaderNodeOutputMaterial'); out.location = (250, 0)
    nt.links.new(e.outputs[0], out.inputs['Surface'])
    if img:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = img; t.extension = 'CLIP'; t.location = (-300, 0); nt.links.new(t.outputs['Color'], e.inputs['Color'])
    else: e.inputs['Color'].default_value = (*rgb, 1)
    m.surface_render_method = 'DITHERED'
"""

def plane_img(p, card, label=None):
    menu(label or f'Images as Planes  ·  {p["img"]}  ·  height {p["h"]} m  ·  Align {"-Y" if p["name"].startswith("PAGE") else "+Y"}',
         f"bpy.ops.image.import_as_mesh_planes(files=[{{'name':{p['img']!r}}}], directory={CUTD!r}, relative=True, shader='SHADELESS', size_mode='ABSOLUTE', height={p['h']}, align_axis={('-Y' if p['name'].startswith('PAGE') else '+Y')!r})")   # page faces the stack's front; app faces the back, seen after the card turns 180°
    place(p, card)
def place(p, card):
    q(ex=f"from mathutils import Matrix\no=bpy.context.object; o.name={p['name']!r}; bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)\n"
         f"o.parent=bpy.data.objects[{card!r}]; o.matrix_parent_inverse=Matrix.Identity(4); o.matrix_basis=Matrix.Translation((0,{p['y']},0))\n"
         + (f"flat(o)" if p['img'] else f"flat(o,(1.0,0.32,0.05))"))
def rim(p, card, label=None):
    menu(label or f'Shift A > Mesh > Plane  ·  R X 90  ·  size {p["w"]} × {p["h"]}', f"bpy.ops.mesh.primitive_plane_add(size=1, rotation=(1.5708,0,0)), bpy.ops.object.transform_apply(rotation=True), setattr(bpy.context.object,'scale',({p['w']},1,{p['h']})), bpy.ops.object.transform_apply(scale=True)")
    place(p, card)
def card_empty(c, label=None):
    q(ex=f"bpy.context.scene.cursor.location={tuple(c['loc'])!r}")
    menu(label or f'Shift A > Empty > Plain Axes  ·  {c["card"]}', "bpy.ops.object.empty_add(type='PLAIN_AXES', radius=0.2, location=bpy.context.scene.cursor.location)")
    q(ex=f"o=bpy.context.object; o.name={c['card']!r}; o.rotation_euler={tuple(c['rot'])!r}; bpy.context.scene.cursor.location=(0,0,0)")

def intro(): q(ex=FLAT); time.sleep(0.5)
def save_as():
    x, y = vc(); move(x + 150, y - 60)
    real_key('X > Delete  ·  remove the default cube', 'x'); time.sleep(0.4); kc('return'); time.sleep(0.5)
    ensure("'Cube' not in bpy.data.objects", "bpy.data.objects.remove(bpy.data.objects['Cube'])", 'delete cube')
    menu('File > Save As  ·  cut_part8.blend', f"bpy.ops.wm.save_as_mainfile(filepath={SAVE8!r})"); time.sleep(0.5)
def settings():
    setv('Output: 1920 × 1080 · 30 fps · Frames 1–120 · PNG RGBA · //out/cut_', "s=bpy.context.scene; r=s.render; r.resolution_x,r.resolution_y,r.resolution_percentage=1920,1080,100; r.fps=30; s.frame_start,s.frame_end=1,120; r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGBA'; r.filepath='//out/cut_'")
    time.sleep(0.8)
    setv('Render: EEVEE · Film > Transparent · Color Management: Standard', "s=bpy.context.scene; s.render.film_transparent=True; s.view_settings.view_transform='Standard'")
    time.sleep(0.8); x, y = vc(); move(x + 200, y); numpad('Numpad 1  ·  front view', 1)
def camera():
    q(ex="bpy.context.scene.cursor.location=(0,-8.9056,0)")
    menu('Shift A > Camera  ·  name it CUT_cam', "bpy.ops.object.camera_add(location=bpy.context.scene.cursor.location, rotation=(1.5708,0,0))")
    q(ex="o=bpy.context.object; o.name=o.data.name='CUT_cam'; o.data.lens=50; bpy.context.scene.cursor.location=(0,0,0)")
    setv('Location 0, -8.9, 0 · Rotation 90°, 0, 0 · 50 mm', "o=bpy.data.objects['CUT_cam']; o.location=(0,-8.9056,0); o.rotation_euler=(1.5708,0,0)")
    x, y = vc(); move(x + 200, y); numpad('Ctrl Numpad 0  ·  make it the active camera', 0, 'ctrl')
    ensure("bpy.context.scene.camera.name=='CUT_cam'", "bpy.context.scene.camera=bpy.data.objects['CUT_cam']", 'active camera')
def card0():
    c = CARDS[0]; card_empty(c, 'Shift A > Empty > Plain Axes  ·  CARD_0, the holder')
def card0_page(): plane_img(CARDS[0]['page'], 'CARD_0')
def card0_app(): plane_img(CARDS[0]['app'], 'CARD_0'); time.sleep(0.5)
def card0_rim(): rim(CARDS[0]['rim'], 'CARD_0'); time.sleep(0.8)
def others():
    hud(key='CARD_1 … CARD_4  ·  same steps'); note('repeated (scripted)'); SCRIPTED.append('cards 1-4')
    for c in CARDS[1:]:
        card_empty(c, f'{c["card"]}  ·  page {c["page"]["img"]}, app {c["app"]["img"]}, rim')
        plane_img(c['page'], c['card'], f'{c["card"]}  ·  {c["page"]["img"]}'); plane_img(c['app'], c['card'], f'{c["card"]}  ·  {c["app"]["img"]}'); rim(c['rim'], c['card'], f'{c["card"]}  ·  rim')
        time.sleep(0.4)
    q(ex="[o.select_set(o.name.startswith(('CARD','PAGE','APP','RIM'))) for o in bpy.context.view_layer.objects]")
    x, y = vc(); move(x, y); numpad('Numpad .  ·  frame them', '.'); q(ex="[o.select_set(False) for o in bpy.context.view_layer.objects]"); time.sleep(1)
def scripts1():
    tab('Scripting'); ensure("bpy.context.window.workspace.name=='Scripting'", "bpy.context.window.workspace=bpy.data.workspaces['Scripting']", 'Scripting workspace')
    run6('fly.py', 'cards fly out')
def scripts2(): run6('swap.py', 'page → app')
def scripts3(): run6('camera.py', 'camera move')
def play():
    tab('Layout'); ensure("bpy.context.window.workspace.name=='Layout'", "bpy.context.window.workspace=bpy.data.workspaces['Layout']", 'Layout workspace')
    q(ex="[o.select_set(False) for o in bpy.context.view_layer.objects]; bpy.context.scene.frame_set(1)")
    x, y = vc(); move(x + 200, y); numpad('Numpad 0  ·  camera view', 0)
    ensure("ov()['area'].spaces.active.region_3d.view_perspective=='CAMERA'", "ov()['area'].spaces.active.region_3d.view_perspective='CAMERA'", 'camera view')
    real_key('Space  ·  play', 'space'); time.sleep(4.3); real_key('Space  ·  stop', 'space')
def play2(): q(ex="bpy.context.scene.frame_set(1)"); real_key('Space  ·  play again', 'space'); time.sleep(4.3); real_key('Space  ·  stop', 'space')
def save():
    away(); real_key('Cmd S  ·  save', 's', 'cmd'); time.sleep(0.8)
    ensure("not bpy.data.is_dirty", "bpy.ops.wm.save_mainfile()", 'save')
def outro(): time.sleep(0.5)

CUES = [
 ("This part is the cut shot: one set of notes, five ways. Five note pages fly out of a stack and turn into the app's screens: live lecture, whiteboard, chat, quiz and flashcards. There's no owl in it, so it gets its own Blender file. Start a new file.", intro),
 ("Delete the default cube, and save the file as cut part eight.", save_as),
 ("Set it up like the owl shots: nineteen twenty by ten eighty, thirty frames per second, one hundred twenty frames, PNG with alpha, a transparent film and the Standard view transform. Then the front view.", settings),
 ("Add a new camera for this shot, called CUT cam, straight in front, nearly nine metres back, with a fifty millimetre lens. Make it the active camera with control numpad zero.", camera),
 ("Each card is an empty holding three planes. Add the first empty, CARD zero.", card0),
 ("The first plane is the note page: page one, imported as an image plane. For screenshots, use a plain Emission material, with no toon shading, so the image stays sharp. Parent it to the card.", card0_page),
 ("The second plane is the app screen, the live lecture screenshot, just in front of the page. Import it facing the other way, plus Y, because the card turns around in flight, and the app is the side we see at the end.", card0_app),
 ("The third is the orange rim: a plain plane, slightly bigger than the screen, with an orange Emission colour, sitting between them, so it shows as a border around the screen.", card0_rim),
 ("The other four cards are the same: page two with the whiteboard, page three with the chat, page four with the quiz, and page one again with the flashcards.", others),
 ("In the Scripting workspace, the motion. All five cards start stacked, slightly offset, like a pile of notes. From frame thirty six they fly out one after another, each turning around to face the camera, and land in a grid.", scripts1),
 ("The swap: each card switches from its note page to the app screen and rim, staggered at frames forty six, fifty five, sixty two, sixty seven and seventy five.", scripts2),
 ("And a slow camera move: it pulls back as the cards spread out, then eases in.", scripts3),
 ("Look through the camera and play.", play),
 ("Once more: the stack, the cards flying out, and the pages becoming the app.", play2),
 ("Save with command S.", save),
 ("Render it from the command line like the others. That's every shot of the demo video. Thanks for watching.", outro),
]
CHAPTERS = {0: 'Part 8 · Cut shot (new file)', 4: 'Part 8 · Cards', 9: 'Part 8 · Animation'}
if __name__ == '__main__': main(8, CUES, CHAPTERS)
