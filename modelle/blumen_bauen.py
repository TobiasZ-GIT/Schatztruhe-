# Builds the style sample of "Das Blumenbeet": sunflower FLW_Sunflower_Mesh and soil cell SOIL_Cell.
# blender -b --python modelle/blumen_bauen.py   (or exec(open(...).read()) via --python-expr)
# Metres, Z up, front faces -Y. Rebuilds everything from zero (fixed seeds), bakes the painted look
# into T_*_BaseColor.png and saves modelle/blumen/Flowers_Master_v002.blend (v001 = first style sample).
import bpy, bmesh, math, os, random, json
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

random.seed(11)
HERE = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else r'C:/Claude/Schatztruhe-/modelle'
OUT = os.path.join(HERE, 'blumen')
TEX = os.path.join(OUT, 'textures')
os.makedirs(TEX, exist_ok=True)
BLEND = os.path.join(OUT, 'Flowers_Master_v002.blend')
ATLAS = 1024
UV_MARGIN = 0.0085          # fraction of the atlas: 8.7 px at 1024
CELL, FOOT = 0.20, 0.19
sc = bpy.context.scene

# ---------- scene from zero ----------
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
for c in list(bpy.data.collections):
    bpy.data.collections.remove(c)
for blk in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.lights, bpy.data.cameras,
            bpy.data.worlds, bpy.data.node_groups, bpy.data.actions):
    for d in list(blk):
        blk.remove(d)
sc.unit_settings.system = 'METRIC'
sc.unit_settings.scale_length = 1.0
sc.unit_settings.length_unit = 'METERS'
sc.render.fps, sc.render.fps_base = 30, 1.0

COLL = {}
for name in ('REF', 'SOIL', 'FLW_Sunflower', 'LIGHTS_CAM'):
    COLL[name] = bpy.data.collections.new(name)
    sc.collection.children.link(COLL[name])


def smoothstep(a, b, x):
    t = min(max((x - a) / (b - a), 0.0), 1.0)
    return t * t * (3 - 2 * t)


# ---------- mesh accumulator: faces carry per-corner UV and paint attributes ----------
class Acc:
    def __init__(self):
        self.v, self.f, self.mat, self.uv, self.pa, self.part = [], [], [], [], [], []

    def vert(self, p):
        self.v.append(tuple(p))
        return len(self.v) - 1

    def face(self, corners, mat, part):
        # corners: (vertex index, uv, paint attribute)
        self.f.append(tuple(c[0] for c in corners))
        self.uv.append([c[1] for c in corners])
        self.pa.append([c[2] for c in corners])
        self.mat.append(mat)
        self.part.append(part)


def sheet(acc, rows, ncols, fn, mat, part, rnd):
    """Quad strip from base (s=0) to a single tip vertex (s=1); fn(s, t) -> (position, uv)."""
    grid = []
    for s in rows:
        row = []
        for j in range(ncols + 1):
            t = -1 + 2 * j / ncols
            p, uv = fn(s, t)
            row.append((acc.vert(p), uv, (s, (t + 1) / 2, rnd)))
        grid.append(row)
    p, uv = fn(1.0, 0.0)
    tip = (acc.vert(p), uv, (1.0, .5, rnd))
    for i in range(len(rows) - 1):
        for j in range(ncols):
            acc.face([grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]], mat, part)
    for j in range(ncols):
        acc.face([grid[-1][j], tip, grid[-1][j + 1]], mat, part)


def tube(acc, pts, radii, nseg, mat, part, rnd, seam=Vector((0, 1, 0)), cap0=True, cap1=True, uvoff=0.0):
    """Tube along pts with parallel-transport frames; UV seam on the `seam` side."""
    n = len(pts)
    tang = [(pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized() for i in range(n)]
    N = (seam - seam.dot(tang[0]) * tang[0]).normalized()
    arc = [0.0]
    for i in range(1, n):
        arc.append(arc[-1] + (pts[i] - pts[i - 1]).length)
    rmean = sum(radii) / n
    rings = []
    for i in range(n):
        if i:
            ax = tang[i - 1].cross(tang[i])
            if ax.length > 1e-9:
                N = Matrix.Rotation(tang[i - 1].angle(tang[i]), 3, ax.normalized()) @ N
            N = (N - N.dot(tang[i]) * tang[i]).normalized()
        B = tang[i].cross(N)
        row = []
        for k in range(nseg + 1):
            a = 2 * math.pi * k / nseg
            vi = acc.vert(pts[i] + (N * math.cos(a) + B * math.sin(a)) * radii[i]) if k < nseg else row[0][0]
            row.append((vi, (a * rmean, arc[i]), (arc[i] / arc[-1], k / nseg, rnd)))
        rings.append(row)
    for i in range(n - 1):
        for k in range(nseg):
            acc.face([rings[i][k], rings[i][k + 1], rings[i + 1][k + 1], rings[i + 1][k]], mat, part)

    def cap(i, flip, ox):
        c = (acc.vert(pts[i]), (ox, 0.0), (arc[i] / arc[-1], .5, rnd))
        ring = [(r[0], (ox + radii[i] * math.cos(2 * math.pi * k / nseg), radii[i] * math.sin(2 * math.pi * k / nseg)), r[2])
                for k, r in enumerate(rings[i])]
        for k in range(nseg):
            acc.face([c, ring[k], ring[k + 1]] if flip else [c, ring[k + 1], ring[k]], mat, part)
    if cap0:
        cap(0, False, uvoff + 1.0)
    if cap1:
        cap(n - 1, True, uvoff + 2.0)


def bezier(p0, p1, p2, p3, t):
    u = 1 - t
    return p0 * u ** 3 + p1 * 3 * u * u * t + p2 * 3 * u * t * t + p3 * t ** 3


# ---------- sunflower ----------
# part ids (painting): 1 stem, 2 petiole, 3 petal front ring, 4 petal back ring, 5 disc, 6 head back, 7 bract, 8 leaf
PLANT, BLOOM = 0, 1
acc = Acc()

ELEV = math.radians(38)                       # head face tilted 38 deg up towards the viewer
n_h = Vector((0, -math.cos(ELEV), math.sin(ELEV)))
x_h = Vector((1, 0, 0))
y_h = n_h.cross(x_h)                          # head "up"
MH = Matrix((x_h, y_h, n_h)).transposed()     # head local -> world rotation
C = Vector((0.002, -0.016, 0.214))            # head centre (disc plane)
HL = lambda x, y, z: C + MH @ Vector((x, y, z))

# stem: gentle S, hooks into the back of the head
B_end = C - n_h * 0.012
P = [Vector((0, 0, 0)), Vector((0, 0, 0.085)), B_end - n_h * 0.045, B_end]
NR = 22
stem_t = [i / (NR - 1) for i in range(NR)]
stem_pts = [bezier(*P, t) for t in stem_t]
stem_r = [0.0064 - 0.0015 * u + 0.0034 * smoothstep(.84, 1, u) + 0.0012 * (1 - smoothstep(0, .07, u)) for u in stem_t]
tube(acc, stem_pts, stem_r, 10, PLANT, 1, .5, cap1=False, uvoff=0.0)


def stem_at(u):
    return bezier(*P, u)


# head: disc (front) and back as one surface of revolution, profile from front centre to back centre
RD, RMAX = 0.024, 0.0292
prof = [(RD * q, 0.0015 + 0.0068 * (1 - q * q) ** 0.9) for q in (.12, .25, .38, .5, .62, .74, .85, .94, 1.0)]
prof += [(0.0262, 0.0008), (0.0280, -0.0008), (RMAX, -0.003)]
FRONT_RINGS = len(prof)                       # rings up to the widest one belong to the disc
for ph in (.22, .46, .7, .94, 1.18, 1.38):
    prof.append((RMAX * math.cos(ph), -0.003 - 0.0135 * math.sin(ph)))
prof.append((0.004, -0.0172))
NSEG = 32
rings = []
for ri, (r, z) in enumerate(prof):
    row = []
    for k in range(NSEG):
        a = 2 * math.pi * k / NSEG
        x, y = r * math.cos(a), r * math.sin(a)
        row.append((acc.vert(HL(x, y, z)), x, y))
    rings.append(row)


def hc(vx, region):
    vi, x, y = vx
    uv = (x, y) if region == 5 else (-x + 0.1, y)
    return (vi, uv, ((x / RMAX + 1) / 2, (y / RMAX + 1) / 2, 0.0))


cf = acc.vert(HL(0, 0, 0.0083))
cb = acc.vert(HL(0, 0, -0.0175))
for k in range(NSEG):
    k1 = (k + 1) % NSEG
    acc.face([(cf, (0, 0), (.5, .5, 0)), hc(rings[0][k], 5), hc(rings[0][k1], 5)], BLOOM, 5)
    for ri in range(len(rings) - 1):
        reg = 5 if ri + 1 < FRONT_RINGS else 6
        mat = BLOOM if reg == 5 else PLANT
        acc.face([hc(rings[ri][k], reg), hc(rings[ri + 1][k], reg), hc(rings[ri + 1][k1], reg), hc(rings[ri][k1], reg)], mat, reg)
    acc.face([hc(rings[-1][k], 6), (cb, (0.1, 0), (.5, .5, 0)), hc(rings[-1][k1], 6)], PLANT, 6)


# petals: two staggered rings of 9, each petal 5-10 % different
def petal(ring, phi):
    front = ring == 0
    L = (0.034 if front else 0.0365) * random.uniform(.92, 1.08)
    W = 0.0068 * random.uniform(.92, 1.08)
    phi += math.radians(random.uniform(-1.8, 1.8))
    lift = (0.30 if front else 0.08) * random.uniform(.9, 1.1)
    droop = (0.16 if front else 0.12) * random.uniform(.9, 1.1)
    cup, roll = 0.6 * random.uniform(.9, 1.1), 0.45 * random.uniform(.9, 1.1)
    twist = random.uniform(-.12, .12)
    bend = random.uniform(-.06, .06)
    zb = 0.0012 if front else -0.0009
    r0 = 0.019
    d = Vector((math.cos(phi), math.sin(phi), 0))
    td = Vector((-math.sin(phi), math.cos(phi), 0))

    def fn(s, t):
        w = W * (0.35 + 0.65 * math.sin(math.pi * s) ** 0.7) * (1 - s ** 3)
        lat = t * w + bend * L * s * s
        z = zb + L * (lift * s - droop * s * s) + w * (cup * t * t + roll * t ** 4) + twist * t * w
        loc = d * (r0 + s * L) + td * lat + Vector((0, 0, z))
        return HL(*loc), (t * w, s * L)
    sheet(acc, (0, .12, .26, .41, .56, .71, .85), 4, fn, BLOOM, 3 if front else 4, random.random())


for i in range(9):
    petal(1, 2 * math.pi * i / 9 + .1)
for i in range(9):
    petal(0, 2 * math.pi * (i + .5) / 9 + .1)


# green bracts behind the petals
def bract(phi):
    L, W, beta = 0.016 * random.uniform(.9, 1.1), 0.0042 * random.uniform(.9, 1.1), math.radians(35)
    rad = Vector((math.cos(phi), math.sin(phi), 0))
    td = Vector((-math.sin(phi), math.cos(phi), 0))
    d = rad * math.cos(beta) - Vector((0, 0, 1)) * math.sin(beta)
    nb = d.cross(td)
    base = rad * 0.0262 + Vector((0, 0, -0.0045))

    def fn(s, t):
        w = W * (0.6 + 0.4 * math.sin(math.pi * s)) * (1 - s * s)
        loc = base + d * (s * L) + td * (t * w) + nb * (w * 0.4 * t * t - L * 0.18 * s * s)
        return HL(*loc), (t * w, s * L)
    sheet(acc, (0, .3, .6, .82), 4, fn, PLANT, 7, random.random())


for i in range(12):
    bract(2 * math.pi * i / 12 + random.uniform(-.08, .08))


# heart-shaped leaves on short petioles
def leaf(u, az, L, W, Lp, hp, el, droop, fold):
    S = stem_at(u)
    az = math.radians(az)
    dh = Vector((math.cos(az), math.sin(az), 0))
    side = Vector((-math.sin(az), math.cos(az), 0))
    up = Vector((0, 0, 1))
    E = S + dh * Lp + up * hp
    pp = [S + dh * (Lp * x) + up * (hp * math.sin(math.pi / 2 * min(x, 1))) for x in (0, .25, .5, .75, 1.0, 1.2)]
    tube(acc, pp, [0.0023, 0.0021, 0.0019, 0.0017, 0.0016, 0.0015], 6, PLANT, 2, random.random(), seam=up, uvoff=5.0 + u)
    twist = random.uniform(-.15, .15)
    wave = random.uniform(.0008, .0013)
    rnd = random.random()

    def fn(s, t):
        w = W * max(math.sin(math.pi * (0.26 + 0.74 * s)), 0.0) ** 0.6
        a = s - 0.24 * (1 - s) ** 2.5 * abs(t) ** 1.5      # heart lobes reach back past the petiole
        across = w * t
        z = L * (el * a - droop * a * a) + fold * abs(across) + 0.18 * W * abs(t) ** 3
        z += wave * math.sin(6 * math.pi * s) * t * t + twist * across
        return E + dh * (L * a) + side * across + up * z, (across, L * a)
    sheet(acc, (0, .07, .15, .23, .32, .41, .5, .59, .68, .77, .85, .93), 10, fn, PLANT, 8, rnd)


leaf(.20, 200, 0.066, 0.031, 0.017, 0.008, 0.38, 0.48, 0.26)
leaf(.36, -18, 0.061, 0.029, 0.015, 0.009, 0.42, 0.52, 0.24)
leaf(.53, 128, 0.050, 0.024, 0.012, 0.007, 0.40, 0.50, 0.22)


def make_object(name, acc, mats, coll):
    me = bpy.data.meshes.new(name)
    me.from_pydata(acc.v, [], acc.f)
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set('material_index', acc.mat)
    me.polygons.foreach_set('use_smooth', [True] * len(acc.f))
    uv = me.uv_layers.new(name='UVMap')
    uv.data.foreach_set('uv', [c for face in acc.uv for corner in face for c in corner])
    pa = me.attributes.new('PA', 'FLOAT_VECTOR', 'CORNER')
    pa.data.foreach_set('vector', [c for face in acc.pa for corner in face for c in corner])
    pb = me.attributes.new('PB', 'FLOAT_VECTOR', 'CORNER')
    pb.data.foreach_set('vector', [c for p, face in zip(acc.part, acc.f) for _ in face for c in (p / 10, 0, 0)])
    me.update()
    assert not me.validate(), name + ': mesh needed repairs'
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob


def new_material(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.use_backface_culling = False            # leaves and petals are single sheets: glTF doubleSided
    return m


M_PLANT, M_BLOOM, M_SOIL = new_material('MAT_Sunflower_Plant'), new_material('MAT_Sunflower_Bloom'), new_material('MAT_Soil')
M_SOIL.use_backface_culling = True            # closed from every visible side, no need for doubleSided
acc.v = [(x, y, max(z, 0.0)) for x, y, z in acc.v]     # stem base ring sits on z = 0
flower = make_object('FLW_Sunflower_Mesh', acc, [M_PLANT, M_BLOOM], COLL['FLW_Sunflower'])


def select(objs, active=None):
    for o in bpy.data.objects:
        if o.name in bpy.context.view_layer.objects:
            o.select_set(False)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = active or objs[0]


def pack_uvs(ob):
    select([ob])
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(udim_source='CLOSEST_UDIM', rotate=True, rotate_method='ANY', scale=True,
                            merge_overlap=False, margin_method='FRACTION', margin=UV_MARGIN, shape_method='CONCAVE')
    bpy.ops.object.mode_set(mode='OBJECT')


pack_uvs(flower)


# ---------- soil cell ----------
# a soft, slightly irregular earth hill; the border is a flat furrow bottom (zero slope), so nine cells
# side by side read as nine hills with soft furrows between them
sacc = Acc()
srng = random.Random(21)                      # own stream: the sunflower stays bit-identical
GN = 24
H_EDGE, H_SKIRT = 0.024, 0.030
A1, A2 = srng.uniform(0, 6.3), srng.uniform(0, 6.3)
bumps = []
for k in range(26):
    big = k < 7
    while True:
        ang, rad = srng.uniform(0, 6.3), srng.uniform(.03, .075)
        cx, cy = rad * math.cos(ang), rad * math.sin(ang)
        if all(math.hypot(cx - b[0], cy - b[1]) > (.03 if big else .016) for b in bumps):
            break
    bumps.append((cx, cy, srng.uniform(.0022, .0034) if big else srng.uniform(.0011, .0019),
                  srng.uniform(.012, .017) if big else srng.uniform(.0085, .011)))


def mound(x, y):
    r, th = math.hypot(x, y), math.atan2(y, x)
    q = min(r * (1 + .045 * math.cos(2 * th + A1) + .03 * math.cos(3 * th + A2)) / .092, 1.0)
    return -H_EDGE * q * q * (3 - 2 * q), q   # smoothstep: round top, flat furrow at the border


def soil_height(x, y):
    zm, q = mound(x, y)
    bump = sum(a * math.exp(-((x - cx) ** 2 + (y - cy) ** 2) / (2 * sg * sg)) for cx, cy, a, sg in bumps)
    bump *= smoothstep(1.0, .72, q) * smoothstep(.12, .32, q)
    return zm + bump, bump


grid = {}
for i in range(GN + 1):
    for j in range(GN + 1):
        x, y = -.1 + CELL * i / GN, -.1 + CELL * j / GN
        z, bump = soil_height(x, y)
        z = 0.0 if (i, j) == (GN // 2, GN // 2) else min(z, -0.0004)   # centre exactly 0, the rest below
        grid[i, j] = (sacc.vert((x, y, z)), (x, y), (x / CELL + .5, y / CELL + .5, min(max(-z / H_EDGE, 0.0), 1.0)))
for i in range(GN):
    for j in range(GN):
        sacc.face([grid[i, j], grid[i + 1, j], grid[i + 1, j + 1], grid[i, j + 1]], 0, 1)
# skirt down to -3 cm, one UV strip per side
sides = [[(i, 0) for i in range(GN + 1)], [(GN, j) for j in range(GN + 1)],
         [(i, GN) for i in range(GN, -1, -1)], [(0, j) for j in range(GN, -1, -1)]]
bottom = {}
for si, side in enumerate(sides):
    top, bot = [], []
    for k, key in enumerate(side):
        vi = grid[key][0]
        x, y, z = sacc.v[vi]
        u = CELL * k / GN + si * 0.3
        top.append((vi, (u, z + 1.0), (x / CELL + .5, y / CELL + .5, 0.0)))
        if key not in bottom:
            bottom[key] = sacc.vert((x, y, -H_SKIRT))
        bot.append((bottom[key], (u, -H_SKIRT + 1.0), (x / CELL + .5, y / CELL + .5, 0.0)))
    for k in range(GN):
        sacc.face([top[k], bot[k], bot[k + 1], top[k + 1]], 0, 2)
soil = make_object('SOIL_Cell', sacc, [M_SOIL], COLL['SOIL'])
# skirt flat and its top edge sharp: border normals stay straight up, so neighbouring cells shade seamlessly
sm = soil.data
sm.polygons.foreach_set('use_smooth', [i < GN * GN for i in range(len(sm.polygons))])
top_verts = {v for p in sm.polygons[GN * GN:] for v in p.vertices if sm.vertices[v].co.z > -H_SKIRT + 1e-5}
sharp = sm.attributes.new('sharp_edge', 'BOOLEAN', 'EDGE')
sharp.data.foreach_set('value', [e.vertices[0] in top_verts and e.vertices[1] in top_verts for e in sm.edges])
pack_uvs(soil)


# ---------- bake: paint attributes + AO from Cycles, colour composed in numpy ----------
world = bpy.data.worlds.new('WRL_Studio')
sc.world = world
world.use_nodes = True
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.use_denoising = False


def bake(ob, mats, kind, attr=None, samples=1, size=ATLAS):
    img = bpy.data.images.new(f'bake_{ob.name}_{attr or kind}', size, size, alpha=False, float_buffer=True)
    img.colorspace_settings.name = 'Non-Color'
    for m in mats:
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new('ShaderNodeOutputMaterial')
        em = nt.nodes.new('ShaderNodeEmission')
        nt.links.new(em.outputs[0], out.inputs['Surface'])
        if attr:
            at = nt.nodes.new('ShaderNodeAttribute')
            at.attribute_name = attr
            nt.links.new(at.outputs['Vector'], em.inputs['Color'])
        tex = nt.nodes.new('ShaderNodeTexImage')
        tex.image = img
        nt.nodes.active = tex
    sc.cycles.samples = samples
    for o in bpy.data.objects:
        if o.type == 'MESH':
            o.hide_render = o != ob
    select([ob])
    bpy.ops.object.bake(type=kind, margin=16, margin_type='EXTEND', use_clear=True)
    px = np.empty(size * size * 4, np.float32)
    img.pixels.foreach_get(px)
    bpy.data.images.remove(img)
    return px.reshape(size, size, 4)[:, :, :3]


def hexc(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)


def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    t = np.asarray(t)[..., None] if np.ndim(t) else t
    return a + (b - a) * t


def apply_ao(col, ao, strength):
    # soft AO, shadows a little cooler
    shade = np.clip(1 - ao, 0, 1)[..., None]
    cool = np.array([.86, .91, 1.02], np.float32)
    return col * (1 - strength * shade) * (1 + (cool - 1) * shade * .6)


def save_png(name, rgb):
    h, w = rgb.shape[:2]
    img = bpy.data.images.new(name, w, h, alpha=False)
    px = np.ones((h, w, 4), np.float32)
    px[:, :, :3] = np.clip(rgb, 0, 1)
    img.pixels.foreach_set(px.ravel())
    path = os.path.join(TEX, name + '.png')
    img.filepath_raw = path
    img.file_format = 'PNG'
    img.save()
    bpy.data.images.remove(img)
    img = bpy.data.images.load(path)
    img.name = name + '.png'
    img.colorspace_settings.name = 'sRGB'
    return img


world.light_settings.distance = 0.025
PA = bake(flower, [M_PLANT, M_BLOOM], 'EMIT', 'PA')
PB = bake(flower, [M_PLANT, M_BLOOM], 'EMIT', 'PB')
AO = bake(flower, [M_PLANT, M_BLOOM], 'AO', samples=128)[:, :, 0]

s, tt, rnd = PA[:, :, 0], PA[:, :, 1] * 2 - 1, PA[:, :, 2]
part = np.rint(PB[:, :, 0] * 10).astype(int)
at = np.abs(tt)
col = np.zeros(PA.shape, np.float32) + hexc('#4c7f2c')

# stem and petioles: darker base, lighter neck, faint fibres
m = (part == 1) | (part == 2)
g = lerp(hexc('#2c5a1d'), hexc('#5f9536'), sstep(0, 1, s))
g = lerp(g, hexc('#86b34a'), sstep(.9, 1, s) * (part == 1))
fib = 1 - .05 * (0.5 + 0.5 * np.cos(2 * np.pi * 7 * tt)) ** 4
col[m] = (g * fib[..., None])[m]

# leaves: gradient base to tip and towards the edge, light midrib, chevron side veins
m = part == 8
k = np.clip(.55 * s + .45 * at, 0, 1)
g = lerp(hexc('#285619'), hexc('#3f7d27'), sstep(0, .55, k))
g = lerp(g, hexc('#6ea53c'), sstep(.55, 1.05, k))
mid = np.exp(-(tt / .045) ** 2) * (1 - .6 * s) * sstep(0, .06, s)
vc = s * 6.5 - at * 2.4
vein = (0.5 + 0.5 * np.cos(2 * np.pi * vc)) ** 10 * (1 - sstep(.7, .95, at)) * (1 - sstep(.85, 1, s)) * sstep(.08, .2, at)
g = lerp(g, hexc('#a5cf6a'), np.clip(mid * .75 + vein * .32, 0, 1))
g = g * (.95 + .1 * rnd)[..., None]
col[m] = g[m]

# bracts and head back
m = part == 7
g = lerp(hexc('#356a20'), hexc('#7fb446'), sstep(0, 1, s))
g = lerp(g, hexc('#9fca66'), np.exp(-(tt / .12) ** 2) * .4 * (1 - s))
col[m] = g[m]
x, y = PA[:, :, 0] * 2 - 1, PA[:, :, 1] * 2 - 1
rr = np.sqrt(x * x + y * y)
m = part == 6
g = lerp(hexc('#3a6c22'), hexc('#6aa03c'), sstep(.2, 1, rr))
th = np.arctan2(y, x)
g = g * (1 - .06 * (0.5 + 0.5 * np.cos(24 * th)) ** 3)[..., None]
col[m] = g[m]

# disc: dark brown with seed spirals (21/34), olive centre, lighter rim
m = part == 5
rho = rr * RMAX / RD
lr = np.log(np.maximum(rho, .02))
seeds = (0.5 + 0.5 * np.cos(21 * (th + 1.25 * lr))) * (0.5 + 0.5 * np.cos(34 * (th - .78 * lr)))
seeds = sstep(.18, .62, seeds) * sstep(.13, .3, rho) * (1 - sstep(.86, .96, rho))
g = lerp(hexc('#33240f'), hexc('#3a2212'), sstep(.04, .16, rho))
g = lerp(g, hexc('#6a4219'), seeds * .8)
g = lerp(g, hexc('#8a5a22'), sstep(.8, .95, rho))
g = lerp(g, hexc('#b07a30'), sstep(.96, 1.06, rho))
g = g * (1 + .07 * y)[..., None]
col[m] = g[m]

# petals: orange base, golden body, light warm tip, soft veins
for pid, base in ((3, '#e8820f'), (4, '#dc700d')):
    m = part == pid
    g = lerp(hexc(base), hexc('#f7b51e'), sstep(0, .3, s))
    g = lerp(g, hexc('#ffd84c'), sstep(.35, 1.0, s))
    g = lerp(g, hexc('#ffe27a'), sstep(.8, 1, at) * sstep(.3, .9, s) * .1)
    vein = sum(np.exp(-((tt - c) / .07) ** 2) for c in (-.58, -.22, .22, .58)) + 1.3 * np.exp(-(tt / .06) ** 2)
    vein = np.clip(vein, 0, 1.3) * sstep(.04, .16, s) * (1 - sstep(.55, .92, s))
    g = g * (1 - .075 * vein)[..., None]
    g = g * (.96 + .08 * rnd)[..., None]
    col[m] = g[m]

col = apply_ao(col, AO, .18)
img_flower = save_png('T_Sunflower_BaseColor', col)

# soil: painted crumbs on a periodic field (cells tile), darker hollows, lighter clods
SPA = bake(soil, [M_SOIL], 'EMIT', 'PA')
SPB = bake(soil, [M_SOIL], 'EMIT', 'PB')
world.light_settings.distance = 0.02
SAO = bake(soil, [M_SOIL], 'AO', samples=128)[:, :, 0]
F = 1024                                      # paint field over one cell, periodic so cells tile
yy, xx = np.mgrid[0:F, 0:F].astype(np.float32) / F
prng = random.Random(5)
# loose garden soil: rounded clumps and crumbs in three sizes, lit from the front right like the game's sun,
# each with a soft shadow on its far side (relief, no outlines)
LD = np.array([.8, -1.1]) / math.hypot(.8, -1.1)
paint = lerp(hexc('#624732'), hexc('#6f513a'), (0.5 + 0.25 * np.sin(2 * np.pi * (xx + .3)) * np.cos(2 * np.pi * 2 * yy)
                                                + 0.25 * np.sin(2 * np.pi * (2 * xx - yy + .1))))
LAYERS = [(90, .03, .05, '#73553b', .24), (450, .013, .023, '#7b5a3e', .17), (700, .0055, .010, '#846344', .10)]
for count, rmin, rmax, body_c, shadow in LAYERS:
    bc = hexc(body_c)
    for _ in range(count):
        cx, cy, r = prng.random(), prng.random(), prng.uniform(rmin, rmax)
        jit = prng.uniform(.92, 1.08)
        p1, p2, el, rot = prng.uniform(0, 6.3), prng.uniform(0, 6.3), prng.uniform(.72, 1.0), prng.uniform(0, 3.14)
        x0, x1, y0, y1 = int((cx - 1.8 * r) * F), int((cx + 1.8 * r) * F) + 1, int((cy - 1.8 * r) * F), int((cy + 1.8 * r) * F) + 1
        sub = np.ix_(np.arange(y0, y1) % F, np.arange(x0, x1) % F)
        dx = (np.arange(x0, x1) / F - cx)[None, :]
        dy = (np.arange(y0, y1) / F - cy)[:, None]

        def dist(ox, oy):
            ux, uy = dx - ox, dy - oy
            u, v = ux * math.cos(rot) + uy * math.sin(rot), (-ux * math.sin(rot) + uy * math.cos(rot)) / el
            th = np.arctan2(v, u)
            return np.sqrt(u * u + v * v) / r * (1 + .06 * np.cos(3 * th + p1) + .04 * np.cos(5 * th + p2))
        d = dist(0, 0)
        ds = dist(-LD[0] * .38 * r, -LD[1] * .38 * r)
        body = sstep(1.0, .55, d)
        halo = sstep(1.3, .75, ds) * (1 - body)
        lit = np.clip((dx * LD[0] + dy * LD[1]) / r, -1, 1)
        col_b = bc[None, None, :] * (jit * (1 + .13 * lit + .07 * np.clip(1 - d, 0, 1)))[..., None]
        paint[sub] = lerp(paint[sub] * (1 - shadow * halo)[..., None], col_b, body)
sx = np.clip((SPA[:, :, 0] * F).astype(int), 0, F - 1)
sy = np.clip((SPA[:, :, 1] * F).astype(int), 0, F - 1)
h = SPA[:, :, 2]                              # 0 hill top .. 1 furrow
spart = np.rint(SPB[:, :, 0] * 10).astype(int)
g = paint[sy, sx]
g = g * (1.05 - .2 * sstep(.55, 1, h))[..., None]                     # sun-dried top, darker furrow
g = lerp(g, g * np.array([.9, .93, 1.0], np.float32), sstep(.6, 1, h))  # furrow slightly cooler
g = np.where((spart == 2)[..., None], hexc('#47321f'), g)
g = apply_ao(g, SAO, .15)
img_soil = save_png('T_Soil_BaseColor', g)


# ---------- final export-ready materials: image + fixed values only ----------
def final_material(m, img, rough):
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = img
    tex.name = tex.label = img.name
    b.inputs['Metallic'].default_value = 0.0
    b.inputs['Roughness'].default_value = rough
    nt.links.new(tex.outputs['Color'], b.inputs['Base Color'])
    nt.links.new(b.outputs['BSDF'], out.inputs['Surface'])
    out.location, b.location, tex.location = (300, 0), (0, 0), (-350, 0)
    m.surface_render_method = 'DITHERED'      # opaque
    b.inputs['Alpha'].default_value = 1.0


final_material(M_PLANT, img_flower, 0.65)
final_material(M_BLOOM, img_flower, 0.60)
final_material(M_SOIL, img_soil, 0.75)
for ob in (flower, soil):
    for a in ('PA', 'PB'):
        ob.data.attributes.remove(ob.data.attributes[a])
    ob.hide_render = False

# ---------- reference, lights, cameras, preview look ----------
def ref_square(name, half):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-half, -half, 0), (half, -half, 0), (half, half, 0), (-half, half, 0)], [(0, 1), (1, 2), (2, 3), (3, 0)], [])
    ob = bpy.data.objects.new(name, me)
    ob.hide_render = True
    COLL['REF'].objects.link(ob)


ref_square('REF_Footprint_19cm', FOOT / 2)
ref_square('REF_Cell_20cm', CELL / 2)
h = bpy.data.objects.new('REF_Height_26cm', None)
h.empty_display_type = 'SINGLE_ARROW'
h.empty_display_size = 0.26
COLL['REF'].objects.link(h)


def area(name, loc, power, size, color):
    l = bpy.data.lights.new(name, 'AREA')
    l.energy, l.size, l.color = power, size, color
    o = bpy.data.objects.new(name, l)
    o.location = loc
    o.rotation_euler = (Vector((0, 0, .12)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    COLL['LIGHTS_CAM'].objects.link(o)


area('Key', (0.9, -1.0, 1.3), 65, 1.0, (1, .96, .9))
area('Fill', (-1.1, -0.6, 0.6), 28, 1.4, (.9, .95, 1))
area('Rim', (-0.2, 1.2, 0.9), 55, 0.9, (1, 1, 1))


def camera(name, lens, loc, target):
    cd = bpy.data.cameras.new(name)
    cd.lens, cd.sensor_width = lens, 36
    cd.clip_start = 0.01
    o = bpy.data.objects.new(name, cd)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    COLL['LIGHTS_CAM'].objects.link(o)
    return o


tgt = (0, 0, 0.11)
dist = 0.5
camera('AR', 26, (0, -dist * math.cos(math.radians(45)), 0.11 + dist * math.sin(math.radians(45))), tgt)
sc.camera = camera('Front', 60, (0, -0.8, 0.13), (0, 0, 0.125))

# world: light grey seen by the camera, softer ambient for lighting
nt = world.node_tree
nt.nodes.clear()
wo = nt.nodes.new('ShaderNodeOutputWorld')
lp = nt.nodes.new('ShaderNodeLightPath')
bg_cam, bg_light = nt.nodes.new('ShaderNodeBackground'), nt.nodes.new('ShaderNodeBackground')
bg_cam.name, bg_light.name = 'BG_Camera', 'BG_Light'
bg_cam.inputs['Color'].default_value = (.62, .62, .62, 1)
bg_light.inputs['Color'].default_value = (.62, .64, .68, 1)
bg_light.inputs['Strength'].default_value = 0.55
mix = nt.nodes.new('ShaderNodeMixShader')
nt.links.new(lp.outputs['Is Camera Ray'], mix.inputs['Fac'])
nt.links.new(bg_light.outputs[0], mix.inputs[1])
nt.links.new(bg_cam.outputs[0], mix.inputs[2])
nt.links.new(mix.outputs[0], wo.inputs['Surface'])
world.light_settings.distance = 0.2

for e in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
    try:
        sc.render.engine = e
        break
    except TypeError:
        pass
sc.eevee.taa_render_samples = 64
sc.eevee.use_shadows = True
sc.eevee.use_raytracing = True
sc.render.resolution_x = sc.render.resolution_y = 1080
sc.render.resolution_percentage = 100
sc.render.film_transparent = False
sc.view_settings.view_transform = 'Standard'   # the game renders without tone mapping
sc.view_settings.look = 'None'
select([flower])
bpy.ops.wm.save_as_mainfile(filepath=BLEND, relative_remap=True)


# ---------- validation ----------
def validate(ob, foot=None):
    me = ob.data
    rep = {'name': ob.name}
    me.calc_loop_triangles()
    rep['tris'] = len(me.loop_triangles)
    rep['verts'], rep['faces'] = len(me.vertices), len(me.polygons)
    rep['ngons'] = sum(1 for p in me.polygons if p.loop_total > 4)
    rep['materials'] = [m.name for m in me.materials]
    rep['used_slots'] = sorted(set(p.material_index for p in me.polygons))
    co = np.array([v.co[:] for v in me.vertices])
    lo, hi = co.min(0), co.max(0)
    rep['bbox_cm'] = {'min': [round(v * 100, 2) for v in lo], 'max': [round(v * 100, 2) for v in hi],
                      'size_BxTxH': [round(v * 100, 2) for v in hi - lo]}
    if foot:
        rep['inside_footprint'] = bool(np.all(np.abs(co[:, :2]) <= foot / 2 + 1e-9))
    rep['transform_identity'] = ob.matrix_world == Matrix.Identity(4)
    rep['negative_scale'] = any(s < 0 for s in ob.scale)
    rep['modifiers'] = [m.type for m in ob.modifiers]
    bm = bmesh.new()
    bm.from_mesh(me)
    rep['doubles_1e-5'] = len(bmesh.ops.find_doubles(bm, verts=bm.verts, dist=1e-5)['targetmap'])
    rep['loose_verts'] = sum(1 for v in bm.verts if not v.link_faces)
    rep['loose_edges'] = sum(1 for e in bm.edges if not e.link_faces)
    rep['nonmanifold_edges_3plus'] = sum(1 for e in bm.edges if len(e.link_faces) > 2)
    rep['inconsistent_normals'] = sum(1 for e in bm.edges if len(e.link_loops) == 2 and e.link_loops[0].vert == e.link_loops[1].vert)
    rep['degenerate_faces'] = sum(1 for f in bm.faces if f.calc_area() < 1e-10)
    # connected parts and whether each one touches another (nothing floating)
    bm.faces.ensure_lookup_table()
    comp, seen = [], set()
    for f in bm.faces:
        if f.index in seen:
            continue
        stack, cur = [f], []
        seen.add(f.index)
        while stack:
            g = stack.pop()
            cur.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in seen:
                        seen.add(h.index)
                        stack.append(h)
        comp.append(cur)
    rep['parts'] = len(comp)
    trees = []
    for cfaces in comp:
        vs = sorted({v.index for f in cfaces for v in f.verts})
        remap = {vi: i for i, vi in enumerate(vs)}
        trees.append(BVHTree.FromPolygons([me.vertices[vi].co for vi in vs], [[remap[v.index] for v in f.verts] for f in cfaces]))
    adj = {i: set() for i in range(len(comp))}
    for i in range(len(comp)):
        for j in range(i + 1, len(comp)):
            if trees[i].overlap(trees[j]):
                adj[i].add(j)
                adj[j].add(i)
    reach, stack = {0}, [0]
    while stack:
        for j in adj[stack.pop()]:
            if j not in reach:
                reach.add(j)
                stack.append(j)
    rep['floating_parts'] = len(comp) - len(reach)
    # UV: islands, overlap, gap, texel density
    uvl = bm.loops.layers.uv.active
    parent = list(range(len(bm.faces)))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for e in bm.edges:
        if len(e.link_loops) == 2:
            l1, l2 = e.link_loops
            a1, b1 = l1[uvl].uv, l1.link_loop_next[uvl].uv
            a2, b2 = l2[uvl].uv, l2.link_loop_next[uvl].uv
            if (a1 - b2).length < 1e-6 and (b1 - a2).length < 1e-6:
                parent[find(l1.face.index)] = find(l2.face.index)
    isl = [find(f.index) for f in bm.faces]
    ids = {r: i + 1 for i, r in enumerate(sorted(set(isl)))}
    rep['uv_islands'] = len(ids)
    allu = np.array([l[uvl].uv[:] for f in bm.faces for l in f.loops])
    rep['uv_in_0_1'] = bool(allu.min() >= 0 and allu.max() <= 1)
    R = ATLAS
    lab = np.zeros((R, R), np.int32)
    over = 0
    uv_area, a3d = {}, {}
    for f in bm.faces:
        iid = ids[isl[f.index]]
        pts = [l[uvl].uv * R for l in f.loops]
        a3d[iid] = a3d.get(iid, 0) + f.calc_area()
        for k in range(1, len(pts) - 1):
            p0, p1, p2 = pts[0], pts[k], pts[k + 1]
            den = (p1.y - p2.y) * (p0.x - p2.x) + (p2.x - p1.x) * (p0.y - p2.y)
            uv_area[iid] = uv_area.get(iid, 0) + abs(den) / 2
            if abs(den) < 1e-12:
                continue
            x0, x1 = int(max(min(p0.x, p1.x, p2.x) - 1, 0)), int(min(max(p0.x, p1.x, p2.x) + 1, R - 1))
            y0, y1 = int(max(min(p0.y, p1.y, p2.y) - 1, 0)), int(min(max(p0.y, p1.y, p2.y) + 1, R - 1))
            gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5)
            w0 = ((p1.y - p2.y) * (gx - p2.x) + (p2.x - p1.x) * (gy - p2.y)) / den
            w1 = ((p2.y - p0.y) * (gx - p2.x) + (p0.x - p2.x) * (gy - p2.y)) / den
            inside = (w0 >= 0) & (w1 >= 0) & (1 - w0 - w1 >= 0)
            sub = lab[y0:y1 + 1, x0:x1 + 1]
            over += int(np.sum(inside & (sub != 0) & (sub != iid)))
            sub[inside] = iid
    rep['uv_overlap_px'] = over
    rep['uv_coverage'] = round(float(np.mean(lab > 0)), 3)
    # smallest gap between islands: grow all islands 1 px per step until two meet
    cur, gap = np.pad(lab, 16), None
    for step in range(1, 12):
        nxt = cur.copy()
        clash = np.zeros_like(cur, bool)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                sh = np.roll(np.roll(cur, dy, 0), dx, 1)
                fill = (nxt == 0) & (sh != 0)
                nxt[fill] = sh[fill]
                clash |= (sh != 0) & (nxt != 0) & (sh != nxt)
        if clash.any():
            gap = 2 * (step - 1)
            break
        cur = nxt
    rep['uv_min_gap_px_approx'] = gap if gap else '>=22'
    dens = [math.sqrt(uv_area[i] / a3d[i]) for i in uv_area if a3d[i] > 2e-5]
    rep['texel_density_px_per_m'] = {'min': round(min(dens)), 'max': round(max(dens)), 'median': round(float(np.median(dens)))}
    bm.free()
    return rep


report = {'blender': bpy.app.version_string, 'fps': sc.render.fps, 'units': sc.unit_settings.system,
          'flower': validate(flower, FOOT), 'soil': validate(soil),
          'textures': {i.name: list(i.size) for i in bpy.data.images}}
zs = np.array([v.co.z for v in soil.data.vertices])
report['soil']['z_centre'] = round(min(abs(v.co.z) for v in soil.data.vertices if abs(v.co.x) < 1e-6 and abs(v.co.y) < 1e-6), 6)
report['soil']['z_max_cm'] = round(float(zs.max()) * 100, 3)
CHK = os.path.join(HERE, 'vorschau', 'blumen')
os.makedirs(CHK, exist_ok=True)
with open(os.path.join(CHK, 'blumen_check.json'), 'w') as fh:
    json.dump(report, fh, indent=1)
print('CHECK', json.dumps(report))
