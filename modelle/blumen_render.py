# Review renders of the flowers (never saves the .blend).
# blender -b modelle/blumen/Flowers_Master_v005.blend --python modelle/blumen_render.py -- [OUTDIR] [views] [wet_rgb] [wet_rough]
# views: comma list of front, ar, silhouette_front, silhouette_ar, flachlicht_ar, kopf_nah, erde_trocken_nass,
#   erde_trocken_nass_spiellicht, erde_nah, beet_3x3_ar, beet_3x3_gemischt_ar, beet_3x3_gemischt_spiellicht_ar,
#   lineup_front, lineup_ar, lineup_silhouette_front, lineup_silhouette_ar, lineup_graustufen_ar, lineup_flachlicht_ar,
#   beet_3x3_mix_ar, beet_3x3_mix_spiellicht_ar, tulpe_nah, glocke_nah, margerite_nah
# "spiellicht" = close to the game: one directional light + hemisphere light, no environment reflection (Cycles)
import bpy, math, os, sys
import numpy as np
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
HERE = os.path.dirname(os.path.dirname(bpy.data.filepath))
out = args[0] if args and args[0] else os.path.join(HERE, 'vorschau', 'blumen')
only = args[1].split(',') if len(args) > 1 and args[1] else None
WET_COLOR = ([float(v) for v in (args[2] if len(args) > 2 and args[2] else '0.42,0.37,0.32').split(',')] * 3)[:3]  # base colour * rgb
WET_ROUGH = float(args[3]) if len(args) > 3 else 0.65     # engine: roughness * factor
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene
flower = bpy.data.objects['FLW_Sunflower_Mesh']
soil = bpy.data.objects['SOIL_Cell']
lights = [bpy.data.objects[n] for n in ('Key', 'Fill', 'Rim')]
FLOWERS = [bpy.data.objects[n] for n in ('FLW_Sunflower_Mesh', 'FLW_Tulip_Mesh', 'FLW_Bellflower_Mesh', 'FLW_Daisy_Mesh')]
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
    mul.inputs[7].default_value = (*WET_COLOR, 1)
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
ENGINE = sc.render.engine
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
    for f in FLOWERS[1:]:
        f.hide_render = True
    sc.render.resolution_x = sc.render.resolution_y = 1080
    for l in lights:
        l.hide_render = False
    bg_cam.inputs['Color'].default_value, bg_light.inputs['Color'].default_value, bg_light.inputs['Strength'].default_value = base_world
    bpy.context.view_layer.material_override = None
    sc.view_settings.view_transform = 'Standard'
    sc.render.engine = ENGINE
    sc.world = world


def game_light():
    # three.js: DirectionalLight 0xfff0d6 x1.25 from (.8, 1.6, 1.1) (y up), HemisphereLight 0xffe9c8 / 0x40200f x.55,
    # no environment map, no tone mapping. Cycles so glossy rays can be kept from seeing the sky.
    for l in lights:
        l.hide_render = True
    sd = bpy.data.lights.new('review_sun', 'SUN')
    sd.energy = 1.25 * math.pi                 # Blender sun = irradiance; three.js legacy light = albedo * intensity
    sd.color = (1, .941, .839)
    sd.angle = math.radians(1)
    sun = bpy.data.objects.new('review_sun', sd)
    sun.rotation_euler = (-Vector((.8, -1.1, 1.6))).to_track_quat('-Z', 'Y').to_euler()
    sc.collection.objects.link(sun)
    temp.append(sun)
    w = bpy.data.worlds.get('preview_game') or bpy.data.worlds.new('preview_game')
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    tc, sep = nt.nodes.new('ShaderNodeTexCoord'), nt.nodes.new('ShaderNodeSeparateXYZ')
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = -1, 1
    grad = nt.nodes.new('ShaderNodeMix')
    grad.data_type = 'RGBA'
    grad.inputs[6].default_value = (.251, .125, .059, 1)
    grad.inputs[7].default_value = (1, .914, .784, 1)
    hemi, cam_bg, black = (nt.nodes.new('ShaderNodeBackground') for _ in range(3))
    hemi.inputs['Strength'].default_value = .55
    cam_bg.inputs['Color'].default_value = (.62, .62, .62, 1)
    black.inputs['Color'].default_value = (0, 0, 0, 1)
    lp = nt.nodes.new('ShaderNodeLightPath')
    m1, m2 = nt.nodes.new('ShaderNodeMixShader'), nt.nodes.new('ShaderNodeMixShader')
    out_w = nt.nodes.new('ShaderNodeOutputWorld')
    nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    nt.links.new(sep.outputs['Z'], mr.inputs['Value'])
    nt.links.new(mr.outputs['Result'], grad.inputs['Factor'])
    nt.links.new(grad.outputs[2], hemi.inputs['Color'])
    nt.links.new(lp.outputs['Is Glossy Ray'], m1.inputs['Fac'])
    nt.links.new(hemi.outputs[0], m1.inputs[1])
    nt.links.new(black.outputs[0], m1.inputs[2])
    nt.links.new(lp.outputs['Is Camera Ray'], m2.inputs['Fac'])
    nt.links.new(m1.outputs[0], m2.inputs[1])
    nt.links.new(cam_bg.outputs[0], m2.inputs[2])
    nt.links.new(m2.outputs[0], out_w.inputs['Surface'])
    sc.world = w
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = 96
    sc.cycles.use_denoising = True


def bed(wet_cells=(), with_flower=True):
    flower.hide_render = not with_flower
    soil.hide_render = True
    wet = wet_material() if wet_cells else None
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            tmp_copy(soil, (i * 0.2, j * 0.2, 0), wet if (i, j) in wet_cells else None)
    ar_cam(0.85, (0, 0, 0.03))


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

# soil dry (left) and wet (right), studio and game-like light
for view in ('erde_trocken_nass', 'erde_trocken_nass_spiellicht'):
    if want(view):
        flower.hide_render = soil.hide_render = True
        if view.endswith('spiellicht'):
            game_light()
        wet = wet_material()
        tmp_copy(soil, (-0.105, 0, 0))
        tmp_copy(soil, (0.105, 0, 0), wet)
        ar_cam(0.42, (0, 0.0, -0.012))
        render(view)
        reset()
        bpy.data.materials.remove(wet)

# one dry cell, close AR view
if want('erde_nah'):
    flower.hide_render = True
    ar_cam(0.27, (0, 0, -0.008))
    render('erde_nah')
    reset()

# 3 x 3 bed with the sunflower in the middle; mixed: four watered cells (centre included)
WET_CELLS = ((0, 0), (1, 0), (-1, -1), (0, 1))
for view, cells, game in (('beet_3x3_ar', (), False), ('beet_3x3_gemischt_ar', WET_CELLS, False),
                          ('beet_3x3_gemischt_spiellicht_ar', WET_CELLS, True)):
    if want(view):
        if game:
            game_light()
        bed(cells)
        render(view)
        reset()


# ---------- phase 2: all four species ----------
def black_override():
    blk = bpy.data.materials.get('preview_black')
    if blk is None:
        blk = bpy.data.materials.new('preview_black')
        blk.use_nodes = True
        nt = blk.node_tree
        nt.nodes.clear()
        em = nt.nodes.new('ShaderNodeEmission')
        em.inputs['Color'].default_value = (0, 0, 0, 1)
        nt.links.new(em.outputs[0], nt.nodes.new('ShaderNodeOutputMaterial').inputs['Surface'])
    bpy.context.view_layer.material_override = blk
    for l in lights:
        l.hide_render = True
    bg_cam.inputs['Color'].default_value = (1, 1, 1, 1)
    bg_light.inputs['Strength'].default_value = 0


def flat_light():
    for l in lights:
        l.hide_render = True
    bg_light.inputs['Color'].default_value = (.62, .62, .62, 1)
    bg_light.inputs['Strength'].default_value = 1.6


def lineup(with_soil=True):
    # sunflower, tulip, bellflower, daisy side by side, each on its own (dry) cell, same scale
    flower.hide_render = soil.hide_render = True
    for x, f in zip((-.3, -.1, .1, .3), FLOWERS):
        tmp_copy(f, (x, 0, 0))
        if with_soil:
            tmp_copy(soil, (x, 0, 0))
    sc.render.resolution_x, sc.render.resolution_y = 1920, 1080


def lineup_front_cam():
    camera('review_lineup_front', (0, -1.2, .13), (0, 0, .12), 50)


def lineup_ar_cam():
    ar_cam(1.0, (0, 0, .05), lens=40)


def desaturate(src, dst):
    img = bpy.data.images.load(src)
    w, h = img.size
    px = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(px)
    px = px.reshape(-1, 4)
    lin = np.where(px[:, :3] <= .04045, px[:, :3] / 12.92, ((px[:, :3] + .055) / 1.055) ** 2.4)
    y = lin @ np.array([.2126, .7152, .0722], np.float32)
    v = np.where(y <= .0031308, y * 12.92, 1.055 * np.power(np.maximum(y, 0), 1 / 2.4) - .055)
    px[:, :3] = v[:, None]
    out_img = bpy.data.images.new('preview_grey', w, h, alpha=False)
    out_img.pixels.foreach_set(px.ravel())
    out_img.filepath_raw = dst
    out_img.file_format = 'PNG'
    out_img.save()
    bpy.data.images.remove(out_img)
    bpy.data.images.remove(img)
    print('RENDER', dst)


for view in ('lineup_front', 'lineup_ar', 'lineup_graustufen_ar'):
    if want(view):
        lineup()
        lineup_front_cam() if view == 'lineup_front' else lineup_ar_cam()
        if view == 'lineup_graustufen_ar':
            tmp = os.path.join(out, '_tmp_lineup_ar.png')
            sc.render.filepath = tmp
            bpy.ops.render.render(write_still=True)
            desaturate(tmp, os.path.join(out, view + '.png'))
            os.remove(tmp)
        else:
            render(view)
        reset()
for view in ('lineup_silhouette_front', 'lineup_silhouette_ar'):
    if want(view):
        lineup(with_soil=False)
        black_override()
        lineup_front_cam() if view.endswith('front') else lineup_ar_cam()
        render(view)
        reset()
if want('lineup_flachlicht_ar'):
    lineup()
    flat_light()
    lineup_ar_cam()
    render('lineup_flachlicht_ar')
    reset()

# mixed 3 x 3 bed, every cell watered: sunflowers on the diagonal, the others around them
MIX = {(-1, 1): 0, (0, 0): 0, (1, -1): 0, (0, -1): 1, (-1, 0): 1, (0, 1): 2, (1, 0): 2, (-1, -1): 3, (1, 1): 3}
# three daisies in the middle row (a daisy win), mixed plants around
MIX_DAISY = {(-1, 0): 3, (0, 0): 3, (1, 0): 3, (-1, -1): 1, (0, -1): 2, (1, -1): 0, (-1, 1): 0, (0, 1): 1, (1, 1): 2}
MIX_TULIP = {(-1, 0): 1, (0, 0): 1, (1, 0): 1, (-1, -1): 3, (0, -1): 2, (1, -1): 0, (-1, 1): 0, (0, 1): 3, (1, 1): 2}
for view, game, mix in (('beet_3x3_mix_ar', False, MIX), ('beet_3x3_mix_spiellicht_ar', True, MIX),
                        ('beet_3x3_margeriten_spiellicht_ar', True, MIX_DAISY),
                        ('beet_3x3_tulpen_spiellicht_ar', True, MIX_TULIP)):
    if want(view):
        if game:
            game_light()
        cells = tuple(mix)
        bed(cells, with_flower=False)
        for (i, j), k in mix.items():
            tmp_copy(FLOWERS[k], (i * .2, j * .2, 0))
        ar_cam(0.9, (0, 0, .05), lens=34)
        render(view)
        reset()


def bloom_box(ob):
    me = ob.data
    ids = {v for p in me.polygons if p.material_index == 1 for v in p.vertices}
    co = np.array([me.vertices[i].co[:] for i in ids])
    return Vector(co.min(0)), Vector(co.max(0))


# close-ups: one plant on a watered cell, camera 30 deg above, framed on the blossoms
for view, k in (('tulpe_nah', 1), ('glocke_nah', 2), ('margerite_nah', 3)):
    if want(view):
        flower.hide_render = soil.hide_render = True
        tmp_copy(FLOWERS[k], (0, 0, 0))
        tmp_copy(soil, (0, 0, 0), wet_material())
        lo, hi = bloom_box(FLOWERS[k])
        c, size = (lo + hi) / 2, max(hi - lo)
        c.z -= size * .25
        d = max(size * 4.2, .2)
        a = math.radians(30)
        camera('review_close', (c.x, c.y - d * math.cos(a), c.z + d * math.sin(a)), c, 60)
        render(view)
        reset()



# ---------- phase 3: sunflower animation (needs Flowers_Master_v006.blend) ----------
CLIPS = (('Grow', 'Sunflower_Grow', (0, 3, 8, 15, 22, 30, 38, 45, 52, 60), 5),
         ('Idle', 'Sunflower_Idle', (0, 12, 24, 36, 48, 60, 72, 84), 4),
         ('Win', 'Sunflower_Win', (0, 7, 12, 16, 22, 30, 38, 54), 4))


def play(act, f, rig='FLW_Sunflower_Rig'):
    adt = bpy.data.objects[rig].animation_data
    adt.use_nla = False
    adt.action = act
    adt.action_slot = act.slots[0]
    sc.frame_set(f)


def stop_play(rig='FLW_Sunflower_Rig'):
    adt = bpy.data.objects[rig].animation_data
    adt.action = None
    adt.use_nla = True
    sc.frame_set(0)


def contact_sheet(files, cols, dst):
    imgs = [bpy.data.images.load(f) for f in files]
    w, h = imgs[0].size
    rows = (len(imgs) + cols - 1) // cols
    sheet = np.ones((rows * h, cols * w, 4), np.float32)
    sheet[:, :, :3] = .8
    for i, img in enumerate(imgs):
        px = np.empty(w * h * 4, np.float32)
        img.pixels.foreach_get(px)
        r, c = i // cols, i % cols
        y0 = (rows - 1 - r) * h                  # blender images start at the bottom row
        sheet[y0:y0 + h, c * w:(c + 1) * w] = px.reshape(h, w, 4)
        bpy.data.images.remove(img)
    out_img = bpy.data.images.new('preview_sheet', cols * w, rows * h, alpha=False)
    out_img.pixels.foreach_set(sheet.ravel())
    out_img.filepath_raw = dst
    out_img.file_format = 'PNG'
    out_img.save()
    bpy.data.images.remove(out_img)
    print('RENDER', dst)


def anim_setup(res, samples):
    game_light()
    sc.cycles.samples = samples
    soil.hide_render = True
    tmp_copy(soil, (0, 0, 0), wet_material())
    sc.render.resolution_x = sc.render.resolution_y = res


# every frame of a clip at 540 px (game light, AR camera), contact sheet, GIF via ffmpeg
# views: anim (all clips) or anim_grow / anim_idle / anim_win
ANIM_CLIPS = [c for c in CLIPS if want('anim') or want('anim_' + c[0].lower())]
if ANIM_CLIPS:
    import shutil, subprocess
    anim_setup(540, 24)
    ar_cam(0.56, (0, -0.01, 0.11), lens=50)
    for clip, aname, picks, cols in ANIM_CLIPS:
        act = bpy.data.actions[aname]
        n = int(round(act.frame_range[1]))
        d = os.path.join(out, 'anim', clip.lower())
        os.makedirs(d, exist_ok=True)
        for f in range(n + 1):
            play(act, f)
            sc.render.filepath = os.path.join(d, f'f{f:03d}.png')
            bpy.ops.render.render(write_still=True)
        contact_sheet([os.path.join(d, f'f{f:03d}.png') for f in picks], cols, os.path.join(out, clip.lower() + '_kontakt.png'))
        ff = shutil.which('ffmpeg')
        if ff:
            gif = os.path.join(out, clip.lower() + '.gif')
            subprocess.run([ff, '-y', '-loglevel', 'error', '-framerate', '30', '-i', os.path.join(d, 'f%03d.png'),
                            '-vf', 'split[a][b];[a]palettegen=max_colors=192[p];[b][p]paletteuse=dither=bayer:bayer_scale=3',
                            '-loop', '0', gif], check=True)
            print('RENDER', gif)
        else:
            print('NO_FFMPEG frames in', d)
    stop_play()
    reset()

# close-up of the head while the bud opens (AR direction, closer)
if want('grow_nah'):
    anim_setup(540, 32)
    ar_cam(0.30, (0.0, -0.02, 0.20), lens=50)
    d = os.path.join(out, 'anim', 'grow_nah')
    os.makedirs(d, exist_ok=True)
    picks = [int(x) for x in os.environ['NAH_FRAMES'].split(',')] if os.environ.get('NAH_FRAMES') else list(range(26, 55, 4))
    for f in picks:
        play(bpy.data.actions['Sunflower_Grow'], f)
        sc.render.filepath = os.path.join(d, f'f{f:03d}.png')
        bpy.ops.render.render(write_still=True)
    contact_sheet([os.path.join(d, f'f{f:03d}.png') for f in picks], int(os.environ.get('NAH_COLS', 4)),
                  os.path.join(out, os.environ.get('NAH_NAME', 'grow_nah_kontakt') + '.png'))
    stop_play()
    reset()

# close-ups of the extreme poses (check deformation at leaf joints and the head)
if want('anim_extrem'):
    anim_setup(1080, 48)
    for clip, f, cam in (('Sunflower_Grow', 20, ((0.06, -0.30, 0.22), (0, -0.01, 0.10))),
                         ('Sunflower_Grow', 38, ((0.05, -0.22, 0.30), (0, -0.01, 0.18))),
                         ('Sunflower_Win', 16, ((0.05, -0.30, 0.36), (0, -0.01, 0.20))),
                         ('Sunflower_Win', 7, ((0.20, -0.24, 0.16), (0, 0, 0.10)))):
        play(bpy.data.actions[clip], f)
        camera('review_extrem', cam[0], cam[1], 50)
        render(f'extrem_{clip.split("_")[1].lower()}_{f:03d}')
    stop_play()
    reset()

# ---------- phase 4: tulip / bellflower / daisy clips, bed finale (needs Flowers_Master_v009.blend) ----------
FLOWER_ANIM = {'tulpe': 'Tulip', 'glocke': 'Bellflower', 'margerite': 'Daisy'}
GROW_PICKS = (0, 3, 8, 15, 22, 30, 38, 45, 52, 60)
WIN_PICKS = (0, 7, 12, 16, 22, 30, 38, 54)


def gif_from(d, dst, fps=30):
    import shutil, subprocess
    ff = shutil.which('ffmpeg')
    if not ff:
        print('NO_FFMPEG frames in', d)
        return
    subprocess.run([ff, '-y', '-loglevel', 'error', '-framerate', str(fps), '-i', os.path.join(d, 'f%03d.png'),
                    '-vf', 'split[a][b];[a]palettegen=max_colors=192[p];[b][p]paletteuse=dither=bayer:bayer_scale=3',
                    '-loop', '0', dst], check=True)
    print('RENDER', dst)


# views: anim_tulpe / anim_glocke / anim_margerite -> grow_kontakt_<n>.png, win_kontakt_<n>.png, grow_<n>.gif
for nick, key in FLOWER_ANIM.items():
    if not want('anim_' + nick):
        continue
    anim_setup(540, 24)
    flower.hide_render = True
    fl = bpy.data.objects[f'FLW_{key}_Mesh']
    fl.hide_render = False
    ar_cam(0.56, (0, -0.01, 0.10), lens=50)
    rig_name = f'FLW_{key}_Rig'
    for clip, picks, cols in (('Grow', GROW_PICKS, 5), ('Win', WIN_PICKS, 4)):
        act = bpy.data.actions[f'{key}_{clip}']
        n = int(round(act.frame_range[1]))
        d = os.path.join(out, 'anim', f'{nick}_{clip.lower()}')
        os.makedirs(d, exist_ok=True)
        frames = range(n + 1) if clip == 'Grow' else picks
        for f in frames:
            play(act, f, rig_name)
            sc.render.filepath = os.path.join(d, f'f{f:03d}.png')
            bpy.ops.render.render(write_still=True)
        contact_sheet([os.path.join(d, f'f{f:03d}.png') for f in picks], cols, os.path.join(out, f'{clip.lower()}_kontakt_{nick}.png'))
        if clip == 'Grow':
            gif_from(d, os.path.join(out, f'grow_{nick}.gif'))
    stop_play(rig_name)
    fl.hide_render = True
    reset()


class Poser:
    """Copy of a flower (rig + mesh) at a cell; pose set per frame straight from the baked actions."""

    def __init__(self, key, loc):
        src_rig, src_mesh = bpy.data.objects[f'FLW_{key}_Rig'], bpy.data.objects[f'FLW_{key}_Mesh']
        self.rig = src_rig.copy()
        self.rig.animation_data_clear()
        self.rig.location = loc
        sc.collection.objects.link(self.rig)
        temp.append(self.rig)
        m = src_mesh.copy()
        m.parent = self.rig
        m.matrix_parent_inverse.identity()
        m.location = (0, 0, 0)
        m.modifiers['Armature'].object = self.rig
        m.hide_render = False
        sc.collection.objects.link(m)
        temp.append(m)
        self.chans = {}
        for clip in ('Grow', 'Idle', 'Win'):
            act = bpy.data.actions[f'{key}_{clip}']
            cb = act.layers[0].strips[0].channelbag(act.slots[0])
            lst = []
            for fc in cb.fcurves:
                bname = fc.data_path.split('"')[1]
                attr = fc.data_path.rsplit('.', 1)[1]
                lst.append((fc, self.rig.pose.bones[bname], attr, fc.array_index))
            self.chans[clip] = (lst, int(round(act.frame_range[1])))

    def values(self, clip, t):
        lst, n = self.chans[clip]
        t = min(max(t, 0), n)
        return [fc.evaluate(t) for fc, pb, attr, i in lst]

    def pose(self, clip, t, blend=None):
        # blend = (clip_b, t_b, w): short cross-fade like the engine would do (channel lerp, then renormalise)
        v = self.values(clip, t)
        if blend:
            vb = self.values(blend[0], blend[1])
            v = [x + (y - x) * blend[2] for x, y in zip(v, vb)]
        for (fc, pb, attr, i), x in zip(self.chans[clip][0], v):
            getattr(pb, attr)[i] = x
        if blend:
            for pb in self.rig.pose.bones:
                pb.rotation_quaternion.normalize()


# view beet_finale: all nine grow slightly staggered, then the three sunflowers of the middle row play Win
if want('beet_finale'):
    anim_setup(540, 20)
    flower.hide_render = True
    for o in temp[:]:
        if o.name.startswith('SOIL'):
            bpy.data.objects.remove(o, do_unlink=True)
            temp.remove(o)
    FINAL = {(-1, 0): 'Sunflower', (0, 0): 'Sunflower', (1, 0): 'Sunflower',
             (-1, 1): 'Tulip', (0, 1): 'Daisy', (1, 1): 'Bellflower',
             (-1, -1): 'Daisy', (0, -1): 'Bellflower', (1, -1): 'Tulip'}
    START = {(-1, -1): 0, (1, 1): 4, (0, 0): 8, (1, -1): 12, (-1, 1): 16, (0, -1): 20, (1, 0): 24, (-1, 0): 28, (0, 1): 32}
    WIN_AT, TOTAL = 100, 156
    bed(tuple(FINAL), with_flower=False)
    posers = {c: Poser(k, (c[0] * .2, c[1] * .2, 0)) for c, k in FINAL.items()}
    ar_cam(0.9, (0, 0, .06), lens=34)
    d = os.path.join(out, 'anim', 'beet_finale')
    os.makedirs(d, exist_ok=True)
    for f in range(TOTAL):
        for c, P in posers.items():
            t = f - START[c]
            if t < 60:
                P.pose('Grow', t)
            elif FINAL[c] == 'Sunflower' and c[1] == 0 and WIN_AT <= f < WIN_AT + 54:
                w = min((f - WIN_AT + 1) / 6, 1.0)            # 6-frame cross-fade from the running idle into Win
                ti = (WIN_AT - START[c] - 60) % P.chans['Idle'][1]
                P.pose('Idle', ti, ('Win', f - WIN_AT, w)) if w < 1 else P.pose('Win', f - WIN_AT)
            else:
                ti = (t - 60) if f < WIN_AT or FINAL[c] != 'Sunflower' or c[1] != 0 else f - WIN_AT - 54
                P.pose('Idle', ti % P.chans['Idle'][1])
        sc.frame_set(0)
        bpy.context.view_layer.update()
        sc.render.filepath = os.path.join(d, f'f{f:03d}.png')
        bpy.ops.render.render(write_still=True)
    gif_from(d, os.path.join(out, 'beet_finale.gif'))
    reset()

for m in [m for m in bpy.data.materials if m.name.startswith('preview_soil_wet')]:
    bpy.data.materials.remove(m)
print('ENGINE', sc.render.engine, 'WET', WET_COLOR, WET_ROUGH)
