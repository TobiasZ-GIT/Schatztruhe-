# Rigs + animation of the four flowers on top of Flowers_Master_v005.blend.
# blender -b modelle/blumen/Flowers_Master_v005.blend --python modelle/blumen_rig.py
# Geometry, UVs and textures stay untouched: only vertex groups, one Armature modifier and the parent are added.
# Clips (30 fps) <Name>_Grow 0-60, <Name>_Idle (loop: sunflower 90, tulip 102, bellflower 111, daisy 120), <Name>_Win 0-54,
# as NLA tracks Grow / Idle / Win. Saves modelle/blumen/Flowers_Master_v009.blend (v006-v008 = sunflower rounds)
# and writes vorschau/blumen/rig_check.json.
import bpy, math, os, sys, json
import numpy as np
from mathutils import Vector, Quaternion

HERE = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else r'C:/Claude/Schatztruhe-/modelle'
if not os.path.isfile(os.path.join(HERE, 'blumen_bauen.py')):
    HERE = r'C:/Claude/Schatztruhe-/modelle'
OUT = os.path.join(HERE, 'blumen')
BLEND = os.path.join(OUT, 'Flowers_Master_v009.blend')
CHK = os.path.join(HERE, 'vorschau', 'blumen')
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


def open_u(f, s0, dur, over):
    """Share of the folded pose: 1 until s0, ease-out (full speed at once) to -over, small spring back to 0."""
    if f <= s0:
        return 1.0
    t = (f - s0) / dur
    if t < 1:
        return 1 - (1 + over) * (1 - (1 - t) ** 2.5)
    e = s0 + dur
    return curve(f, [(e, -over), (e + 4, over * .25), (e + 8, 0.0), (e + 9, 0.0)], hold=True)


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
    # petals open without ramp-up (ease-out); the bracts stay closed until the petals move, then fold back faster
    # than them (any later and the opening petals would cut through the closed bract cone)
    ub = open_u(f, 24.2, 5.5, .04)
    for b in bract_names:
        ang, sc_b, loc = bud[b]
        add_rot(d, b, bract_axis[b], ang * ub)
        d[b][1] = 1 + (sc_b - 1) * max(ub, 0)
        d[b][2] = loc * smoothstep(0, .3, ub)
    for b in petal_names:                       # petals grow and fold out at once, back ring slightly ahead, running round
        s0 = (24.6 if petal_front[b] else 24) + .8 * petal_phase[b]
        up = open_u(f, s0, 8, .06)
        ang, sc_p, loc = bud[b]
        add_rot(d, b, petal_axis[b], ang * up)
        d[b][1] = 1 + (sc_p - 1) * up * abs(up)       # size runs ahead of the opening angle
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
def make_action(rig_ob, bones, name, fn, nframes):
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    slot = act.slots.new('OBJECT', rig_ob.name)
    strip = act.layers.new('Layer').strips.new(type='KEYFRAME')
    cb = strip.channelbag(slot, ensure=True)
    poses = [fn(f) for f in range(nframes + 1)]
    for b in bones:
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
        chans += [('scale', i, [max(p[b][1], 0.001) for p in poses]) for i in range(3)]
        chans += [('location', i, [p[b][2][i] for p in poses]) for i in range(3)]
        for path, idx, vals in chans:
            fc = cb.fcurves.new(f'pose.bones["{b}"].{path}', index=idx, group_name=b)
            fc.keyframe_points.add(len(vals))
            fc.keyframe_points.foreach_set('co', [c for f, v in enumerate(vals) for c in (f, v)])
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR'          # baked: one key per frame
            fc.update()
    return act, slot


def add_clips(rig_ob, bones, key, clips):
    """clips: (track, fn, frames) -> actions <key>_<track>, NLA tracks Grow / Idle / Win."""
    adt_ = rig_ob.animation_data_create()
    acts = {}
    for track, fn, n in clips:
        acts[track] = (*make_action(rig_ob, bones, f'{key}_{track}', fn, n), n)
    for track, (act, slot, n) in acts.items():
        tr = adt_.nla_tracks.new()
        tr.name = track
        st = tr.strips.new(track, 0, act)
        st.action_slot = slot
        st.blend_type = 'REPLACE'
    return acts


ACTS = add_clips(rig, BONES, 'Sunflower', [('Grow', grow, GROW_N), ('Idle', idle, IDLE_N), ('Win', win, WIN_N)])


# ======================= tulip, bellflower, daisy =======================
for _c in ('FLW_Tulip', 'FLW_Bellflower', 'FLW_Daisy'):     # rigs need a visible collection for edit mode
    bpy.data.collections[_c].hide_viewport = False
    for _lc in bpy.context.view_layer.layer_collection.children:
        if _lc.name == _c:
            _lc.hide_viewport = False


def components(mesh):
    par = list(range(len(mesh.vertices)))

    def fnd(a):
        while par[a] != a:
            par[a] = par[par[a]]
            a = par[a]
        return a
    for p in mesh.polygons:
        for v in p.vertices[1:]:
            par[fnd(v)] = fnd(p.vertices[0])
    out, mats = {}, {}
    for v in range(len(mesh.vertices)):
        out.setdefault(fnd(v), []).append(v)
    for p in mesh.polygons:
        mats.setdefault(fnd(p.vertices[0]), set()).add(p.material_index)
    res = []
    for r, vs in out.items():
        cen = sum((mesh.vertices[v].co for v in vs), Vector()) / len(vs)
        res.append({'v': vs, 'mats': mats[r], 'cen': cen})
    return res


class StemCurve:
    def __init__(self, ctrl, ns=400):
        self.pts = [bezier(*ctrl, i / ns) for i in range(ns + 1)]
        a = [0.0]
        for i in range(ns):
            a.append(a[-1] + (self.pts[i + 1] - self.pts[i]).length)
        self.length = a[-1]
        self.arc = [x / a[-1] for x in a]
        self.ns = ns

    def at(self, a):
        i = min(max(int(np.searchsorted(self.arc, a)), 1), self.ns)
        f = (a - self.arc[i - 1]) / max(self.arc[i] - self.arc[i - 1], 1e-12)
        return self.pts[i - 1].lerp(self.pts[i], f)

    def nearest(self, p):
        return self.arc[int(np.argmin([(q - p).length_squared for q in self.pts]))]


class FR:
    """Rig builder for one flower mesh (same conventions as the sunflower above)."""

    def __init__(self, key):
        self.key = key
        self.mesh = bpy.data.objects[f'FLW_{key}_Mesh']
        self.me = self.mesh.data
        self.coll = bpy.data.collections[f'FLW_{key}']
        self.co = [v.co.copy() for v in self.me.vertices]
        self.comps = components(self.me)
        self.W = [dict() for _ in self.co]
        self.order = []

    def begin(self):
        arm_ = bpy.data.armatures.new(f'FLW_{self.key}_Rig')
        self.rig = bpy.data.objects.new(f'FLW_{self.key}_Rig', arm_)
        self.coll.objects.link(self.rig)
        for o in bpy.data.objects:
            if o.name in bpy.context.view_layer.objects:
                o.select_set(False)
        bpy.context.view_layer.objects.active = self.rig
        self.rig.select_set(True)
        bpy.ops.object.mode_set(mode='EDIT')
        self.eb = arm_.edit_bones

    def bone(self, name, head, tail, par=None, roll_ref=Vector((0, -1, 0))):
        b = self.eb.new(name)
        b.head, b.tail = head, tail
        b.align_roll(roll_ref)
        b.parent = self.eb[par] if par else None
        b.use_connect = False
        b.use_deform = True
        self.order.append(name)
        return name

    def end(self):
        bpy.ops.object.mode_set(mode='OBJECT')
        self.bones = list(self.order)
        self.rest_q = {b.name: b.matrix_local.to_quaternion() for b in self.rig.data.bones}

    def stem(self, curve_, n, top=None, blend=.5):
        self.curve, self.stem_names = curve_, []
        for k in range(n):
            self.stem_names.append(self.bone(f'stem_{k + 1:02d}', curve_.at(k / n), curve_.at((k + 1) / n),
                                             self.stem_names[-1] if self.stem_names else 'root'))
        self.stem_top = top                      # (arc where the blend into the top bone starts, bone)
        self.stem_blend = blend                  # half width of the blend zone around a joint (.5 = linear mid to mid)

    def stem_bone_at(self, a):
        return self.stem_names[min(int(a * len(self.stem_names)), len(self.stem_names) - 1)]

    def stem_w(self, a):
        n = len(self.stem_names)
        mids = [(k + .5) / n for k in range(n)]
        if a <= mids[0]:
            w = {self.stem_names[0]: 1.0}
        elif a >= mids[-1]:
            w = {self.stem_names[-1]: 1.0}
        else:
            k = int((a - mids[0]) * n)
            f = (a - mids[k]) * n
            if self.stem_blend < .5:
                f = smoothstep(.5 - self.stem_blend, .5 + self.stem_blend, f)
            w = {self.stem_names[k]: 1 - f, self.stem_names[k + 1]: f}
        if self.stem_top:
            h = smoothstep(self.stem_top[0], 1.0, a)
            if h:
                w = {nm: x * (1 - h) for nm, x in w.items()}
                w[self.stem_top[1]] = w.get(self.stem_top[1], 0) + h
        return w

    def leaf_bones(self, leaves, start=1):
        """leaves: component dicts; rosette leaves (low) hang on root, the others on their stem bone."""
        for i, L in enumerate(leaves):
            vs = L['v']
            if L['cen'].z < .012:
                base = min(vs, key=lambda v: self.co[v].x ** 2 + self.co[v].y ** 2)
                L['arc'], par = None, 'root'
            else:
                base = min(vs, key=lambda v: (self.co[v] - self.curve.at(self.curve.nearest(self.co[v]))).length)
                L['arc'] = self.curve.nearest(self.co[base])
                par = self.stem_bone_at(L['arc'])
            L['base'] = self.co[base]
            L['tip'] = self.co[max(vs, key=lambda v: (self.co[v] - L['base']).length)]
            L['name'] = self.bone(f'leaf_{i + start:02d}', L['base'], L['base'] + (L['tip'] - L['base']) * .8, par)

    def leaf_weights(self, leaves):
        for L in leaves:
            pw = {'root': 1.0} if L['arc'] is None else self.stem_w(L['arc'])
            for v in L['v']:
                f = smoothstep(.0015, .010, (self.co[v] - L['base']).length)
                w = {nm: x * (1 - f) for nm, x in pw.items()}
                w[L['name']] = w.get(L['name'], 0) + f
                self.W[v] = w

    def finish_weights(self):
        groups = {nm: self.mesh.vertex_groups.new(name=nm) for nm in self.bones}
        for v, w in enumerate(self.W):
            w = {nm: x for nm, x in w.items() if x > 1e-4}
            assert w, f'{self.key}: vertex {v} without weight'
            top = sorted(w.items(), key=lambda kv: -kv[1])[:4]
            t = sum(x for _, x in top)
            for nm, x in top:
                groups[nm].add([v], x / t, 'REPLACE')
        m = self.mesh.modifiers.new('Armature', 'ARMATURE')
        m.object = self.rig
        m.use_vertex_groups = True
        self.mesh.parent = self.rig
        self.mesh.matrix_parent_inverse.identity()

    # ----- poses -----
    def blank(self):
        return {b: [Quaternion(), 1.0, Vector()] for b in self.bones}

    def add_rot(self, pose, b, axis, ang):
        if ang:
            pose[b][0] = pose[b][0] @ Quaternion(self.rest_q[b].inverted() @ axis, ang)

    def add_q(self, pose, b, q):                 # q: rotation in armature rest axes
        if q.angle > 1e-9:
            pose[b][0] = pose[b][0] @ Quaternion(self.rest_q[b].inverted() @ q.axis, q.angle)

    def local(self, b, vec):
        return self.rest_q[b].inverted() @ vec

    def on_idle0(self, d):
        return {b: [d[b][0] @ self.idle0[b][0], d[b][1] * self.idle0[b][1], d[b][2] + self.idle0[b][2]] for b in self.bones}

    def clips(self, grow_fn, idle_fn, win_fn, ng, ni, nw):
        self.idle0 = idle_fn(0)
        self.N = {'Grow': ng, 'Idle': ni, 'Win': nw}
        self.acts = add_clips(self.rig, self.bones, self.key, [('Grow', grow_fn, ng), ('Idle', idle_fn, ni), ('Win', win_fn, nw)])


def fold_axis(base, tip, toward):
    """Rotation axis that turns the bone direction towards 'toward' for positive angles."""
    d = (tip - base).normalized()
    return d.cross(toward).normalized()


def rad_axis(p, centre, axis):
    q = p - centre
    h = q.dot(axis)
    rv = q - axis * h
    return rv.normalized(), rv.length, h


GROW_ROOT = [(0, .02), (3, .22), (8, .41), (15, .57), (24, .86), (31, 1.05), (38, .98), (45, 1.0), (60, 1.0)]   # as the sunflower


def sway(fr, pose, w, amp_y, amp_x, k0=0.0, lag=1.0):
    for k, b in enumerate(fr.stem_names):
        fr.add_rot(pose, b, Y, DEG(amp_y) * math.sin(w - .45 * lag * k + k0))
        fr.add_rot(pose, b, X, DEG(amp_x) * math.sin(2 * w + .9 - .35 * lag * k + k0))


# ---------- tulip ----------
def rig_tulip():
    fr = FR('Tulip')
    A = Vector((math.sin(math.radians(4)), -math.sin(math.radians(18)), math.cos(math.radians(18)))).normalized()
    Q = Vector((0.004, -0.010, 0.126))
    HC = 0.073
    curve_ = StemCurve([Vector((0, 0, 0)), Vector((0, 0, 0.05)), Q - A * 0.045, Q + A * 0.003])
    probe = curve_.at(.5)
    stem_c = min(fr.comps, key=lambda c: min((fr.co[v] - probe).length for v in c['v']))
    petals = [c for c in fr.comps if c['mats'] == {1} and len(c['v']) > 100]
    pistil = [c for c in fr.comps if c['mats'] == {1} and len(c['v']) <= 100]
    leaves = [c for c in fr.comps if c['mats'] == {0} and c is not stem_c]
    assert len(petals) == 6 and len(pistil) == 1 and len(leaves) == 2, (len(petals), len(pistil), len(leaves))
    for P_ in petals:
        rv, r, _ = rad_axis(P_['cen'], Q, A)
        P_['rad'], P_['r'] = rv, r
        P_['base'] = fr.co[min(P_['v'], key=lambda v: (fr.co[v] - Q).dot(A))]
        P_['tip'] = fr.co[max(P_['v'], key=lambda v: (fr.co[v] - Q).dot(A))]
    rs = sorted(P_['r'] for P_ in petals)
    for P_ in petals:
        P_['inner'] = P_['r'] < (rs[2] + rs[3]) / 2
    petals.sort(key=lambda P_: math.atan2(P_['rad'].y, P_['rad'].x) % (2 * math.pi))
    leaves.sort(key=lambda L: math.atan2(L['cen'].y, L['cen'].x))

    fr.begin()
    fr.bone('root', Vector((0, 0, 0)), Vector((0, 0, 0.02)))
    fr.stem(curve_, 4, top=(.86, 'head'))
    fr.bone('head', Q, Q + A * HC * .6, fr.stem_names[-1], roll_ref=Vector((1, 0, 0)))
    for i, P_ in enumerate(petals):
        P_['name'] = fr.bone(f'petal_{i + 1:02d}', P_['base'], P_['tip'], 'head', roll_ref=A)
    fr.leaf_bones(leaves)
    fr.end()

    for v in stem_c['v']:
        fr.W[v] = fr.stem_w(curve_.nearest(fr.co[v]))
    for v in pistil[0]['v']:
        fr.W[v] = {'head': 1.0}
    for P_ in petals:
        span = (P_['tip'] - P_['base']).dot(A)
        for v in P_['v']:
            f = smoothstep(.1, .45, (fr.co[v] - P_['base']).dot(A) / span)
            fr.W[v] = {'head': 1 - f, P_['name']: f}
    fr.leaf_weights(leaves)
    fr.finish_weights()

    pn = [P_['name'] for P_ in petals]
    inner = {P_['name']: P_['inner'] for P_ in petals}
    phase = {P_['name']: i / 6 for i, P_ in enumerate(petals)}
    p_axis = {P_['name']: fold_axis(P_['base'], P_['tip'], -P_['rad']) for P_ in petals}     # + closes the cup
    ln = [L['name'] for L in leaves]
    l_axis = {}
    for L in leaves:
        d = L['tip'] - L['base']
        l_axis[L['name']] = Vector((d.x, d.y, 0)).normalized().cross(Z).normalized()      # + folds up
    IDLE, GROW, WIN = 102, 60, 54

    def idle(f):
        pose = fr.blank()
        w = 2 * math.pi * f / IDLE
        sway(fr, pose, w, 1.3, 0.7)
        fr.add_rot(pose, 'head', X, DEG(1.6) * math.sin(2 * w + .2))
        fr.add_rot(pose, 'head', Y, DEG(1.0) * math.sin(w + 1.5))
        for i, b in enumerate(ln):
            fr.add_rot(pose, b, l_axis[b], DEG(2.5) * math.sin(2 * w + 1.9 * i))
        for b in pn:
            fr.add_rot(pose, b, p_axis[b], DEG(.8) * math.sin(2 * w + 2 * math.pi * phase[b]))
        return pose

    def grow(f):
        d = fr.blank()
        d['root'][1] = curve(f, GROW_ROOT)
        for b in fr.stem_names:
            fr.add_rot(d, b, X, DEG(curve(f, [(0, 0), (22, 0), (30, -2), (37, 1), (43, 0), (60, 0)], hold=True)))
        d['head'][1] = curve(f, [(0, .3), (14, .4), (28, .78), (36, 1.04), (42, .99), (48, 1.0), (60, 1.0)], hold=True)
        fr.add_rot(d, 'head', X, DEG(curve(f, [(0, 6), (28, 6), (38, -2), (44, 0), (60, 0)], hold=True)))
        u = open_u(f, 42, 8, .12)                  # closed bud cup, opens a little into the final pose at the end
        for b in pn:
            fr.add_rot(d, b, p_axis[b], DEG(10.5 if inner[b] else 9.0) * u)
        for b in ln:                               # two seed-like leaves visible from frame 2-3
            d[b][1] = curve(f, [(0, 1.35), (5, 1.35), (20, 1.04), (26, .99), (32, 1.0), (60, 1.0)], hold=True)
            fr.add_rot(d, b, l_axis[b], DEG(curve(f, [(0, 10), (5, 10), (20, -4), (26, 1.5), (32, 0), (60, 0)], hold=True)))
        return fr.on_idle0(d)

    def win(f):
        d = fr.blank()
        d['root'][1] = curve(f, [(0, 1.0), (6, .92), (9, .91), (15, 1.1), (21, 1.03), (26, .98), (31, 1.03), (37, .99), (43, 1.0), (54, 1.0)], hold=True)
        for b in fr.stem_names:
            fr.add_rot(d, b, X, DEG(curve(f, [(0, 0), (7, 3), (15, -2.5), (22, 1.2), (29, -1), (36, .5), (43, 0), (54, 0)], hold=True)))
        fr.add_rot(d, 'head', X, DEG(curve(f, [(0, 0), (7, 8), (15, -10), (22, 4), (29, -4), (36, 1.5), (43, 0), (54, 0)], hold=True)))
        fr.add_rot(d, 'head', Y, DEG(curve(f, [(0, 0), (15, 0), (21, 5), (27, -4), (33, 2), (40, 0), (54, 0)], hold=True)))
        for b in pn:                               # cup opens wider and springs back
            k = .85 if inner[b] else 1.0
            fr.add_rot(d, b, p_axis[b], DEG(k * curve(f, [(0, 0), (7, 4), (15, -16), (21, -6), (26, -12), (32, -3), (38, 2), (44, -.5), (50, 0), (54, 0)], hold=True)))
        for i, b in enumerate(ln):
            fr.add_rot(d, b, l_axis[b], DEG(curve(f, [(0, 0), (8 + 2 * i, 6), (15 + 2 * i, -8), (22 + 2 * i, 5), (29 + 2 * i, -3), (36, 1), (44, 0), (54, 0)], hold=True)))
        return fr.on_idle0(d)

    fr.clips(grow, idle, win, GROW, IDLE, WIN)
    return fr


# ---------- bellflower ----------
def rig_bellflower():
    fr = FR('Bellflower')
    SPb = [Vector((0, 0, 0)), Vector((-.012, 0, .13)), Vector((.010, -.006, .285)), Vector((.074, -.014, .150))]
    curve_ = StemCurve(SPb)
    probe = curve_.at(.3)
    stem_c = min(fr.comps, key=lambda c: min((fr.co[v] - probe).length for v in c['v']))
    bells = [c for c in fr.comps if c['mats'] == {1}]
    rest = [c for c in fr.comps if c['mats'] == {0} and c is not stem_c]
    sepals = [c for c in rest if len(c['v']) <= 12]
    pedicels = [c for c in rest if 12 < len(c['v']) < 45]
    leaves = [c for c in rest if len(c['v']) >= 45]
    assert len(bells) == 4 and len(sepals) == 20 and len(pedicels) == 4 and len(leaves) == 9, \
        (len(bells), len(sepals), len(pedicels), len(leaves))
    val = [0] * len(fr.co)
    for e in fr.me.edges:
        for v in e.vertices:
            val[v] += 1
    for Bc in bells:
        apex = [v for v in Bc['v'] if val[v] >= 20]
        assert len(apex) == 2, len(apex)
        ped = min(pedicels, key=lambda c: min((fr.co[v] - Bc['cen']).length for v in c['v']))
        Bc['ped'] = ped
        dist = lambda a: min((fr.co[v] - fr.co[a]).length for v in ped['v'])
        outer_a, inner_a = sorted(apex, key=dist)
        M = (fr.co[inner_a] - fr.co[outer_a]).normalized()
        E = fr.co[outer_a] + M * .0008
        Bc['M'], Bc['E'] = M, E
        far = max(ped['v'], key=lambda v: (fr.co[v] - E).length)
        Bc['arc'] = curve_.nearest(fr.co[far])
        Bc['S'] = curve_.at(Bc['arc'])
        bx = M.cross(Z).normalized()
        by = M.cross(bx)
        loc = {}
        for v in Bc['v']:
            q = fr.co[v] - E
            ax = q.dot(M)
            rr = q - M * ax
            loc[v] = (ax, math.atan2(rr.dot(by), rr.dot(bx)), rr.length)
        Bc['loc'], Bc['bx'], Bc['by'] = loc, bx, by
        Bc['axmax'] = max(x[0] for x in loc.values())
        # lobe tips: the five angles where the mouth flares furthest
        prof = [0.0] * 360
        for ax, th, r in loc.values():
            if ax > .5 * Bc['axmax']:
                k = int(math.degrees(th) % 360)
                prof[k] = max(prof[k], r)
        th0 = max(range(72), key=lambda t: sum(max(prof[(t + 72 * j + o) % 360] for o in (-2, -1, 0, 1, 2)) for j in range(5)))
        Bc['lobes'] = [math.radians(th0 + 72 * j) for j in range(5)]
        Bc['sepals'] = [c for c in sepals if (c['cen'] - E).length < .02]
        assert len(Bc['sepals']) == 5, len(Bc['sepals'])
    bells.sort(key=lambda Bc: Bc['arc'])
    leaves.sort(key=lambda L: (L['cen'].z > .012, L['cen'].z if L['cen'].z > .012 else math.atan2(L['cen'].y, L['cen'].x)))

    def adiff(a, b):
        return abs((a - b + math.pi) % (2 * math.pi) - math.pi)

    fr.begin()
    fr.bone('root', Vector((0, 0, 0)), Vector((0, 0, 0.02)))
    NS = 12                                        # many short stem bones: the arch is straightened in Grow
    fr.stem(curve_, NS, blend=.2)
    lobe_k = 0
    for i, Bc in enumerate(bells):
        mouth = Bc['E'] + Bc['M'] * Bc['axmax']
        Bc['name'] = fr.bone(f'bell_{i + 1:02d}', Bc['S'], mouth, fr.stem_bone_at(Bc['arc']), roll_ref=Bc['M'])
        Bc['lobe_names'], Bc['lobe_axis'] = [], {}
        for th in Bc['lobes']:
            near = [v for v, (ax, t, r) in Bc['loc'].items() if adiff(t, th) < math.radians(12)]
            mid = [v for v in near if .55 < Bc['loc'][v][0] / Bc['axmax'] < .7] or near
            h = sum((fr.co[v] for v in mid), Vector()) / len(mid)
            tip = fr.co[max(near, key=lambda v: Bc['loc'][v][2] + Bc['loc'][v][0])]
            lobe_k += 1
            nm = fr.bone(f'petal_{lobe_k:02d}', h, tip, Bc['name'], roll_ref=Bc['M'])
            rd = (Bc['bx'] * math.cos(th) + Bc['by'] * math.sin(th))
            Bc['lobe_axis'][nm] = fold_axis(h, tip, -rd)          # + rolls the lobe in (closed bell)
            Bc['lobe_names'].append(nm)
    fr.leaf_bones(leaves)
    fr.end()

    for v in stem_c['v']:
        fr.W[v] = fr.stem_w(curve_.nearest(fr.co[v]))
    for Bc in bells:
        for v, (ax, th, r) in Bc['loc'].items():
            f = smoothstep(.5, .85, ax / Bc['axmax'])
            ds = sorted((adiff(th, t), nm) for t, nm in zip(Bc['lobes'], Bc['lobe_names']))
            (d1, n1), (d2, n2) = ds[0], ds[1]
            w = {Bc['name']: 1 - f}
            if f:
                w[n1] = f * d2 / (d1 + d2)
                w[n2] = f * d1 / (d1 + d2)
            fr.W[v] = w
        for c in Bc['sepals']:
            for v in c['v']:
                fr.W[v] = {Bc['name']: 1.0}
        sw = fr.stem_w(Bc['arc'])
        L0 = (Bc['E'] - Bc['S']).length
        for v in Bc['ped']['v']:
            f = smoothstep(.15, .7, (fr.co[v] - Bc['S']).length / L0)
            w = {nm: x * (1 - f) for nm, x in sw.items()}
            w[Bc['name']] = w.get(Bc['name'], 0) + f
            fr.W[v] = w
    fr.leaf_weights(leaves)
    fr.finish_weights()

    # straight stem pose: every stem bone pointing up (while the shoot grows), then it bends into the arch
    dirs = [(curve_.at((k + 1) / NS) - curve_.at(k / NS)).normalized() for k in range(NS)]
    T = [d.rotation_difference(Z) for d in dirs]
    D = [T[0]] + [T[k - 1].inverted() @ T[k] for k in range(1, NS)]
    bn = [Bc['name'] for Bc in bells]
    ln = [L['name'] for L in leaves]
    rosette = [L['name'] for L in leaves if L['arc'] is None]
    l_axis = {}
    for L in leaves:
        dd = L['tip'] - L['base']
        l_axis[L['name']] = Vector((dd.x, dd.y, 0)).normalized().cross(Z).normalized()
    IDLE, GROW, WIN = 111, 60, 54

    def idle(f):
        pose = fr.blank()
        w = 2 * math.pi * f / IDLE
        sway(fr, pose, w, 0.45, 0.25, lag=.5)
        for i, b in enumerate(bn):                 # bells swing a little, out of phase
            fr.add_rot(pose, b, Y, DEG(3.0) * math.sin(w * 2 + 1.3 * i))
            fr.add_rot(pose, b, X, DEG(1.5) * math.sin(w + .9 * i))
        for i, b in enumerate(ln):
            fr.add_rot(pose, b, l_axis[b], DEG(2.0) * math.sin(2 * w + 1.7 * i))
        return pose

    def grow(f):
        d = fr.blank()
        d['root'][1] = curve(f, GROW_ROOT)
        straight = curve(f, [(0, 1), (12, 1), (30, 0), (35, -.08), (40, .03), (45, 0), (60, 0)], hold=True)
        for k, b in enumerate(fr.stem_names):
            if straight:
                fr.add_q(d, b, Quaternion(D[k].axis, D[k].angle * straight))
        for i, Bc in enumerate(bells):             # big bell first, then the smaller ones
            s0 = 14 + 6 * i
            d[Bc['name']][1] = curve(f, [(0, .03), (s0, .03), (s0 + 10, 1.06), (s0 + 14, .98), (s0 + 18, 1.0), (60, 1.0)], hold=True)
            u = open_u(f, 38 + 2.5 * i, 6, .1)     # lobes rolled in until the end
            for nm in Bc['lobe_names']:
                fr.add_rot(d, nm, Bc['lobe_axis'][nm], DEG(42) * u)
        for i, b in enumerate(ln):
            if b in rosette:
                d[b][1] = curve(f, [(0, 1.3), (5, 1.3), (20, 1.04), (26, .99), (32, 1.0), (60, 1.0)], hold=True)
                fr.add_rot(d, b, l_axis[b], DEG(curve(f, [(0, 35), (5, 35), (20, -4), (26, 1.5), (32, 0), (60, 0)], hold=True)))
            else:
                s0 = 8 + 5 * (i - len(rosette))
                d[b][1] = curve(f, [(0, .02), (s0, .05), (s0 + 12, 1.06), (s0 + 17, .98), (s0 + 21, 1.0), (60, 1.0)], hold=True)
                fr.add_rot(d, b, l_axis[b], DEG(curve(f, [(0, 60), (s0, 60), (s0 + 13, -5), (s0 + 18, 1.5), (s0 + 22, 0), (60, 0)], hold=True)))
        return fr.on_idle0(d)

    def win(f):
        d = fr.blank()
        d['root'][1] = curve(f, [(0, 1.0), (6, .94), (12, 1.06), (19, .98), (26, 1.02), (33, 1.0), (54, 1.0)], hold=True)
        for k, b in enumerate(fr.stem_names):      # the arch springs
            fr.add_rot(d, b, Y, DEG(.5 * curve(f, [(0, 0), (6, -2), (13, 3), (20, -2), (27, 1.2), (34, -.5), (41, 0), (54, 0)], hold=True)))
        for i, Bc in enumerate(bells):             # bells ring: swing, staggered, dying out
            o = 2 * i
            fr.add_rot(d, Bc['name'], Y, DEG(curve(f, [(0, 0), (4 + o, 0), (9 + o, 20), (15 + o, -17), (21 + o, 13), (27 + o, -9), (33 + o, 5), (39 + o, -2), (45 + o, 0), (54, 0)], hold=True)))
            u = curve(f, [(0, 0), (8 + o, 0), (14 + o, -.35), (22 + o, .1), (30 + o, 0), (54, 0)], hold=True)
            for nm in Bc['lobe_names']:
                fr.add_rot(d, nm, Bc['lobe_axis'][nm], DEG(42) * u)
        for i, b in enumerate(ln):
            fr.add_rot(d, b, l_axis[b], DEG(curve(f, [(0, 0), (8 + i, 5), (15 + i, -6), (22 + i, 3), (30, 0), (54, 0)], hold=True)))
        return fr.on_idle0(d)

    fr.clips(grow, idle, win, GROW, IDLE, WIN)
    return fr


# ---------- daisy ----------
def rig_daisy():
    fr = FR('Daisy')
    el = math.radians(47)
    nd = Vector((0, -math.cos(el), math.sin(el)))
    HS = 1.18
    CD = Vector((-0.004, -0.014, 0.138))
    Bd = CD - nd * .007 * HS
    curve_ = StemCurve([Vector((0, 0, 0)), Vector((0, 0, .05)), Bd - nd * .03, Bd])
    probe = curve_.at(.5)
    head_c = [c for c in fr.comps if c['mats'] == {0, 1}]
    stem_c = min(fr.comps, key=lambda c: min((fr.co[v] - probe).length for v in c['v']))
    rays = [c for c in fr.comps if c['mats'] == {1}]
    leaves = [c for c in fr.comps if c['mats'] == {0} and c is not stem_c]
    assert len(head_c) == 1 and len(rays) == 21 and len(leaves) == 11, (len(head_c), len(rays), len(leaves))
    xh = Vector((1, 0, 0))
    yh = nd.cross(xh)
    for R in rays:
        R['base'] = fr.co[min(R['v'], key=lambda v: (fr.co[v] - CD).length)]
        R['tip'] = fr.co[max(R['v'], key=lambda v: (fr.co[v] - CD).length)]
    rays.sort(key=lambda R: math.atan2((R['tip'] - CD).dot(yh), (R['tip'] - CD).dot(xh)) % (2 * math.pi))
    leaves.sort(key=lambda L: (L['cen'].z > .012, L['cen'].z if L['cen'].z > .012 else math.atan2(L['cen'].y, L['cen'].x)))

    fr.begin()
    fr.bone('root', Vector((0, 0, 0)), Vector((0, 0, 0.02)))
    fr.stem(curve_, 4, top=(.92, 'head'))
    fr.bone('head', Bd, CD + nd * .008, fr.stem_names[-1], roll_ref=yh)
    for i, R in enumerate(rays):
        R['name'] = fr.bone(f'petal_{i + 1:02d}', R['base'], R['tip'], 'head', roll_ref=nd)
    fr.leaf_bones(leaves)
    fr.end()

    for v in stem_c['v']:
        fr.W[v] = fr.stem_w(curve_.nearest(fr.co[v]))
    for v in head_c[0]['v']:
        fr.W[v] = {'head': 1.0}
    for R in rays:                                 # rigid: the bud moves the ray bases off the disc
        for v in R['v']:
            fr.W[v] = {R['name']: 1.0}
    fr.leaf_weights(leaves)
    fr.finish_weights()

    rn = [R['name'] for R in rays]
    phase = {R['name']: i / 21 for i, R in enumerate(rays)}
    r_axis = {R['name']: fold_axis(R['base'], R['tip'], nd) for R in rays}     # + folds forward
    # bud: small rays, bases lifted just above the disc rim, folded into a closed cone in front of the disc
    BASE_, APEX_ = (.0108, .0014), (0.0, .0145)
    bud = {}
    for R in rays:
        rv, r0, h0 = rad_axis(R['base'], CD, nd)
        dv = R['tip'] - R['base']
        phi0 = math.atan2(dv.dot(nd), dv.dot(rv))
        phi1 = math.atan2(APEX_[1] - BASE_[1], APEX_[0] - BASE_[0])
        sc_ = .95 * math.hypot(APEX_[0] - BASE_[0], APEX_[1] - BASE_[1]) / dv.length
        bud[R['name']] = (phi1 - phi0, sc_, fr.local(R['name'], rv * (BASE_[0] - r0) + nd * (BASE_[1] - h0)))
    ln = [L['name'] for L in leaves]
    rosette = [L['name'] for L in leaves if L['arc'] is None]
    l_axis = {}
    for L in leaves:
        dd = L['tip'] - L['base']
        l_axis[L['name']] = Vector((dd.x, dd.y, 0)).normalized().cross(Z).normalized()
    IDLE, GROW, WIN = 120, 60, 54

    def idle(f):
        pose = fr.blank()
        w = 2 * math.pi * f / IDLE
        sway(fr, pose, w, 1.4, 0.8)
        fr.add_rot(pose, 'head', X, DEG(2.0) * math.sin(2 * w + .6))
        fr.add_rot(pose, 'head', Y, DEG(1.2) * math.sin(w + 2.1))
        for i, b in enumerate(ln):
            fr.add_rot(pose, b, l_axis[b], DEG(2.5) * math.sin(2 * w + 1.7 * i))
        for b in rn:
            fr.add_rot(pose, b, r_axis[b], DEG(1.5) * math.sin(2 * w + 2 * math.pi * phase[b]))
        return pose

    def grow(f):
        d = fr.blank()
        d['root'][1] = curve(f, GROW_ROOT)
        fr.add_rot(d, 'head', X, DEG(curve(f, [(0, 8), (28, 8), (38, -2), (44, 0), (60, 0)], hold=True)))
        d['head'][1] = curve(f, [(0, .45), (22, .5), (30, .7), (38, 1.04), (44, .99), (50, 1.0), (60, 1.0)], hold=True)
        for b in rn:                               # rays grow and fold out at once, running round
            u = open_u(f, 27 + 3 * phase[b], 9, .06)
            ang, sc_, loc = bud[b]
            fr.add_rot(d, b, r_axis[b], ang * u)
            d[b][1] = 1 + (sc_ - 1) * u
            d[b][2] = loc * max(u, 0)
        for i, b in enumerate(ln):
            if b in rosette:
                d[b][1] = curve(f, [(0, 1.3), (5, 1.3), (20, 1.04), (26, .99), (32, 1.0), (60, 1.0)], hold=True)
                fr.add_rot(d, b, l_axis[b], DEG(curve(f, [(0, 35), (5, 35), (20, -4), (26, 1.5), (32, 0), (60, 0)], hold=True)))
            else:
                s0 = 8 + 4 * (i - len(rosette))
                d[b][1] = curve(f, [(0, .02), (s0, .05), (s0 + 12, 1.06), (s0 + 17, .98), (s0 + 21, 1.0), (60, 1.0)], hold=True)
                fr.add_rot(d, b, l_axis[b], DEG(curve(f, [(0, 60), (s0, 60), (s0 + 13, -5), (s0 + 18, 1.5), (s0 + 22, 0), (60, 0)], hold=True)))
        return fr.on_idle0(d)

    def win(f):
        d = fr.blank()
        d['root'][1] = curve(f, [(0, 1.0), (6, .92), (9, .91), (15, 1.1), (21, 1.03), (26, .98), (31, 1.03), (37, .99), (43, 1.0), (54, 1.0)], hold=True)
        for b in fr.stem_names:
            fr.add_rot(d, b, X, DEG(curve(f, [(0, 0), (7, 3), (15, -2.5), (22, 1.2), (29, -1), (36, .5), (43, 0), (54, 0)], hold=True)))
        fr.add_rot(d, 'head', X, DEG(curve(f, [(0, 0), (7, 8), (14, -12), (20, -4), (26, -10), (33, -2), (40, 1), (46, 0), (54, 0)], hold=True)))
        fr.add_rot(d, 'head', Y, DEG(curve(f, [(0, 0), (10, 0), (16, 12), (22, -12), (28, 9), (34, -5), (40, 2), (46, 0), (54, 0)], hold=True)))
        for b in rn:
            s = 2 * phase[b]
            fr.add_rot(d, b, r_axis[b], DEG(curve(f, [(0, 0), (7, 8), (15 + s, -20), (21 + s, -8), (26 + s, -15), (33 + s, -3), (39, 3), (45, -1), (50, 0), (54, 0)], hold=True)))
        for i, b in enumerate(ln):
            fr.add_rot(d, b, l_axis[b], DEG(curve(f, [(0, 0), (8 + i, 6), (15 + i, -8), (22 + i, 4), (30, 0), (54, 0)], hold=True)))
        return fr.on_idle0(d)

    fr.clips(grow, idle, win, GROW, IDLE, WIN)
    return fr


class SunflowerFR:                                 # the sunflower above, seen through the FR interface for the checks
    key, rig, mesh, bones, acts = 'Sunflower', rig, mesh_ob, BONES, ACTS
    N = {'Grow': GROW_N, 'Idle': IDLE_N, 'Win': WIN_N}
    idle0 = IDLE0


RIGS = [SunflowerFR, rig_tulip(), rig_bellflower(), rig_daisy()]


# ---------- checks ----------
def chan_values(act, slot, f):
    cb = act.layers[0].strips[0].channelbag(slot)
    return np.array([fc.evaluate(f) for fc in cb.fcurves])


def check(fr):
    acts, N = fr.acts, fr.N

    def pd(a, fa, b, fb):
        return float(np.max(np.abs(chan_values(*acts[a][:2], fa) - chan_values(*acts[b][:2], fb))))
    me_ = fr.mesh.data
    nw = [len(v.groups) for v in me_.vertices]
    sums = [sum(g.weight for g in v.groups) for v in me_.vertices]
    rep_ = {'bones': len(fr.rig.data.bones), 'bone_names': [b.name for b in fr.rig.data.bones],
            'deform_bones': sum(b.use_deform for b in fr.rig.data.bones),
            'modifiers': [m.type for m in fr.mesh.modifiers], 'constraints': sum(len(pb.constraints) for pb in fr.rig.pose.bones),
            'shape_keys': me_.shape_keys is not None,
            'clips': {t: {'action': a.name, 'frames': n, 'seconds': round(n / 30, 3)} for t, (a, s_, n) in acts.items()},
            'weights': {'max_influences': max(nw), 'unweighted_verts': sum(1 for x in nw if x == 0),
                        'sum_min': round(min(sums), 5), 'sum_max': round(max(sums), 5)},
            'loop_idle_start_vs_end': pd('Idle', 0, 'Idle', N['Idle']),
            'grow_end_vs_idle_start': pd('Grow', N['Grow'], 'Idle', 0),
            'win_start_vs_idle_start': pd('Win', 0, 'Idle', 0),
            'win_end_vs_idle_start': pd('Win', N['Win'], 'Idle', 0),
            'rest_vs_idle_start_max_deg': round(max(math.degrees(fr.idle0[b][0].angle) for b in fr.bones), 2)}
    vals = []
    for a, s_, n in acts.values():
        cb = a.layers[0].strips[0].channelbag(s_)
        vals += [fc.evaluate(f) for fc in cb.fcurves if fc.data_path.endswith('scale') for f in range(n + 1)]
    rep_['min_scale'] = round(min(vals), 4)
    adt_ = fr.rig.animation_data
    adt_.use_nla = False
    bounds = {}
    for track, (act, slot, n) in acts.items():
        adt_.action = act
        adt_.action_slot = slot
        lo, hi = np.full(3, 9.0), np.full(3, -9.0)
        for f in list(range(0, n + 1, 5)) + [n]:
            sc.frame_set(f)
            ev = fr.mesh.evaluated_get(bpy.context.evaluated_depsgraph_get())
            m = ev.to_mesh()
            c = np.empty(len(m.vertices) * 3)
            m.vertices.foreach_get('co', c)
            ev.to_mesh_clear()
            mw = np.array(fr.mesh.matrix_world)
            c = c.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]
            lo, hi = np.minimum(lo, c.min(0)), np.maximum(hi, c.max(0))
        bounds[track] = {'min_cm': [round(x * 100, 2) for x in lo], 'max_cm': [round(x * 100, 2) for x in hi],
                         'inside_footprint': bool(max(abs(lo[0]), abs(lo[1]), hi[0], hi[1]) <= FOOT / 2),
                         'height_ok': bool(hi[2] <= .30), 'above_-3cm': bool(lo[2] >= -.03)}
    rep_['bounds_every_5_frames'] = bounds
    adt_.action = None
    adt_.use_nla = True
    return rep_


report = {fr.key: check(fr) for fr in RIGS}
sc.frame_start, sc.frame_end = 0, 120
sc.frame_set(0)
bpy.ops.wm.save_as_mainfile(filepath=BLEND, relative_remap=True)
os.makedirs(CHK, exist_ok=True)
with open(os.path.join(CHK, 'rig_check.json'), 'w') as fh:
    json.dump(report, fh, indent=1)
print('RIGCHECK', json.dumps(report))

# ---------- optional: final GLBs (blender ... --python blumen_rig.py -- export C:/Claude/Schatztruhe-/assets/beet) ----------
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
if len(args) >= 2 and args[0] == 'export':
    dst = args[1]
    os.makedirs(dst, exist_ok=True)

    def export(objs, path, anim):
        for o in bpy.data.objects:
            if o.name in bpy.context.view_layer.objects:
                o.select_set(o in objs)
        bpy.context.view_layer.objects.active = objs[0]
        bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=True, export_apply=False,
                                  export_cameras=False, export_lights=False, export_image_format='AUTO',
                                  export_animations=anim, export_animation_mode='NLA_TRACKS', export_def_bones=True,
                                  export_force_sampling=True, export_skins=anim)
        print('EXPORT', path)
    for fr in RIGS:
        export([fr.rig, fr.mesh], os.path.join(dst, f'FLW_{fr.key}.glb'), True)
    export([bpy.data.objects['SOIL_Cell']], os.path.join(dst, 'SOIL_Cell.glb'), False)
