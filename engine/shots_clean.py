# HUMANGY challenge: "Can your pet humans stay clean without a shower?"
# Same glass tank. Props: Roman oil flask + strigil, the clean-linen shirt change, a Roman fuller's tub of urine,
# a medieval public bathhouse tub. Ending: Gy brings a giant jug "the Roman way".
import math
import bpy
from mathutils import Vector
import gylib as G
import shots_long as SL
import shots_tank as ST
import shots_bath as SB
from shots_long import stand_at, smooth, lerp
from shots_tank import TX, TW, TD, TH, piece, apply_build

FPS = 24
LOOP = 48
SHOTS = ['C_hook', 'C_dirty', 'C_nosoap', 'C_oil1', 'C_oil2', 'C_gy1', 'C_lin1', 'C_lin2',
         'C_ful1', 'C_ful2', 'C_ful3', 'C_bath1', 'C_bath2', 'C_gy2', 'C_end', 'C_wide']
ONEWAY = ['C_oil1', 'C_lin1', 'C_ful1', 'C_bath1', 'C_end']
NIGHT = set()
ZO = (TX - 1.05, 0.75)      # oil + strigil (back left)
ZL = (TX + 0.20, 0.95)      # clothesline with linen shirts (back centre/right)
ZF = (TX + 1.05, 0.55)      # fuller's urine tub (back right)
ZB = (TX - 0.55, -0.70)     # bathhouse tub (front left/centre)
SPOTS = [(-0.40, 0.10), (-0.05, 0.22), (0.30, 0.08), (0.62, -0.20)]
DIRTY = (0.62, 0.50, 0.34)


def build():
    R = SB.build()
    keep = ('bt_floor', 'bt_straw')
    for o in bpy.data.objects:
        if (o.name.startswith(('bt_', 'b1_', 'king', 'groom'))) and not o.name.startswith(keep):
            o['clean_hide'] = 1
    T = G.mat_toon; E = G.mat_emit
    wood = T('cl_wood', (0.70, 0.46, 0.28), shade=0.66); dark = T('cl_dark', (0.50, 0.32, 0.18), shade=0.66)
    bronze = T('bronze', (0.85, 0.62, 0.30), shade=0.66, rim=0.35)
    # ---- oil flask + strigil on a little bench
    ox, oy = ZO
    G.box('cl_bench', (0.50, 0.26, 0.30), (ox, oy + 0.10, 0.21), mat=T('cl_marble', (0.95, 0.94, 0.90)), outline=0.008, bevel=0.02)
    R['flask'] = G.empty('cl_flask')
    G.sphere('cl_flaskb', 0.07, (0, 0, 0.07), mat=bronze, parent=R['flask'], outline=0.005)
    G.cyl('cl_flaskn', 0.022, 0.07, (0, 0, 0.15), mat=bronze, parent=R['flask'], outline=0.004)
    R['flask'].location = (ox - 0.12, oy + 0.10, 0.36)
    R['strigil'] = G.empty('cl_strigil')
    for i in range(7):
        a = math.radians(-60 + i * 20)
        G.box('cl_sb%d' % i, (0.035, 0.018, 0.010), (0.08 * math.cos(a), 0, 0.08 * math.sin(a) + 0.08), rot=(0, -a + math.radians(90), 0),
              mat=bronze, parent=R['strigil'], outline=0.003)
    G.box('cl_sh', (0.02, 0.02, 0.12), (-0.02, 0, 0.02), mat=bronze, parent=R['strigil'], outline=0.003)
    R['oil'] = [G.sphere('cl_oil%d' % i, 0.022, (0, 0, 0), scale=(1, 1, 1.4), mat=T('oilm', (0.95, 0.85, 0.35), rim=0.5), outline=0.002) for i in range(5)]
    R['dirt'] = [G.sphere('cl_dirt%d' % i, 0.018, (0, 0, 0), mat=T('dirtm', (0.45, 0.33, 0.20)), outline=0.002) for i in range(8)]
    # ---- clothesline with clean linen shirts
    lx, ly = ZL
    for i, sx in enumerate((-0.45, 0.45)):
        G.cyl('cl_post%d' % i, 0.02, 1.05, (lx + sx, ly, 0.55), mat=wood, outline=0.005, verts=10)
    G.cyl('cl_line', 0.006, 0.92, (lx, ly, 1.02), rot=(0, math.radians(90), 0), mat=T('rope', (0.9, 0.88, 0.8)), outline=0.002, verts=6)
    linen = T('linen', (1.0, 1.0, 0.98), shade=0.82)
    R['shirts'] = []
    for i, sx in enumerate((-0.25, 0.05, 0.32)):
        s = G.empty('cl_shirt%d' % i)
        G.box('cl_sbody%d' % i, (0.18, 0.02, 0.24), (0, 0, -0.14), mat=linen, parent=s, outline=0.005, bevel=0.02)
        G.box('cl_sarms%d' % i, (0.30, 0.02, 0.07), (0, 0, -0.05), mat=linen, parent=s, outline=0.005, bevel=0.02)
        G.box('cl_peg%d' % i, (0.015, 0.03, 0.04), (0, 0, 0.0), mat=T('pegc', (0.85, 0.6, 0.35)), parent=s, outline=0.002)
        s.location = (lx + sx, ly - 0.01, 1.02)
        piece(R, 'lin', s, i)
        R['shirts'].append(s)
    # ---- fuller's tub of urine
    fx, fy = ZF
    tub = T('tubw', (0.62, 0.42, 0.26), pattern='stripes', col2=(0.52, 0.35, 0.22), scale=28)
    piece(R, 'ful', G.cyl('cl_ftub', 0.32, 0.34, (fx, fy, 0.23), mat=tub, outline=0.01, verts=28), 0)
    for i, z in enumerate((0.12, 0.34)):
        piece(R, 'ful', G.cyl('cl_fhoop%d' % i, 0.325, 0.03, (fx, fy, z), mat=T('hoop', (0.35, 0.35, 0.38), rim=0.3), outline=0.004, verts=28), 1)
    R['urine'] = G.cyl('cl_urine', 0.30, 0.02, (fx, fy, 0.34), mat=T('urinem', (1.0, 0.88, 0.25), shade=0.85, rim=0.25), outline=0, verts=28)
    piece(R, 'ful', R['urine'], 2)
    R['fcloth'] = G.box('cl_fcloth', (0.26, 0.20, 0.03), (fx + 0.05, fy - 0.05, 0.355), rot=(0, 0, 0.4), mat=T('togab', (0.92, 0.92, 0.88)), outline=0.004, bevel=0.02)
    piece(R, 'ful', R['fcloth'], 3)
    R['pots'] = []
    for i, (dx, dy) in enumerate(((-0.42, -0.25), (-0.44, 0.05))):
        pt = G.cyl('cl_upot%d' % i, 0.07, 0.14, (fx + dx, fy + dy, 0.13), mat=T('amph', (0.80, 0.48, 0.30)), outline=0.005, r2=0.05)
        piece(R, 'ful', pt, 4)
    R['stinkc'] = [G.cyl('cl_stink%d' % i, 0.010, 0.22, (0, 0, 0), mat=E('stinkm', (0.55, 0.80, 0.30), 1.0), outline=0, verts=6) for i in range(5)]
    # ---- medieval bathhouse tub
    bx, by = ZB
    parts = [G.box('cl_btub', (1.10, 0.62, 0.26), (bx, by, 0.19), mat=tub, outline=0.01, bevel=0.04),
             G.box('cl_bwater', (1.02, 0.54, 0.02), (bx, by, 0.30), mat=T('bwater', (0.55, 0.78, 0.90), shade=0.85, rim=0.25), outline=0)]
    for i, sx in enumerate((-0.58, 0.58)):
        parts.append(G.cyl('cl_bpole%d' % i, 0.018, 0.95, (bx + sx, by + 0.25, 0.55), mat=wood, outline=0.004, verts=8))
    parts.append(G.box('cl_bcanopy', (1.24, 0.70, 0.04), (bx, by, 1.04), mat=T('canopy', (0.95, 0.90, 0.80), pattern='stripes', col2=(0.85, 0.35, 0.35), scale=12), outline=0.006, bevel=0.01))
    for i, o in enumerate(parts):
        piece(R, 'bath', o, i)
    R['bubbles'] = [G.sphere('cl_bub%d' % i, 0.025, (0, 0, 0), mat=T('bub', (1, 1, 1), rim=0.5), outline=0.002, seg=8, ring=6) for i in range(10)]
    # ---- giant jug for the ending
    R['jug'] = G.empty('cl_jug')
    G.cyl('cl_jugb', 0.45, 0.9, (0, 0, 0.45), mat=T('jugm', (0.80, 0.48, 0.30)), parent=R['jug'], outline=0.015, r2=0.30, verts=24)
    G.cyl('cl_jugl', 0.25, 0.25, (0, 0, 1.0), mat=T('jugm', (0.80, 0.48, 0.30)), parent=R['jug'], outline=0.012, verts=24)
    G.cyl('cl_jugliq', 0.23, 0.02, (0, 0, 1.12), mat=T('urinem', (1.0, 0.88, 0.25)), parent=R['jug'], outline=0, verts=24)
    R['stream'] = G.cyl('cl_stream', 0.035, 1.9, (0, 0, 0), mat=T('urinem', (1.0, 0.88, 0.25)), outline=0.003, verts=12)
    return R


def _reset(R):
    SB._reset(R)
    for o in bpy.data.objects:
        if o.get('clean_hide'):
            o.hide_render = True
    for grp in ('lin', 'ful', 'bath'):
        for o, loc, sc, _ in R['build'][grp]:
            o.location = loc; o.scale = sc; o.hide_render = False
            G.set_visible(o, True)
    for o in R['oil'] + R['dirt'] + R['stinkc'] + R['bubbles']:
        o.hide_render = True
    G.set_visible(R['strigil'], False); G.set_visible(R['flask'], True); G.set_visible(R['jug'], False); R['stream'].hide_render = True
    for h in R['hs']:
        shirt_color(h, None)


def shirt_color(h, col):
    """Tint a human's shirt (all its RGB nodes): col None = original colour."""
    for o in [h.root] + list(h.root.children_recursive):
        for slot in getattr(o, 'material_slots', []):
            m = slot.material
            if not m or '_shirt' not in m.name or not m.use_nodes:
                continue
            rgbs = [n for n in m.node_tree.nodes if n.type == 'RGB']
            if '_orig' not in m:
                m['_orig'] = [list(n.outputs[0].default_value) for n in rgbs]
            for j, n in enumerate(rgbs):
                if col is None:
                    n.outputs[0].default_value = m['_orig'][j]
                else:
                    f = 1.0 if j == 0 else 0.88
                    n.outputs[0].default_value = [min(1, c * f + (0.1 if j else 0)) for c in col] + [1.0]


def update(R, shot, k):
    if shot not in SHOTS:
        return SB.update(R, shot, k)
    SL.update(R, 'S1a_dark', 0)
    _reset(R)
    t = k / FPS; x = smooth(k / (LOOP - 1)); p = k / (LOOP - 1)
    gy, cam = R['gy'], R['cam']
    h0, h1, h3, hN = R['hs']
    cam_ = SL._cam
    show = lambda h: G.set_visible(h.root, True)
    gy.root.location = ST.TANK_GY; gy.root.scale = (ST.GY_SCALE,) * 3
    bL = G.blink_curve(t, 1.9, 0.3); bR = G.blink_curve(t, 1.9, 0.15)
    talk = 0.25 + 0.3 * abs(math.sin(t * 9))
    gy.set(t, lidL=0.25 + 0.75 * bL, lidR=0.3 + 0.7 * bR, tilt=0.3, look=(0, 0.9), smile=1.6, head=(16, 0, 4 * math.sin(t * 1.3)),
           lean=10, armL=ST.ARML, armR=ST.ARMR)
    ox, oy = ZO; lx, ly = ZL; fx, fy = ZF; bx, by = ZB
    WIDE = ((TX + 0.9, -5.3, 1.35), (TX + 0.8, -5.0, 1.4))

    def crowd(dirty=True, faces=None):
        for i, h in enumerate((h0, h1, h3, hN)):
            show(h); stand_at(h, (TX + SPOTS[i][0], SPOTS[i][1], 0.06), [10, -15, 20, -5][i])
            if dirty:
                shirt_color(h, DIRTY)
            h.set(t, blink=G.blink_curve(t, 1.5 + 0.2 * i, i), brow=0.5, brow_in=0.6, mouth=0.15, arms=(-10, -10), look=(0.3 * math.sin(t + i), 0.2))

    def stink(origin, n=5):
        for i, s in enumerate(R['stinkc'][:n]):
            s.hide_render = False
            ph = (t * 0.6 + i / n) % 1.0
            side = -1 if i % 2 else 1
            s.location = (origin[0] + side * (0.26 + 0.03 * (i // 2)) + 0.02 * math.sin(t * 6 + i), origin[1], origin[2] + 0.45 * ph)
            s.rotation_euler = (0, math.radians(15 * math.sin(t * 5 + i)), 0); s.scale = (1, 1, 1 - ph)

    def hide_builds():
        for grp in ('lin', 'ful', 'bath'):
            for o, *_ in R['build'][grp]:
                G.set_visible(o, False)

    if shot in ('C_hook', 'C_dirty', 'C_nosoap'):
        hide_builds(); crowd()
        for i, h in enumerate((h0, h1, h3, hN)):
            stink((TX + SPOTS[i][0], SPOTS[i][1] - 0.2, 0.75), 2) if i < 2 else None
        if shot == 'C_hook':
            cam_(cam, lerp(*WIDE, x), lerp((TX, 1.5, 2.35), (TX, 1.5, 2.45), x), 22, 11.0)
        elif shot == 'C_dirty':
            for i, d in enumerate(R['dirt']):
                d.hide_render = False
                h = (h0, h1, h3, hN)[i % 4]
                d.location = h.root.location + Vector((0.13 * math.cos(i * 2.4), -0.15, 0.25 + 0.05 * i % 0.3))
            cam_(cam, lerp((TX + 0.1, -1.55, 0.75), (TX + 0.08, -1.45, 0.75), x), (TX + 0.1, 0.12, 0.50), 28, 3.5)
        else:
            for i, h in enumerate((h0, h1, h3, hN)):
                h.set(t, blink=G.blink_curve(t, 2.0, i), brow=1.0, brow_in=-0.2, mouth=0.6, arms=(60, 60), look=(0, 0.3))
            cam_(cam, lerp((TX - 0.2, -1.2, 1.05), (TX - 0.18, -1.1, 1.03), x), (TX + 0.1, 0.15, 0.55), 26, 3.5)
    elif shot in ('C_oil1', 'C_oil2'):
        show(h0); stand_at(h0, (ox + 0.20, oy - 0.35, 0.06), -20)
        G.set_visible(R['strigil'], True)
        if shot == 'C_oil1':
            shirt_color(h0, DIRTY)
            u = smooth(min(1, p * 1.3))
            R['flask'].location = (ox - 0.12 + 0.25 * u, oy + 0.10 - 0.35 * u, 0.36 + 0.55 * u)
            R['flask'].rotation_euler = (0, math.radians(-120 * u), 0)
            for i, d in enumerate(R['oil']):
                ph = (p * 2 + i / 5.0) % 1.0
                d.hide_render = u < 0.9
                d.location = R['flask'].location + Vector((0.05, -0.02, -0.05 - 0.35 * ph))
            R['strigil'].location = (ox + 0.05, oy + 0.08, 0.36); R['strigil'].rotation_euler = (0, math.radians(90), 0)
            h0.set(t, blink=G.blink_curve(t, 1.6), brow=0.3, mouth=0.3, mouth_w=1.2, look=(0, 0.5), head=(15, 0, 0))
        else:
            sc = 0.5 + 0.5 * math.sin(t * 6)
            R['strigil'].location = (ox + 0.36, oy - 0.50, 0.38 + 0.18 * sc); R['strigil'].rotation_euler = (math.radians(20), math.radians(10), 0)
            for i, d in enumerate(R['dirt'][:5]):
                d.hide_render = False
                ph = (t * 0.8 + i / 5.0) % 1.0
                d.location = (ox + 0.38 + 0.02 * i, oy - 0.58, 0.35 - 0.28 * ph)
            shirt_color(h0, tuple(DIRTY[j] + (0.95 - DIRTY[j]) * 0.5 * (1 + math.sin(t)) * 0.5 for j in range(3)))
            h0.set(t, blink=G.blink_curve(t, 1.6), brow=-0.1, mouth=0.35, mouth_w=1.3, look=(0.6, 0.4), arms=(-10, 60))
        cam_(cam, lerp((ox + 0.95, oy - 1.55, 0.85), (ox + 0.9, oy - 1.45, 0.84), x), (ox + 0.15, oy - 0.2, 0.55), 26, 3.5)
    elif shot in ('C_lin1', 'C_lin2'):
        show(h1); stand_at(h1, (lx + 0.05, ly - 0.42, 0.06), 0)
        if shot == 'C_lin1':
            apply_build(R, 'lin', min(1.0, p * 1.4), drop=0.5)
            shirt_color(h1, DIRTY)
            h1.set(t, blink=G.blink_curve(t, 1.6), brow=0.4, mouth=0.2, look=(0, -0.8), head=(-20, 0, 0))
        else:
            q = smooth(min(1, p * 1.8))
            shirt_color(h1, tuple(DIRTY[j] + (1.0 - DIRTY[j]) * q for j in range(3)))
            G.set_visible(R['shirts'][1], q < 0.5)
            h1.root.location.z += 0.08 * math.sin(q * math.pi)
            h1.set(t, blink=G.blink_curve(t, 1.6), brow=-0.3 * q, mouth=0.2 + 0.2 * q, mouth_w=1.0 + 0.4 * q, arms=(80 * (1 - q), 80 * (1 - q)))
        cam_(cam, lerp((lx + 0.15, ly - 1.75, 0.95), (lx + 0.13, ly - 1.65, 0.94), x), (lx + 0.02, ly - 0.2, 0.72), 26, 3.5)
    elif shot in ('C_ful1', 'C_ful2', 'C_ful3'):
        if shot == 'C_ful1':
            apply_build(R, 'ful', min(1.0, p * 1.4), drop=0.5)
            cam_(cam, lerp((fx - 0.55, fy - 1.55, 0.95), (fx - 0.5, fy - 1.45, 0.94), x), (fx, fy, 0.35), 26, 3.5)
        else:
            show(h3); stand_at(h3, (fx, fy + 0.02, 0.33 + 0.06 * abs(math.sin(t * 7))), 0)
            R['fcloth'].location = (fx + 0.12, fy - 0.12, 0.355); R['fcloth'].rotation_euler = (0, 0, 0.4 + 0.3 * math.sin(t * 7))
            stink((fx, fy - 0.36, 0.42))
            face = dict(brow=1.0, brow_in=0.9, mouth=0.12, mouth_w=0.5) if shot == 'C_ful2' else dict(brow=1.2, brow_in=-0.3, mouth=0.8, mouth_w=0.8)
            h3.set(t, blink=G.blink_curve(t, 1.4), arms=(95, 95) if shot == 'C_ful3' else (-20, -20), head=(0, 0, 6 * math.sin(t * 7)), **face)
            if shot == 'C_ful2':
                cam_(cam, lerp((fx - 0.45, fy - 1.45, 0.95), (fx - 0.42, fy - 1.35, 0.95), x), (fx, fy, 0.55), 26, 3.5)
            else:
                cam_(cam, lerp((fx - 0.25, fy - 0.95, 0.85), (fx - 0.23, fy - 0.88, 0.85), x), (fx, fy, 0.72), 30, 3.0)
    elif shot in ('C_bath1', 'C_bath2'):
        if shot == 'C_bath1':
            apply_build(R, 'bath', min(1.0, p * 1.5), drop=0.5)
            cam_(cam, lerp((bx + 0.6, by - 1.75, 1.0), (bx + 0.55, by - 1.65, 0.98), x), (bx, by, 0.40), 26, 3.5)
        else:
            for i, h in enumerate((h0, h1, hN)):
                show(h); stand_at(h, (bx - 0.34 + i * 0.34, by + 0.02, 0.10), [10, -10, 5][i])
                h.set(t, blink=G.blink_curve(t, 1.6 + 0.3 * i, i), brow=[-0.2, 0.8, 0.1][i], brow_in=[0, 0.8, 0][i], mouth=[0.35, 0.1, 0.4][i],
                      mouth_w=[1.3, 0.5, 1.2][i], arms=(-10, -10), look=(0.7 * math.sin(t * 1.3 + i), 0))
            for i, b in enumerate(R['bubbles']):
                b.hide_render = False
                ph = (t * 0.5 + i / 10.0) % 1.0
                b.location = (bx - 0.45 + 0.1 * i, by - 0.18 + 0.04 * math.sin(i * 3), 0.31 + 0.02 * math.sin(t * 4 + i))
                b.scale = (0.6 + 0.6 * ph,) * 3
            cam_(cam, lerp((bx + 0.35, by - 1.75, 0.85), (bx + 0.32, by - 1.65, 0.85), x), (bx, by, 0.50), 26, 3.5)
    elif shot in ('C_gy1', 'C_gy2'):
        hide_builds()
        gy.set(t, lidL=0.15 + 0.85 * bL, lidR=0.2 + 0.8 * bR, tilt=0.1 if shot == 'C_gy1' else 0.5, look=(0, 0.8), smile=1.8 if shot == 'C_gy1' else 2.2,
               open_=talk, head=(14, 0, 5 * math.sin(t * 1.5)), lean=10, armL=ST.ARML, armR=(-100, -35, 0), glow=0.0 if shot == 'C_gy1' else 0.7)
        cam_(cam, lerp((TX + 0.6, -2.6, 3.0), (TX + 0.55, -2.4, 3.05), x), (TX + 0.2, 4.6, 4.5), 22, 11.0)
    elif shot in ('C_end', 'C_wide'):
        crowd(dirty=False)
        if shot == 'C_end':
            apply_build(R, 'ful', 1.0)
            G.set_visible(R['jug'], True)
            u = smooth(min(1, p * 1.2))
            R['jug'].location = (fx - 0.55, fy + 0.05, 3.6 - 1.25 * u)
            R['jug'].rotation_euler = (0, math.radians(55 * u), 0)
            st = R['stream']; st.hide_render = u < 0.95
            st.location = (fx - 0.02, fy + 0.05, 1.32); st.scale = (1, 1, 1 + 0.03 * math.sin(t * 20))
            gy.set(t, lidL=0.1, lidR=0.15, look=(0.3, 1.0), smile=2.2, open_=0.15, head=(18, 0, 0), lean=12, armL=ST.ARML, armR=(-100, -20, 0), glow=0.8)
            v = smooth(min(1, max(0, (p - 0.3) * 2)))
            for i, h in enumerate((h0, h1, h3, hN)):
                h.root.location.z += 0.03 * abs(math.sin(t * 14 + i))
                h.set(t, blink=0.0, brow=1.3, brow_in=-0.4, mouth=0.2 + 0.7 * v, mouth_w=0.8, look=(0.4, -1), head=(-25 * v, 0, 0), arms=(100 * v, 100 * v), shake=0.6)
            cam_(cam, lerp((TX + 0.5, -4.4, 1.6), (TX + 0.45, -4.1, 1.7), x), lerp((TX + 0.2, 1.0, 1.6), (TX + 0.2, 1.0, 2.0), x), 22, 11.0)
        else:
            cam_(cam, lerp(*WIDE, x), lerp((TX, 1.5, 2.35), (TX, 1.5, 2.45), x), 22, 11.0)
    return {}
