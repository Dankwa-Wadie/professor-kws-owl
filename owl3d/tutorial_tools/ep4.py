"""Episode 4: face layers (irises, lids, mouth), glasses arms, pencil. Starts from owl_part3.blend."""
import ep3
from ep3 import *
SAVE4 = TF + 'owl_part4.blend'
C4 = json.load(open(D + '/ep4/cards.json')); O4 = json.load(open(D + '/ep4_orig.json'))
for n, c in C4.items(): ep3.CP[n] = c
ep3.CARD.update({'iris_L': 'OWL_iris_L', 'iris_R': 'OWL_iris_R', 'mouth_open': 'OWL_mouthOpen'})
GA = [f'g_{i}' for i in range(4)]
PENCIL = [('OWL_pencil', 'OWL_yellow'), ('OWL_pencilWood', 'OWL_wood'), ('OWL_pencilLead', 'OWL_black'), ('OWL_pencilFerrule', 'OWL_grey'), ('OWL_pencilEraser', 'OWL_pink')]
COLS = {'OWL_yellow': ((0.922, 0.462, 0.027), 'CONSTANT'), 'OWL_wood': ((0.88, 0.644, 0.352), 'EASE'), 'OWL_pink': ((0.784, 0.254, 0.254), 'CONSTANT'),
        'OWL_black': ((0.01, 0.01, 0.01), 'EASE'), 'OWL_grey': ((0.323, 0.323, 0.323), 'CONSTANT')}

def lid_card(n, f):
    """Lid uses the same lid.png for both eyes; import, then name and place it."""
    ep3.CARD['lid'] = n; ep3.CP[n] = C4[n]; import_card('lid', f'Images as Planes  ·  lid.png  ·  height {C4[n]["h"]} m  ·  {n}')

def intro(): q(ex=PARTS); q(ex=TOON); time.sleep(0.5)
def save_as():
    menu('File > Save As  ·  owl_part4.blend', f"bpy.ops.wm.save_as_mainfile(filepath={SAVE4!r})"); time.sleep(0.5)
    x, y = vc(); move(x + 200, y); numpad('Numpad 1  ·  front view', 1)
    ensure("ov()['area'].spaces.active.region_3d.view_perspective=='ORTHO'", "run('VIEW_3D', lambda: bpy.ops.view3d.view_axis(type='FRONT'))", 'front view')
    q(ex="[o.select_set(o.name=='OWL_face2d') for o in bpy.context.view_layer.objects]; bpy.context.view_layer.objects.active=bpy.data.objects['OWL_face2d']")
    x, y = vc(); move(x, y); numpad('Numpad .  ·  frame the face', '.'); time.sleep(0.8)
def irises():
    import_card('iris_L'); time.sleep(0.6); import_card('iris_R', 'Images as Planes  ·  iris_R.png  ·  same steps'); time.sleep(1)
def mouth():
    import_card('mouth_open'); time.sleep(1.5)
    setv('Outliner: hide OWL_mouthOpen in viewport & render', "o=bpy.data.objects['OWL_mouthOpen']; o.hide_viewport=True; o.hide_render=True"); time.sleep(0.8)
def lids():
    lid_card('OWL_lid_L', 'lid'); time.sleep(0.4); lid_card('OWL_lid_R', 'lid'); time.sleep(1.5)
    setv('Scale Z 0  ·  lids rest open', "[setattr(bpy.data.objects[n].scale,'z',0) for n in ('OWL_lid_L','OWL_lid_R')]"); time.sleep(0.8)
def lid_demo():
    setv('N panel · Scale Z 0 → 1  ·  the lid closes from the top', "[setattr(bpy.data.objects[n].scale,'z',1) for n in ('OWL_lid_L','OWL_lid_R')]"); time.sleep(2.5)
    setv('Scale Z back to 0  ·  rest: open, invisible', "[setattr(bpy.data.objects[n].scale,'z',0) for n in ('OWL_lid_L','OWL_lid_R')]"); time.sleep(1.5)
def glasses():
    scripted_parts('Shift A > Mesh > Cylinder (12 sides)  ·  2 arms per side, from the rims back to the head', 'OWL_glassArms', GA, kind='cyl12', dt=0.6)
    setv('Ctrl J · Ctrl A · Scale X 0.91', f"joinall({GA!r}, 'OWL_glassArms', (0,0,0), (0.91,1,1))")
def glasses_mat():
    setv('Material: toon, black (Ease)', "o=bpy.data.objects['OWL_glassArms']; o.data.materials.clear(); o.data.materials.append(toon('OWL_black',(0.01,0.01,0.01),'EASE'))")
    q(ex="[o.select_set(False) for o in bpy.context.view_layer.objects]")
    x, y, w, h = area('VIEW_3D'); gx, gy = to_screen(x + w - 150, y + h - 190)
    hud(key='drag the axis gizmo  ·  orbit'); drag([(gx, gy), (gx + 60, gy + 10)], 1500); time.sleep(2)
    x, y = vc(); move(x + 200, y); numpad('Numpad 1  ·  front', 1)
def pencil():
    hud(key='Pencil: 6-sided cylinder, cone tip, lead, ferrule, eraser'); note('5 small meshes (scripted)'); SCRIPTED.append('pencil meshes')
    for n, m in PENCIL:
        d = O4[n]
        q(ex=f"me=bpy.data.meshes.new({n!r}); me.from_pydata({d['verts']!r},[],{d['faces']!r}); me.update(); o=bpy.data.objects.new({n!r},me); bpy.context.collection.objects.link(o); o.location=(0,-0.22,0)")
        time.sleep(0.6)
    setv('Toon materials: yellow, wood, black, grey, pink', "\n".join(
        f"o=bpy.data.objects[{n!r}]; o.data.materials.append(bpy.data.materials.get({m!r}) or toon({m!r},{COLS[m][0]!r},{COLS[m][1]!r}))" for n, m in PENCIL))
    time.sleep(2)
def pencil_hide():
    setv('Outliner: hide the 5 pencil meshes in viewport & render', "\n".join(f"o=bpy.data.objects[{n!r}]; o.hide_viewport=True; o.hide_render=True" for n, _ in PENCIL)); time.sleep(1)
def camera_look():
    x, y = vc(); move(x + 200, y); numpad('Numpad 0  ·  camera view', 0)
    ensure("ov()['area'].spaces.active.region_3d.view_perspective=='CAMERA'", "ov()['area'].spaces.active.region_3d.view_perspective='CAMERA'", 'camera view')
    time.sleep(3)
def save():
    away(); real_key('Cmd S  ·  save', 's', 'cmd'); time.sleep(0.8)
    ensure("not bpy.data.is_dirty", "bpy.ops.wm.save_mainfile()", 'save')
def outro(): time.sleep(0.5)

CUES = [
 ("Welcome to part four. Today we add the layers that bring the face to life: the irises, the eyelids and the open mouth, plus the arms of the glasses and the pencil. Open the file from part three.", intro),
 ("Save it as part four, go to the front view, and frame the face.", save_as),
 ("The irises are their own cards, so they can move later. Import iris L with Images as Planes, same as the other cards: the image colour into Emission, the alpha mixed with Transparent. Place it over the left eye, just in front of the face card, so it never flickers through. Then the right iris the same way.", irises),
 ("The open mouth is another card. Import it and place it over the beak. It stays hidden for now. In the animation part, we show it for each spoken word, which is our lip sync.", mouth),
 ("The eyelids use one painted lid image for both eyes. Import it twice, and put each lid's origin on its top edge, so it closes from the top down.", lids),
 ("A lid rests at Z scale zero, so it's invisible. Scale Z to one and it covers the eye. That's a blink. Leave it at zero, not zero point zero one, or a thin line stays visible when the eye is open.", lid_demo),
 ("The painted face already has the glasses rims. For depth when the owl turns, add the arms in three D: thin twelve-sided cylinders running from the rims back to the head, two on each side. Join them and narrow them slightly on X.", glasses),
 ("Give them the toon material in near-black. Orbit, and you'll see them reach back to the head.", glasses_mat),
 ("The pencil is five tiny meshes: a six-sided cylinder for the body, a cone for the sharpened wood, the lead, the metal ferrule and the pink eraser. Each gets a flat toon colour.", pencil),
 ("In this shot, the painted wing card already shows the pencil, so the three D pencil stays hidden in the viewport and the render, just like in the original file.", pencil_hide),
 ("Look through the camera with numpad zero. The face now has separate irises, lids and a mouth, ready to animate.", camera_look),
 ("Save with command S.", save),
 ("In the next part, we build the rig of empties and animate the wave, the blinks and the lip sync.", outro),
]
CHAPTERS = {0: 'Part 4 · Face layers', 6: 'Part 4 · Glasses & pencil'}
if __name__ == '__main__': main(4, CUES, CHAPTERS)
