# Review renders of the flower style sample (never saves the .blend).
# blender -b modelle/blumen/Flowers_Master_v001.blend --python modelle/blumen_render.py -- [OUTDIR] [views] [wet_color] [wet_rough]
# views: comma list of front, ar, silhouette_front, silhouette_ar, flachlicht_ar, erde_trocken_nass, beet_3x3_ar, kopf_nah
import bpy, math, os, sys
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
HERE = os.path.dirname(os.path.dirname(bpy.data.filepath))
out = args[0] if args and args[0] else os.path.join(HERE, 'vorschau', 'blumen')
only = args[1].split(',') if len(args) > 1 and args[1] else None
WET_COLOR = float(args[2]) if len(args) > 2 else 0.50     # engine: base colour * factor
WET_ROUGH = float(args[3]) if len(args) > 3 else 0.75     # engine: roughness * factor (0.75 -> 0.56)
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene
flower = bpy.data.objects['FLW_Sunflower_Mesh']
soil = bpy.data.objects['SOIL_Cell']
lights = [bpy.data.objects[n] for n in ('Key', 'Fill', 'Rim')]
temp = []


def tmp_copy(ob, loc, mat=None):
    o = ob.copy()
    o.location = loc
    o.hide_render = False
    if mat:
        o.data = ob.data.copy()
        o.data.materials[0] = mat
    sc.collection.objects.link(o)
    temp.append(o)
    return o


def clear_temp():
    while temp:
        bpy.data.objects.remove(temp.pop(), do_unlink=True)


def wet_material():
    m = bpy.data.materials['MAT_Soil'].copy()
    m.name = 'preview_soil_wet'
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    tex = next(n for n in nt.nodes if n.type == 'TEX_IMAGE')
    mul = nt.nodes.new('ShaderNodeMix')
    mul.data_type, mul.blend_type = 'RGBA', 'MULTIPLY'
    mul.inputs['Factor'].default_value = 1
    mul.inputs[7].default_value = (WET_COLOR, WET_COLOR, WET_COLOR, 1)
    nt.links.new(tex.outputs['Color'], mul.inputs[6])
    nt.links.new(mul.outputs[2], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value *= WET_ROUGH
    return m


def camera(name, loc, target, lens):
    cam = bpy.data.objects.get(name)
    if cam is None:
        cam = bpy.data.objects.new(name, bpy.data.cameras.new(name))
        sc.collection.objects.link(cam)
        temp.append(cam)
        cam.data.clip_start = 0.01
    cam.data.lens = lens
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = cam


def ar_cam(dist, target, lens=26, deg=45):
    a = math.radians(deg)
    camera('review_ar', (target[0], target[1] - dist * math.cos(a), target[2] + dist * math.sin(a)), target, lens)


world = sc.world
bg_cam, bg_light = world.node_tree.nodes['BG_Camera'], world.node_tree.nodes['BG_Light']
base_world = (tuple(bg_cam.inputs['Color'].default_value), tuple(bg_light.inputs['Color'].default_value), bg_light.inputs['Strength'].default_value)


def render(name):
    sc.render.filepath = os.path.join(out, name + '.png')
    bpy.ops.render.render(write_still=True)
    print('RENDER', sc.render.filepath)


def want(n):
    return only is None or n in only


def reset():
    clear_temp()
    flower.hide_render = soil.hide_render = False
    for l in lights:
        l.hide_render = False
    bg_cam.inputs['Color'].default_value, bg_light.inputs['Color'].default_value, bg_light.inputs['Strength'].default_value = base_world
    bpy.context.view_layer.material_override = None
    sc.view_settings.view_transform = 'Standard'


reset()
if want('front'):
    sc.camera = bpy.data.objects['Front']
    render('front')
if want('ar'):
    sc.camera = bpy.data.objects['AR']
    render('ar')
if want('kopf_nah'):
    camera('review_head', (0.05, -0.33, 0.42), (0.002, -0.02, 0.21), 60)
    render('kopf_nah')

# silhouettes: flower only, black on white
if want('silhouette_front') or want('silhouette_ar'):
    blk = bpy.data.materials.new('preview_black')
    blk.use_nodes = True
    nt = blk.node_tree
    nt.nodes.clear()
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (0, 0, 0, 1)
    nt.links.new(em.outputs[0], nt.nodes.new('ShaderNodeOutputMaterial').inputs['Surface'])
    bpy.context.view_layer.material_override = blk
    soil.hide_render = True
    for l in lights:
        l.hide_render = True
    bg_cam.inputs['Color'].default_value = (1, 1, 1, 1)
    bg_light.inputs['Strength'].default_value = 0
    if want('silhouette_front'):
        sc.camera = bpy.data.objects['Front']
        render('silhouette_front')
    if want('silhouette_ar'):
        sc.camera = bpy.data.objects['AR']
        render('silhouette_ar')
    reset()

# flat diffuse light: no lamps, uniform grey sky (poor AR light estimate)
if want('flachlicht_ar'):
    for l in lights:
        l.hide_render = True
    bg_light.inputs['Color'].default_value = (.62, .62, .62, 1)
    bg_light.inputs['Strength'].default_value = 1.6
    sc.camera = bpy.data.objects['AR']
    render('flachlicht_ar')
    reset()

# soil dry (left) and wet (right)
if want('erde_trocken_nass'):
    flower.hide_render = soil.hide_render = True
    wet = wet_material()
    tmp_copy(soil, (-0.105, 0, 0))
    tmp_copy(soil, (0.105, 0, 0), wet)
    ar_cam(0.42, (0, 0.0, -0.012))
    render('erde_trocken_nass')
    reset()
    bpy.data.materials.remove(wet)

# 3 x 3 bed with the sunflower in the middle, AR view
if want('beet_3x3_ar'):
    soil.hide_render = True
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            tmp_copy(soil, (i * 0.2, j * 0.2, 0))
    ar_cam(0.85, (0, 0, 0.03))
    render('beet_3x3_ar')
    reset()
print('ENGINE', sc.render.engine, 'WET', WET_COLOR, WET_ROUGH)
