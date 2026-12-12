# Renders a short lid-opening animation as PNG frames for review.
# blender -b truhe.blend --python truhe_render.py -- OUT size samples none ; then this file
import bpy, math, sys
from mathutils import Vector
out = sys.argv[sys.argv.index('--') + 1]
sc = bpy.context.scene
pivot = bpy.data.objects['DeckelDrehpunkt']
cam = bpy.data.objects['review_cam']
cam.location = (.42, -.9, .62)
cam.rotation_euler = (Vector((0, 0, .14)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
glow = bpy.data.lights.new('glow', 'POINT'); glow.color = (1, .78, .35); glow.shadow_soft_size = .05
g = bpy.data.objects.new('glow', glow); sc.collection.objects.link(g); g.location = (0, 0, .24)


def ease_out_back(t, s=1.25):
    t -= 1
    return t * t * ((s + 1) * t + s) + 1


N = 28
for f in range(N):
    t = min(1, max(0, (f - 3) / 18))
    pivot.rotation_euler = (math.radians(-105 * ease_out_back(t)), 0, 0)
    glow.energy = 18 * min(1, t * 1.4)
    sc.render.filepath = f'{out}/anim_{f:02d}.png'
    bpy.ops.render.render(write_still=True)
