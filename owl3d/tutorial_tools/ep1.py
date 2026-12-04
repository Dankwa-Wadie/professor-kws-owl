"""Episode 1: new file, scene settings, reference images."""
from runner import *
REF = TF + 'ref/'
SAVE = TF + 'owl_part1.blend'
PT = {'render': 337, 'output': 365, 'object': 521, 'data': 661, 'data_empty': 633}   # Properties tab icons, screen y (x = PROPS_X)
def ptab(name, label): hud(key=label); click(PROPS_X, PT[name]); time.sleep(0.6)

def intro(): time.sleep(0.5)
def new_file():
    hud(key='File > New > General'); note('this is the default startup file'); time.sleep(2)
def del_cube():
    x, y = obj_screen('Cube'); hud(key='click the cube'); click(x, y); time.sleep(0.4)
    ensure("[o.name for o in bpy.context.selected_objects]==['Cube']", "[o.select_set(o.name=='Cube') for o in bpy.data.objects]", 'select Cube')
    real_key('Delete', 'fwd-delete', ok="'Cube' not in bpy.data.objects",
             fix="bpy.data.objects.remove(bpy.data.objects['Cube'])", what='delete cube')
def color_mgmt():
    ptab('render', 'Properties > Render')
    setv('Color Management > View Transform: Standard', "bpy.context.scene.view_settings.view_transform='Standard'")
    time.sleep(2)
def fps():
    ptab('output', 'Properties > Output')
    setv('Frame Rate: 30 fps', "bpy.context.scene.render.fps=30")
    setv('Resolution: 1920 x 1080', "s=bpy.context.scene.render; s.resolution_x=1920; s.resolution_y=1080")
def save_as():
    menu(f'File > Save As  ·  owl_part1.blend', f"bpy.ops.wm.save_as_mainfile(filepath={SAVE!r})")
    note('save next to a  ref  folder that holds your images'); time.sleep(2)
def ai_views():
    hud(key='Editor Type > Image Editor'); note('editor switched (scripted)')
    q(ex=f"a=ov()['area']; a.ui_type='IMAGE_EDITOR'; a.spaces.active.image=bpy.data.images.load({REF+'turnaround.jpg'!r})")
    time.sleep(0.8); q(ex="run('IMAGE_EDITOR', lambda: bpy.ops.image.view_all(fit_view=True))"); note('turnaround made with an image-generation AI')
def ai_check():
    q(ex=f"ov('IMAGE_EDITOR')['area'].spaces.active.image=bpy.data.images.load({REF+'mascot-wave.png'!r})")
    time.sleep(0.5); q(ex="run('IMAGE_EDITOR', lambda: bpy.ops.image.view_all(fit_view=True))"); note('the original front drawing'); time.sleep(3)
    q(ex=f"ov('IMAGE_EDITOR')['area'].spaces.active.image=bpy.data.images.load({REF+'ta_back.png'!r})")
    time.sleep(0.5); q(ex="run('IMAGE_EDITOR', lambda: bpy.ops.image.view_all(fit_view=True))"); note('back view, cut from the turnaround')
def back_to_3d():
    hud(key='Editor Type > 3D Viewport'); q(ex="ov('IMAGE_EDITOR')['area'].ui_type='VIEW_3D'"); time.sleep(0.6)
    x, y = area_center('VIEW_3D'); move(x, y)
    numpad('Numpad 1  ·  Front view', 1)
    ensure("ov()['area'].spaces.active.region_3d.view_perspective=='ORTHO'", "run('VIEW_3D', lambda: bpy.ops.view3d.view_axis(type='FRONT'))", 'front view')
def add_front():
    q(ex="bpy.context.scene.cursor.location=(0,0,0)")
    menu('Add > Image > Reference  ·  mascot-wave.png',
         f"bpy.ops.object.empty_image_add(filepath={REF+'mascot-wave.png'!r}, relative_path=True, align='WORLD', location=(0,1.2,1.01), rotation=(1.5708,0,0))")
    q(ex="o=bpy.context.active_object; o.name='REF_front'; o.empty_display_size=2.066; o.data.filepath=bpy.path.relpath(o.data.filepath)")
    time.sleep(0.5); x, y = area_center('VIEW_3D'); move(x + 300, y); numpad('Numpad .  ·  frame selected', '.'); time.sleep(1)
def ref_props():
    ptab('data_empty', 'Properties > Object Data (image empty)')
    ensure("ov('PROPERTIES')['area'].spaces.active.context=='DATA'", "ov('PROPERTIES')['area'].spaces.active.context='DATA'", 'Object Data tab')
    setv('Depth: Back   ·   Side: Front', "o=bpy.data.objects['REF_front']; o.empty_image_depth='BACK'; o.empty_image_side='FRONT'")
    setv('Opacity: 0.5', "o=bpy.data.objects['REF_front']; o.use_empty_image_alpha=True; o.color[3]=0.5")
    setv('Show in: Orthographic only', "o=bpy.data.objects['REF_front']; o.show_empty_image_perspective=False")
def add_back():
    x, y = area_center('VIEW_3D'); move(x + 300, y); numpad('Ctrl Numpad 1  ·  Back view', 1, 'ctrl')
    ensure("abs(ov()['area'].spaces.active.region_3d.view_rotation.to_euler().z) > 1", "run('VIEW_3D', lambda: bpy.ops.view3d.view_axis(type='BACK'))", 'back view')
    menu('Add > Image > Reference  ·  ta_back.png',
         f"bpy.ops.object.empty_image_add(filepath={REF+'ta_back.png'!r}, relative_path=True, align='WORLD', location=(0.12,-1.2,0.97), rotation=(1.5708,0,3.1416))")
    q(ex="o=bpy.context.active_object; o.name='REF_back'; o.empty_display_size=2.202; o.empty_image_depth='BACK'; o.empty_image_side='FRONT'; o.use_empty_image_alpha=True; o.color[3]=0.5; o.show_empty_image_perspective=False; o.data.filepath=bpy.path.relpath(o.data.filepath)")
    note('same settings as the front image'); time.sleep(1.5)
    numpad('Numpad 1  ·  Front again', 1)
    ensure("abs(ov()['area'].spaces.active.region_3d.view_rotation.to_euler().z) < 1", "run('VIEW_3D', lambda: bpy.ops.view3d.view_axis(type='FRONT'))", 'front view')
def measure():
    hud(key='Measure tool'); click(29, 424); time.sleep(0.5)
    top, bot = w2s(0, 0, 1.93), w2s(0, 0, 0.02)
    hud(key='drag: ear tip to toe'); drag([top, ((top[0] + bot[0]) // 2, (top[1] + bot[1]) // 2), bot], 1400); time.sleep(2.5)
    note('owl height H ≈ 1.9 m · body width ≈ 0.5 H')
def measure_w():
    l, r = w2s(-0.47, 0, 0.75), w2s(0.47, 0, 0.75)
    hud(key='drag: body width'); drag([l, r], 1100); time.sleep(2)
def lock():
    hud(key='Select Box tool'); click(29, 168); time.sleep(0.3)
    hud(key='M > New Collection "References"'); note('menu command (scripted)'); SCRIPTED.append('move to collection')
    q(ex="""c=bpy.data.collections.new('References'); bpy.context.scene.collection.children.link(c)
for n in ('REF_front','REF_back'):
    o=bpy.data.objects[n]
    for u in o.users_collection: u.objects.unlink(o)
    c.objects.link(o)
c.hide_select=True""")
    note('References collection: not selectable, so it never gets in the way'); time.sleep(2)
def save():
    x, y = area_center('VIEW_3D'); move(x, y); real_key('Cmd S  ·  save', 's', 'cmd'); time.sleep(0.8)
    ensure("not bpy.data.is_dirty", "bpy.ops.wm.save_mainfile()", 'save')
def outro(): time.sleep(0.5)

CUES = [
 ("Welcome to part one of building Professor K W S in Blender. We start from an empty file, and by the end of this part we'll have the scene set up, with reference drawings to model against.", intro),
 ("Make a new file with File, New, General. This is Blender's default startup scene: a camera, a light and a cube.", new_file),
 ("We don't need the cube. Click it to select it, then press Delete.", del_cube),
 ("Our owl is a flat cartoon, so colour management matters. In the Render properties, set the View Transform to Standard. The default, Ag X, would wash out the bright orange and cream.", color_mgmt),
 ("In the Output properties, set the frame rate to thirty frames per second, and the resolution to nineteen twenty by ten eighty. The finished animations all run at thirty.", fps),
 ("Save the file now, with File, Save As. Put it in a project folder, with a folder called ref beside it for your images. Saving first lets Blender store image paths relative to the file.", save_as),
 ("Now the reference. Our owl began as one front drawing. To model in three D, you also need to know what it looks like from the side and the back. If you only have a front drawing, you can ask an image-generation A I for different angles of the same character. Give it the drawing, and ask for a turnaround sheet.", ai_views),
 ("Always check the new views against the original. A I can change proportions, colours, or the number of toes. Cut the views you need into separate images, like this back view.", ai_check),
 ("Switch back to the three D viewport, and press numpad one for the front view. No numpad? Use the backtick pie menu, or click the axis gizmo.", back_to_3d),
 ("Add the drawing with Add, Image, Reference. I place it a little behind the origin, sitting on the floor, so the owl's toes touch zero.", add_front),
 ("In the image's Object Data properties, set depth to Back, so it draws behind your model. Turn on opacity at fifty percent, and show it only in orthographic views, so it stays out of the way when you orbit.", ref_props),
 ("Go to the back view with control and numpad one, and add the back image the same way, rotated to face backwards. Then return to the front.", add_back),
 ("Before modelling, measure. Take the Measure tool and drag from the ear tip to the toe. That's our height, H, about one point nine metres. Everything else is a fraction of H.", measure),
 ("Measure the body too. The body is about half of H wide, and the head is just as wide. Write these numbers down; we'll check the model against them all the way through.", measure_w),
 ("Finally, put both images in their own collection called References, and make it unselectable, so you can't move them by accident.", lock),
 ("Save with command S, or control S on Windows.", save),
 ("That's the setup done. In part two we leave Blender for a moment, and cut the drawing into painted cards in GIMP.", outro),
]
CHAPTERS = {0: 'Part 1 · Setup & reference', 6: 'Part 1 · Reference images', 12: 'Part 1 · Measuring'}
if __name__ == '__main__': main(1, CUES, CHAPTERS)
