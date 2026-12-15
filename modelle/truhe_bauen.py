# Builds the treasure chest for the template "Die Schatztruhe".
# Run inside Blender (background is fine). Units: metres, Blender Z up, front faces -Y.
# Sizes match the game (schatztruhe.html): W .44, D .30, body height .22, lid hinge at the back top edge.
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, Euler

random.seed(7)
W, D, H, T = .44, .30, .22, .02
A, B = D / 2, .108          # lid ellipse half axes (depth, height)
LID_T = .016                # stave thickness
PLATE_Z = H - .10           # lock plate centre

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
for c in list(bpy.data.collections):
    bpy.data.collections.remove(c)
for blk in (bpy.data.meshes, bpy.data.materials, bpy.data.node_groups, bpy.data.lights, bpy.data.cameras):
    for d in list(blk):
        blk.remove(d)

root = bpy.data.collections.new('Truhe')
bpy.context.scene.collection.children.link(root)


# ---------- materials ----------
def principled(name, color, metal=0.0, rough=0.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Metallic'].default_value = metal
    b.inputs['Roughness'].default_value = rough
    return m, b


def hexrgb(h):
    h = h.lstrip('#')
    return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))


def add_noise_rough(m, b, lo, hi, scale=40.0, bump=0.0):
    nt = m.node_tree
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = scale
    nz.inputs['Detail'].default_value = 6
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.inputs['To Min'].default_value = lo
    mr.inputs['To Max'].default_value = hi
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    nt.links.new(nz.outputs['Fac'], mr.inputs['Value'])
    nt.links.new(mr.outputs['Result'], b.inputs['Roughness'])
    if bump:
        bp = nt.nodes.new('ShaderNodeBump')
        bp.inputs['Strength'].default_value = bump
        bp.inputs['Distance'].default_value = .0005
        nt.links.new(nz.outputs['Fac'], bp.inputs['Height'])
        nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])


def wood_material(name, dark, mid, light):
    m, b = principled(name, hexrgb(mid), 0, .62)
    nt = m.node_tree
    n = nt.nodes
    tc = n.new('ShaderNodeTexCoord')
    oi = n.new('ShaderNodeObjectInfo')
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.6, 15, 15)       # grain runs along local X
    off = n.new('ShaderNodeVectorMath'); off.operation = 'ADD'
    rs = n.new('ShaderNodeVectorMath'); rs.operation = 'SCALE'
    rs.inputs['Scale'].default_value = 17.0
    nt.links.new(oi.outputs['Random'], rs.inputs[0])
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    nt.links.new(mp.outputs['Vector'], off.inputs[0])
    nt.links.new(rs.outputs['Vector'], off.inputs[1])
    nz = n.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 1.5
    nz.inputs['Detail'].default_value = 9
    nz.inputs['Roughness'].default_value = .62
    nz.inputs['Distortion'].default_value = .35
    nt.links.new(off.outputs['Vector'], nz.inputs['Vector'])
    wv = n.new('ShaderNodeTexWave')          # fine growth lines
    wv.wave_type = 'BANDS'; wv.bands_direction = 'Z'
    wv.inputs['Scale'].default_value = 2.6
    wv.inputs['Distortion'].default_value = 9
    wv.inputs['Detail'].default_value = 4
    nt.links.new(off.outputs['Vector'], wv.inputs['Vector'])
    mix = n.new('ShaderNodeMix'); mix.data_type = 'FLOAT'
    mix.inputs['Factor'].default_value = .14
    nt.links.new(nz.outputs['Fac'], mix.inputs['A'])
    nt.links.new(wv.outputs['Fac'], mix.inputs['B'])
    cr = n.new('ShaderNodeValToRGB')
    e = cr.color_ramp.elements
    e[0].position, e[0].color = .22, (*hexrgb(dark), 1)
    e[1].position, e[1].color = .82, (*hexrgb(light), 1)
    mid_el = e.new(.5); mid_el.color = (*hexrgb(mid), 1)
    nt.links.new(mix.outputs['Result'], cr.inputs['Fac'])
    # per-plank tint so neighbouring boards differ a little
    tint = n.new('ShaderNodeMapRange')
    tint.inputs['To Min'].default_value = .62
    tint.inputs['To Max'].default_value = 1.2
    nt.links.new(oi.outputs['Random'], tint.inputs['Value'])
    mul = n.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'
    mul.inputs['Factor'].default_value = 1
    nt.links.new(cr.outputs['Color'], mul.inputs[6])
    comb = n.new('ShaderNodeCombineColor')
    for i in range(3):
        nt.links.new(tint.outputs['Result'], comb.inputs[i])
    nt.links.new(comb.outputs['Color'], mul.inputs[7])
    ao = n.new('ShaderNodeAmbientOcclusion'); ao.only_local = True
    ao.inputs['Distance'].default_value = .012
    aom = n.new('ShaderNodeMix'); aom.data_type = 'RGBA'; aom.blend_type = 'MULTIPLY'
    aom.inputs['Factor'].default_value = .85
    # irregular wood: broad darker streaks along the grain and a few knots
    st = n.new('ShaderNodeTexNoise'); st.inputs['Scale'].default_value = .12; st.inputs['Detail'].default_value = 2
    nt.links.new(off.outputs['Vector'], st.inputs['Vector'])
    stv = n.new('ShaderNodeMapRange')
    stv.inputs['From Min'].default_value, stv.inputs['From Max'].default_value = .3, .7
    stv.inputs['To Min'].default_value, stv.inputs['To Max'].default_value = .68, 1.1
    nt.links.new(st.outputs['Fac'], stv.inputs['Value'])
    km_map = n.new('ShaderNodeMapping'); km_map.inputs['Scale'].default_value = (5, 12, 12)
    km_off = n.new('ShaderNodeVectorMath'); km_off.operation = 'ADD'
    nt.links.new(tc.outputs['Object'], km_map.inputs['Vector'])
    nt.links.new(km_map.outputs['Vector'], km_off.inputs[0]); nt.links.new(rs.outputs['Vector'], km_off.inputs[1])
    vo = n.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 1.0
    nt.links.new(km_off.outputs['Vector'], vo.inputs['Vector'])
    kd = n.new('ShaderNodeMapRange'); kd.interpolation_type = 'SMOOTHSTEP'
    kd.inputs['From Min'].default_value, kd.inputs['From Max'].default_value = .02, .13
    kd.inputs['To Min'].default_value, kd.inputs['To Max'].default_value = 1, 0
    nt.links.new(vo.outputs['Distance'], kd.inputs['Value'])
    sep = n.new('ShaderNodeSeparateColor'); nt.links.new(vo.outputs['Color'], sep.inputs[0])
    gt = n.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = .72
    nt.links.new(sep.outputs[0], gt.inputs[0])
    km = n.new('ShaderNodeMath'); km.operation = 'MULTIPLY'
    nt.links.new(kd.outputs['Result'], km.inputs[0]); nt.links.new(gt.outputs[0], km.inputs[1])
    kf = n.new('ShaderNodeMath'); kf.operation = 'MULTIPLY_ADD'; kf.inputs[1].default_value = -.6; kf.inputs[2].default_value = 1
    nt.links.new(km.outputs[0], kf.inputs[0])
    tot = n.new('ShaderNodeMath'); tot.operation = 'MULTIPLY'
    nt.links.new(stv.outputs['Result'], tot.inputs[0]); nt.links.new(kf.outputs[0], tot.inputs[1])
    c2 = n.new('ShaderNodeCombineColor')
    for i in range(3):
        nt.links.new(tot.outputs[0], c2.inputs[i])
    mul2 = n.new('ShaderNodeMix'); mul2.data_type = 'RGBA'; mul2.blend_type = 'MULTIPLY'
    mul2.inputs['Factor'].default_value = 1
    nt.links.new(mul.outputs[2], mul2.inputs[6]); nt.links.new(c2.outputs['Color'], mul2.inputs[7])
    nt.links.new(mul2.outputs[2], aom.inputs[6])
    nt.links.new(ao.outputs['AO'], aom.inputs[7])
    nt.links.new(aom.outputs[2], b.inputs['Base Color'])
    rr = n.new('ShaderNodeMapRange')
    rr.inputs['To Min'].default_value = .5
    rr.inputs['To Max'].default_value = .78
    nt.links.new(mix.outputs['Result'], rr.inputs['Value'])
    nt.links.new(rr.outputs['Result'], b.inputs['Roughness'])
    bp = n.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = .22
    bp.inputs['Distance'].default_value = .0008
    nt.links.new(mix.outputs['Result'], bp.inputs['Height'])
    nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


M_WOOD = wood_material('Holz', '#3a2414', '#5e3a22', '#8b5d36')
M_WOOD_IN = wood_material('Holz_innen', '#1e1008', '#3a2213', '#523320')
M_IRON, b = principled('Eisen', hexrgb('#34302c'), .85, .45); add_noise_rough(M_IRON, b, .32, .62, 60, .25)
M_BRASS, b = principled('Messing', hexrgb('#c0913f'), 1, .26); add_noise_rough(M_BRASS, b, .18, .42, 80, .08)
M_BRONZE, b = principled('Bronze', hexrgb('#5a4126'), .9, .32)
M_GOLD, b = principled('Gold', hexrgb('#efc25a'), 1, .2); add_noise_rough(M_GOLD, b, .16, .32, 120)
M_VELVET, b = principled('Samt', hexrgb('#3a0710'), 0, .88)
b.inputs['Sheen Weight'].default_value = .55
b.inputs['Sheen Tint'].default_value = (*hexrgb('#a83046'), 1)
b.inputs['Sheen Roughness'].default_value = .45
M_PEARL, b = principled('Perle', hexrgb('#f1eadc'), 0, .18)
b.inputs['Coat Weight'].default_value = 1
M_LOGO, b = principled('Logo', hexrgb('#f2efe6'), 0, .55)
M_FLOOR, b = principled('Boden', hexrgb('#8d8a85'), 0, .75)


def gem_material(name, h):
    m, b = principled(name, hexrgb(h), 0, .03)
    b.inputs['Transmission Weight'].default_value = .85
    b.inputs['IOR'].default_value = 1.76
    b.inputs['Emission Color'].default_value = (*hexrgb(h), 1)
    b.inputs['Emission Strength'].default_value = .15
    return m


M_RUBY, M_SAPPHIRE, M_EMERALD = gem_material('Rubin', '#d0103a'), gem_material('Saphir', '#1f4fd0'), gem_material('Smaragd', '#139a5a')


# ---------- helpers ----------
def new_obj(name, bm, mat, coll, smooth=True):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    if isinstance(mat, (list, tuple)):
        for mm in mat: me.materials.append(mm)
    elif mat:
        me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = smooth
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob


def bevel(ob, width=.002, seg=2, angle=40):
    m = ob.modifiers.new('Bevel', 'BEVEL')
    m.width = width; m.segments = seg
    m.limit_method = 'ANGLE'; m.angle_limit = math.radians(angle)
    m.harden_normals = True
    return m


def box(name, size, loc, mat, coll, rot=(0, 0, 0), bev=.002, seg=2):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    ob = new_obj(name, bm, mat, coll)
    ob.location = loc; ob.rotation_euler = rot
    if bev: bevel(ob, bev, seg)
    return ob


def rivet(name, loc, normal, coll, r=.0042, mat=None):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=4, radius=r)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -1e-5], context='VERTS')
    bmesh.ops.scale(bm, vec=(1, 1, .55), verts=bm.verts)
    ob = new_obj(name, bm, mat or M_IRON, coll)
    ob.location = loc
    ob.rotation_euler = Vector((0, 0, 1)).rotation_difference(Vector(normal)).to_euler()
    return ob


def coll_new(name, parent=root):
    c = bpy.data.collections.new(name)
    parent.children.link(c)
    return c


C_BODY, C_METAL, C_LID, C_LOCK, C_INNER = (coll_new(n) for n in ('Korpus', 'Beschlaege', 'Deckel', 'Schloss', 'Schatz'))

# ---------- body: boards with gaps ----------
rows = 3
gap = .0028
row_h = H / rows
for side, y in (('vorn', -D / 2 + T / 2), ('hinten', D / 2 - T / 2)):
    for r in range(rows):
        z = r * row_h + row_h / 2
        ob = box(f'Brett_{side}_{r}', (W, T, row_h - gap), (0, y + random.uniform(-.0006, .0006), z), M_WOOD, C_BODY,
                 rot=(math.radians(random.uniform(-.35, .35)), 0, 0), bev=.0022)
for sx in (-1, 1):
    for r in range(rows):
        z = r * row_h + row_h / 2
        box(f'Brett_seite{sx:+d}_{r}', (D - 2 * T, T, row_h - gap), (sx * (W / 2 - T / 2) + random.uniform(-.0005, .0005), 0, z), M_WOOD, C_BODY,
            rot=(math.radians(random.uniform(-.35, .35)), 0, math.radians(90)), bev=.0022)
for i in range(3):   # floor boards
    w = (D - 2 * T) / 3
    box(f'Boden_{i}', (W - 2 * T, w - .002, T), (0, -D / 2 + T + w / 2 + i * w, T / 2), M_WOOD_IN, C_BODY, bev=.0015)

# velvet lining inside the body
lin = .003
box('Futter_vorn', (W - 2 * T, lin, H - T - .012), (0, -D / 2 + T + lin / 2, T + (H - T - .012) / 2), M_VELVET, C_INNER, bev=.001, seg=1)
box('Futter_hinten', (W - 2 * T, lin, H - T - .012), (0, D / 2 - T - lin / 2, T + (H - T - .012) / 2), M_VELVET, C_INNER, bev=.001, seg=1)
for sx in (-1, 1):
    box(f'Futter_seite{sx:+d}', (lin, D - 2 * T - 2 * lin, H - T - .012), (sx * (W / 2 - T - lin / 2), 0, T + (H - T - .012) / 2), M_VELVET, C_INNER, bev=.001, seg=1)
box('Futter_boden', (W - 2 * T, D - 2 * T, lin), (0, 0, T + lin / 2), M_VELVET, C_INNER, bev=.001, seg=1)

# ---------- iron: bands, corner guards, rivets ----------
BAND_T, BAND_H = .0035, .026
band_z = (.036, H - .024)
o = BAND_T / 2
for zi, z in enumerate(band_z):
    box(f'Band_vorn_{zi}', (W + 2 * BAND_T, BAND_T, BAND_H), (0, -D / 2 - o, z), M_IRON, C_METAL, bev=.0012)
    box(f'Band_hinten_{zi}', (W + 2 * BAND_T, BAND_T, BAND_H), (0, D / 2 + o, z), M_IRON, C_METAL, bev=.0012)
    for sx in (-1, 1):
        box(f'Band_seite{sx:+d}_{zi}', (BAND_T, D, BAND_H), (sx * (W / 2 + o), 0, z), M_IRON, C_METAL, bev=.0012)
    # rivets along the bands
    for x in [i * .046 for i in range(-4, 5)]:
        if zi == 1 and abs(x) < .04:
            continue
        rivet(f'Niete_v{zi}_{x:+.3f}', (x, -D / 2 - BAND_T, z), (0, -1, 0), C_METAL)
        rivet(f'Niete_h{zi}_{x:+.3f}', (x, D / 2 + BAND_T, z), (0, 1, 0), C_METAL)
    for sx in (-1, 1):
        for y in (-.06, 0, .06):
            rivet(f'Niete_s{sx:+d}{zi}_{y:+.2f}', (sx * (W / 2 + BAND_T), y, z), (sx, 0, 0), C_METAL)

G_W, G_T = .046, .0035
go = BAND_T + G_T / 2
for sx in (-1, 1):
    for sy in (-1, 1):
        # one leg on the front/back face, one on the side face, slightly proud of the bands
        box(f'Ecke_{sx:+d}{sy:+d}_a', (G_W, G_T, H + .004), (sx * (W / 2 + BAND_T - G_W / 2), sy * (D / 2 + go), H / 2), M_IRON, C_METAL, bev=.0014)
        box(f'Ecke_{sx:+d}{sy:+d}_b', (G_T, G_W, H + .004), (sx * (W / 2 + go), sy * (D / 2 + BAND_T - G_W / 2), H / 2), M_IRON, C_METAL, bev=.0014)
        for z in (.014, H / 2, H - .006):
            rivet(f'Niete_e{sx:+d}{sy:+d}a{z:.3f}', (sx * (W / 2 + BAND_T - G_W / 2 + .004 * sx), sy * (D / 2 + go + G_T / 2), z), (0, sy, 0), C_METAL, r=.0036)
            rivet(f'Niete_e{sx:+d}{sy:+d}b{z:.3f}', (sx * (W / 2 + go + G_T / 2), sy * (D / 2 + BAND_T - G_W / 2 + .004 * sy), z), (sx, 0, 0), C_METAL, r=.0036)

# ---------- lock plate, axle, dials ----------
py = -D / 2 - .003
box('Schlossplatte', (.2, .006, .11), (0, py, PLATE_Z), M_BRASS, C_LOCK, bev=.0025, seg=3)
box('Schlossplatte_Rand', (.184, .003, .094), (0, py - .004, PLATE_Z), M_BRASS, C_LOCK, bev=.0012)
box('Schlossplatte_Feld', (.172, .002, .082), (0, py - .0052, PLATE_Z), M_BRONZE, C_LOCK, bev=.0006, seg=1)
for sx in (-1, 1):
    for sz in (-1, 1):
        rivet(f'Niete_schloss{sx:+d}{sz:+d}', (sx * .089, py - .003, PLATE_Z + sz * .046), (0, -1, 0), C_LOCK, r=.0042, mat=M_BRASS)
DIAL_Y = -D / 2 - .032
DIAL_Z = PLATE_Z - .008
# axle with two brackets that hold the three dials
bm = bmesh.new()
bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=.0032, radius2=.0032, depth=.19,
                      matrix=Matrix.Translation((0, DIAL_Y, DIAL_Z)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
new_obj('Achse', bm, M_BRASS, C_LOCK)
for sx in (-1, 1):
    box(f'Achshalter{sx:+d}', (.012, .03, .016), (sx * .092, (DIAL_Y + py) / 2, DIAL_Z), M_BRASS, C_LOCK, bev=.002, seg=2)
for r in range(3):
    ob = box(f'Wuerfel_{r}', (.046, .044, .044), ((r - 1) * .058, DIAL_Y, DIAL_Z), M_BRONZE, C_LOCK, bev=.0065, seg=3)
    for k in range(r + 1):   # 1, 2, 3 dots above each dial
        rivet(f'Punkt_{r}_{k}', ((r - 1) * .058 + (k - r / 2) * .011, py - .0055, PLATE_Z + .032), (0, -1, 0), C_LOCK, r=.0036, mat=M_IRON)
        bpy.data.objects[f'Punkt_{r}_{k}'].location.y = py - .0062

# ---------- lid ----------
pivot = bpy.data.objects.new('DeckelDrehpunkt', None)
pivot.empty_display_type = 'ARROWS'; pivot.empty_display_size = .05
C_LID.objects.link(pivot)
pivot.location = (0, D / 2, H)
inv = Matrix.Translation(pivot.location).inverted()


def to_lid(ob):
    ob.parent = pivot
    ob.matrix_parent_inverse = inv
    return ob


def ell(th, a=A, b=B):
    return Vector((-a * math.cos(th), H + b * math.sin(th)))


N_ST = 7
CAP_X = W / 2 - T / 2
stave_len = W - 2 * T - .001
for i in range(N_ST):
    p0, p1 = ell(math.pi * i / N_ST), ell(math.pi * (i + 1) / N_ST)
    d = p1 - p0
    ch = d.length
    n = Vector((-d.y, d.x)) / ch
    c = (p0 + p1) / 2 - n * (LID_T / 2)
    ang = math.atan2(d.y, d.x)
    ob = box(f'Daube_{i}', (stave_len, ch - .0028, LID_T), (random.uniform(-.0004, .0004), c.x, c.y), M_WOOD, C_LID,
             rot=(ang, 0, 0), bev=.002)
    to_lid(ob)

# end caps: half-ellipse boards
for sx in (-1, 1):
    bm = bmesh.new()
    segs = 28
    pts = [ell(math.pi * k / segs) for k in range(segs + 1)]
    v0 = [bm.verts.new((p.x, T / 2, p.y)) for p in pts]
    v1 = [bm.verts.new((p.x, -T / 2, p.y)) for p in pts]
    bm.faces.new(v0[::-1]); bm.faces.new(v1)
    for k in range(segs):
        bm.faces.new((v0[k], v0[k + 1], v1[k + 1], v1[k]))
    bm.faces.new((v0[-1], v0[0], v1[0], v1[-1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = new_obj(f'Stirn{sx:+d}', bm, M_WOOD, C_LID)
    ob.location = (sx * CAP_X, 0, 0)
    ob.rotation_euler = (0, 0, math.pi / 2)
    bevel(ob, .0022, 2, 30)
    to_lid(ob)


def arc_band(name, x0, x1, a_in, b_in, a_out, b_out, mat, coll, th0=0, th1=math.pi, segs=40):
    bm = bmesh.new()
    rings = []
    for k in range(segs + 1):
        th = th0 + (th1 - th0) * k / segs
        pi_, po = ell(th, a_in, b_in), ell(th, a_out, b_out)
        rings.append([bm.verts.new((x0, pi_.x, pi_.y)), bm.verts.new((x0, po.x, po.y)),
                      bm.verts.new((x1, po.x, po.y)), bm.verts.new((x1, pi_.x, pi_.y))])
    for k in range(segs):
        a_, b_ = rings[k], rings[k + 1]
        for j in range(4):
            bm.faces.new((a_[j], a_[(j + 1) % 4], b_[(j + 1) % 4], b_[j]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = new_obj(name, bm, mat, coll)
    bevel(ob, .001, 1, 30)
    return ob


# iron bands over the lid; two inner ones double as hinge straps
BAND_X = (-.15, .15)
for bx in BAND_X:
    to_lid(arc_band(f'Deckelband{bx:+.2f}', bx - .013, bx + .013, A - .004, B - .004, A + .0035, B + .0035, M_IRON, C_LID))
    for k in range(1, 8):
        th = math.pi * k / 8
        p = ell(th, A + .0035, B + .0035)
        nrm = Vector((0, -B * math.cos(th), A * math.sin(th))).normalized()
        to_lid(rivet(f'Niete_deckel{bx:+.2f}_{k}', (bx, p.x, p.y), nrm, C_LID, r=.0038))
for sx in (-1, 1):   # trim along both lid ends
    x = sx * (W / 2 + .0005)
    to_lid(arc_band(f'Deckelkante{sx:+d}', x - .012 * (sx > 0), x + .012 * (sx < 0), A - .006, B - .006, A + .0035, B + .0035, M_IRON, C_LID))
to_lid(box('Deckelkante_vorn', (W + .007, .0035, .016), (0, -A - .0018, H + .008), M_IRON, C_LID, bev=.001))

# logo plate on the second stave, facing the camera
i = 1
p0, p1 = ell(math.pi * i / N_ST), ell(math.pi * (i + 1) / N_ST)
d = p1 - p0; n = Vector((-d.y, d.x)).normalized(); c = (p0 + p1) / 2
ang = math.atan2(d.y, d.x)
to_lid(box('Logoschild_Rahmen', (.18, .054, .004), (0, c.x + n.x * .002, c.y + n.y * .002), M_BRASS, C_LID, rot=(ang, 0, 0), bev=.0018, seg=3))
bm = bmesh.new()   # a flat face with UVs: the game draws the logo onto it
bm.loops.layers.uv.new('UVMap')
bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=.5, calc_uvs=True)
bmesh.ops.scale(bm, vec=(.164, .040, 1), verts=bm.verts)
logo = new_obj('Logoschild', bm, M_LOGO, C_LID, smooth=False)
logo.location = (0, c.x + n.x * .0042, c.y + n.y * .0042); logo.rotation_euler = (ang, 0, 0)
to_lid(logo)
for sx in (-1, 1):
    to_lid(rivet(f'Niete_logo{sx:+d}', (sx * .084, c.x + n.x * .0042, c.y + n.y * .0042), (0, n.x, n.y), C_LID, r=.0028, mat=M_BRASS))

# hasp hanging from the lid front onto the lock plate
hz_top = H + .010
bm = bmesh.new()
outline = [(-.023, 0), (.023, 0), (.023, -.038)] + [(.023 * math.cos(t), -.038 - .012 * math.sin(t)) for t in [math.pi * k / 10 for k in range(1, 10)]] + [(-.023, -.038)]
v0 = [bm.verts.new((x, 0, z)) for x, z in outline]
v1 = [bm.verts.new((x, -.005, z)) for x, z in outline]
bm.faces.new(v0); bm.faces.new(v1[::-1])
for k in range(len(outline)):
    bm.faces.new((v0[k], v1[k], v1[(k + 1) % len(outline)], v0[(k + 1) % len(outline)]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
hasp = new_obj('Ueberfalle', bm, M_BRASS, C_LID)
hasp.location = (0, -D / 2 - .0075, hz_top)
bevel(hasp, .0015, 2, 30)
to_lid(hasp)
bm = bmesh.new()
bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=.0055, radius2=.0055, depth=.05,
                      matrix=Matrix.Translation((0, -D / 2 - .0085, hz_top)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
to_lid(new_obj('Ueberfalle_Scharnier', bm, M_BRASS, C_LID))
to_lid(rivet('Ueberfalle_Knopf', (0, -D / 2 - .0125, hz_top - .036), (0, -1, 0), C_LID, r=.006, mat=M_BRASS))

# velvet lining under the lid, tufted with small studs
bm = bmesh.new()
segs, a_l, b_l = 30, A - LID_T - .004, B - LID_T - .004
x0, x1 = -(W / 2 - T) + .001, (W / 2 - T) - .001
row0 = [bm.verts.new((x0, *ell(math.pi * k / segs, a_l, b_l))) for k in range(segs + 1)]
row1 = [bm.verts.new((x1, *ell(math.pi * k / segs, a_l, b_l))) for k in range(segs + 1)]
for k in range(segs):
    bm.faces.new((row0[k + 1], row0[k], row1[k], row1[k + 1]))
lining = new_obj('Futter_Deckel', bm, M_VELVET, C_LID)
sol = lining.modifiers.new('Dicke', 'SOLIDIFY'); sol.thickness = .003
to_lid(lining)
for xi in (-.13, -.045, .045, .13):
    for th in (.6, 1.25, 1.9, 2.55):
        p = ell(th, a_l - .0005, b_l - .0005)
        nrm = Vector((0, B * math.cos(th), -A * math.sin(th))).normalized()   # points into the lid cavity
        to_lid(rivet(f'Knopf_{xi:+.3f}_{th:.2f}', (xi, p.x, p.y), nrm, C_LID, r=.0034, mat=M_BRASS))

# hinges at the back: knuckles and straps down the body
for bx in BAND_X:
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=.0075, radius2=.0075, depth=.034,
                          matrix=Matrix.Translation((bx, D / 2 + .006, H)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
    new_obj(f'Scharnier{bx:+.2f}', bm, M_IRON, C_METAL)
    box(f'Scharnierband{bx:+.2f}', (.026, .0035, .07), (bx, D / 2 + BAND_T + .0018, H - .035), M_IRON, C_METAL, bev=.0012)
    for z in (H - .015, H - .06):
        rivet(f'Niete_scharnier{bx:+.2f}_{z:.3f}', (bx, D / 2 + BAND_T + .0036, z), (0, 1, 0), C_METAL, r=.0038)

# ---------- treasure ----------
FLOOR_Z = T + lin
IX, IY = W / 2 - T - .022, D / 2 - T - .022


def mound(x, y):
    return FLOOR_Z + .095 + .078 * math.exp(-((x / .15) ** 2 + (y / .09) ** 2))


# hidden filler under the coins so gaps never show the floor
bm = bmesh.new()
nx, ny = 22, 14
grid = [[bm.verts.new((-IX + 2 * IX * i / nx, -IY + 2 * IY * j / ny, mound(-IX + 2 * IX * i / nx, -IY + 2 * IY * j / ny) - .007)) for j in range(ny + 1)] for i in range(nx + 1)]
for i in range(nx):
    for j in range(ny):
        bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
new_obj('Muenzberg_Kern', bm, M_GOLD, C_INNER)

bm = bmesh.new()
for k in range(230):
    x, y = random.uniform(-IX, IX), random.uniform(-IY, IY)
    z = mound(x, y) - random.uniform(0, .006)
    eps = .01
    gx = (mound(x + eps, y) - mound(x - eps, y)) / (2 * eps)
    gy = (mound(x, y + eps) - mound(x, y - eps)) / (2 * eps)
    nrm = Vector((-gx, -gy, 1)).normalized()
    rot = Vector((0, 0, 1)).rotation_difference(nrm).to_matrix().to_4x4()
    jit = Euler((random.uniform(-.45, .45), random.uniform(-.45, .45), random.uniform(0, 6.3))).to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=.0155, radius2=.0155, depth=.0034,
                          matrix=Matrix.Translation((x, y, z)) @ rot @ jit)
coins = new_obj('Muenzen', bm, M_GOLD, C_INNER)
try:
    coins.data.set_sharp_from_angle(angle=math.radians(35))
except Exception:
    pass

# gold bars leaning in the back left
for k, (x, y, rz, tilt) in enumerate(((-.135, .055, .25, .42), (-.105, .075, .05, .38))):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=(.07, .032, .022), verts=bm.verts)
    top = [v for v in bm.verts if v.co.z > 0]
    bmesh.ops.scale(bm, vec=(.8, .7, 1), verts=top)
    ob = new_obj(f'Goldbarren_{k}', bm, M_GOLD, C_INNER)
    ob.location = (x, y, mound(x, y) + .008); ob.rotation_euler = (tilt, 0, rz)
    bevel(ob, .0012, 2)

# gems: faceted, flat shaded
def gem(name, mat, loc, r, rot):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=r, radius2=r * .62, depth=r * .5, matrix=Matrix.Translation((0, 0, r * .25)))
    bmesh.ops.create_cone(bm, cap_ends=False, segments=8, radius1=0.0001, radius2=r, depth=r * .9, matrix=Matrix.Translation((0, 0, -r * .45)))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=r * .02)
    ob = new_obj(name, bm, mat, C_INNER, smooth=False)
    ob.location = loc; ob.rotation_euler = rot
    return ob


gem('Edelstein_Rubin', M_RUBY, (.04, .02, mound(.04, .02) + .012), .026, (.3, .2, .4))
gem('Edelstein_Saphir', M_SAPPHIRE, (-.06, -.03, mound(-.06, -.03) + .006), .016, (-.5, .3, 1.1))
gem('Edelstein_Smaragd', M_EMERALD, (.09, -.045, mound(.09, -.045) + .004), .014, (.7, -.2, .3))
gem('Edelstein_Saphir2', M_SAPPHIRE, (.13, .05, mound(.13, .05) + .004), .013, (.2, .6, 2.1))
gem('Edelstein_Rubin2', M_RUBY, (-.14, -.06, mound(-.14, -.06) + .003), .012, (-.4, .1, .9))
gem('Edelstein_Smaragd2', M_EMERALD, (-.02, .07, mound(-.02, .07) + .004), .015, (.5, .4, 1.7))

# pearl necklace draped across the coins
bm = bmesh.new()
for k in range(34):
    t = k / 33
    x = -.12 + .2 * t
    y = -.06 + .05 * math.sin(t * math.pi * 1.2) - .02 * t
    z = mound(x, y) + .004
    bmesh.ops.create_uvsphere(bm, u_segments=6, v_segments=4, radius=.0048, matrix=Matrix.Translation((x, y, z)))
new_obj('Perlenkette', bm, M_PEARL, C_INNER)

result = {'objects': len(bpy.data.objects), 'tris_est': sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH')}
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
