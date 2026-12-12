# Renders review images of the chest. Usage:
# blender -b truhe.blend --python truhe_render.py -- OUTDIR [size] [samples]
import bpy, math, sys
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
out = args[0] if args else '//renders'
size = int(args[1]) if len(args) > 1 else 900
samples = int(args[2]) if len(args) > 2 else 48
sc = bpy.context.scene

for o in [o for o in bpy.data.objects if o.get('review')]:
    bpy.data.objects.remove(o, do_unlink=True)


def tag(o):
    o['review'] = True
    sc.collection.objects.link(o)
    return o


# floor
me = bpy.data.meshes.new('review_floor')
me.from_pydata([(-3, -3, 0), (3, -3, 0), (3, 3, 0), (-3, 3, 0)], [], [(0, 1, 2, 3)])
fl = tag(bpy.data.objects.new('review_floor', me))
fm = bpy.data.materials.get('review_boden') or bpy.data.materials.new('review_boden')
fm.use_nodes = True
fm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.27, .26, .25, 1)
fm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .75
fl.data.materials.append(fm)

# lights
def area(name, loc, power, size, color=(1, 1, 1)):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = power; l.size = size; l.color = color
    o = tag(bpy.data.objects.new(name, l)); o.location = loc
    o.rotation_euler = (Vector((0, 0, .12)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o

area('key', (1.1, -1.3, 1.5), 150, 1.0, (1, .96, .9))
area('fill', (-1.4, -.7, .8), 45, 1.5, (.9, .95, 1))
area('rim', (-.3, 1.5, 1.2), 90, 1.0)

world = bpy.data.worlds.get('review') or bpy.data.worlds.new('review')
world.use_nodes = True
world.node_tree.nodes['Background'].inputs['Color'].default_value = (.55, .57, .6, 1)
world.node_tree.nodes['Background'].inputs['Strength'].default_value = .35
sc.world = world

cam_data = bpy.data.cameras.new('review_cam'); cam_data.lens = 55
cam = tag(bpy.data.objects.new('review_cam', cam_data)); sc.camera = cam

engine = None
for e in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT', 'CYCLES'):
    try:
        sc.render.engine = e; engine = e; break
    except TypeError:
        pass
if engine == 'CYCLES':
    sc.cycles.samples = samples; sc.cycles.use_denoising = True
else:
    try:
        sc.eevee.taa_render_samples = samples
        sc.eevee.use_shadows = True
        sc.eevee.use_raytracing = True
    except AttributeError:
        pass
sc.render.resolution_x = sc.render.resolution_y = size
sc.render.film_transparent = False
sc.view_settings.view_transform = 'AgX'

pivot = bpy.data.objects['DeckelDrehpunkt']
VIEWS = [
    ('vorn_oben', 0.0, -1.05, .62, .11, 0),
    ('dreiviertel', .78, -.82, .5, .11, 0),
    ('seite', 1.05, -.05, .32, .11, 0),
    ('hinten', -.6, .95, .45, .12, 0),
    ('tief', .45, -.95, .1, .13, 0),
    ('offen_vorn', .25, -.95, .75, .14, -105),
    ('offen_innen', .05, -.55, .72, .12, -105),
    ('schloss_nah', .12, -.48, .2, .11, 0),
]
only = args[3].split(',') if len(args) > 3 else None
for name, x, y, z, tz, lid in VIEWS:
    if only and name not in only:
        continue
    pivot.rotation_euler = (math.radians(lid), 0, 0)
    cam.location = (x, y, z)
    cam.rotation_euler = (Vector((0, 0, tz)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = f'{out}/{name}.png'
    bpy.ops.render.render(write_still=True)
pivot.rotation_euler = (0, 0, 0)
print('ENGINE', engine)
