# HUMANGY long video: "Your Human Sleeps Wrong" – plate-based (24-frame loops @12fps per shot, 2D camera on top)
import math, bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
import gylib as G
import shots_test8 as BASE
import shots_ep01 as EP

FPS = 12          # plate fps
LOOP = 24         # frames per plate
smooth, lerp = BASE.smooth, BASE.lerp

# name: (set, oneway)  oneway=True -> play once and hold last frame (no ping-pong)
SHOTS = {
    'H1_awake': 0, 'H2_gy': 0, 'H3_peas': 0,
    'S1a_dark': 0, 'S1b_wake': 0, 'S1c_pray': 0, 'S1d_eat': 0, 'S1e_chat': 0, 'S1f_neighbor': 0, 'S1g_gy': 0, 'S1h_candle': 0, 'S1i_ceiling': 0,
    'S3a_room': 0, 'S3b_climb': 1, 'S3c_shut': 1, 'S3d_double': 0, 'S3e_store': 0,
    'S4a_great': 0, 'S4b_packed': 0, 'S4c_carve': 0, 'S4d_museum': 0,
    'S5a_pillow': 0, 'S5b_rice': 0, 'S5c_roll': 1, 'S5d_gy': 0,
    'S6a_street': 0, 'S6b_tap': 0, 'S6c_shooter': 0, 'S6d_peas': 0, 'S6e_who': 0,
    'O2_gy': 0,
}
ONEWAY = {k for k, v in SHOTS.items() if v}
NIGHT = {'H1_awake', 'S1a_dark', 'S1b_wake', 'S1c_pray', 'S1d_eat', 'S1e_chat', 'S1f_neighbor', 'S1h_candle', 'S1i_ceiling', 'S6a_street', 'S6b_tap', 'S6e_who'}

BX, GX, PX, SX = 30.0, 60.0, 90.0, 120.0     # set offsets (box bed, great bed, pillow, street)


def lie_at(h, loc, roll=0.0, yaw=0.0):
    """lying on back, head toward +y (yaw rotates), roll lifts torso."""
    h.root.location = loc
    h.root.rotation_euler = (math.radians(-90 + roll), 0, math.radians(yaw))


def stand_at(h, loc, yaw=0.0):
    h.root.location = loc
    h.root.rotation_euler = (0, 0, math.radians(yaw))


def build():
    R = EP.build()
    T = G.mat_toon; E = G.mat_emit
    wood = T('wood', (0.78, 0.52, 0.32), shade=0.68)
    dark = T('darkwood', (0.55, 0.34, 0.20), shade=0.68)
    # ---- wall clock in main room (3:00)
    G.cyl('clock', 0.16, 0.04, (0.55, 1.33, 1.55), rot=(math.radians(90), 0, 0), mat=T('clockface', (0.99, 0.97, 0.92)), outline=0.012)
    G.box('clock_h', (0.018, 0.02, 0.09), (0.55, 1.30, 1.595), mat=E('blk', G.C['black']), outline=0)
    G.box('clock_m', (0.11, 0.02, 0.016), (0.60, 1.30, 1.55), mat=E('blk', G.C['black']), outline=0)
    # bread for eating
    R['bread'] = G.sphere('bread', 0.06, (0, 0, 0), scale=(1.3, 0.8, 0.7), mat=T('bread', (0.90, 0.62, 0.30)), outline=0.006)
    # ---- BOX BED set (one-room farmhouse) at x=BX
    G.box('bx_floor', (4, 3.2, 0.12), (BX, 0, -0.06), mat=T('stonefloor', (0.80, 0.76, 0.72), pattern='checker', col2=(0.72, 0.68, 0.64), scale=3), outline=0.02)
    G.box('bx_wall', (4, 0.12, 2.2), (BX, 1.5, 1.1), mat=T('plaster', (0.98, 0.92, 0.80)), outline=0.02)
    G.box('bx_wallL', (0.12, 3.2, 2.2), (BX - 2.0, 0, 1.1), mat=T('plaster', (0.98, 0.92, 0.80)), outline=0.02)
    G.box('bx_hearth', (0.9, 0.4, 0.9), (BX - 1.2, 1.25, 0.45), mat=T('stone', (0.62, 0.60, 0.62)), outline=0.015, bevel=0.03)
    G.box('bx_fire', (0.45, 0.1, 0.3), (BX - 1.2, 1.04, 0.25), mat=E('fire', (1.0, 0.55, 0.15), 1.6), outline=0)
    G.box('bx_table', (0.8, 0.5, 0.06), (BX - 0.9, -0.3, 0.55), mat=wood, outline=0.012)
    for dx in (-0.33, 0.33):
        for dy in (-0.2, 0.2):
            G.cyl('bx_tleg%.2f%.2f' % (dx, dy), 0.03, 0.55, (BX - 0.9 + dx, -0.3 + dy, 0.27), mat=wood, outline=0.008)
    G.cyl('bx_bowl', 0.09, 0.05, (BX - 0.9, -0.3, 0.61), mat=T('bowl', (0.40, 0.55, 0.85)), outline=0.006, r2=0.06)
    # the box bed (double-decker), front at y=0.55
    bbx = BX + 0.6
    inner = E('bbin', (0.30, 0.18, 0.11))
    G.box('bb_back', (1.5, 0.06, 1.9), (bbx, 1.40, 0.95), mat=inner, outline=0.02)
    for sx_ in (-0.75, 0.75):
        G.box('bb_side%.2f' % sx_, (0.08, 0.80, 1.9), (bbx + sx_, 1.02, 0.95), mat=dark, outline=0.02, bevel=0.02)
    for zz_ in (0.24, 1.05, 1.90):
        G.box('bb_shelf%.2f' % zz_, (1.58, 0.80, 0.10), (bbx, 1.02, zz_), mat=dark, outline=0.02, bevel=0.02)
    for zz_ in (0.24, 1.05):
        G.box('bb_mat%.2f' % zz_, (1.40, 0.62, 0.10), (bbx, 1.06, zz_ + 0.10), mat=T('matt', (0.97, 0.96, 0.93)), outline=0.008, bevel=0.03)
    R['bb_doors'] = []
    for i, z in enumerate((0.55, 1.35)):
        for side in (-1, 1):
            d = G.empty('bb_door%d%d' % (i, side), (bbx + side * 0.30, 0.64, z))
            G.box(d.name + 'p', (0.60, 0.04, 0.58), (0, 0, 0), mat=wood, parent=d, outline=0.01, bevel=0.01)
            for k in range(3):
                G.cyl(d.name + 's%d' % k, 0.012, 0.46, (-0.16 + 0.16 * k, -0.03, 0), mat=dark, parent=d, outline=0.004)
            R['bb_doors'].append((d, side, bbx + side * 0.30))
    R['clothes2'] = G.box('bb_clothes', (0.35, 0.25, 0.12), (bbx + 0.3, 0.85, 0.40), mat=T('clothes', (0.45, 0.62, 0.90)), outline=0.008, bevel=0.03)
    G.box('bb_clothes2', (0.30, 0.25, 0.10), (bbx - 0.3, 0.85, 0.40), mat=T('clothesr', (0.95, 0.55, 0.50)), outline=0.008, bevel=0.03)
    # drawer gag (nightstand drawer in main room)
    R['drawer'] = G.empty('drawer', (1.18, 0.78, 0.28))
    G.box('drawer_box', (0.30, 0.30, 0.14), (0, 0, 0), mat=T('ward2', (0.80, 0.60, 0.44)), parent=R['drawer'], outline=0.01, bevel=0.01)
    G.sphere('drawer_knob', 0.02, (0, -0.16, 0.0), mat=T('brass', (0.95, 0.75, 0.30)), parent=R['drawer'], outline=0.004)
    # ---- GREAT BED set at x=GX
    G.box('gb_floor', (7, 5, 0.12), (GX, 0, -0.06), mat=T('floor', (0.96, 0.78, 0.62), pattern='planks', col2=(0.82, 0.60, 0.46), scale=3.2), outline=0.02)
    G.box('gb_wall', (7, 0.12, 3.5), (GX, 2.4, 1.75), mat=T('wallred', (0.86, 0.50, 0.50), pattern='stripes', col2=(0.92, 0.60, 0.58), scale=4), outline=0.02)
    oak = T('oak', (0.50, 0.30, 0.16), shade=0.66)
    G.box('gb_head', (3.3, 0.15, 2.0), (GX, 1.75, 1.0), mat=oak, outline=0.02, bevel=0.04)
    for dx in (-1.6, 1.6):
        for dy in (1.75, -1.35):
            G.cyl('gb_post%.1f%.1f' % (dx, dy), 0.10, 2.6, (GX + dx, dy, 1.3), mat=oak, outline=0.015)
            G.sphere('gb_bulb%.1f%.1f' % (dx, dy), 0.18, (GX + dx, dy, 0.9), scale=(1, 1, 1.4), mat=oak, outline=0.015)
    G.box('gb_canopy', (3.5, 3.4, 0.25), (GX, 0.2, 2.6), mat=oak, outline=0.02, bevel=0.03)
    G.box('gb_curtain', (3.4, 0.05, 0.4), (GX, -1.38, 2.35), mat=T('curtr', (0.80, 0.20, 0.25)), outline=0.01)
    G.box('gb_matt', (3.1, 3.0, 0.30), (GX, 0.2, 0.40), mat=T('matt', (0.97, 0.96, 0.93)), outline=0.015, bevel=0.06)
    G.box('gb_quilt', (3.2, 2.2, 0.32), (GX, -0.15, 0.58), mat=T('quiltg', (0.40, 0.62, 0.45), pattern='checker', col2=(0.85, 0.78, 0.45), scale=3), outline=0.015, bevel=0.05)
    # museum rope
    for dx in (-2.2, 2.2):
        G.cyl('gb_stanch%.1f' % dx, 0.04, 0.9, (GX + dx, -2.0, 0.45), mat=T('brass', (0.95, 0.75, 0.30)), outline=0.008)
    G.tube('gb_rope', [(GX - 2.2, -2.0, 0.85), (GX, -2.0, 0.65), (GX + 2.2, -2.0, 0.85)], 0.03, mat=T('rope', (0.80, 0.15, 0.20)))
    R['museum'] = [bpy.data.objects[n] for n in ('gb_stanch-2.2', 'gb_stanch2.2', 'gb_rope')]
    R['carved'] = G.box('gb_carved', (0.02, 0.10, 0.2), (GX + 1.5, -1.35, 1.2), mat=E('carve', (0.30, 0.16, 0.08)), outline=0)
    # ---- PILLOW set at x=PX (tatami room)
    G.box('px_floor', (4, 3, 0.12), (PX, 0, -0.06), mat=T('tatami', (0.86, 0.84, 0.58), pattern='stripes', col2=(0.78, 0.76, 0.50), scale=8), outline=0.02)
    G.box('px_wall', (4, 0.12, 2.0), (PX, 1.3, 1.0), mat=T('shoji', (0.98, 0.96, 0.90), pattern='checker', col2=(0.88, 0.80, 0.66), scale=6), outline=0.02)
    G.box('px_futon', (0.8, 1.6, 0.10), (PX, 0.0, 0.05), mat=T('futon', (0.92, 0.55, 0.60)), outline=0.012, bevel=0.03)
    R['taka'] = G.empty('taka', (PX, 0.62, 0.0))
    G.box('taka_base', (0.36, 0.14, 0.24), (0, 0, 0.12), mat=T('lacquer', (0.55, 0.10, 0.10), shade=0.6), parent=R['taka'], outline=0.01, bevel=0.02)
    G.cyl('taka_cush', 0.06, 0.30, (0, 0, 0.27), rot=(0, math.radians(90), 0), mat=T('cush', (0.95, 0.85, 0.55)), parent=R['taka'], outline=0.008)
    import random
    rnd = random.Random(3); R['rice'] = []
    ricem = T('rice', (0.99, 0.99, 0.96), shade=0.85)
    for i in range(70):
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(0.22, 0.45)
        o = G.sphere('rice%d' % i, 0.012, (PX + r * math.cos(a), 0.62 + r * math.sin(a) * 0.8, 0.012), scale=(1.6, 1, 0.8), mat=ricem, outline=0, seg=8, ring=5)
        R['rice'].append(o)
    R['maiko'] = G.Human('maiko', shirt=(0.85, 0.25, 0.35), hair=(0.06, 0.05, 0.06), skin=(0.99, 0.93, 0.90), stripes=False)
    hm = G.mat_toon('maiko_hairm', (0.06, 0.05, 0.06))
    G.sphere('maiko_bun', 0.13, (0, 0.05, 0.20), scale=(1.3, 0.9, 0.8), mat=hm, parent=R['maiko'].head, outline=0.008)
    G.sphere('maiko_bun2', 0.08, (0, 0.13, 0.08), scale=(1.2, 1.0, 0.9), mat=hm, parent=R['maiko'].head, outline=0.008)
    G.cyl('maiko_pin', 0.008, 0.36, (0, 0.05, 0.24), rot=(0, math.radians(90), math.radians(20)), mat=T('brass', (0.95, 0.75, 0.30)), parent=R['maiko'].head, outline=0.004)
    R['hairrice'] = [G.sphere('hr%d' % i, 0.012, (rnd.uniform(-0.12, 0.12), rnd.uniform(-0.05, 0.12), rnd.uniform(0.12, 0.30)), mat=ricem, parent=R['maiko'].head, outline=0, seg=8, ring=5) for i in range(18)]
    # ---- STREET set at x=SX (predawn, brick houses)
    G.box('st_ground', (8, 5, 0.12), (SX, 0, -0.06), mat=T('cobble', (0.60, 0.60, 0.66), pattern='checker', col2=(0.52, 0.52, 0.58), scale=10), outline=0.02)
    G.box('st_facade', (8, 0.3, 4.0), (SX, 1.2, 2.0), mat=T('brick', (0.78, 0.42, 0.35), pattern='planks', col2=(0.62, 0.32, 0.26), scale=6), outline=0.02)
    R['windows'] = []
    for i, wx in enumerate((-2.2, -0.7, 0.8, 2.3)):
        for wz in (1.0, 2.6):
            G.box('st_wf%d%.1f' % (i, wz), (0.75, 0.08, 0.85), (SX + wx, 1.03, wz), mat=T('trim', (0.98, 0.97, 0.94)), outline=0.01)
            w = G.box('st_win%d%.1f' % (i, wz), (0.62, 0.09, 0.72), (SX + wx, 1.02, wz), mat=E('winlit' if (i + int(wz)) % 3 == 0 else 'windark', (1.0, 0.85, 0.5) if (i + int(wz)) % 3 == 0 else (0.20, 0.22, 0.40)), outline=0)
            R['windows'].append(w)
    G.box('st_door', (0.6, 0.1, 1.1), (SX + 0.05, 1.03, 0.55), mat=T('doorg', (0.25, 0.45, 0.35)), outline=0.012)
    G.box('st_sky', (40, 0.2, 30), (SX, 12, 8), mat=E('dawn', (0.55, 0.60, 0.88)), outline=0)
    G.cyl('st_lamp', 0.04, 2.2, (SX - 1.5, 0.2, 1.1), mat=T('iron', (0.20, 0.20, 0.24)), outline=0.008)
    G.sphere('st_lampglow', 0.12, (SX - 1.5, 0.2, 2.25), mat=E('lampg', (1.0, 0.85, 0.5), 1.5), outline=0)
    R['knock'] = G.Human('knock', shirt=(0.35, 0.38, 0.50), hair=(0.40, 0.40, 0.40), mustache=True, stripes=False)
    G.cyl('knock_hat', 0.13, 0.14, (0, 0.0, 0.17), mat=T('hat', (0.18, 0.18, 0.22)), parent=R['knock'].head, outline=0.008)
    G.cyl('knock_brim', 0.19, 0.02, (0, 0.0, 0.11), mat=T('hat', (0.18, 0.18, 0.22)), parent=R['knock'].head, outline=0.006)
    G.cyl('knock_stick', 0.012, 1.8, (0, -0.02, -0.25 + 0.9), mat=T('bamboo', (0.85, 0.75, 0.45)), parent=R['knock'].arms[1], outline=0.005)
    R['mary'] = G.Human('mary', shirt=(0.30, 0.28, 0.35), hair=(0.55, 0.50, 0.48), cap=(0.20, 0.20, 0.25), stripes=False)
    G.cyl('mary_skirt', 0.22, 0.35, (0, 0, 0.17), mat=T('skirt', (0.25, 0.24, 0.30)), parent=R['mary'].body, outline=0.01, r2=0.14)
    G.cyl('mary_shooter', 0.015, 0.30, (0, -0.02, -0.30), mat=T('iron', (0.20, 0.20, 0.24)), parent=R['mary'].arms[1], outline=0.005)
    R['peas'] = [G.sphere('pea%d' % i, 0.022, (SX, 0, 0), mat=T('pea', (0.45, 0.80, 0.30)), outline=0.004) for i in range(4)]
    for k in ('bread',):
        R[k].hide_render = True
    return R


ALL_H = None


def _hide_all(R):
    for h in R['hs'] + [R[k] for k in ('fr', 'ad', 'st', 'e1', 'e2', 'maiko', 'knock', 'mary')]:
        G.set_visible(h.root, False)
    G.set_visible(R['hand'], False)
    R['lump'].hide_render = True
    R['bread'].hide_render = True
    for p in R['peas']:
        p.hide_render = True
    for o in R['museum']:
        o.hide_render = True
    for o in R['hairrice']:
        o.hide_render = True
    R['carved'].hide_render = True


def _show(h, v=True):
    G.set_visible(h.root, v)


def _cam(cam, eye, tgt, lens, fstop=4.0, roll=0.0, focus=None):
    G.look_at(cam, eye, tgt, roll=roll); cam.data.lens = lens
    G.dof(cam, focus or (Vector(eye) - Vector(tgt)).length, fstop)


def update(R, shot, k):
    """k = plate frame 0..LOOP-1. Returns anchors."""
    t = k / FPS                      # 0..2 s
    x = smooth(k / (LOOP - 1))
    hs, gy, hand, cam = R['hs'], R['gy'], R['hand'], R['cam']
    h0, h1, h3, hN = hs
    fr, ad, st, e1, e2 = R['fr'], R['ad'], R['st'], R['e1'], R['e2']
    _hide_all(R)
    hN.root.scale = (1, 1, 1)
    XS = BASE.XS_FINAL; lie = BASE.pose_lying
    R['sash'].location.z = 1.28; R['door'].rotation_euler = (0, 0, 0)
    R['drawer'].location = (1.18, 0.78, 0.28)
    for d, side, x0 in R['bb_doors']:
        d.location.x = x0
    gy.set(t, lid=0.4, smile=1.2, head=(6, 0, 0), lean=6, armR=(0, 0, -12))
    anchors = {}

    def four_in_bed(roll=0, awake=()):
        for h, xx in zip((h0, h1, hN, h3), XS):
            _show(h); lie(h, xx, roll=roll if h in awake else 0)

    def zz(h, i):
        h.set(t, blink=1.0, mouth=0.15, head=(0, 0, (8, -6, 10, -8)[i % 4]))

    if shot == 'H1_awake':
        four_in_bed(roll=35, awake=(hN,))
        for i, h in enumerate((h0, h1, h3)):
            zz(h, i)
        hN.set(t, blink=G.blink_curve(t, 1.9, 0.5), brow=0.8, brow_in=0.4, mouth=0.15, look=(0.3 * math.sin(t * 2), 0.6))
        _cam(cam, lerp((0.35, -0.55, 1.55), (0.33, -0.40, 1.50), x), (0.25, 0.85, 0.95), 28, 4.0)
    elif shot in ('H2_gy', 'S1g_gy', 'S5d_gy', 'O2_gy'):
        four_in_bed()
        for i, h in enumerate((h0, h1, hN, h3)):
            h.set(t, blink=G.blink_curve(t, 2.0 + 0.3 * i, i), brow=0.3, brow_in=1.0 if h is hN else 0, mouth=0.2, look=(0, 1))
        tender = shot in ('O2_gy',)
        gy.set(t, lidL=0.3 + 0.7 * G.blink_curve(t, 1.9, 0.3), lidR=0.38 + 0.62 * G.blink_curve(t, 1.9, 0.15), tilt=0.45 if tender else 0.15,
               look=(0, 0.9), smile=1.8, open_=0.3 + 0.3 * abs(math.sin(t * 9)), head=(6, 0, 8 * math.sin(t * 1.5)), lean=6,
               armR=(-75, 0, -20) if shot == 'S1g_gy' else (0, 0, -12))
        _cam(cam, lerp((0.30, -0.70, 0.95), (0.33, -0.55, 0.98), x), lerp((0.6, 8.5, 8.4), (0.6, 8.5, 8.6), x), 19, 8.0, -3 + 2 * x, focus=11.5)
    elif shot in ('S1a_dark', 'S1b_wake', 'S1c_pray', 'S1d_eat', 'S1e_chat', 'S1i_ceiling', 'S1h_candle'):
        awake = {'S1a_dark': (), 'S1b_wake': (hN, h0), 'S1c_pray': (hN,), 'S1d_eat': (h0,), 'S1e_chat': (h1, h3), 'S1i_ceiling': (), 'S1h_candle': (hN,)}[shot]
        four_in_bed(roll=35, awake=awake)
        for i, h in enumerate((h0, h1, hN, h3)):
            if h not in awake:
                zz(h, i)
        if shot == 'S1a_dark':
            _cam(cam, lerp((1.3, -1.6, 2.3), (1.4, -1.8, 2.4), x), (0.0, 0.45, 0.6), 26, 5.0)
        elif shot == 'S1b_wake':
            for h in awake:
                h.set(t, blink=1 - smooth(t / 0.4), brow=0.9 * smooth(t / 0.4), mouth=0.3, look=(0, 0.5), arms=(40, 40))
            _cam(cam, lerp((0.05, -0.85, 1.62), (0.05, -0.70, 1.58), x), (0.0, 0.70, 0.92), 28, 4.0)
        elif shot == 'S1c_pray':
            hN.set(t, blink=1.0, brow=0.4, brow_in=0.5, mouth=0.1 + 0.15 * abs(math.sin(t * 6)), arms=(-30, -30), head=(-10, 0, 0))
            _cam(cam, lerp((0.20, -0.20, 1.35), (0.20, -0.05, 1.30), x), (0.19, 0.90, 0.85), 30, 3.0)
        elif shot == 'S1d_eat':
            h0.set(t, blink=G.blink_curve(t, 1.5), brow=0.3, mouth=0.15 + 0.35 * abs(math.sin(t * 8)), arms=(10, 85), look=(0.3, 0))
            R['bread'].hide_render = False
            hd = h0.arms[1].matrix_world @ Vector((0, -0.03, -0.26)); R['bread'].location = hd
            _cam(cam, lerp((-0.35, -0.55, 1.50), (-0.38, -0.42, 1.46), x), (-0.50, 0.85, 0.90), 28, 3.5)
        elif shot == 'S1e_chat':
            h1.set(t, blink=G.blink_curve(t, 1.7), brow=0.5, mouth=0.2 + 0.4 * abs(math.sin(t * 10)), look=(1, 0), arms=(20, 50 + 20 * math.sin(t * 5)), head=(0, 0, -20))
            h3.set(t, blink=G.blink_curve(t, 2.1, 0.5), brow=0.6, mouth=0.25 + 0.3 * abs(math.sin(t * 7 + 1)), look=(-1, 0), arms=(40, 20), head=(0, 0, 20))
            _cam(cam, lerp((0.25, -0.75, 1.55), (0.22, -0.60, 1.52), x), (0.12, 0.80, 0.90), 28, 4.0)
        elif shot == 'S1h_candle':
            hN.set(t, blink=G.blink_curve(t, 1.6), brow=0.2, mouth=0.15, look=(1, 0.2))
            _cam(cam, lerp((0.70, 0.30, 0.95), (0.75, 0.40, 0.93), x), (1.15, 0.92, 0.62), 32, 2.8)
        else:  # ceiling stare
            for h in (h0, h1, h3):
                pass
            hN.set(t, blink=G.blink_curve(t, 1.8, 0.4), brow=0.4, brow_in=0.6, mouth=0.1, look=(0, 1))
            _cam(cam, lerp((0.19, 0.30, 2.0), (0.19, 0.38, 1.92), x), (0.19, 0.90, 0.80), 28, 3.5, 0)
    elif shot == 'S1f_neighbor':
        four_in_bed(roll=35, awake=(h0, hN))
        for i, h in enumerate((h1, h3)):
            zz(h, i)
        _show(st)
        R['door'].rotation_euler = (0, 0, math.radians(-75))
        stand_at(st, (-1.05, -0.35, 0.02 * abs(math.sin(t * 9))), 110)
        st.set(t, brow=0.6, mouth=0.2 + 0.4 * abs(math.sin(t * 9)), arms=(10, 75), look=(0.5, 0), blink=G.blink_curve(t, 1.8))
        for h in (h0, hN):
            h.set(t, brow=0.7, mouth=0.4, look=(-1, 0), arms=(60, 20), head=(0, 0, 25))
        _cam(cam, lerp((0.95, 0.70, 1.55), (0.90, 0.60, 1.52), x), (-0.8, -0.20, 0.70), 24, 5.0, 3)
    elif shot.startswith('S3'):
        bbx = BX + 0.6
        if shot == 'S3a_room':
            _show(hN); stand_at(hN, (BX - 0.2, 0.1, 0), 200)
            hN.set(t, blink=G.blink_curve(t, 1.8), brow=0.3, mouth=0.15, look=(0.5, 0), arms=(10, 10))
            _show(h0); lie_at(h0, (bbx + 0.40, 1.00, 1.18), roll=40, yaw=90)
            h0.set(t, blink=G.blink_curve(t, 2.2), brow=0.2, mouth=0.15, look=(-1, 0))
            for d, side, x0 in R['bb_doors']:
                d.location.x = x0 + side * 0.32
            _cam(cam, lerp((BX - 1.2, -2.6, 1.8), (BX - 1.0, -2.4, 1.75), x), (BX + 0.1, 0.8, 0.9), 26, 6.0)
        elif shot == 'S3b_climb':
            _show(hN)
            p = smooth(t / 1.6)
            lie_at(hN, (bbx + 0.40, 0.45 + 0.55 * p, 0.10 + 0.27 * p), roll=60 * (1 - p) + 20, yaw=90)
            hN.set(t, blink=0, brow=0.5, mouth=0.3, arms=(120 * (1 - p) + 20, 120 * (1 - p) + 20), look=(1, 0))
            for d, side, x0 in R['bb_doors']:
                d.location.x = x0 + side * 0.32
            _cam(cam, lerp((bbx - 0.1, -1.5, 1.0), (bbx - 0.05, -1.35, 0.98), x), (bbx - 0.1, 0.9, 0.55), 28, 4.0)
        elif shot == 'S3c_shut':
            _show(hN); lie_at(hN, (bbx + 0.40, 1.00, 0.37), roll=35, yaw=90)
            hN.set(t, blink=G.blink_curve(t, 1.4), brow=0.6, mouth=0.15, look=(0, 0), arms=(20, 20))
            c = smooth(t / 1.0)
            for d, side, x0 in R['bb_doors']:
                d.location.x = x0 + side * 0.32 * (1 - c) if d.name.startswith('bb_door0') else x0 + side * 0.32
            _cam(cam, lerp((bbx, -1.3, 0.8), (bbx, -1.2, 0.78), x), (bbx, 0.9, 0.6), 28, 4.0)
        elif shot == 'S3d_double':
            _show(hN); _show(h3)
            lie_at(hN, (bbx + 0.40, 1.00, 0.37), roll=40, yaw=90); lie_at(h3, (bbx - 0.40, 1.00, 1.18), roll=40, yaw=-90)
            hN.set(t, blink=G.blink_curve(t, 1.7), brow=0.5, mouth=0.2, look=(0.5, 0.8))
            h3.set(t, blink=G.blink_curve(t, 2.0, 0.6), brow=0.4, mouth=0.2, look=(-0.5, -0.8))
            for d, side, x0 in R['bb_doors']:
                d.location.x = x0 + side * 0.32
            _cam(cam, lerp((bbx + 0.2, -1.9, 1.1), (bbx + 0.15, -1.7, 1.08), x), (bbx, 0.8, 0.95), 26, 5.0)
        elif shot == 'S3e_store':
            for d, side, x0 in R['bb_doors']:
                d.location.x = x0 + side * 0.32
            _cam(cam, lerp((bbx + 0.1, -0.9, 0.8), (bbx, -0.8, 0.78), x), (bbx, 0.95, 0.40), 30, 3.5)
        elif shot == 'S3f_drawer':
            four_in_bed()
            for i, h in enumerate((h0, h1, h3)):
                zz(h, i)
            G.set_visible(hN.root, True)
            c = smooth((t - 0.3) / 1.0)
            R['drawer'].location = (1.18, 0.78 - 0.30 * (1 - c), 0.28)
            dl = R['drawer'].location
            hN.root.location = (dl.x - 0.0, dl.y + 0.12, dl.z - 0.05); hN.root.rotation_euler = (math.radians(-90 + 70), 0, math.radians(90)); hN.root.scale = (0.45,) * 3
            hN.set(t, brow=0.8, brow_in=1.0, mouth=0.5, look=(0, 0.3))
            G.set_visible(hand, True); hand.location = (1.18, 0.10 - 0.25 * c + 0.0, 1.0 + 1.0); hand.rotation_euler = (math.radians(-70), 0, 0)
            _cam(cam, lerp((0.55, -0.35, 0.85), (0.60, -0.25, 0.80), x), (1.15, 0.70, 0.35), 28, 3.5)
    elif shot.startswith('S4'):
        people = [h0, h1, hN, h3, fr, ad, e1, e2]
        for i, h in enumerate(people):
            _show(h); lie_at(h, (GX - 1.35 + i * 0.385, 0.85, 0.55), roll=30)
            h.set(t, blink=G.blink_curve(t, 1.6 + 0.2 * i, i * 0.3), brow=0.3 if i % 2 else -0.2, brow_in=0.5 if h is hN else 0, mouth=0.15 + 0.1 * (i % 3), look=((-1) ** i * 0.6, 0.3))
        if shot == 'S4a_great':
            _cam(cam, lerp((GX + 2.6, -4.6, 2.8), (GX + 2.3, -4.2, 2.7), x), (GX, 0.3, 1.0), 26, 8.0)
        elif shot == 'S4b_packed':
            _cam(cam, lerp((GX - 0.2, -0.9, 1.6), (GX - 0.1, -0.7, 1.55), x), (GX, 1.0, 0.85), 26, 4.0)
        elif shot == 'S4c_carve':
            _show(st); stand_at(st, (GX + 1.25, -1.6, 0), 135)
            st.set(t, brow=-0.3, mouth=0.25, arms=(10, 70 + 15 * math.sin(t * 12)), look=(0.5, 0.3), blink=G.blink_curve(t, 1.5))
            R['carved'].hide_render = False
            _cam(cam, lerp((GX + 0.2, -2.9, 1.5), (GX + 0.3, -2.7, 1.48), x), (GX + 1.4, -1.4, 1.0), 26, 5.0)
        else:
            for o in R['museum']:
                o.hide_render = False
            _cam(cam, lerp((GX - 2.0, -5.0, 2.0), (GX - 1.7, -4.7, 1.95), x), (GX, 0.0, 1.0), 26, 8.0)
    elif shot.startswith('S5'):
        mk = R['maiko']; _show(mk)
        for o in R['rice']:
            o.hide_render = False
        if shot == 'S5c_roll':
            p = smooth((t - 0.3) / 0.8)
            lie_at(mk, (PX + 0.45 * p, -0.05, 0.10 + 0.05 * (1 - p)), roll=10 * (1 - p), yaw=0)
            mk.root.rotation_euler.y = math.radians(70 * p)
            for o in R['hairrice']:
                o.hide_render = p < 0.6
            mk.set(t, blink=1 - p, brow=0.9 * p, mouth=0.6 * p, look=(0, 0))
            _cam(cam, lerp((PX + 0.9, -1.3, 1.25), (PX + 0.85, -1.2, 1.2), x), (PX + 0.2, 0.4, 0.2), 28, 4.0)
        else:
            lie_at(mk, (PX, -0.05, 0.10), roll=10)
            mk.set(t, blink=1.0 if shot == 'S5a_pillow' else G.blink_curve(t, 1.5), brow=0.2, mouth=0.12, head=(0, 0, 4 * math.sin(t * 2)))
            if shot == 'S5a_pillow':
                _cam(cam, lerp((PX + 1.1, -1.0, 1.0), (PX + 1.0, -0.9, 0.98), x), (PX, 0.4, 0.25), 28, 4.0)
            else:
                _cam(cam, lerp((PX + 0.70, -0.30, 1.30), (PX + 0.65, -0.22, 1.25), x), (PX, 0.50, 0.05), 28, 4.0)
    elif shot.startswith('S6'):
        kn, ma = R['knock'], R['mary']
        if shot in ('S6a_street', 'S6b_tap', 'S6e_who'):
            _show(kn)
            if shot == 'S6e_who':
                stand_at(kn, (SX + 0.05, 0.6, 0.0), 0)
                kn.root.rotation_euler = (math.radians(0), 0, math.radians(10))
                kn.set(t, blink=1.0, brow=0.0, mouth=0.15, head=(15, 0, 10), arms=(10, 10))
                _cam(cam, lerp((SX + 0.8, -1.4, 1.0), (SX + 0.7, -1.25, 0.98), x), (SX + 0.05, 0.6, 0.6), 28, 4.0)
            else:
                stand_at(kn, (SX - 0.7, 0.45, 0), 180)
                tap = abs(math.sin(t * 6))
                kn.set(t, blink=G.blink_curve(t, 1.7), brow=0.2, mouth=0.15, arms=(10, 165 + 8 * tap), head=(-25, 0, 0))
                if shot == 'S6a_street':
                    _cam(cam, lerp((SX + 1.8, -3.5, 1.6), (SX + 1.6, -3.2, 1.6), x), (SX - 0.3, 1.0, 1.6), 26, 8.0)
                else:
                    _cam(cam, lerp((SX - 0.2, -0.6, 1.9), (SX - 0.25, -0.5, 1.95), x), (SX - 0.7, 1.0, 2.5), 26, 4.0)
        else:
            _show(ma); stand_at(ma, (SX + 0.6, 0.0, 0), 200)
            ma.set(t, blink=G.blink_curve(t, 1.8), brow=-0.4, mouth=0.1, arms=(10, 150), head=(-30, 0, 0))
            for i, p in enumerate(R['peas']):
                ph = ((t * 1.2 + i * 0.25) % 1.0)
                start = Vector((SX + 0.55, -0.05, 1.3)); end = Vector((SX + 0.8, 1.0, 2.6))
                pos = start.lerp(end, ph); pos.z += 0.3 * math.sin(ph * math.pi)
                p.location = pos; p.hide_render = False
            if shot == 'S6c_shooter':
                _cam(cam, lerp((SX + 1.9, -0.9, 0.9), (SX + 1.8, -0.8, 0.9), x), (SX + 0.6, 0.3, 1.25), 26, 4.0)
            else:
                _cam(cam, lerp((SX + 0.4, -0.5, 2.0), (SX + 0.45, -0.4, 2.05), x), (SX + 0.8, 1.0, 2.6), 28, 3.5)
    S = G.S
    for key, obj in (('hN_head', hN.head), ('h0_head', h0.head), ('gy_head', gy.head), ('mk_head', R['maiko'].head), ('kn_head', R['knock'].head)):
        p = world_to_camera_view(S, cam, obj.matrix_world.translation)
        anchors[key] = (p.x, 1 - p.y, p.z)
    hN.root.scale = (1, 1, 1) if shot != 'S3f_drawer' else hN.root.scale
    return anchors
