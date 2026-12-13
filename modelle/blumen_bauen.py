# Builds the flowers of "Das Blumenbeet": FLW_Sunflower/Tulip/Bellflower/Daisy_Mesh and soil cell SOIL_Cell.
# blender -b --python modelle/blumen_bauen.py   (or exec(open(...).read()) via --python-expr)
# Metres, Z up, front faces -Y. Rebuilds everything from zero (fixed seeds), bakes the painted look
# into T_*_BaseColor.png and saves modelle/blumen/Flowers_Master_v005.blend (v001-v004 = earlier rounds).
import bpy, bmesh, math, os, random, json
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

random.seed(11)
# __file__ is unreliable when run via exec(); only trust it if it really is this script
_f = globals().get('__file__', '')
HERE = os.path.dirname(os.path.abspath(_f)) if _f.endswith('blumen_bauen.py') else r'C:/Claude/Schatztruhe-/modelle'
OUT = os.path.join(HERE, 'blumen')
TEX = os.path.join(OUT, 'textures')
os.makedirs(TEX, exist_ok=True)
BLEND = os.path.join(OUT, 'Flowers_Master_v005.blend')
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


# ======================= phase 2: tulip, bellflower, daisy =======================
# each species: own random stream, own collection, one mesh, MAT_<Name>_Plant / _Bloom, one 1024 atlas
for _n in ('FLW_Tulip', 'FLW_Bellflower', 'FLW_Daisy'):
    COLL[_n] = bpy.data.collections.new(_n)
    sc.collection.children.link(COLL[_n])
UP = Vector((0, 0, 1))


def surf(acc, rows, mat, part, out_dir):
    """Faces between consecutive corner rows (a row of length 1 is an apex). The whole surface gets one
    winding, chosen so the normals agree with out_dir(p) on average."""
    faces = []
    for a, b in zip(rows, rows[1:]):
        if len(a) == 1:
            faces += [[a[0], b[k + 1], b[k]] for k in range(len(b) - 1)]
        elif len(b) == 1:
            faces += [[a[k], a[k + 1], b[0]] for k in range(len(a) - 1)]
        else:
            faces += [[a[k], a[k + 1], b[k + 1], b[k]] for k in range(len(a) - 1)]
    score = 0.0
    for f in faces:
        p = [Vector(acc.v[c[0]]) for c in f]
        n = (p[2] - p[0]).cross(p[3] - p[1]) if len(p) == 4 else (p[1] - p[0]).cross(p[2] - p[0])
        score += n.dot(out_dir(sum(p, Vector()) / len(p)))
    for f in faces:
        acc.face(f[::-1] if score < 0 else f, mat, part)


def grid_uv(P, closed):
    """Metric unwrap of a grid of positions: v along the rows, u across (closed rows: around)."""
    n = len(P[0])
    mid = n // 2
    out, v = [], 0.0
    for i, row in enumerate(P):
        if i:
            if closed:
                v += sum((row[j] - P[i - 1][j]).length for j in range(n - 1)) / (n - 1)
            else:
                v += (row[mid] - P[i - 1][mid]).length
        u = [0.0] * n
        if closed:
            for j in range(1, n):
                u[j] = u[j - 1] + (row[j] - row[j - 1]).length
            u = [x - u[-1] / 2 for x in u]
        else:
            for j in range(mid + 1, n):
                u[j] = u[j - 1] + (row[j] - row[j - 1]).length
            for j in range(mid - 1, -1, -1):
                u[j] = u[j + 1] - (row[j + 1] - row[j]).length
        out.append([(x, v) for x in u])
    return out


def corner_rows(acc, P, PA, closed, reuse=None):
    UV = grid_uv(P, closed)
    rows = []
    for i, prow in enumerate(P):
        r = []
        for j, p in enumerate(prow):
            if closed and j == len(prow) - 1:
                vi = r[0][0]
            elif reuse is not None and reuse[i][j] is not None:
                vi = reuse[i][j]
            else:
                vi = acc.vert(p)
            r.append((vi, UV[i][j], PA[i][j]))
        rows.append(r)
    return rows


def add_apex(acc, rows, p, pa, at_start, vi=None):
    ref = rows[0] if at_start else rows[-1]
    cen = sum((Vector(acc.v[c[0]]) for c in ref), Vector()) / len(ref)
    d = (Vector(p) - cen).length
    us = [c[1][0] for c in ref]
    uv = ((min(us) + max(us)) / 2, ref[0][1][1] + (-d if at_start else d))
    apex = [(acc.vert(p) if vi is None else vi, uv, pa)]
    return [apex] + rows if at_start else rows + [apex]


def open_sheet(acc, rows_s, ncols, fn, mat, part, rnd, out_dir):
    """Open strip from the base row to a single tip vertex, fn(s, t) -> position."""
    ts = [-1 + 2 * j / ncols for j in range(ncols + 1)]
    P = [[fn(s, t) for t in ts] for s in rows_s]
    PA = [[(s, (t + 1) / 2, rnd) for t in ts] for s in rows_s]
    rows = add_apex(acc, corner_rows(acc, P, PA, False), fn(1.0, 0.0), (1.0, .5, rnd), False)
    surf(acc, rows, mat, part, out_dir)


def blade(acc, rng, S, az, L, W, el, droop, fold, nrows, ncols, lobes=0, depth=0.0):
    """Narrow leaf from the stem axis point S; lobes > 0 cuts pinnate notches into both margins."""
    az = math.radians(az)
    dh = Vector((math.cos(az), math.sin(az), 0))
    side = Vector((-math.sin(az), math.cos(az), 0))
    twist, wave, rnd = rng.uniform(-.12, .12), rng.uniform(.0003, .0007), rng.random()

    def fn(s, t):
        w = W * math.sin(math.pi * (.1 + .9 * s)) ** .6 * (1 + .12 * (1 - s))
        if lobes:
            w *= 1 - depth * (0.5 + 0.5 * math.cos(2 * math.pi * (lobes * s + .5))) ** 3 * smoothstep(.04, .16, s)
        x = w * t
        z = L * (el * s - droop * s * s) + fold * abs(x) + wave * math.sin(5 * math.pi * s) * t * t + twist * x * s
        return S + dh * (L * s) + side * x + UP * z
    open_sheet(acc, [i / nrows for i in range(nrows)], ncols, fn, 0, 8, rnd, lambda p: UP)


def clamp_ground(acc, follow_mound=False):
    # z >= 0; with follow_mound low leaves may lie on the soil hill: 6 mm above its slope (clear of the clumps)
    def floor(x, y):
        if not follow_mound:
            return 0.0
        q = min(math.hypot(x, y) / .092, 1.0)
        return min(0.0, -H_EDGE * q * q * (3 - 2 * q) + .006)
    acc.v = [(x, y, max(z, floor(x, y))) for x, y, z in acc.v]


def rosette(acc, rng, n, L, W, lobes=0, depth=0.0, az0=0.0):
    # basal leaves fanning out low and lying on the soil hill
    for i in range(n):
        az = az0 + 360 * i / n + rng.uniform(-12, 12)
        r = math.radians(az)
        blade(acc, rng, Vector((math.cos(r) * .0015, math.sin(r) * .0015, .003)), az, L * rng.uniform(.9, 1.08), W * rng.uniform(.92, 1.08), .32, .75, .18,
              4 * lobes + 4 if lobes else 12, 4, lobes, depth)


# ---------- tulip ----------
# part ids: 1 stem, 3 outer petals outside, 6 inner petals outside, 4 petal insides, 5 pistil, 8 leaf
def build_tulip(mats):
    rng = random.Random(31)
    acc = Acc()
    A = Vector((math.sin(math.radians(4)), -math.sin(math.radians(TULIP_TILT)), math.cos(math.radians(TULIP_TILT)))).normalized()
    ex = (Vector((1, 0, 0)) - A * A.x).normalized()
    ey = A.cross(ex)
    Q = Vector((0.004, -0.010, 0.126))        # cup base
    HC = 0.073                                # cup height (round 3: cup 22 % larger)
    CS = 1.22
    SP = [Vector((0, 0, 0)), Vector((0, 0, 0.05)), Q - A * 0.045, Q + A * 0.003]
    ts = [i / 17 for i in range(18)]
    tube(acc, [bezier(*SP, t) for t in ts],
         [0.0046 - 0.0010 * u + 0.0042 * smoothstep(.86, 1, u) + 0.0013 * (1 - smoothstep(0, .06, u)) for u in ts], 8, 0, 1, .5)

    def cup_r(s):                             # egg profile
        if s < .45:                           # narrow base sits inside the stem bulb
            return CS * (.0040 + .0166 * math.sin(math.pi / 2 * s / .45) ** .75)
        return CS * (.0206 - .0066 * smoothstep(.45, 1.0, s) ** 1.25)   # top a little more open

    def radial(p):
        d = p - Q
        return d - A * d.dot(A)
    S_ROWS = (0, .05, .11, .18, .26, .35, .45, .55, .65, .74, .82, .89, .95)
    NCP = 10
    tcols = [-1 + 2 * j / NCP for j in range(NCP + 1)]

    def petal(phi, inner):
        Hk = (.965 if inner else 1.0) * rng.uniform(.96, 1.04)
        HW = math.radians(55 if inner else 58) * rng.uniform(.95, 1.05)
        k = .905 if inner else 1.0
        phi += math.radians(rng.uniform(-3, 3))
        flare = (.0010 if inner else .0032) * rng.uniform(.8, 1.2)
        lean = rng.uniform(-.05, .05)
        rnd = rng.random()

        def fn(s, t):
            hw = HW * (.55 + .45 * math.sin(math.pi / 2 * min(s / .4, 1))) * math.sqrt(max(1 - smoothstep(.6, 1, s) ** 2, 0))
            a = phi + t * hw + lean * s * s
            r = k * cup_r(s) * (1 + .07 * (1 - t * t)) + flare * smoothstep(.8, 1, s) ** 2
            return Q + A * (-.0012 + Hk * HC * s) + (ex * math.cos(a) + ey * math.sin(a)) * r

        def thick(s, t):
            return .045 * cup_r(s) * math.sqrt(max(1 - t * t, 0)) * smoothstep(0, .12, s) * (1 - smoothstep(.85, 1, s))
        edge = lambda i, j: i == 0 or j in (0, NCP)
        Po = [[fn(s, t) for t in tcols] for s in S_ROWS]
        PA = [[(s, (t + 1) / 2, rnd) for t in tcols] for s in S_ROWS]
        Pi = [[p if edge(i, j) else p - radial(p).normalized() * thick(S_ROWS[i], tcols[j]) for j, p in enumerate(row)]
              for i, row in enumerate(Po)]
        outer = corner_rows(acc, Po, PA, False)
        reuse = [[c[0] if edge(i, j) else None for j, c in enumerate(row)] for i, row in enumerate(outer)]
        inside = corner_rows(acc, Pi, PA, False, reuse)
        outer = add_apex(acc, outer, fn(1.0, 0.0), (1.0, .5, rnd), False)
        inside = add_apex(acc, inside, fn(1.0, 0.0), (1.0, .5, rnd), False, vi=outer[-1][0][0])
        surf(acc, outer, 1, 6 if inner else 3, radial)
        surf(acc, inside, 1, 4, lambda p: -radial(p))
    for i in range(3):
        petal(2 * math.pi * (i + .5) / 3 + .3, True)
    for i in range(3):
        petal(2 * math.pi * i / 3 + .3, False)
    # pistil with a fat stigma, just visible through the opening
    tube(acc, [Q + A * (0.002 + 0.024 * x) for x in (0, .25, .5, .75, .9, 1.0)],
         [.0020, .0018, .0016, .0017, .0029, .0022], 6, 1, 5, .5, seam=ex)

    # two long, broad leaves clasping the stem base, arching out, slightly wavy
    def leaf(az, L, W, lean0, lean1, wave):
        rnd = rng.random()
        az = math.radians(az)
        dh = Vector((math.cos(az), math.sin(az), 0))
        side = Vector((-math.sin(az), math.cos(az), 0))
        R0, NS = .0042, 80
        ang = [lean0 + (lean1 - lean0) * (i / NS) ** 1.6 for i in range(NS + 1)]
        cl = [dh * R0 + UP * .0008]
        for i in range(NS):
            a = (ang[i] + ang[i + 1]) / 2
            cl.append(cl[-1] + (dh * math.sin(a) + UP * math.cos(a)) * L / NS)
        twist = rng.uniform(-.1, .1)

        def fn(s, t):
            i = min(int(s * NS), NS - 1)
            f = s * NS - i
            c = cl[i].lerp(cl[i + 1], f)
            a = ang[i] + (ang[i + 1] - ang[i]) * f
            nad = -dh * math.cos(a) + UP * math.sin(a)          # upper (inner) face of the leaf
            w = W * (.48 + .52 * math.sin(math.pi / 2 * min(s / .3, 1))) * math.sqrt(max(1 - smoothstep(.55, 1, s) ** 2, 0))
            x = w * t
            kap = (1 / R0) * (1 - smoothstep(0, .3, s)) + 16 * smoothstep(0, .3, s)   # wraps the stem, then a soft U
            p = c + side * (math.sin(kap * x) / kap) + nad * ((1 - math.cos(kap * x)) / kap)
            return p + nad * (wave * math.sin(2 * math.pi * 3.2 * s) * t * t * smoothstep(.1, .3, s) + twist * x * s)
        open_sheet(acc, (0, .04, .09, .15, .22, .3, .38, .46, .54, .62, .7, .78, .85, .91, .96), 6, fn, 0, 8, rnd,
                   lambda p: UP - dh)
    leaf(160, .118, .0160, math.radians(10), math.radians(78), .0012)
    leaf(-28, .100, .0150, math.radians(8), math.radians(70), .0010)
    clamp_ground(acc)
    return make_object('FLW_Tulip_Mesh', acc, mats, COLL['FLW_Tulip'])


# ---------- bellflower ----------
# part ids: 1 stem, 2 pedicel, 3 bell outside, 4 bell inside, 7 sepal, 8 leaf
def build_bellflower(mats):
    rng = random.Random(41)
    acc = Acc()
    SP = [Vector((0, 0, 0)), Vector((-.012, 0, .13)), Vector((.010, -.006, .285)), Vector((.074, -.014, .150))]
    NR = 30
    ts = [i / (NR - 1) for i in range(NR)]
    tube(acc, [bezier(*SP, t) for t in ts], [.0044 - .0019 * u + .0014 * (1 - smoothstep(0, .05, u)) for u in ts], 8, 0, 1, .5)
    NC = 30                                   # 5 lobes x 6 columns
    S_OUT = (0, .12, .26, .42, .58, .72, .83, .91, .96, 1.0)
    S_IN = (1.0, .93, .82, .62, .38)
    ks = [2 * math.pi * j / NC for j in range(NC + 1)]

    def bell(u, sig, az, elev, plen):
        rnd = rng.random()
        S = bezier(*SP, u)
        az = math.radians(az + rng.uniform(-6, 6))
        elev = math.radians(elev + rng.uniform(-4, 4))
        hd = Vector((math.cos(az), math.sin(az), 0))
        M = hd * math.cos(elev) - UP * math.sin(elev)          # bell axis, base -> mouth
        E = S - UP * plen + hd * plen * .35
        pp = [bezier(S, S - UP * plen * .4, E - M * plen * .4, E + M * .0018, x) for x in (0, .25, .5, .75, 1)]
        tube(acc, pp, [.0019, .0016, .0014, .0014, .0015], 6, 0, 2, rnd, seam=hd)
        Lb, Rm = .040 * sig, .0200 * sig
        bx = M.cross(UP).normalized()
        by = M.cross(bx)
        th0 = rng.uniform(0, 2 * math.pi / 5)

        def P(s, k):                          # k: angle from a lobe tip
            lam = (.5 + .5 * math.cos(5 * k)) ** 1.5
            ax = Lb * (s - .26 * (1 - lam) * smoothstep(.5, 1, s) * s) - Lb * .10 * smoothstep(.82, 1, s) ** 2 * lam
            r = Rm * (.2 + .8 * math.sin(math.pi / 2 * s) ** 1.1) + Rm * .45 * smoothstep(.7, 1, s) ** 2 * (.5 + .5 * lam)
            return E + M * ax + (bx * math.cos(k + th0) + by * math.sin(k + th0)) * r

        def radial(p):
            d = p - E
            return d - M * d.dot(M)
        e = 1e-4
        sgn = 1 if (P(.52, 0) - P(.48, 0)).cross(P(.5, e) - P(.5, -e)).dot(radial(P(.5, 0))) > 0 else -1

        def normal(s, k):
            return (P(min(s + e, 1), k) - P(max(s - e, 0), k)).cross(P(s, k + e) - P(s, k - e)).normalized() * sgn
        thick = lambda s: .0008 * sig * smoothstep(1.0, .92, s)
        Po = [[P(s, k) for k in ks] for s in S_OUT]
        outer = corner_rows(acc, Po, [[(s, j / NC, rnd) for j in range(NC + 1)] for s in S_OUT], True)
        outer = add_apex(acc, outer, E - M * .0008, (0.0, .5, rnd), True)
        Pi = [[P(s, k) - normal(s, k) * thick(s) for k in ks] for s in S_IN]
        reuse = [[c[0] for c in outer[-1]]] + [[None] * (NC + 1) for _ in S_IN[1:]]
        inside = corner_rows(acc, Pi, [[(s, j / NC, rnd) for j in range(NC + 1)] for s in S_IN], True, reuse)
        inside = add_apex(acc, inside, E + M * Lb * .22, (.2, .5, rnd), False)
        surf(acc, outer, 1, 3, radial)
        surf(acc, inside, 1, 4, lambda p: -radial(p))
        # five small sepals between the lobes, bent back over the bell top
        for i in range(5):
            k = math.pi / 5 + 2 * math.pi * i / 5 + rng.uniform(-.1, .1)
            rd = bx * math.cos(k + th0) + by * math.sin(k + th0)
            d = (rd * .55 + M * .45).normalized()
            side = M.cross(rd).normalized()
            base = P(.06, k) - rd * .0006
            Ls, Ws = .0062 * sig, .0019 * sig

            def fn(s, t, base=base, d=d, side=side, rd=rd, Ls=Ls, Ws=Ws):
                w = Ws * math.sqrt(max(1 - s * s, 0)) * (.75 + .25 * math.sin(math.pi * s))
                return base + d * (Ls * s) + side * (w * t) + rd * (Ls * .25 * s * s)
            open_sheet(acc, (0, .35, .7), 2, fn, 0, 7, rnd, lambda p, rd=rd: rd)
    for args in BELLS:
        bell(*args)
    rosette(acc, rng, 5, .056, .0105, az0=20)
    for u, az, L, W in ((.10, 200, .050, .0090), (.19, -15, .046, .0085), (.28, 130, .040, .0078), (.36, -60, .034, .0068)):
        blade(acc, rng, bezier(*SP, u), az, L, W, .6, .55, .2, 10, 4)
    clamp_ground(acc, follow_mound=True)
    return make_object('FLW_Bellflower_Mesh', acc, mats, COLL['FLW_Bellflower'])


# ---------- daisy ----------
# part ids: 1 stem, 3 ray, 5 disc, 6 involucre (head back), 8 leaf
def build_daisy(mats):
    rng = random.Random(51)
    acc = Acc()
    el = math.radians(47)                     # disc faces the 45 deg AR camera
    n = Vector((0, -math.cos(el), math.sin(el)))
    HS = 1.18                                 # head scale (round 2: more presence in the bed)
    xh = Vector((1, 0, 0))
    yh = n.cross(xh)
    MHd = Matrix((xh, yh, n)).transposed()
    CD = Vector((-0.004, -0.014, 0.138))
    HLd = lambda x, y, z: CD + MHd @ Vector((x, y, z))
    B = CD - n * .007 * HS
    SP = [Vector((0, 0, 0)), Vector((0, 0, .05)), B - n * .03, B]
    ts = [i / 19 for i in range(20)]
    tube(acc, [bezier(*SP, t) for t in ts],
         [.0036 - .0008 * u + .0014 * smoothstep(.88, 1, u) + .0012 * (1 - smoothstep(0, .06, u)) for u in ts], 8, 0, 1, .5)
    # head: domed disc (planar UV) and green involucre cup, sharing the rim ring
    Rc, Hd, NSG = .0092 * HS, .0045 * HS, 20
    ks = [2 * math.pi * j / NSG for j in range(NSG + 1)]
    ring = lambda r, z: [HLd(r * math.cos(k), r * math.sin(k), z) for k in ks]
    front_q = (.25, .45, .62, .77, .89, 1.0)
    front = []
    for q in front_q:
        row = []
        for j, k in enumerate(ks):
            x, y = Rc * q * math.cos(k), Rc * q * math.sin(k)
            vi = row[0][0] if j == NSG else acc.vert(HLd(x, y, Hd * (1 - q * q) ** .8))
            row.append((vi, (x, y), ((q * math.cos(k) + 1) / 2, (q * math.sin(k) + 1) / 2, 0.0)))
        front.append(row)
    rim_ids = [c[0] for c in front[-1]]
    front = [[(acc.vert(HLd(0, 0, Hd)), (0.0, 0.0), (.5, .5, 0.0))]] + front
    surf(acc, front, 1, 5, lambda p: p - (CD - n * .005))
    back_prof = [(r * HS, z * HS) for r, z in ((.0104, -.0012), (.0100, -.0036), (.0084, -.0058), (.0058, -.0074), (.0030, -.0083))]
    Pb = [ring(Rc, 0.0)] + [ring(r, z) for r, z in back_prof]
    PAb = [[(i / len(Pb), j / NSG, .5) for j in range(NSG + 1)] for i in range(len(Pb))]
    back = corner_rows(acc, Pb, PAb, True, [rim_ids] + [[None] * (NSG + 1) for _ in back_prof])
    back = add_apex(acc, back, HLd(0, 0, -.0086 * HS), (1.0, .5, .5), False)
    surf(acc, back, 0, 6, lambda p: p - CD)
    # 21 narrow rays, alternately a hair higher so neighbours never fight
    for i in range(21):
        phi = 2 * math.pi * i / 21 + rng.uniform(-.03, .03)
        L, W = .026 * HS * rng.uniform(.93, 1.07), .0026 * rng.uniform(.93, 1.07)
        lift, droop = .10 * rng.uniform(.8, 1.2), .17 * rng.uniform(.85, 1.15)
        zb = .0001 + (.00035 if i % 2 else 0)
        twist, bend = rng.uniform(-.15, .15), rng.uniform(-.05, .05)
        d = Vector((math.cos(phi), math.sin(phi), 0))
        td = Vector((-math.sin(phi), math.cos(phi), 0))

        def fn(s, t, L=L, W=W, lift=lift, droop=droop, zb=zb, twist=twist, bend=bend, d=d, td=td):
            w = W * (.38 + .62 * math.sin(math.pi / 2 * min(s / .25, 1))) * max(1 - smoothstep(.78, 1, s) ** 2.5, 0) ** .5
            z = zb + L * (lift * s - droop * s * s) + .3 * w * abs(t) + twist * t * w
            return HLd(*(d * (.0080 * HS + s * L) + td * (t * w + bend * L * s * s) + Vector((0, 0, z))))
        open_sheet(acc, (0, .12, .26, .42, .58, .72, .84, .92, .97), 2, fn, 1, 3, rng.random(), lambda p: n)
    # pinnate, narrow leaves along the lower stem
    rosette(acc, rng, 6, .058, .0105, 5, .45, az0=10)
    for u, az, L, W, lobes in ((.16, 205, .048, .0090, 5), (.27, -20, .044, .0084, 4), (.38, 115, .038, .0074, 4),
                               (.50, -65, .030, .0062, 3), (.62, 160, .023, .0050, 3)):
        blade(acc, rng, bezier(*SP, u), az, L, W, .45, .5, .15, 4 * lobes + 4, 4, lobes, .5)
    clamp_ground(acc, follow_mound=True)
    return make_object('FLW_Daisy_Mesh', acc, mats, COLL['FLW_Daisy'])


TULIP_TILT = 18                               # cup axis, deg towards the viewer (see report)
BELLS = ((.40, 1.0, -135, 40, .012), (.65, .82, -80, 45, .010), (.88, .72, -65, 50, .009), (.99, .58, -95, 70, .007))
MATS2 = {k: (new_material(f'MAT_{k}_Plant'), new_material(f'MAT_{k}_Bloom')) for k in ('Tulip', 'Bellflower', 'Daisy')}
tulip = build_tulip(list(MATS2['Tulip']))
bellflower = build_bellflower(list(MATS2['Bellflower']))
daisy = build_daisy(list(MATS2['Daisy']))
for _o in (tulip, bellflower, daisy):
    pack_uvs(_o)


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


# ---------- phase 2 paint ----------
def paint_setup(PA, PB, base):
    part = np.rint(PB[:, :, 0] * 10).astype(int)
    tt = PA[:, :, 1] * 2 - 1
    return PA[:, :, 0], tt, np.abs(tt), PA[:, :, 2], part, np.zeros(PA.shape, np.float32) + hexc(base)


def put(col, m, g):
    col[m] = g[m]


def paint_tulip(PA, PB):
    s, tt, at, rnd, part, col = paint_setup(PA, PB, '#4f7a48')
    g = lerp(hexc('#355c34'), hexc('#6c9a5c'), sstep(0, 1, s))
    put(col, part == 1, g * (1 - .05 * (0.5 + 0.5 * np.cos(2 * np.pi * 4 * tt)) ** 4)[..., None])
    # glaucous blue-green leaves: lighter than the red cup in grey, cool against warm
    k = np.clip(.6 * s + .4 * at, 0, 1)
    g = lerp(hexc('#2a4a32'), hexc('#456a48'), sstep(0, .6, k))
    g = lerp(g, hexc('#62845a'), sstep(.6, 1.05, k) * .55)
    g = lerp(g, hexc('#76986c'), np.exp(-(tt / .07) ** 2) * (1 - .5 * s) * .45)
    g = g * (1 - .045 * (0.5 + 0.5 * np.cos(2 * np.pi * 4.5 * tt)) ** 6)[..., None] * (.96 + .08 * rnd)[..., None]
    put(col, part == 8, g)
    for pid, dark in ((3, 1.0), (6, .93)):
        g = lerp(hexc('#6a0c18'), hexc('#d61c24'), sstep(0, .18, s))   # dark red only at the base
        g = lerp(g, hexc('#f0302b'), sstep(.18, .55, s))
        g = lerp(g, hexc('#ff5638'), sstep(.6, 1, s))
        g = lerp(g, hexc('#ff7a48'), sstep(.7, 1, at) * sstep(.45, .95, s) * .35)
        g = g * (1 - .06 * (0.5 + 0.5 * np.cos(2 * np.pi * 5 * tt)) ** 6 * sstep(.05, .3, s))[..., None]
        put(col, part == pid, g * (dark * (.96 + .08 * rnd))[..., None])
    g = lerp(hexc('#f7cc3e'), hexc('#ee6a2c'), sstep(.14, .36, s))         # yellow inside, seen from above
    put(col, part == 4, lerp(g, hexc('#d62228'), sstep(.32, .6, s)))
    put(col, part == 5, lerp(hexc('#b9b56a'), hexc('#e8e29a'), sstep(.3, 1, s)))
    return col


def paint_green(col, s, tt, at, rnd, part, stem_ids=(1, 2)):
    m = np.isin(part, stem_ids)
    put(col, m, lerp(hexc('#2c5a1d'), hexc('#5f9536'), sstep(0, 1, s)))
    k = np.clip(.55 * s + .45 * at, 0, 1)
    g = lerp(hexc('#285619'), hexc('#3f7d27'), sstep(0, .55, k))
    g = lerp(g, hexc('#6ea53c'), sstep(.55, 1.05, k))
    g = lerp(g, hexc('#a5cf6a'), np.exp(-(tt / .09) ** 2) * (1 - .6 * s) * .7)
    put(col, part == 8, g * (.95 + .1 * rnd)[..., None])


def paint_bellflower(PA, PB):
    s, tt, at, rnd, part, col = paint_setup(PA, PB, '#4c7f2c')
    paint_green(col, s, tt, at, rnd, part)
    put(col, part == 7, lerp(hexc('#356a20'), hexc('#7fb446'), sstep(0, 1, s)))
    lobe = 0.5 + 0.5 * np.cos(2 * np.pi * 5 * PA[:, :, 1])
    g = lerp(hexc('#2c2170'), hexc('#4a3db0'), sstep(0, .3, s))
    g = lerp(g, hexc('#6b5bd4'), sstep(.25, .75, s))
    g = lerp(g, hexc('#b3a3ef'), sstep(.74, 1, s) * (.55 + .45 * lobe))   # light lilac rims
    g = g * (1 - .10 * lobe ** 40 * sstep(.1, .3, s) - .12 * (1 - lobe) ** 40 * sstep(.05, .5, s))[..., None]
    put(col, part == 3, g * (.95 + .1 * rnd)[..., None])
    g = lerp(hexc('#22185a'), hexc('#46389e'), sstep(.3, .85, s))
    g = lerp(g, hexc('#7c6cd0'), lobe ** 30 * sstep(.4, .9, s) * .5)
    put(col, part == 4, lerp(g, hexc('#a391e2'), sstep(.88, 1, s)))
    return col


def paint_daisy(PA, PB):
    s, tt, at, rnd, part, col = paint_setup(PA, PB, '#3c7426')
    paint_green(col, s, tt, at, rnd, part)
    # rays: white with a cool blue-grey shadow at the base, never above ~0.85
    g = lerp(hexc('#9aa5b6'), hexc('#c5cbd4'), sstep(0, .35, s))
    g = lerp(g, hexc('#d9d7cf'), sstep(.3, .85, s))
    g = g * (1 - .05 * np.exp(-(tt / .15) ** 2) * sstep(.1, .4, s))[..., None] * (.97 + .03 * rnd)[..., None]
    put(col, part == 3, np.minimum(g, .851))
    x, y = PA[:, :, 0] * 2 - 1, PA[:, :, 1] * 2 - 1
    rr, th = np.sqrt(x * x + y * y), np.arctan2(y, x)
    lr = np.log(np.maximum(rr, .02))
    flor = (0.5 + 0.5 * np.cos(13 * (th + 1.3 * lr))) * (0.5 + 0.5 * np.cos(21 * (th - .8 * lr)))
    g = lerp(hexc('#c98a08'), hexc('#e9ad12'), sstep(1.0, .55, rr))
    g = lerp(g, hexc('#f5c829'), sstep(.7, .15, rr) * .6)
    g = lerp(g, hexc('#b9a51e'), sstep(.16, .02, rr) * .45)
    g = lerp(g, hexc('#f8d64a'), sstep(.35, .75, flor) * sstep(.12, .25, rr) * .35)
    put(col, part == 5, g * (1 - .1 * sstep(.4, 0, flor) * sstep(.12, .25, rr))[..., None])
    g = lerp(hexc('#5f9a3c'), hexc('#2f5c20'), sstep(0, 1, s))
    put(col, part == 6, g * (1 - .1 * (0.5 + 0.5 * np.cos(2 * np.pi * 16 * PA[:, :, 1])) ** 3)[..., None])
    return col


def bake_paint(ob, mats, paint, tex):
    world.light_settings.distance = 0.025
    pa = bake(ob, mats, 'EMIT', 'PA')
    pb = bake(ob, mats, 'EMIT', 'PB')
    ao = bake(ob, mats, 'AO', samples=128)[:, :, 0]
    return save_png(tex, apply_ao(paint(pa, pb), ao, .18))


IMG2 = {'Tulip': bake_paint(tulip, MATS2['Tulip'], paint_tulip, 'T_Tulip_BaseColor'),
        'Bellflower': bake_paint(bellflower, MATS2['Bellflower'], paint_bellflower, 'T_Bellflower_BaseColor'),
        'Daisy': bake_paint(daisy, MATS2['Daisy'], paint_daisy, 'T_Daisy_BaseColor')}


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
for k, rough in (('Tulip', .55), ('Bellflower', .60), ('Daisy', .65)):
    final_material(MATS2[k][0], IMG2[k], 0.65)
    final_material(MATS2[k][1], IMG2[k], rough)
for ob in (tulip, bellflower, daisy):
    for a in ('PA', 'PB'):
        ob.data.attributes.remove(ob.data.attributes[a])
    ob.hide_render = True                     # all four stand at the origin: only the sunflower renders by default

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
for _n in ('FLW_Tulip', 'FLW_Bellflower', 'FLW_Daisy'):
    bpy.context.view_layer.layer_collection.children[_n].hide_viewport = True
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
          'flower': validate(flower, FOOT), 'soil': validate(soil), 'tulip': validate(tulip, FOOT),
          'bellflower': validate(bellflower, FOOT), 'daisy': validate(daisy, FOOT),
          'textures': {i.name: list(i.size) for i in bpy.data.images}}
zs = np.array([v.co.z for v in soil.data.vertices])
report['soil']['z_centre'] = round(min(abs(v.co.z) for v in soil.data.vertices if abs(v.co.x) < 1e-6 and abs(v.co.y) < 1e-6), 6)
report['soil']['z_max_cm'] = round(float(zs.max()) * 100, 3)
CHK = os.path.join(HERE, 'vorschau', 'blumen')
os.makedirs(CHK, exist_ok=True)
with open(os.path.join(CHK, 'blumen_check.json'), 'w') as fh:
    json.dump(report, fh, indent=1)
print('CHECK', json.dumps(report))
