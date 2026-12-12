# Bakes the wood into one texture and exports the chest for the game.
# blender -b truhe.blend --python truhe_export.py   (never saves the .blend: joins and bakes are destructive)
# Output: assets/truhe/truhe.glb and assets/truhe/holz.png (converted to WebP afterwards)
import bpy, math, os

HERE = os.path.dirname(bpy.data.filepath)
OUT = os.path.normpath(os.path.join(HERE, '..', 'assets', 'truhe'))
os.makedirs(OUT, exist_ok=True)
SIZE = 2048
sc = bpy.context.scene
vl = bpy.context.view_layer
pivot = bpy.data.objects['DeckelDrehpunkt']
pivot.rotation_euler = (0, 0, 0)
meshes = [o for o in bpy.data.collections['Truhe'].all_objects if o.type == 'MESH']


def select(objs, active=None):
    for o in vl.objects:
        o.select_set(False)
    for o in objs:
        o.select_set(True)
    vl.objects.active = active or objs[0]


# 1. modifiers applied, every mesh its own data
for o in meshes:
    if o.data.users > 1:
        o.data = o.data.copy()
select(meshes)
bpy.ops.object.convert(target='MESH')

# 2. one shared UV layout for all wooden parts
mat_of = lambda o: o.data.materials[0].name if o.data.materials else ''
wood = [o for o in meshes if mat_of(o) in ('Holz', 'Holz_innen')]
for o in wood:
    while o.data.uv_layers:
        o.data.uv_layers.remove(o.data.uv_layers[0])
    o.data.uv_layers.new(name='UVMap')
select(wood)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.004, scale_to_bounds=False)
bpy.ops.uv.pack_islands(margin=.004, rotate=True)
bpy.ops.object.mode_set(mode='OBJECT')

# 3. bake the procedural wood (colour with contact shadows) into one image
img = bpy.data.images.new('Holz_bake', SIZE, SIZE, alpha=False)
for name in ('Holz', 'Holz_innen'):
    nt = bpy.data.materials[name].node_tree
    node = nt.nodes.new('ShaderNodeTexImage')
    node.image = img
    nt.nodes.active = node
sc.render.engine = 'CYCLES'
sc.cycles.samples = 24
sc.cycles.device = 'CPU'
select(wood)
bpy.ops.object.bake(type='DIFFUSE', pass_filter={'COLOR'}, margin=8, use_clear=True)
img.filepath_raw = os.path.join(OUT, 'holz.png')
img.file_format = 'PNG'
img.save()

# 4. plain materials: the game sets its own (by name), so nothing is embedded
for m in bpy.data.materials:
    if not m.use_nodes:
        continue
    nt = m.node_tree
    b = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    col = tuple(b.inputs['Base Color'].default_value) if b else (1, 1, 1, 1)
    for n in list(nt.nodes):
        if n.type not in ('BSDF_PRINCIPLED', 'OUTPUT_MATERIAL'):
            nt.nodes.remove(n)
    if b:
        b.inputs['Base Color'].default_value = col

# 5. fewer draw calls: join by material, separately for body and lid
keep = {'Wuerfel_0', 'Wuerfel_1', 'Wuerfel_2', 'Logoschild'}
frame = [bpy.data.objects[n] for n in ('Logoschild_Rahmen', 'Niete_logo-1', 'Niete_logo+1')]
select(frame, frame[0])
bpy.ops.object.join()
frame[0].name = 'Logo_Rahmen'
keep.add('Logo_Rahmen')
groups = {}
for o in [o for o in bpy.data.collections['Truhe'].all_objects if o.type == 'MESH' and o.name not in keep]:
    lidpart = o.parent == pivot
    groups.setdefault(('Deckel' if lidpart else 'Korpus', mat_of(o)), []).append(o)
for (part, mat), objs in groups.items():
    select(objs, objs[0])
    if len(objs) > 1:
        bpy.ops.object.join()
    objs[0].name = f'{part}_{mat}'

# 6. export
final = [o for o in bpy.data.collections['Truhe'].all_objects if o.type in ('MESH', 'EMPTY')]
select(final, pivot)
kw = dict(filepath=os.path.join(OUT, 'truhe.glb'), export_format='GLB', use_selection=True, export_apply=True,
          export_yup=True, export_texcoords=True, export_normals=True, export_materials='EXPORT',
          export_animations=False, export_cameras=False, export_lights=False)
try:
    bpy.ops.export_scene.gltf(export_image_format='NONE', **kw)
except TypeError:
    bpy.ops.export_scene.gltf(**kw)
tris = 0
dg = bpy.context.evaluated_depsgraph_get()
for o in final:
    if o.type == 'MESH':
        me = o.evaluated_get(dg).to_mesh()
        me.calc_loop_triangles()
        tris += len(me.loop_triangles)
        o.evaluated_get(dg).to_mesh_clear()
print('EXPORT', {'objects': [o.name for o in final], 'tris': tris})
