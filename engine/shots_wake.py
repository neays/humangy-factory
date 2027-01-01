# HUMANGY challenge: "Can your pet humans wake up without an alarm?"
# Same glass tank, new props: candle clock with nails, knocker-upper's pole at a window,
# Mary Smith's pea shooter, and Levi Hutchins' 1787 cabinet alarm clock that only rings at 4 a.m.
import math
import bpy
from mathutils import Vector
import gylib as G
import shots_long as SL
import shots_tank as ST
import shots_bath as SB
from shots_long import lie_at, stand_at, smooth, lerp
from shots_tank import TX, TW, TD, TH, piece, apply_build

FPS = 24
LOOP = 48
SHOTS = ['W_hook', 'W_sleep', 'W_noclock', 'W_candle1', 'W_candle2', 'W_gy1', 'W_knock1', 'W_knock2',
         'W_pea1', 'W_pea2', 'W_clock1', 'W_clock2', 'W_gy2', 'W_all', 'W_end']
ONEWAY = {'W_candle1', 'W_candle2', 'W_knock1', 'W_pea1', 'W_clock1', 'W_all'}
NIGHT = set()
Z1 = SB.Z1                                  # bed, left-back
ZN = (TX - 0.30, 0.95)                      # nightstand with candle
ZH = (TX + 0.95, 1.05)                      # house facade with window (faces -y)
ZK = (TX + 0.55, 0.30)                      # knocker-upper stands here
ZM = (TX + 1.20, -0.45)                     # Mary Smith with the pea shooter
ZC = (TX - 0.95, -0.70)                     # cabinet alarm clock
KEEP = ('bt_floor', 'bt_straw', 'b1_')


def build():
    R = SB.build()
    for o in bpy.data.objects:
        if (o.name.startswith('bt_') or o.name.startswith('king') or o.name.startswith('groom')) and not o.name.startswith(KEEP):
            o['wake_hide'] = 1
    T = G.mat_toon; E = G.mat_emit
    wood = T('wk_wood', (0.66, 0.42, 0.26), shade=0.66); dark = T('wk_dark', (0.48, 0.30, 0.18), shade=0.66)
    metal = T('wk_metal', (0.75, 0.76, 0.80), shade=0.72, rim=0.3); gold = T('gold', (1.0, 0.80, 0.30), shade=0.7, rim=0.35)
    # ---- nightstand + candle clock
    nx, ny = ZN
    G.box('wk_stand', (0.34, 0.30, 0.44), (nx, ny, 0.28), mat=wood, outline=0.008, bevel=0.02)
    G.cyl('wk_plate', 0.11, 0.02, (nx, ny, 0.51), mat=metal, outline=0.005, verts=24)
    R['candle'] = G.cyl('wk_candle', 0.045, 0.36, (nx, ny, 0.70), mat=T('wax', (0.99, 0.96, 0.88), shade=0.85), outline=0.005, verts=20)
    R['flame'] = G.sphere('wk_flame', 0.03, (nx, ny, 0.90), scale=(0.8, 0.8, 1.6), mat=E('flame', (1.0, 0.70, 0.25), 2.0), outline=0)
    R['glow'] = G.sphere('wk_glow', 0.10, (nx, ny, 0.90), mat=ST.glass_mat('wk_glowm', 0.30), outline=0)
    R['glow'].active_material.node_tree.nodes['Emission'].inputs['Color'].default_value = (1.0, 0.7, 0.3, 1)
    R['nails'] = [G.cyl('wk_nail%d' % i, 0.007, 0.10, (0, 0, 0), rot=(0, math.radians(90), 0), mat=metal, outline=0.003, verts=8) for i in range(2)]
    # ---- house facade with a window
    hx, hy = ZH
    brick = T('wk_brick', (0.80, 0.45, 0.36), pattern='planks', col2=(0.70, 0.38, 0.30), scale=9)
    G.box('wk_house', (1.20, 0.14, 1.35), (hx, hy, 0.73), mat=brick, outline=0.01, bevel=0.02)
    G.box('wk_roof', (1.30, 0.40, 0.08), (hx, hy - 0.10, 1.44), rot=(math.radians(-12), 0, 0), mat=T('wk_roofm', (0.35, 0.38, 0.50)), outline=0.008, bevel=0.01)
    G.box('wk_win', (0.34, 0.02, 0.32), (hx + 0.15, hy - 0.075, 0.98), mat=E('wk_winm', (0.95, 0.85, 0.55), 0.9), outline=0.006)
    for i, (sz, lc) in enumerate((((0.40, 0.04, 0.04), (0, 0, 0.17)), ((0.40, 0.04, 0.04), (0, 0, -0.17)), ((0.04, 0.04, 0.38), (0.18, 0, 0)),
                                  ((0.04, 0.04, 0.38), (-0.18, 0, 0)), ((0.02, 0.03, 0.34), (0, 0, 0)), ((0.34, 0.03, 0.02), (0, 0, 0)))):
        G.box('wk_wf%d' % i, sz, (hx + 0.15 + lc[0], hy - 0.09, 0.98 + lc[2]), mat=T('wk_frame', (0.96, 0.96, 0.96)), outline=0.004, bevel=0.005)
    G.box('wk_door', (0.26, 0.02, 0.52), (hx - 0.33, hy - 0.075, 0.33), mat=dark, outline=0.006, bevel=0.01)
    R['pole'] = G.cyl('wk_pole', 0.012, 1.25, (0, 0, 0), mat=wood, outline=0.004, verts=8)
    R['shooter'] = G.cyl('wk_shooter', 0.018, 0.32, (0, 0, 0), mat=metal, outline=0.004, verts=10)
    R['peas'] = [G.sphere('wk_pea%d' % i, 0.018, (0, 0, 0), mat=T('pea', (0.45, 0.78, 0.30)), outline=0.003, seg=10, ring=6) for i in range(6)]
    # ---- 1787 cabinet alarm clock (built piece by piece)
    cx, cy = ZC
    parts = [G.box('wk_cab', (0.40, 0.28, 1.10), (cx, cy, 0.61), mat=T('pine', (0.85, 0.62, 0.38), pattern='planks', col2=(0.78, 0.55, 0.32), scale=6), outline=0.01, bevel=0.02),
             G.box('wk_cabtop', (0.46, 0.32, 0.06), (cx, cy, 1.19), mat=dark, outline=0.008, bevel=0.01),
             G.cyl('wk_dial', 0.14, 0.02, (cx, cy - 0.145, 0.92), rot=(math.radians(90), 0, 0), mat=T('dial', (0.98, 0.97, 0.92)), outline=0.005, verts=32)]
    for i in range(12):
        a = math.radians(90 - i * 30)
        parts.append(G.box('wk_tick%d' % i, (0.012, 0.005, 0.03), (cx + 0.115 * math.cos(a), cy - 0.158, 0.92 + 0.115 * math.sin(a)), rot=(0, -a + math.radians(90), 0),
                           mat=E('blk', G.C['black']), outline=0))
    a4 = math.radians(90 - 4 * 30)
    parts.append(G.box('wk_hhand', (0.075, 0.006, 0.014), (cx + 0.037 * math.cos(a4), cy - 0.162, 0.92 + 0.037 * math.sin(a4)), rot=(0, -a4, 0), mat=E('blk', G.C['black']), outline=0))
    parts.append(G.box('wk_mhand', (0.012, 0.006, 0.10), (cx, cy - 0.164, 0.97), mat=E('blk', G.C['black']), outline=0))
    parts.append(G.box('wk_mirror', (0.30, 0.01, 0.45), (cx, cy - 0.145, 0.42), mat=T('mirror', (0.75, 0.88, 0.95), rim=0.4), outline=0.005, bevel=0.01))
    for i, o in enumerate(parts):
        piece(R, 'clock', o, min(i, 4))
    R['bell'] = G.empty('wk_bell')
    G.sphere('wk_bellm', 0.09, (0, 0, 0), scale=(1, 1, 0.7), mat=gold, parent=R['bell'], outline=0.006)
    G.cyl('wk_bellpin', 0.01, 0.08, (0, 0, -0.06), mat=dark, parent=R['bell'], outline=0.003)
    piece(R, 'clock', R['bell'], 5)
    R['bell'].location = (cx, cy, 1.30)
    return R


def _reset(R):
    SB._reset(R)
    for o in bpy.data.objects:
        if o.get('wake_hide'):
            o.hide_render = True
    for grp in ('clock',):
        for o, loc, sc, _ in R['build'][grp]:
            o.location = loc; o.scale = sc; o.hide_render = False
    G.set_visible(R['bell'], True)
    for o in [R['pole'], R['shooter']] + R['peas'] + R['nails']:
        o.hide_render = True
    G.set_visible(R['knock'].root, False); G.set_visible(R['mary'].root, False)
    R['candle'].scale = (1, 1, 1); R['candle'].location.z = 0.70
    R['flame'].hide_render = False; R['glow'].hide_render = False


def candle_at(R, melt, lit=True, nails=True):
    """melt 0..1 shortens the candle; nails stuck at two heights fall when the wax reaches them."""
    nx, ny = ZN
    h = 0.36 * (1 - 0.6 * melt)
    R['candle'].scale = (1, 1, h / 0.36); R['candle'].location.z = 0.52 + h / 2
    top = 0.52 + h
    R['flame'].location = (nx, ny, top + 0.04); R['glow'].location = (nx, ny, top + 0.04)
    R['flame'].hide_render = not lit; R['glow'].hide_render = not lit
    for i, nl in enumerate(R['nails']):
        nl.hide_render = not nails
        zstick = 0.80 - 0.10 * i
        if top > zstick + 0.01:
            nl.location = (nx + 0.045, ny, zstick); nl.rotation_euler = (0, math.radians(90), 0)
        else:
            f = min(1.0, (zstick + 0.01 - top) / 0.05)
            nl.location = (nx + 0.045 + 0.03 * f, ny - 0.02 * f, zstick - (zstick - 0.53) * f * f)
            nl.rotation_euler = (math.radians(70 * f), math.radians(90 - 60 * f), 0)
        if top <= zstick + 0.01 and i == 0:
            R['_clang'] = True


def update(R, shot, k):
    if shot not in SHOTS:
        return SB.update(R, shot, k)
    SL.update(R, 'S1a_dark', 0)
    _reset(R)
    t = k / FPS; x = smooth(k / (LOOP - 1)); p = k / (LOOP - 1)
    gy, cam = R['gy'], R['cam']
    h0, h1, h3, hN = R['hs']; kn, ma = R['knock'], R['mary']
    cam_ = SL._cam
    show = lambda h: G.set_visible(h.root, True)
    gy.root.location = ST.TANK_GY; gy.root.scale = (ST.GY_SCALE,) * 3
    bL = G.blink_curve(t, 1.9, 0.3); bR = G.blink_curve(t, 1.9, 0.15)
    talk = 0.25 + 0.3 * abs(math.sin(t * 9))
    gy.set(t, lidL=0.25 + 0.75 * bL, lidR=0.3 + 0.7 * bR, tilt=0.3, look=(0, 0.9), smile=1.6, head=(16, 0, 4 * math.sin(t * 1.3)),
           lean=10, armL=ST.ARML, armR=ST.ARMR)
    R['pot'].hide_render = True
    x1, y1 = Z1; nx, ny = ZN; hx, hy = ZH; cx, cy = ZC
    WIDE = ((TX + 0.9, -5.3, 1.35), (TX + 0.8, -5.0, 1.4))
    show(h1); lie_at(h1, (x1, y1 - 0.44, 0.61), roll=10)
    snore = 0.15 + 0.15 * abs(math.sin(t * 2.2))
    h1.set(t, blink=1.0, brow=-0.1, mouth=snore, head=(0, 0, 8))
    candle_at(R, 0.0, lit=False, nails=False)

    def knocker(tap):
        show(kn); stand_at(kn, (ZK[0], ZK[1], 0.06), 160)
        kn.set(t, blink=G.blink_curve(t, 1.6), brow=0.2, mouth=0.2, head=(20, 0, 0), arms=(150, 20))
        R['pole'].hide_render = False
        base = Vector((ZK[0] + 0.22, ZK[1] + 0.04, 0.50))
        tip = Vector((hx + 0.15, hy - 0.12, 0.98 + 0.03 * tap))
        d = tip - base
        R['pole'].location = base + d * 0.5
        R['pole'].rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
        R['pole'].scale = (1, 1, d.length / 1.25)

    def mary(shoot=0.0, peas=True):
        show(ma); stand_at(ma, (ZM[0], ZM[1], 0.06), 200)
        ma.set(t, blink=G.blink_curve(t, 1.8), brow=0.6, mouth=0.35 + 0.3 * shoot, head=(18, 0, -10), arms=(100, 100))
        R['shooter'].hide_render = False
        m0 = Vector((ZM[0] - 0.03, ZM[1] + 0.12, 0.66))
        aim = (Vector((hx + 0.15, hy - 0.12, 0.98)) - m0).normalized()
        R['shooter'].location = m0 + aim * 0.16
        R['shooter'].rotation_euler = aim.to_track_quat('Z', 'Y').to_euler()
        if peas:
            end = Vector((hx + 0.15, hy - 0.10, 0.98))
            for i, pe in enumerate(R['peas']):
                ph = (p * 1.6 + i / 6.0) % 1.0
                pe.hide_render = False
                if ph < 0.7:
                    u = ph / 0.7; pe.location = m0 + aim * 0.32 + (end - m0 - aim * 0.32) * u + Vector((0, 0, 0.12 * math.sin(u * math.pi)))
                else:
                    u = (ph - 0.7) / 0.3; pe.location = end + Vector((0.05 * u * (1 if i % 2 else -1), -0.25 * u, -0.9 * u * u))

    def bell_ring(r):
        R['bell'].rotation_euler = (0, math.radians(18 * r * math.sin(t * 40)), 0)

    if shot in ('W_hook', 'W_sleep', 'W_noclock'):
        if shot == 'W_hook':
            cam_(cam, lerp(*WIDE, x), lerp((TX, 1.5, 2.35), (TX, 1.5, 2.45), x), 22, 11.0)
        elif shot == 'W_sleep':
            cam_(cam, lerp((x1 + 1.35, y1 - 0.75, 1.05), (x1 + 1.28, y1 - 0.68, 1.03), x), (x1, y1 + 0.15, 0.58), 28, 3.0)
        else:
            cam_(cam, lerp((nx + 0.55, ny - 1.0, 0.85), (nx + 0.5, ny - 0.92, 0.84), x), (nx, ny, 0.62), 28, 3.0)
    elif shot in ('W_candle1', 'W_candle2'):
        if shot == 'W_candle1':
            candle_at(R, 0.0, lit=p > 0.55, nails=True)
            for i, nl in enumerate(R['nails']):
                q = max(0.0, min(1.0, (p - 0.1 - 0.2 * i) / 0.2))
                nl.location.x = nx + 0.045 + 0.10 * (1 - smooth(q)); nl.hide_render = q <= 0
        else:
            candle_at(R, 0.15 + 0.6 * smooth(p), lit=True, nails=True)
        cam_(cam, lerp((nx + 0.30, ny - 0.70, 0.80), (nx + 0.27, ny - 0.64, 0.79), x), (nx, ny, 0.70), 30, 3.0)
    elif shot in ('W_knock1', 'W_knock2'):
        if shot == 'W_knock1':
            u = smooth(min(1, p * 1.4))
            show(kn); stand_at(kn, (ZK[0] - 0.9 * (1 - u), ZK[1] - 0.2 * (1 - u), 0.06 + 0.02 * abs(math.sin(t * 12)) * (1 - u)), 110 + 50 * u)
            kn.set(t, blink=G.blink_curve(t, 1.6), brow=0.2, mouth=0.2, head=(10 * u, 0, 0), arms=(150 * u, 20))
            if u > 0.95:
                knocker(0)
        else:
            knocker(abs(math.sin(t * 7)))
        cam_(cam, lerp((hx - 1.75, hy - 1.15, 1.00), (hx - 1.65, hy - 1.08, 1.00), x), (hx - 0.15, hy - 0.35, 0.85), 24, 4.0)
    elif shot in ('W_pea1', 'W_pea2'):
        mary(1.0)
        if shot == 'W_pea1':
            cam_(cam, lerp((ZM[0] - 1.25, ZM[1] - 0.95, 0.95), (ZM[0] - 1.17, ZM[1] - 0.88, 0.95), x), (ZM[0] - 0.20, ZM[1] + 0.35, 0.75), 24, 3.5)
        else:
            cam_(cam, lerp((hx + 0.35, hy - 0.85, 0.95), (hx + 0.32, hy - 0.78, 0.95), x), (hx + 0.12, hy - 0.08, 0.95), 30, 3.0)
    elif shot in ('W_clock1', 'W_clock2'):
        if shot == 'W_clock1':
            apply_build(R, 'clock', min(1.0, p * 1.3), drop=0.6)
            cam_(cam, lerp((cx + 0.9, cy - 1.6, 1.0), (cx + 0.85, cy - 1.5, 0.98), x), (cx, cy, 0.70), 26, 4.0)
        else:
            bell_ring(1.0)
            cam_(cam, lerp((cx + 0.40, cy - 1.15, 1.35), (cx + 0.37, cy - 1.08, 1.35), x), (cx, cy - 0.1, 1.18), 30, 3.0)
    elif shot in ('W_gy1', 'W_gy2'):
        gy.set(t, lidL=0.15 + 0.85 * bL, lidR=0.2 + 0.8 * bR, tilt=0.1 if shot == 'W_gy1' else 0.5, look=(0, 0.8), smile=1.8 if shot == 'W_gy1' else 2.2,
               open_=talk, head=(14, 0, 5 * math.sin(t * 1.5)), lean=10, armL=ST.ARML, armR=(-100, -35, 0), glow=0.0 if shot == 'W_gy1' else 0.7)
        cam_(cam, lerp((TX + 0.6, -2.6, 3.0), (TX + 0.55, -2.4, 3.05), x), (TX + 0.2, 4.6, 4.5), 22, 11.0)
    elif shot in ('W_all', 'W_end'):
        candle_at(R, 0.75 if shot == 'W_end' else 0.55 + 0.2 * p, lit=True, nails=True)
        knocker(abs(math.sin(t * 9))); mary(1.0); bell_ring(1.0)
        awake = 1.0 if shot == 'W_end' else smooth(min(1, p * 2))
        h1.set(t, blink=0.0 if awake > 0.3 else 1.0, brow=1.3 * awake, brow_in=-0.4 * awake, mouth=0.15 + 0.75 * awake, mouth_w=0.8,
               head=(0, 0, 8 * (1 - awake)), shake=0.8 * awake, arms=(90 * awake, 90 * awake))
        h1.root.location.z += 0.05 * awake * abs(math.sin(t * 16))
        if shot == 'W_all':
            cam_(cam, lerp(*WIDE, x), lerp((TX, 1.5, 2.35), (TX, 1.5, 2.45), x), 22, 11.0)
        else:
            cam_(cam, lerp((x1 + 1.25, y1 - 0.70, 1.0), (x1 + 1.18, y1 - 0.62, 0.98), x), (x1, y1 + 0.2, 0.62), 28, 3.0)
    return {}
