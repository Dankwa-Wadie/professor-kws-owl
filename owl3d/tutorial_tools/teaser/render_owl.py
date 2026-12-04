"""Render the owl fly-in/wave (owl_part5.blend) with a transparent background into work/f/.
blender -b owl3d/tutorial_files/owl_part5.blend --python render_owl.py"""
import bpy, os
W = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'work', 'f') + '/'
s = bpy.context.scene; s.render.film_transparent = True; s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1920, 1080, 100
s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'; s.render.filepath = W
s.frame_start, s.frame_end = 1, 176; bpy.ops.render.render(animation=True)
