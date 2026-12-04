"""Episode 7: the close-up shot (camera push-in, logo fade) and render settings. Starts from owl_part5.blend."""
import ep6
from ep6 import *
SAVE7 = TF + 'owl_part7_close.blend'
SCR7 = json.load(open(D + '/ep7/scripts.json'))
ep6.SCR6.update(SCR7)
ep6.CHK.update({'clear.py': "bpy.context.scene.frame_end==270", 'owl.py': "bool(bpy.data.objects['OWL_root'].animation_data)",
                'camera.py': "bool(bpy.data.objects['Camera'].animation_data)", 'ending.py': "bool(bpy.data.materials['KWS_logo'].node_tree.animation_data)"})

def intro(): time.sleep(0.5)
def save_as():
    menu('File > Save As  ·  owl_part7_close.blend', f"bpy.ops.wm.save_as_mainfile(filepath={SAVE7!r})"); time.sleep(0.5)
    tab('Scripting'); ensure("bpy.context.window.workspace.name=='Scripting'", "bpy.context.window.workspace=bpy.data.workspaces['Scripting']", 'Scripting workspace')
    run6('clear.py', 'clear keys · 270 frames')
    q(ex="r=bpy.data.objects['OWL_root']; r.location=(0,0,0); r.rotation_euler=(0,0,0); r.scale=(1,1,1); [setattr(bpy.data.objects[n].rotation_euler,'y',0) for n in ('WSH_L','WSH_R')]; o=bpy.data.objects['OWL_mouthOpen']; o.hide_viewport=o.hide_render=True; [setattr(bpy.data.objects[n].scale,'z',0) for n in ('OWL_lid_L','OWL_lid_R')]")
def owl(): run6('owl.py', 'hops, wave, blink, lip sync')
def camera(): run6('camera.py', 'camera push-in')
def logo():
    tab('Layout'); ensure("bpy.context.window.workspace.name=='Layout'", "bpy.context.window.workspace=bpy.data.workspaces['Layout']", 'Layout workspace')
    x, y = vc(); move(x + 200, y); numpad('Numpad 1  ·  front view', 1)
    q(ex="bpy.context.scene.cursor.location=(0.016,-0.7,1.473)")
    menu('Images as Planes  ·  kws-mark.png  ·  height 1.026 m', f"bpy.ops.image.import_as_mesh_planes(files=[{{'name':'kws-mark.png'}}], directory={REFD!r}, relative=True, shader='SHADELESS', size_mode='ABSOLUTE', height=1.026, align_axis='-Y')")
    q(ex="o=bpy.context.object; o.name='KWS_logo'; bpy.ops.object.transform_apply(location=False, rotation=True, scale=False); o.location=(0.016,-0.7,1.473); bpy.context.scene.cursor.location=(0,0,0)")
    x, y = vc(); move(x, y); numpad('Numpad .  ·  frame it', '.'); time.sleep(1)
def logo_mat():
    tab('Shading'); ensure("bpy.context.window.workspace.name=='Shading'", "bpy.context.window.workspace=bpy.data.workspaces['Shading']", 'Shading workspace')
    for lbl in ('Image Texture  ·  Color → Emission', 'Add > Input > Value  ·  name it "fade"', 'Add > Converter > Math  ·  Multiply: image Alpha × fade',
                'Math → Mix Shader Factor  ·  Transparent + Emission', 'Material > Settings > Render Method: Blended'):
        hud(key=lbl); note('node added & linked (scripted)'); time.sleep(1.8)
    SCRIPTED.append('logo material')
    q(ex="""o=bpy.data.objects['KWS_logo']; m=o.active_material; m.name='KWS_logo'; nt=m.node_tree; img=next(x for x in nt.nodes if x.type=='TEX_IMAGE').image
nt.nodes.clear(); N=nt.nodes.new; t=N('ShaderNodeTexImage'); t.image=img; t.extension='CLIP'; t.location=(-700,100); v=N('ShaderNodeValue'); v.name=v.label='fade'; v.location=(-700,-200); v.outputs[0].default_value=0
mu=N('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.location=(-400,-50); e=N('ShaderNodeEmission'); e.location=(-400,150); tr=N('ShaderNodeBsdfTransparent'); tr.location=(-200,-150)
mx=N('ShaderNodeMixShader'); mx.location=(0,0); out=N('ShaderNodeOutputMaterial'); out.location=(200,0); L=nt.links.new
L(t.outputs['Color'],e.inputs['Color']); L(t.outputs['Alpha'],mu.inputs[0]); L(v.outputs[0],mu.inputs[1]); L(mu.outputs[0],mx.inputs[0]); L(tr.outputs[0],mx.inputs[1]); L(e.outputs[0],mx.inputs[2]); L(mx.outputs[0],out.inputs['Surface']); m.surface_render_method='BLENDED'""")
    for _ in range(2): q(ex="run('NODE_EDITOR', lambda: bpy.ops.node.view_all())"); time.sleep(0.5)
    time.sleep(2)
def ending():
    tab('Scripting'); ensure("bpy.context.window.workspace.name=='Scripting'", "bpy.context.window.workspace=bpy.data.workspaces['Scripting']", 'Scripting workspace')
    run6('ending.py', 'logo fade & owl off')
def play():
    tab('Layout'); ensure("bpy.context.window.workspace.name=='Layout'", "bpy.context.window.workspace=bpy.data.workspaces['Layout']", 'Layout workspace')
    q(ex="[o.select_set(False) for o in bpy.context.view_layer.objects]; bpy.context.scene.frame_set(140)")
    x, y = vc(); move(x + 200, y); numpad('Numpad 0  ·  camera view', 0)
    ensure("ov()['area'].spaces.active.region_3d.view_perspective=='CAMERA'", "ov()['area'].spaces.active.region_3d.view_perspective='CAMERA'", 'camera view')
    real_key('Space  ·  play from frame 140', 'space'); time.sleep(4.6); real_key('Space  ·  stop', 'space')
def logo_check():
    setv('Frame 230  ·  the logo alone (viewport hides use the render state)', "bpy.context.scene.frame_set(230)\nfor o in bpy.data.objects:\n    if o.name.startswith(('OWL_','WBB','WSH')): o.hide_viewport=o.hide_render")
    x, y = vc(); move(x + 200, y)
    real_key('Z > Rendered  ·  preview', 'z'); time.sleep(0.6); typ('8'); time.sleep(0.3)
    ensure("ov()['area'].spaces.active.shading.type=='RENDERED'", "ov()['area'].spaces.active.shading.type='RENDERED'", 'rendered preview')
    time.sleep(3); q(ex="ov()['area'].spaces.active.shading.type='MATERIAL'\nfor o in bpy.data.objects:\n    if o.name.startswith(('OWL_','WBB','WSH')) and o.name not in ('OWL_mouthOpen','OWL_pencil','OWL_pencilWood','OWL_pencilLead','OWL_pencilFerrule','OWL_pencilEraser','OWL_wingL','OWL_wingR','OWL_footL','OWL_footR','OWL_scarf','OWL_fringe'): o.hide_viewport=False")
    q(ex="bpy.context.scene.frame_set(120)")
def render_settings():
    q(ex="[setattr(a.spaces.active,'context','OUTPUT') for a in bpy.context.window.screen.areas if a.type=='PROPERTIES']")
    setv('Output: 1920 × 1080 · 100% · 30 fps · PNG, RGBA · //out/close_', "s=bpy.context.scene; r=s.render; r.resolution_x,r.resolution_y,r.resolution_percentage=1920,1080,100; r.fps=30; r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGBA'; r.filepath='//out/close_'")
    time.sleep(1); q(ex="[setattr(a.spaces.active,'context','RENDER') for a in bpy.context.window.screen.areas if a.type=='PROPERTIES']")
    setv('Render: EEVEE · Film > Transparent · Color Management: Standard', "s=bpy.context.scene; s.render.film_transparent=True; s.view_settings.view_transform='Standard'")
    time.sleep(1); q(ex="[setattr(a.spaces.active,'context','WORLD') for a in bpy.context.window.screen.areas if a.type=='PROPERTIES']")
    setv('World: Color 0.051 grey', "w=bpy.context.scene.world; w.use_nodes=True; b=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); b.inputs[0].default_value=(0.0509,0.0509,0.0509,1)")
    time.sleep(1.5)
    setv('Card materials: Image Texture > Extension: Clip  ·  no edge bleed', "for m in bpy.data.materials:\n    for n in (m.node_tree.nodes if m.use_nodes else []):\n        if n.type=='TEX_IMAGE': n.extension='CLIP'")
    time.sleep(1)
def f12():
    x, y = vc(); move(x + 200, y)
    real_key('F12  ·  render this frame', 'f12'); time.sleep(6)
    q(ex="[w for w in bpy.context.window_manager.windows]")
    real_key('Esc  ·  close the render', 'esc'); time.sleep(0.8)
def save():
    away(); real_key('Cmd S  ·  save', 's', 'cmd'); time.sleep(0.8)
    ensure("not bpy.data.is_dirty", "bpy.ops.wm.save_mainfile()", 'save')
def cli(): hud(key='blender -b owl_part7_close.blend -a'); note('render all frames from the command line'); time.sleep(4)
def outro(): time.sleep(0.5)

CUES = [
 ("Welcome to the last part: the close-up shot that ends the video, the logo, and the render. Start from the rigged owl of part five again, and save it as part seven close. In the Scripting workspace, clear the old keys and make the shot two hundred seventy frames long.", intro),
 ("", save_as),
 ("The owl talks to camera: small hops, a gentle wave, one blink and lip sync. Same technique as before, new values.", owl),
 ("The camera holds the wide shot until frame one sixty, then pushes in to a close-up of the face by frame two fifteen. It also turns straight on to the owl, so the close-up is centred.", camera),
 ("The logo is one more image card. Import the K W S mark in front of the owl's face.", logo),
 ("Its material is like the other cards, with one extra: a Value node called fade, multiplied with the image's alpha. With fade at zero, the logo is invisible; at one, it's fully there. Set the render method to Blended, so it can be partly transparent.", logo_mat),
 ("The ending script keys the fade from zero at frame two oh five to one at two twenty two. Then, at frame two twenty three, every owl part is switched off in the render, leaving only the logo.", ending),
 ("Play the push-in through the camera.", play),
 ("At frame two thirty, only the logo is left. Check it in the rendered preview.", logo_check),
 ("Now the render settings: nineteen twenty by ten eighty at thirty frames per second, PNG with alpha. EEVEE, because Shader to R G B only works there. A transparent film, so the owl can go over any background in the edit, the Standard view transform so the brand colours stay exact, and a dark grey world. Last, set every card's image texture to Clip, so the edge pixels don't wrap round and leave a thin line.", render_settings),
 ("Press F twelve to render the current frame and check it.", f12),
 ("Save with command S.", save),
 ("To render every frame, run Blender from the command line in the background, with dash b and dash a. The PNG frames keep their transparency, ready for your video editor.", cli),
 ("That's the whole owl: a simple three D body, painted cards on top, a rig of empties, and three shots. Thanks for watching, and have fun making your own.", outro),
]
CUES[0], CUES[1] = (CUES[0][0], intro), ("Save it under its new name, clear the keys, and set the length.", save_as)
CHAPTERS = {0: 'Part 7 · Close-up shot', 4: 'Part 7 · Logo', 9: 'Part 7 · Render'}
if __name__ == '__main__': main(7, CUES, CHAPTERS)
