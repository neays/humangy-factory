# HUMANGY challenge format: "Can your pet humans survive a freezing night?"
# Glass tank on Gy's table, 4 real historical warming methods built piece by piece.
# Plates: 48 frames @24 fps (2 s). ONEWAY build shots play once and hold.
import math, random
import bpy
from mathutils import Vector
import gylib as G
import shots_long as SL
import shots_gy as SG
from shots_long import lie_at, stand_at, smooth, lerp

FPS = 24
LOOP = 48
TX = 200.0
TW, TD, TH = 3.6, 2.8, 2.0           # tank width (x), depth (y), height (z)
TANK_GY = (TX + 0.2, 4.6, -3.9)
GY_SCALE = 5.0
ARML, ARMR = (-25, 75, 0), (-25, -75, 0)
SHOTS = ['T_hook', 'T_cold', 'T_crate', 'T_box1', 'T_box2', 'T_gy1', 'T_pan1', 'T_pan2',
         'T_cur1', 'T_cur2', 'T_pile1', 'T_pile2', 'T_gy2', 'T_freeze', 'T_end']
ONEWAY = {'T_box1', 'T_box2', 'T_pan1', 'T_cur1', 'T_pile1'}
NIGHT = set()
ZA, ZB, ZC, ZD = (TX - 0.95, 0.70), (TX + 0.95, 0.70), (TX - 0.95, -0.72), (TX + 0.85, -0.72)


def pop(p):
    """0..1 -> scale with overshoot."""
    if p <= 0:
        return 0.0
    if p >= 1:
        return 1.0
    return 1 + 0.25 * math.sin(p * math.pi) * (1 - p) * 2 - (1 - p) ** 3


def glass_mat(name='tank_glass', fac=0.05):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N, L = nt.nodes, nt.links
    for n in list(N):
        N.remove(n)
    tr = N.new('ShaderNodeBsdfTransparent'); em = N.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (0.80, 0.95, 1.0, 1); em.inputs['Strength'].default_value = 1.0
    mx = N.new('ShaderNodeMixShader'); mx.inputs['Fac'].default_value = fac
    out = N.new('ShaderNodeOutputMaterial')
    L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    for attr, val in (('surface_render_method', 'BLENDED'), ('blend_method', 'BLEND')):
        try: setattr(m, attr, val)
        except Exception: pass
    try: m.use_backface_culling = False
    except Exception: pass
    return m


def piece(R, group, obj, delay_order):
    R.setdefault('build', {}).setdefault(group, []).append((obj, Vector(obj.location), tuple(obj.scale), delay_order))


def bed(prefix, cx, cy, w, d, quilt, R=None, group=None):
    T = G.mat_toon
    wood = T('bedwood', (0.66, 0.42, 0.26), shade=0.66)
    objs = []
    objs.append(G.box(prefix + '_frame', (w, d, 0.18), (cx, cy, 0.17), mat=wood, outline=0.012, bevel=0.03))
    objs.append(G.box(prefix + '_matt', (w * 0.94, d * 0.94, 0.10), (cx, cy, 0.30), mat=T('matt', (0.97, 0.96, 0.93)), outline=0.008, bevel=0.03))
    objs.append(G.box(prefix + '_pillow', (w * 0.8, 0.18, 0.08), (cx, cy + d * 0.36, 0.38), mat=T('pillow', (1, 1, 1)), outline=0.006, bevel=0.035))
    objs.append(G.box(prefix + '_quilt', (w * 0.98, d * 0.62, 0.07), (cx, cy - d * 0.17, 0.39), mat=quilt, outline=0.008, bevel=0.03))
    if R is not None:
        for i, o in enumerate(objs):
            piece(R, group, o, i)
    return objs


def build():
    R = SG.build()
    T = G.mat_toon; E = G.mat_emit
    rnd = random.Random(7)
    # ---- room: table, backdrop, window with snow night
    G.cyl('tk_table', 7.5, 0.5, (TX, 2.0, -0.25), mat=T('tk_tablem', (0.80, 0.68, 0.90), shade=0.72), outline=0.03, verts=64)
    G.box('tk_back', (60, 0.3, 40), (TX, 26, 8), mat=T('tk_wall', (0.62, 0.78, 0.92), pattern='stripes', col2=(0.70, 0.84, 0.96), scale=1.2), outline=0)
    G.box('tk_win', (9, 0.4, 7), (TX - 9, 25.7, 8), mat=E('tk_night', (0.18, 0.22, 0.45)), outline=0.04)
    for i in range(40):
        G.sphere('tk_star%d' % i, 0.06, (TX - 13 + rnd.uniform(0, 8), 25.4, 5 + rnd.uniform(0, 6)), mat=E('tk_starm', (1, 1, 0.9), 1.5), outline=0, seg=6, ring=4)
    G.sphere('tk_moon', 0.9, (TX - 7, 25.3, 10), mat=E('tk_moonm', (1.0, 0.95, 0.75), 1.3), outline=0)
    # ---- tank
    frame = T('tk_frame', (0.55, 0.85, 0.95), shade=0.8, rim=0.2)
    hx, hy = TW / 2, TD / 2
    for sx in (-1, 1):
        for sy in (-1, 1):
            G.cyl('tk_post%d%d' % (sx, sy), 0.03, TH, (TX + sx * hx, sy * hy, TH / 2), mat=frame, outline=0.006, verts=12)
    for z in (0.02, TH):
        for sy in (-1, 1):
            G.cyl('tk_ex%.1f%d' % (z, sy), 0.03, TW, (TX, sy * hy, z), rot=(0, math.radians(90), 0), mat=frame, outline=0.006, verts=12)
        for sx in (-1, 1):
            G.cyl('tk_ey%.1f%d' % (z, sx), 0.03, TD, (TX + sx * hx, 0, z), rot=(math.radians(90), 0, 0), mat=frame, outline=0.006, verts=12)
    gm = glass_mat()
    for nm, size, loc in (('back', (TW, 0.01, TH), (TX, hy, TH / 2)), ('front', (TW, 0.01, TH), (TX, -hy, TH / 2)),
                          ('left', (0.01, TD, TH), (TX - hx, 0, TH / 2)), ('right', (0.01, TD, TH), (TX + hx, 0, TH / 2))):
        G.box('tk_glass_' + nm, size, loc, mat=gm, outline=0, bevel=0).hide_render = True
    shine = E('tk_shinem', (0.92, 0.98, 1.0), 1.0)
    for i, (x0, w) in enumerate(((-1.35, 0.06), (-1.2, 0.025), (1.45, 0.04))):
        G.box('tk_shine%d' % i, (w, 0.005, TH * 0.9), (TX + x0, -hy - 0.01, TH * 0.5), rot=(0, math.radians(-18), 0), mat=shine, outline=0, bevel=0)
    # ---- snow floor, lumps, frost
    snow = T('tk_snow', (0.97, 0.98, 1.0), shade=0.82)
    G.box('tk_snowfloor', (TW - 0.04, TD - 0.04, 0.08), (TX, 0, 0.04), mat=snow, outline=0.01, bevel=0.03)
    for i in range(70):
        x = rnd.uniform(-hx + 0.1, hx - 0.1); y = rnd.uniform(-hy + 0.1, hy - 0.1)
        if abs(y) < 0.25 or min(abs(x - (ZA[0] - TX)), abs(x - (ZB[0] - TX))) < 0.5:
            pass
        r = rnd.uniform(0.04, 0.11)
        G.sphere('tk_lump%d' % i, r, (TX + x, y, 0.07), scale=(1.4, 1.2, 0.5), mat=snow, outline=0.004, seg=10, ring=6)
    frost = T('tk_frost', (0.88, 0.96, 1.0), shade=0.85)
    for i in range(90):
        side = i % 4; u = rnd.uniform(-1, 1)
        if side == 0: loc = (TX + u * hx, hy - 0.03, 0.08)
        elif side == 1: loc = (TX + u * hx, -hy + 0.03, 0.08)
        elif side == 2: loc = (TX - hx + 0.03, u * hy, 0.08)
        else: loc = (TX + hx - 0.03, u * hy, 0.08)
        G.sphere('tk_frost%d' % i, rnd.uniform(0.05, 0.14), loc, scale=(1, 1, 1.5), mat=frost, outline=0.004, seg=10, ring=6)
    # icicles on top frame edges
    ice = T('tk_ice', (0.75, 0.92, 1.0), shade=0.8, rim=0.3)
    for i in range(14):
        y = -hy + 0.1 + i * (TD - 0.2) / 13
        for sx in (-1, 1):
            G.cyl('tk_icicle%d%d' % (i, sx), 0.035, 0.14 + 0.12 * rnd.random(), (TX + sx * (hx - 0.02), y, TH - 0.10), mat=ice, outline=0.004, verts=8, r2=0.002)
    # props: snowman, firewood (no fire!), thermometer
    G.sphere('tk_sm1', 0.12, (TX - 1.55, -1.15, 0.16), mat=snow, outline=0.006)
    G.sphere('tk_sm2', 0.085, (TX - 1.55, -1.15, 0.35), mat=snow, outline=0.006)
    G.cyl('tk_smnose', 0.012, 0.06, (TX - 1.55, -1.24, 0.35), rot=(math.radians(90), 0, 0), mat=T('carrot', (1.0, 0.55, 0.15)), outline=0.003, r2=0.001)
    for j, dx in enumerate((-0.03, 0.03)):
        G.sphere('tk_smeye%d' % j, 0.01, (TX - 1.55 + dx, -1.23, 0.37), mat=E('blk', G.C['black']), outline=0)
    for j in range(5):
        G.cyl('tk_log%d' % j, 0.035, 0.32, (TX - 0.40 + 0.075 * (j % 3), -1.0, 0.12 + 0.065 * (j // 3)), rot=(math.radians(90), 0, 0),
              mat=T('log', (0.55, 0.35, 0.22), pattern='stripes', col2=(0.45, 0.28, 0.18), scale=30), outline=0.004, verts=10)
    G.box('tk_thermo', (0.07, 0.02, 0.7), (TX + 1.55, hy - 0.02, 1.0), mat=T('thermw', (1, 1, 1)), outline=0.005, bevel=0.01)
    G.box('tk_thermoline', (0.018, 0.01, 0.12), (TX + 1.55, hy - 0.035, 0.75), mat=E('thermb', (0.2, 0.5, 1.0), 1.2), outline=0)
    G.sphere('tk_thermobulb', 0.045, (TX + 1.55, hy - 0.03, 0.64), mat=E('thermb', (0.2, 0.5, 1.0), 1.2), outline=0.004)
    # ---- supply crate (centre back)
    crate = T('tk_crate', (0.80, 0.58, 0.36), pattern='planks', col2=(0.70, 0.48, 0.28), scale=5)
    R['crate'] = G.box('tk_cratebox', (0.55, 0.40, 0.30), (TX, 0.95, 0.23), mat=crate, outline=0.01, bevel=0.02)
    for i in range(4):
        G.box('tk_cplank%d' % i, (0.08, 0.70, 0.04), (TX - 0.18 + 0.12 * i, 0.95, 0.40 + 0.02 * i), rot=(math.radians(8 * (i - 1.5)), 0, math.radians(10 * (i - 1.5))),
              mat=G.mat_toon('bedwood', (0.66, 0.42, 0.26), shade=0.66), outline=0.006, bevel=0.01)
    G.cyl('tk_cloth', 0.08, 0.5, (TX + 0.38, 0.95, 0.12), rot=(0, math.radians(90), 0), mat=T('tk_clothm', (0.85, 0.25, 0.30)), outline=0.006)
    # ---- ZONE A: box bed (Brittany)
    ax, ay = ZA; dark = T('darkwood', (0.55, 0.34, 0.20), shade=0.68); wood = T('wood', (0.78, 0.52, 0.32), shade=0.68)
    parts = [G.box('ba_floor', (0.78, 1.02, 0.12), (ax, ay, 0.14), mat=dark, outline=0.01, bevel=0.02),
             G.box('ba_matt', (0.70, 0.94, 0.08), (ax, ay, 0.24), mat=T('matt', (0.97, 0.96, 0.93)), outline=0.006, bevel=0.03),
             G.box('ba_pillow', (0.55, 0.16, 0.07), (ax, ay + 0.36, 0.31), mat=T('pillow', (1, 1, 1)), outline=0.006, bevel=0.03),
             G.box('ba_back', (0.78, 0.06, 0.78), (ax, ay + 0.51, 0.58), mat=dark, outline=0.01, bevel=0.02),
             G.box('ba_wl', (0.78, 0.06, 0.78), (ax, ay - 0.51, 0.58), mat=dark, outline=0.01, bevel=0.02),
             G.box('ba_sideL', (0.06, 1.02, 0.78), (ax - 0.39, ay, 0.58), mat=dark, outline=0.01, bevel=0.02),
             G.box('ba_roof', (0.86, 1.10, 0.07), (ax, ay, 1.0), mat=dark, outline=0.01, bevel=0.02),
             G.box('ba_carv', (0.02, 0.5, 0.12), (ax + 0.42, ay, 0.92), mat=T('brass', (0.95, 0.75, 0.30)), outline=0.004, bevel=0.005)]
    for i, o in enumerate(parts):
        piece(R, 'box', o, i)
    R['ba_doors'] = []
    for k, s in enumerate((-1, 1)):
        d = G.box('ba_door%d' % k, (0.05, 0.50, 0.60), (ax + 0.41, ay + s * 0.25, 0.58), mat=wood, outline=0.008, bevel=0.01)
        for j in range(3):
            G.cyl('ba_slat%d%d' % (k, j), 0.01, 0.46, (0.03, -0.15 + 0.15 * j, 0), mat=dark, parent=d, outline=0.003, verts=8)
        R['ba_doors'].append((d, s))
    # ---- ZONE B: bed + warming pan
    bx, by = ZB
    bed('bb', bx, by, 0.78, 1.02, T('quiltb', (0.45, 0.62, 0.92), pattern='checker', col2=(0.95, 0.95, 1.0), scale=7))
    R['bb_glow'] = G.sphere('bb_glow', 0.30, (bx, by - 0.15, 0.44), scale=(1.1, 1.3, 0.25), mat=glass_mat('bb_glowm', 0.45), outline=0)
    R['bb_glow'].active_material.node_tree.nodes['Emission'].inputs['Color'].default_value = (1.0, 0.6, 0.2, 1)
    R['tpan'] = G.empty('tpan')
    copper = T('copper', (0.85, 0.48, 0.28), shade=0.62, rim=0.2)
    G.cyl('tpan_body', 0.13, 0.05, (0, 0, 0), mat=copper, parent=R['tpan'], outline=0.008)
    G.cyl('tpan_lid', 0.135, 0.012, (0, 0, 0.03), mat=T('brasslid', (0.95, 0.75, 0.35), rim=0.2), parent=R['tpan'], outline=0.006)
    G.cyl('tpan_handle', 0.015, 0.8, (0.5, 0, 0.02), rot=(0, math.radians(90), 0), mat=wood, parent=R['tpan'], outline=0.005)
    for i in range(6):
        G.sphere('tpan_coal%d' % i, 0.028, (0.05 * math.cos(i * 1.2), 0.05 * math.sin(i * 1.2), 0.045), mat=E('coal', (1.0, 0.40, 0.08), 2.0), parent=R['tpan'], outline=0)
    G.sphere('tpan_aura', 0.22, (0, 0, 0.06), scale=(1.2, 1.2, 0.6), mat=E('panglowm', (1.0, 0.55, 0.2), 0.35), parent=R['tpan'], outline=0)
    # ---- ZONE C: four-poster with curtains
    cx, cy = ZC
    bed('bc', cx, cy, 0.78, 1.02, T('quiltc', (0.95, 0.80, 0.40), pattern='stripes', col2=(0.98, 0.90, 0.60), scale=10))
    red = T('curtr', (0.80, 0.20, 0.25)); oak = T('oak', (0.50, 0.30, 0.16), shade=0.66)
    for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        piece(R, 'cur', G.cyl('bc_post%d' % i, 0.025, 1.05, (cx + sx * 0.40, cy + sy * 0.52, 0.55), mat=oak, outline=0.005, verts=10), i)
    piece(R, 'cur', G.box('bc_canopy', (0.86, 1.10, 0.06), (cx, cy, 1.08), mat=oak, outline=0.008, bevel=0.01), 4)
    piece(R, 'cur', G.box('bc_valance', (0.88, 1.12, 0.10), (cx, cy, 1.02), mat=red, outline=0.008, bevel=0.01), 5)
    R['curtains'] = []
    for i, (size, loc) in enumerate((((0.84, 0.03, 0.9), (cx, cy - 0.54, 0.56)), ((0.03, 1.06, 0.9), (cx - 0.42, cy, 0.56)),
                                     ((0.03, 1.06, 0.9), (cx + 0.42, cy, 0.56)), ((0.84, 0.03, 0.9), (cx, cy + 0.54, 0.56)))):
        c = G.box('bc_curt%d' % i, size, loc, mat=T('curtr2', (0.78, 0.18, 0.24), pattern='stripes', col2=(0.70, 0.14, 0.20), scale=14), outline=0.006, bevel=0.01)
        R['curtains'].append((c, Vector(loc)))
    R['bc_leak'] = G.box('bc_leak', (0.05, 0.02, 0.8), (cx + 0.05, cy - 0.56, 0.56), mat=E('leakm', (1.0, 0.75, 0.35), 1.2), outline=0)
    # ---- ZONE D: the pile (one wide bed)
    dx, dy = ZD
    bed('bd', dx, dy, 1.78, 1.02, T('quiltd', (0.45, 0.78, 0.55), pattern='checker', col2=(0.98, 0.92, 0.55), scale=6))
    # extra human for the pan bed
    return R


HUMANS = lambda R: R['hs'] + [R['e1'], R['e2']]


def _reset(R):
    SL._hide_all(R)
    import shots_week as SW
    SW._hide_new(R)
    for grp in R.get('build', {}).values():
        for o, loc, sc, _ in grp:
            o.location = loc; o.scale = sc; o.hide_render = False
    for d, s in R['ba_doors']:
        d.location.y = ZA[1] + s * 0.25; G.set_visible(d, True)
    for c, loc in R['curtains']:
        c.location = loc; c.scale = (1, 1, 1); c.hide_render = False
    R['bc_leak'].hide_render = False
    R['bb_glow'].hide_render = False
    for n in ('bb', 'bc', 'bd'):
        for part in ('frame', 'matt', 'pillow', 'quilt'):
            bpy.data.objects['%s_%s' % (n, part)].hide_render = False
    G.set_visible(R['tpan'], False)


def apply_build(R, group, p, drop=0.6):
    grp = R['build'][group]; n = max(o[3] for o in grp) + 1
    for o, loc, sc, i in grp:
        q = (p * (n + 1.5) - i) / 1.5               # each piece takes ~1.5 slots
        q = max(0.0, min(1.0, q))
        s = pop(q)
        o.hide_render = q <= 0
        o.scale = (sc[0] * max(s, 0.001), sc[1] * max(s, 0.001), sc[2] * max(s, 0.001))
        o.location = loc + Vector((0, 0, drop * (1 - smooth(q)) ** 2))


def update(R, shot, k):
    if shot not in SHOTS:
        return SG.update(R, shot, k)
    SL.update(R, 'S1a_dark', 0)
    _reset(R)
    t = k / FPS; x = smooth(k / (LOOP - 1)); p = k / (LOOP - 1)
    gy, cam = R['gy'], R['cam']
    h0, h1, h3, hN = R['hs']; e1 = R['e1']
    cam_ = SL._cam
    show = lambda h: G.set_visible(h.root, True)
    gy.root.location = TANK_GY; gy.root.scale = (GY_SCALE,) * 3
    bL = G.blink_curve(t, 1.9, 0.3); bR = G.blink_curve(t, 1.9, 0.15)
    talk = 0.25 + 0.3 * abs(math.sin(t * 9))
    gy.set(t, lidL=0.25 + 0.75 * bL, lidR=0.3 + 0.7 * bR, tilt=0.3, look=(0, 0.9), smile=1.6, head=(16, 0, 4 * math.sin(t * 1.3)),
           lean=10, armL=ARML, armR=ARMR)
    # default: all builds finished
    for g in ('box', 'cur'):
        apply_build(R, g, 1.0)
    shiver = lambda h, i, st=(0, 0): (show(h), stand_at(h, (TX + st[0], st[1], 0.08), [10, -15, 20, -5][i]),
                                      h.set(t, blink=G.blink_curve(t, 1.5 + 0.2 * i, i), brow=0.5, brow_in=1.0, mouth=0.12, mouth_w=0.6,
                                            arms=(-25, -25), shake=1.0, look=(0, 0.3)))
    hide_all_builds = lambda: [setattr(o, 'hide_render', True) for grp in R['build'].values() for o, *_ in grp]
    WIDE = ((TX + 0.9, -5.3, 1.35), (TX + 0.8, -5.0, 1.4))

    if shot in ('T_hook', 'T_cold', 'T_crate', 'T_freeze'):
        hide_all_builds()
        for d, s in R['ba_doors']:
            G.set_visible(d, False)
        for c, _ in R['curtains']:
            c.hide_render = True
        for n in ('bb', 'bc', 'bd'):
            for part in ('frame', 'matt', 'pillow', 'quilt'):
                bpy.data.objects['%s_%s' % (n, part)].hide_render = True
        R['bc_leak'].hide_render = True; R['bb_glow'].hide_render = True
        spots = [(-0.66, -0.12), (-0.22, -0.34), (0.22, -0.14), (0.66, -0.36)]
        for i, h in enumerate((h0, h1, h3, hN)):
            shiver(h, i, spots[i])
        if shot == 'T_hook':
            cam_(cam, lerp(*WIDE, x), lerp((TX, 1.5, 2.35), (TX, 1.5, 2.45), x), 22, 11.0)
        elif shot == 'T_cold':
            gy.set(t, lid=0.5, look=(0, 0.9))
            cam_(cam, lerp((TX + 0.15, -1.55, 0.75), (TX + 0.12, -1.45, 0.74), x), (TX + 0.05, -0.25, 0.62), 30, 3.0)
        elif shot == 'T_crate':
            for i, h in enumerate((h0, h1, h3, hN)):
                h.set(t, blink=G.blink_curve(t, 1.6 + 0.2 * i, i), brow=0.8, mouth=0.35, look=(0, -0.4), head=(-12, 0, 0), arms=(-20, -20), shake=0.5)
                h.root.rotation_euler.z = math.radians(180 + [15, -10, 10, -15][i])
                h.root.location.y += 0.35
            cam_(cam, lerp((TX + 1.35, -0.55, 0.85), (TX + 1.28, -0.48, 0.84), x), (TX, 0.80, 0.33), 26, 4.0)
        else:  # freeze: horrified faces looking up at Gy
            gy.set(t, lidL=0.1, lidR=0.15, look=(0, 1.0), smile=2.0, open_=talk, head=(18, 0, 0), lean=10, armL=ARML, armR=ARMR)
            for i, h in enumerate((h0, h1, h3, hN)):
                h.set(t, blink=0.0, brow=1.2, brow_in=-0.3, mouth=0.9, mouth_w=0.8, look=(0, -1), head=(-30, 0, [8, -6, 5, -8][i]), arms=(60, 60), shake=0.6)
            cam_(cam, lerp((TX + 0.1, -1.75, 1.35), (TX + 0.1, -1.65, 1.33), x), (TX + 0.05, -0.25, 0.60), 28, 4.0)
    elif shot in ('T_box1', 'T_box2'):
        for g in ('cur',):
            for o, *_ in R['build'][g]:
                o.hide_render = True
        show(h1); lie_at(h1, (ZA[0], ZA[1] - 0.44, 0.40), roll=10)
        if shot == 'T_box1':
            apply_build(R, 'box', min(1.0, p * 1.15))
            for d, s in R['ba_doors']:
                G.set_visible(d, False)
            h1.set(t, blink=G.blink_curve(t, 1.4), brow=0.6, mouth=0.3, look=(0.3, 0.5), shake=1.0 - p)
        else:
            for d, s in R['ba_doors']:
                d.location.y = ZA[1] + s * (0.25 + 0.30 * (1 - smooth(min(1, p * 1.4))))
            h1.set(t, blink=min(1, p * 1.6), brow=0.1, mouth=0.18, look=(1, 0.2))
        cam_(cam, lerp((ZA[0] + 1.75, ZA[1] - 0.95, 1.15), (ZA[0] + 1.65, ZA[1] - 0.88, 1.12), x), (ZA[0] + 0.05, ZA[1], 0.52), 26, 4.0)
    elif shot in ('T_pan1', 'T_pan2'):
        show(e1); lie_at(e1, (ZB[0], ZB[1] - 0.44, 0.52), roll=10)
        if shot == 'T_pan1':
            G.set_visible(R['tpan'], True)
            u = smooth(min(1, p * 1.2))
            R['tpan'].location = (ZB[0] + 1.15 - 0.95 * u, ZB[1] - 0.15, 0.36 + 0.25 * (1 - u))
            R['bb_glow'].scale = (1.1 * u, 1.3 * u + 0.01, 0.35 * u + 0.01)
            e1.set(t, blink=G.blink_curve(t, 1.3), brow=0.9 * (1 - u), brow_in=1 - u, mouth=0.2 + 0.2 * u, shake=1 - u, look=(1, 0.2))
        else:
            g = 1 + 0.12 * math.sin(t * 5)
            R['bb_glow'].scale = (1.1 * g, 1.3 * g, 0.35 * g)
            e1.set(t, blink=1.0, brow=-0.2, mouth=0.35, mouth_w=1.3, head=(0, 0, 6 * math.sin(t * 2)))
        cam_(cam, lerp((ZB[0] - 1.0, ZB[1] - 1.35, 1.55), (ZB[0] - 0.92, ZB[1] - 1.26, 1.50), x), (ZB[0] + 0.1, ZB[1] + 0.05, 0.38), 26, 4.0)
    elif shot in ('T_cur1', 'T_cur2'):
        show(h3); lie_at(h3, (ZC[0], ZC[1] - 0.44, 0.52), roll=10)
        if shot == 'T_cur1':
            apply_build(R, 'cur', min(1.0, p * 1.6), drop=0.8)
            q = max(0.0, (p - 0.55) / 0.45)
            for c, loc in R['curtains']:
                s = max(0.001, smooth(q)); c.scale = (1, 1, s); c.location = loc + Vector((0, 0, 0.45 * (1 - s)))
                c.hide_render = q <= 0
            R['bc_leak'].hide_render = q < 0.95
            h3.set(t, blink=G.blink_curve(t, 1.5), brow=0.7, brow_in=0.5, mouth=0.2, look=(0, 0.8), shake=1 - q)
            cam_(cam, lerp((ZC[0] + 1.25, ZC[1] - 1.75, 1.15), (ZC[0] + 1.15, ZC[1] - 1.62, 1.12), x), (ZC[0], ZC[1], 0.62), 26, 4.0)
        else:
            R['bc_leak'].scale = (1 + 0.3 * math.sin(t * 4), 1, 1)
            cam_(cam, lerp((ZC[0] + 0.9, ZC[1] - 1.9, 0.75), (ZC[0] + 0.85, ZC[1] - 1.8, 0.78), x), (ZC[0], ZC[1], 0.62), 26, 4.0)
    elif shot in ('T_pile1', 'T_pile2'):
        xs = [-0.66, -0.22, 0.22, 0.66]
        for i, h in enumerate((h0, h1, h3, hN)):
            show(h)
            q = 1.0 if shot == 'T_pile2' else max(0.0, min(1.0, (p * 1.3 - i * 0.22) / 0.3))
            lie_at(h, (ZD[0] + xs[i], ZD[1] - 0.44, 0.52 + 1.2 * (1 - smooth(q)) ** 2), roll=10)
            h.root.rotation_euler.y = math.radians(25 * (1 - q) * (1 if i % 2 else -1))
            if shot == 'T_pile2':
                h.set(t, blink=1.0, mouth=0.15 + 0.05 * math.sin(t * 3 + i), head=(0, 0, [10, -8, 8, -10][i]), brow=-0.1)
            else:
                h.set(t, blink=G.blink_curve(t, 1.4 + 0.2 * i, i), brow=0.6 * (1 - q), mouth=0.2 + 0.2 * q, arms=(70 * (1 - q), 70 * (1 - q)), look=(0, 0.4))
        cam_(cam, lerp((ZD[0] - 0.5, ZD[1] - 2.5, 1.55), (ZD[0] - 0.45, ZD[1] - 2.35, 1.52), x), (ZD[0], ZD[1] + 0.0, 0.42), 27, 4.0)
    elif shot in ('T_gy1', 'T_gy2'):
        hide_all_builds()
        for n in ('bb', 'bc', 'bd'):
            for part in ('frame', 'matt', 'pillow', 'quilt'):
                bpy.data.objects['%s_%s' % (n, part)].hide_render = shot == 'T_gy1'
        if shot == 'T_gy1':
            for d, s in R['ba_doors']:
                G.set_visible(d, False)
            for c, _ in R['curtains']:
                c.hide_render = True
            R['bc_leak'].hide_render = True; R['bb_glow'].hide_render = True
            gy.set(t, lidL=0.15 + 0.85 * bL, lidR=0.2 + 0.8 * bR, tilt=0.1, look=(0, 0.8), smile=1.7, open_=talk, head=(14, 0, 5 * math.sin(t * 1.5)),
                   lean=10, armL=ARML, armR=(-100, -35, 0))
        else:
            for g in ('box', 'cur'):
                apply_build(R, g, 1.0)
            gy.set(t, lidL=0.4 + 0.6 * bL, lidR=0.45 + 0.55 * bR, tilt=0.5, look=(0, 1.0), smile=2.0, head=(18, 8 * math.sin(t * 1.2), 0),
                   lean=12, armL=ARML, armR=ARMR, glow=0.6)
        cam_(cam, lerp((TX + 0.6, -2.6, 3.0), (TX + 0.55, -2.4, 3.05), x), (TX + 0.2, 4.6, 4.5), 22, 11.0)
    elif shot == 'T_end':
        show(e1); lie_at(e1, (ZB[0], ZB[1] - 0.44, 0.52), roll=10); e1.set(t, blink=1.0, mouth=0.3)
        xs = [-0.66, -0.22, 0.22, 0.66]
        for i, h in enumerate((h0, h1, h3, hN)):
            show(h); lie_at(h, (ZD[0] + xs[i], ZD[1] - 0.44, 0.52), roll=10)
            h.set(t, blink=1.0, mouth=0.15, head=(0, 0, [10, -8, 8, -10][i]))
        cam_(cam, lerp(*WIDE, x), lerp((TX, 1.5, 2.35), (TX, 1.5, 2.45), x), 22, 11.0)
    return {}
