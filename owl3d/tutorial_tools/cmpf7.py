import bpy, sys
out = sys.argv[-1]; s = bpy.context.scene
s.render.resolution_x, s.render.resolution_y = 480, 270
for f in (1, 140, 190, 215, 222, 230):
    s.frame_set(f); s.render.filepath = f'{out}_{f:03d}.png'; bpy.ops.render.render(write_still=True)
