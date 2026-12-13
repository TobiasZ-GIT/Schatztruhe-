# Phase 3: rig + animation of the sunflower on top of Flowers_Master_v005.blend.
# blender -b modelle/blumen/Flowers_Master_v005.blend --python modelle/blumen_rig.py [-- GLB_TEST_PATH]
# Geometry, UVs and textures stay untouched: only vertex groups, one Armature modifier and the parent are added.
# Clips (30 fps): Sunflower_Grow 0-60, Sunflower_Idle 0-90 (loop), Sunflower_Win 0-54, as NLA tracks Grow / Idle / Win.
# Saves modelle/blumen/Flowers_Master_v008.blend (v006/v007 = earlier rig rounds) and writes vorschau/blumen/rig_check.json.
import bpy, math, os, sys, json
import numpy as np
from mathutils import Vector, Quaternion

HERE = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else r'C:/Claude/Schatztruhe-/modelle'
if not os.path.isfile(os.path.join(HERE, 'blumen_bauen.py')):
    HERE = r'C:/Claude/Schatztruhe-/modelle'
OUT = os.path.join(HERE, 'blumen')
BLEND = os.path.join(OUT, 'Flowers_Master_v008.blend')
CHK = os.path.join(HERE, 'vorschau', 'blumen')
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
GLB_TEST = args[0] if args else None
assert os.path.basename(bpy.data.filepath) == 'Flowers_Master_v005.blend', 'run on Flowers_Master_v005.blend'
bpy.context.preferences.filepaths.save_version = 0      # no .blend1 next to the deliverable

sc = bpy.context.scene
sc.render.fps, sc.render.fps_base = 30, 1.0
mesh_ob = bpy.data.objects['FLW_Sunflower_Mesh']
me = mesh_ob.data
coll = bpy.data.collections['FLW_Sunflower']
FOOT = 0.19


def smoothstep(a, b, x):
    t = min(max((x - a) / (b - a), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def bezier(p0, p1, p2, p3, t):
    u = 1 - t
    return p0 * u ** 3 + p1 * 3 * u * u * t + p2 * 3 * u * t * t + p3 * t ** 3


# same construction values as blumen_bauen.py (sunflower)
ELEV = math.radians(38)
n_h = Vector((0, -math.cos(ELEV), math.sin(ELEV)))
C = Vector((0.002, -0.016, 0.214))
B_end = C - n_h * 0.012
P = [Vector((0, 0, 0)), Vector((0, 0, 0.085)), B_end - n_h * 0.045, B_end]
NS = 400
stem_pts = [bezier(*P, i / NS) for i in range(NS + 1)]
arc = [0.0]
for i in range(NS):
    arc.append(arc[-1] + (stem_pts[i + 1] - stem_pts[i]).length)
arc = [a / arc[-1] for a in arc]


def stem_at_arc(a):
    i = int(np.searchsorted(arc, a))
    i = min(max(i, 1), NS)
    f = (a - arc[i - 1]) / max(arc[i] - arc[i - 1], 1e-12)
    return stem_pts[i - 1].lerp(stem_pts[i], f)


def nearest_arc(p):
    d = [(q - p).length_squared for q in stem_pts]
    return arc[int(np.argmin(d))]


# ---------- parts of the mesh: connected components ----------
co = [v.co.copy() for v in me.vertices]
parent = list(range(len(co)))


def find(a):
    while parent[a] != a:
        parent[a] = parent[parent[a]]
        a = parent[a]
    return a


comp_mat = {}
for p in me.polygons:
    vs = list(p.vertices)
    for v in vs[1:]:
        parent[find(v)] = find(vs[0])
for p in me.polygons:
    comp_mat.setdefault(find(p.vertices[0]), set()).add(p.material_index)
comps = {}
for v in range(len(co)):
    comps.setdefault(find(v), []).append(v)
assert len(comps) == 38, len(comps)
stem_c = find(min(range(len(co)), key=lambda v: co[v].length))
head_c = find(min(range(len(co)), key=lambda v: (co[v] - C).length))
petals, bracts, leaf_parts = [], [], []
for r, vs in comps.items():
    if r in (stem_c, head_c):
        continue
    cen = sum((co[v] for v in vs), Vector()) / len(vs)
    if comp_mat[r] == {1}:
        petals.append(vs)
    elif (cen - C).length < 0.05:
        bracts.append(vs)
    else:
        leaf_parts.append(vs)
assert len(petals) == 18 and len(bracts) == 12 and len(leaf_parts) == 6, (len(petals), len(bracts), len(leaf_parts))

# leaves: pair petiole (small) and blade (large) by direction from the stem
leaves = []
for vs in sorted(leaf_parts, key=len, reverse=True)[:3]:
    leaves.append({'blade': vs})
for vs in sorted(leaf_parts, key=len)[:3]:
    cen = sum((co[v] for v in vs), Vector()) / len(vs)
    best = min(leaves, key=lambda L: (sum((co[v] for v in L['blade']), Vector()) / len(L['blade']) - cen).length)
    best['petiole'] = vs
for L in leaves:
    base_v = min(L['petiole'], key=lambda v: (co[v] - stem_at_arc(nearest_arc(co[v]))).length)
    L['arc'] = nearest_arc(co[base_v])
    L['S'] = stem_at_arc(L['arc'])
    far = max(L['blade'], key=lambda v: (co[v] - L['S']).length)
    L['tip'] = co[far]
leaves.sort(key=lambda L: L['arc'])

# petals: base = vertex nearest the head centre, tip = farthest; numbered around the head
x_h = Vector((1, 0, 0))
y_h = n_h.cross(x_h)
for i, vs in enumerate(petals):
    base = min(vs, key=lambda v: (co[v] - C).length)
    tip = max(vs, key=lambda v: (co[v] - C).length)
    petals[i] = {'v': vs, 'base': co[base], 'tip': co[tip]}
petals.sort(key=lambda p: math.atan2((p['tip'] - C).dot(y_h), (p['tip'] - C).dot(x_h)) % (2 * math.pi))
for p in petals:
    p['front'] = (p['base'] - C).dot(n_h) > 0      # front ring sits 2 mm in front of the back ring
for i, vs in enumerate(bracts):
    base = min(vs, key=lambda v: (co[v] - C).length)
    tip = max(vs, key=lambda v: (co[v] - C).length)
    bracts[i] = {'v': vs, 'base': co[base], 'tip': co[tip]}
bracts.sort(key=lambda p: math.atan2((p['tip'] - C).dot(y_h), (p['tip'] - C).dot(x_h)) % (2 * math.pi))

# ---------- armature ----------
NSTEM = 5
arm = bpy.data.armatures.new('FLW_Sunflower_Rig')
rig = bpy.data.objects.new('FLW_Sunflower_Rig', arm)
coll.objects.link(rig)
for o in bpy.data.objects:
    if o.name in bpy.context.view_layer.objects:
        o.select_set(False)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
eb = arm.edit_bones


def bone(name, head, tail, par=None, roll_ref=Vector((0, -1, 0))):
    b = eb.new(name)
    b.head, b.tail = head, tail
    b.align_roll(roll_ref)
    b.parent = eb[par] if par else None
    b.use_connect = False
    b.use_deform = True
    return name


bone('root', Vector((0, 0, 0)), Vector((0, 0, 0.03)))
stem_names = []
for k in range(NSTEM):
    stem_names.append(bone(f'stem_{k + 1:02d}', stem_at_arc(k / NSTEM), stem_at_arc((k + 1) / NSTEM),
                           stem_names[-1] if stem_names else 'root'))
bone('head', B_end, C + n_h * 0.012, stem_names[-1], roll_ref=y_h)
leaf_names = []
for i, L in enumerate(leaves):
    seg = min(int(L['arc'] * NSTEM), NSTEM - 1)
    L['name'] = bone(f'leaf_{i + 1:02d}', L['S'], L['S'] + (L['tip'] - L['S']) * 0.8, stem_names[seg])
    leaf_names.append(L['name'])
petal_names = []
for i, p in enumerate(petals):
    p['name'] = bone(f'petal_{i + 1:02d}', p['base'], p['tip'], 'head', roll_ref=n_h)
    petal_names.append(p['name'])
bract_names = []
for i, p in enumerate(bracts):
    p['name'] = bone(f'bract_{i + 1:02d}', p['base'], p['tip'], 'head', roll_ref=n_h)
    bract_names.append(p['name'])
bpy.ops.object.mode_set(mode='OBJECT')
BONES = ['root'] + stem_names + ['head'] + leaf_names + petal_names + bract_names

# ---------- weights ----------
W = [dict() for _ in co]


def stem_weights(a):
    mids = [(k + .5) / NSTEM for k in range(NSTEM)]
    if a <= mids[0]:
        w = {stem_names[0]: 1.0}
    elif a >= mids[-1]:
        w = {stem_names[-1]: 1.0}
    else:
        k = int((a - mids[0]) * NSTEM)
        f = (a - mids[k]) * NSTEM
        w = {stem_names[k]: 1 - f, stem_names[k + 1]: f}
    h = smoothstep(.94, 1.0, a)                # stem top blends into the head
    if h:
        w = {n: x * (1 - h) for n, x in w.items()}
        w['head'] = w.get('head', 0) + h
    return w


for v in comps[stem_c]:
    W[v] = stem_weights(nearest_arc(co[v]))
for v in comps[head_c]:
    W[v] = {'head': 1.0}
for p in bracts:                                   # rigid: the bud pose turns them by ~155 deg
    for v in p['v']:
        W[v] = {p['name']: 1.0}
for L in leaves:
    sw = stem_weights(L['arc'])
    for v in L['blade']:
        W[v] = {L['name']: 1.0}
    for v in L['petiole']:
        f = smoothstep(.0015, .008, (co[v] - L['S']).length)
        W[v] = {n: x * (1 - f) for n, x in sw.items()}
        W[v][L['name']] = W[v].get(L['name'], 0) + f
for p in petals:                                   # rigid: in the bud the petal bases move off the disc
    for v in p['v']:
        W[v] = {p['name']: 1.0}
groups = {n: mesh_ob.vertex_groups.new(name=n) for n in BONES}
for v, w in enumerate(W):
    w = {n: x for n, x in w.items() if x > 1e-4}
    top = sorted(w.items(), key=lambda kv: -kv[1])[:4]
    s = sum(x for _, x in top)
    for n, x in top:
        groups[n].add([v], x / s, 'REPLACE')
mod = mesh_ob.modifiers.new('Armature', 'ARMATURE')
mod.object = rig
mod.use_vertex_groups = True
mesh_ob.parent = rig
mesh_ob.matrix_parent_inverse.identity()

# ---------- poses ----------
rest_q = {b.name: b.matrix_local.to_quaternion() for b in arm.bones}
DEG = math.radians
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
petal_axis = {p['name']: (p['tip'] - p['base']).normalized().cross(n_h).normalized() for p in petals}  # + closes
leaf_axis = {}
for L in leaves:
    d = L['tip'] - L['S']
    dh = Vector((d.x, d.y, 0)).normalized()
    leaf_axis[L['name']] = dh.cross(Z).normalized()           # + folds the leaf up against the stem
petal_phase = {p['name']: i / 18 for i, p in enumerate(petals)}
petal_front = {p['name']: p['front'] for p in petals}
bract_axis = {p['name']: (p['tip'] - p['base']).normalized().cross(n_h).normalized() for p in bracts}  # + closes


# ---------- bud pose (head-local radius r / height h along n_h, relative to the head centre C) ----------
# petals: small, bases moved in front of the disc, folded into a closed cone; back ring = outer layer
# bracts: pivots moved just outside the disc rim, folded tight over the cone base, tips leave a yellow point free
BUD_PETAL = {False: ((.0160, .0062), (0.0, .0185)), True: ((.0145, .0068), (0.0, .0175))}   # base', apex per ring
BUD_BRACT = ((.031, -.0015), (.0145, .0105), .0045)                                          # pivot', aim, tip radius
bud = {}


def rad_h(p):
    q = p - C
    h = q.dot(n_h)
    rv = q - n_h * h
    return rv.normalized(), rv.length, h


for p in petals + bracts:
    rv, r0, h0 = rad_h(p['base'])
    dvec = p['tip'] - p['base']
    L = dvec.length
    phi0 = math.atan2(dvec.dot(n_h), dvec.dot(rv))
    if p in petals:
        (rb, hb), (ra, ha) = BUD_PETAL[p['front']]
        phi1 = math.atan2(ha - hb, ra - rb)
        scale = .95 * math.hypot(ra - rb, ha - hb) / L
    else:
        (rb, hb), (ra, ha), rtip = BUD_BRACT
        phi1 = math.atan2(ha - hb, ra - rb)
        scale = (rb - rtip) / -math.cos(phi1) / L
    shift = rv * (rb - r0) + n_h * (hb - h0)
    bud[p['name']] = (phi1 - phi0, scale, rest_q[p['name']].inverted() @ shift)


def rot(b, axis, ang):
    return Quaternion(rest_q[b].inverted() @ axis, ang)


def curve(f, keys, hold=False):
    """Cubic Hermite through (frame, value) keys, Catmull-Rom tangents, flat at the ends.
    hold=True: two equal neighbouring keys give a flat hold (no overshoot into the hold)."""
    if f <= keys[0][0]:
        return keys[0][1]
    if f >= keys[-1][0]:
        return keys[-1][1]
    for i in range(len(keys) - 1):
        (f0, v0), (f1, v1) = keys[i], keys[i + 1]
        if f0 <= f <= f1:
            break
    h = f1 - f0
    m0 = 0.0 if i == 0 else (v1 - keys[i - 1][1]) / (f1 - keys[i - 1][0]) * h
    m1 = 0.0 if i + 2 >= len(keys) else (keys[i + 2][1] - v0) / (keys[i + 2][0] - f0) * h
    if hold:
        if v0 == v1:
            m0 = m1 = 0.0
        if i > 0 and keys[i - 1][1] == v0:
            m0 = 0.0
        if i + 2 < len(keys) and keys[i + 2][1] == v1:
            m1 = 0.0
    t = (f - f0) / h
    return (2 * t ** 3 - 3 * t * t + 1) * v0 + (t ** 3 - 2 * t * t + t) * m0 + (-2 * t ** 3 + 3 * t * t) * v1 + (t ** 3 - t * t) * m1


def blank():
    return {b: [Quaternion(), 1.0, Vector()] for b in BONES}


def add_rot(pose, b, axis, ang):
    if ang:
        pose[b][0] = pose[b][0] @ rot(b, axis, ang)


IDLE_N, GROW_N, WIN_N = 90, 60, 54


def idle(f):
    # gentle wind: one sway cycle per loop travelling up the stem, nod and leaf / petal flutter phase shifted
    pose = blank()
    w = 2 * math.pi * f / IDLE_N
    for k, b in enumerate(stem_names):
        add_rot(pose, b, Y, DEG(1.4) * math.sin(w - .45 * k))
        add_rot(pose, b, X, DEG(0.8) * math.sin(2 * w + .9 - .35 * k))
    add_rot(pose, 'head', X, DEG(2.0) * math.sin(2 * w + .3))
    add_rot(pose, 'head', Y, DEG(1.2) * math.sin(w + 1.8))
    for i, b in enumerate(leaf_names):
        add_rot(pose, b, leaf_axis[b], DEG(3.0) * math.sin(2 * w + 1.7 * i))
    for b in petal_names:
        add_rot(pose, b, petal_axis[b], DEG(1.5) * math.sin(2 * w + 2 * math.pi * petal_phase[b]))
    return pose


IDLE0 = idle(0)


def on_idle0(delta):
    """Delta pose on top of the first idle pose: clips meet exactly where delta is neutral."""
    out = {}
    for b in BONES:
        out[b] = [delta[b][0] @ IDLE0[b][0], delta[b][1] * IDLE0[b][1], delta[b][2] + IDLE0[b][2]]
    return out


def grow(f):
    d = blank()
    # sprout visible from frame 2-3, shoots to half height by frame 15 (ease-out), then overshoot and settle
    d['root'][1] = curve(f, [(0, .02), (3, .22), (8, .41), (15, .57), (24, .86), (31, 1.05), (38, .98), (45, 1.0), (60, 1.0)])
    hook = curve(f, [(0, 1), (12, 1), (26, .3), (33, 0), (38, -.15), (45, .03), (50, 0), (60, 0)])
    for k, b in enumerate(stem_names):          # crook neck carries the nodding bud, straightens with overshoot
        add_rot(d, b, X, DEG((1, 2, 4, 7, 10)[k] * hook))
    # no nodding: the head keeps roughly its final direction (<= 10 deg), starts small and grows with the bloom
    nod = curve(f, [(0, 10), (25, 10), (36, -3), (42, 1), (47, 0), (60, 0)], hold=True)
    add_rot(d, 'head', X, DEG(nod - 24 * hook))
    d['head'][1] = curve(f, [(0, .45), (22, .5), (28, .68), (36, 1.04), (42, .99), (48, 1.0), (60, 1.0)], hold=True)
    for i, b in enumerate(leaf_names):
        if i < 2:                                # first two leaves are the seed leaves of the sprout
            d[b][1] = curve(f, [(0, 1.5), (6, 1.5), (18, 1.08), (24, .97), (30, 1.0), (60, 1.0)])
            add_rot(d, b, leaf_axis[b], DEG(curve(f, [(0, 40), (6, 40), (18, -6), (24, 2), (30, 0), (60, 0)])))
        else:
            d[b][1] = curve(f, [(0, .02), (16, .05), (28, 1.08), (34, .97), (40, 1.0), (60, 1.0)])
            add_rot(d, b, leaf_axis[b], DEG(curve(f, [(0, 75), (16, 75), (30, -6), (36, 2), (42, 0), (60, 0)])))
    # u = share of the bud pose (1 bud, 0 rest, < 0 overshoot past rest)
    ub = curve(f, [(0, 1), (22, 1), (25, .7), (31, -.04), (35, .015), (39, 0), (60, 0)], hold=True)
    for b in bract_names:                       # bracts fold back a bit first, then together with the petals
        ang, sc_b, loc = bud[b]
        add_rot(d, b, bract_axis[b], ang * ub)
        d[b][1] = 1 + (sc_b - 1) * max(ub, 0)
        d[b][2] = loc * smoothstep(0, .3, ub)
    for b in petal_names:                       # petals grow and fold out at once, back ring slightly ahead, running round
        s0 = (26 if petal_front[b] else 24) + 2 * petal_phase[b]
        up = curve(f, [(0, 1), (s0, 1), (s0 + 8, -.06), (s0 + 12, .015), (s0 + 15, 0), (60, 0)], hold=True)
        ang, sc_p, loc = bud[b]
        add_rot(d, b, petal_axis[b], ang * up)
        d[b][1] = 1 + (sc_p - 1) * up
        d[b][2] = loc * max(up, 0)
    return on_idle0(d)


def win(f):
    # anticipation (squash, head dips), big stretch with two quick nods and a small turn, petals spread and spring back
    d = blank()
    d['root'][1] = curve(f, [(0, 1.0), (6, .9), (9, .89), (15, 1.12), (21, 1.04), (26, .97), (31, 1.05), (37, .99), (43, 1.01), (48, 1.0), (54, 1.0)])
    for b in stem_names:
        add_rot(d, b, X, DEG(curve(f, [(0, 0), (7, 4), (15, -3), (22, 1.5), (29, -1.5), (36, 1), (43, 0), (54, 0)])))
        add_rot(d, b, Y, DEG(curve(f, [(0, 0), (14, 0), (20, 3), (26, -3), (32, 2), (38, -1), (44, 0), (54, 0)])))
    add_rot(d, 'head', X, DEG(curve(f, [(0, 0), (7, 12), (15, -22), (19, -9), (23, -22), (27, -9), (31, -19), (38, -6), (45, 2), (50, 0), (54, 0)])))
    add_rot(d, 'head', Y, DEG(curve(f, [(0, 0), (15, 0), (20, 7), (25, -7), (30, 5), (35, -2), (41, 0), (54, 0)])))
    for b in petal_names:
        s = 2 * petal_phase[b]
        sp = -26 if petal_front[b] else -18
        add_rot(d, b, petal_axis[b], DEG(curve(f, [(0, 0), (7, 9), (15 + s, sp), (21 + s, sp * .45), (26 + s, sp * .85), (33 + s, sp * .2), (39, 4), (45, -1), (50, 0), (54, 0)])))
    for i, b in enumerate(leaf_names):
        add_rot(d, b, leaf_axis[b], DEG(curve(f, [(0, 0), (8 + 2 * i, 9), (15 + 2 * i, -14), (22 + 2 * i, 8), (29 + 2 * i, -6), (36, 3), (44, 0), (54, 0)])))
    return on_idle0(d)


# ---------- actions (layered Action API, Blender 4.4+) ----------
def make_action(name, fn, nframes):
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    slot = act.slots.new('OBJECT', rig.name)
    strip = act.layers.new('Layer').strips.new(type='KEYFRAME')
    cb = strip.channelbag(slot, ensure=True)
    poses = [fn(f) for f in range(nframes + 1)]
    for b in BONES:
        prev = None
        qs = []
        for p in reversed(poses):                # chained from the last frame: clip ends keep the idle sign
            q = p[b][0].copy()
            if prev is not None:
                q.make_compatible(prev)
            prev = q
            qs.append(q)
        qs.reverse()
        chans = [('rotation_quaternion', i, [q[i] for q in qs]) for i in range(4)]
        chans += [('scale', i, [p[b][1] for p in poses]) for i in range(3)]
        chans += [('location', i, [p[b][2][i] for p in poses]) for i in range(3)]
        for path, idx, vals in chans:
            fc = cb.fcurves.new(f'pose.bones["{b}"].{path}', index=idx, group_name=b)
            fc.keyframe_points.add(len(vals))
            fc.keyframe_points.foreach_set('co', [c for f, v in enumerate(vals) for c in (f, v)])
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR'          # baked: one key per frame
            fc.update()
    return act, slot


CLIPS = [('Grow', 'Sunflower_Grow', grow, GROW_N), ('Idle', 'Sunflower_Idle', idle, IDLE_N), ('Win', 'Sunflower_Win', win, WIN_N)]
adt = rig.animation_data_create()
ACTS = {}
for track, aname, fn, n in CLIPS:
    ACTS[track] = (*make_action(aname, fn, n), n)
for track, (act, slot, n) in ACTS.items():
    tr = adt.nla_tracks.new()
    tr.name = track
    st = tr.strips.new(track, 0, act)
    st.action_slot = slot
    st.blend_type = 'REPLACE'


# ---------- checks ----------
def chan_values(act, slot, f):
    cb = act.layers[0].strips[0].channelbag(slot)
    return np.array([fc.evaluate(f) for fc in cb.fcurves])


def pose_diff(a, fa, b, fb):
    va, vb = chan_values(*ACTS[a][:2], fa), chan_values(*ACTS[b][:2], fb)
    return float(np.max(np.abs(va - vb)))


report = {'bones': len(arm.bones), 'bone_names': [b.name for b in arm.bones],
          'deform_bones': sum(b.use_deform for b in arm.bones),
          'modifiers': [m.type for m in mesh_ob.modifiers]}
nw = [len(v.groups) for v in me.vertices]
sums = [sum(g.weight for g in v.groups) for v in me.vertices]
report['weights'] = {'max_influences': max(nw), 'unweighted_verts': sum(1 for x in nw if x == 0),
                     'sum_min': round(min(sums), 5), 'sum_max': round(max(sums), 5)}
report['loop_idle_0_vs_90'] = pose_diff('Idle', 0, 'Idle', IDLE_N)
report['grow_end_vs_idle_start'] = pose_diff('Grow', GROW_N, 'Idle', 0)
report['win_start_vs_idle_start'] = pose_diff('Win', 0, 'Idle', 0)
report['win_end_vs_idle_start'] = pose_diff('Win', WIN_N, 'Idle', 0)
report['rest_vs_idle_start_max_deg'] = round(max(math.degrees(IDLE0[b][0].angle) for b in BONES), 2)

adt.use_nla = False
bounds = {}
for track, (act, slot, n) in ACTS.items():
    adt.action = act
    adt.action_slot = slot
    lo, hi, worst = np.full(3, 9.0), np.full(3, -9.0), 0.0
    for f in list(range(0, n + 1, 5)) + [n]:
        sc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        ev = mesh_ob.evaluated_get(dg)
        m = ev.to_mesh()
        c = np.empty(len(m.vertices) * 3)
        m.vertices.foreach_get('co', c)
        ev.to_mesh_clear()
        c = c.reshape(-1, 3) @ np.array(mesh_ob.matrix_world)[:3, :3].T + np.array(mesh_ob.matrix_world)[:3, 3]
        lo, hi = np.minimum(lo, c.min(0)), np.maximum(hi, c.max(0))
    bounds[track] = {'min_cm': [round(x * 100, 2) for x in lo], 'max_cm': [round(x * 100, 2) for x in hi],
                     'inside_footprint': bool(max(abs(lo[0]), abs(lo[1]), hi[0], hi[1]) <= FOOT / 2),
                     'height_ok': bool(hi[2] <= .30), 'above_-3cm': bool(lo[2] >= -.03)}
report['bounds_every_5_frames'] = bounds
adt.action = None
adt.use_nla = True
sc.frame_start, sc.frame_end = 0, IDLE_N
sc.frame_set(0)
bpy.ops.wm.save_as_mainfile(filepath=BLEND, relative_remap=True)

if GLB_TEST:
    for o in bpy.data.objects:
        if o.name in bpy.context.view_layer.objects:
            o.select_set(o in (rig, mesh_ob))
    bpy.context.view_layer.objects.active = rig
    bpy.ops.export_scene.gltf(filepath=GLB_TEST, export_format='GLB', use_selection=True, export_animations=True,
                              export_animation_mode='NLA_TRACKS', export_def_bones=True, export_force_sampling=True,
                              export_yup=True, export_apply=False)
    report['glb_test'] = GLB_TEST
os.makedirs(CHK, exist_ok=True)
with open(os.path.join(CHK, 'rig_check.json'), 'w') as fh:
    json.dump(report, fh, indent=1)
print('RIGCHECK', json.dumps(report))
