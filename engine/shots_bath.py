# HUMANGY challenge: "Can your pet humans survive without a bathroom?"
# Same glass tank on Gy's table (from shots_tank), new props: chamber pot, castle garderobe over a moat,
# the king's close stool with his Groom of the Stool, and a Roman latrine bench with one shared sponge stick.
import math, random
import bpy
from mathutils import Vector
import gylib as G
import shots_long as SL
import shots_tank as ST
from shots_long import lie_at, stand_at, smooth, lerp
from shots_tank import TX, TW, TD, TH, pop, piece, apply_build, bed

FPS = 24
LOOP = 48
SHOTS = ['B_hook', 'B_dance', 'B_paper', 'B_pot1', 'B_pot2', 'B_gy1', 'B_gar1', 'B_gar2', 'B_gar3',
         'B_king1', 'B_king2', 'B_gy2', 'B_rom1', 'B_rom2', 'B_rom3', 'B_end', 'B_wide']
ONEWAY = {'B_pot1', 'B_gar1', 'B_king1', 'B_rom1', 'B_rom3', 'B_end'}
NIGHT = set()
Z1, Z2, Z3, Z4 = (TX - 0.95, 0.70), (TX + 0.95, 0.72), (TX - 0.95, -0.70), (TX + 0.80, -0.72)
HIDE_PREFIX = ('ba_', 'bb_', 'bc_', 'bd_', 'tpan', 'tk_crate', 'tk_cplank', 'tk_cloth', 'tk_log', 'tk_snow', 'tk_lump',
               'tk_frost', 'tk_icicle', 'tk_sm', 'tk_thermo')


def build():
    R = ST.build()
    for o in bpy.data.objects:
        if o.name.startswith(HIDE_PREFIX):
            o.hide_render = True
            o['bath_hide'] = 1
    T = G.mat_toon; E = G.mat_emit
    rnd = random.Random(3)
    hx, hy = TW / 2, TD / 2
    # floor: warm wooden planks + a few straw bits
    G.box('bt_floor', (TW - 0.04, TD - 0.04, 0.06), (TX, 0, 0.03),
          mat=T('bt_floorm', (0.86, 0.66, 0.44), pattern='planks', col2=(0.78, 0.58, 0.38), scale=6), outline=0.01, bevel=0.02)
    straw = T('straw', (0.98, 0.86, 0.45))
    for i in range(40):
        G.cyl('bt_straw%d' % i, 0.008, 0.12, (TX + rnd.uniform(-hx + 0.1, hx - 0.1), rnd.uniform(-hy + 0.1, hy - 0.1), 0.065),
              rot=(math.radians(90), 0, rnd.uniform(0, 6.28)), mat=straw, outline=0.002, verts=6)
    # empty toilet-paper holder (the "no paper" gag)
    G.cyl('bt_tpbar', 0.02, 0.42, (TX, hy - 0.08, 0.95), rot=(0, math.radians(90), 0), mat=T('chrome', (0.85, 0.88, 0.92), rim=0.3), outline=0.004)
    G.box('bt_tpplate', (0.52, 0.03, 0.14), (TX, hy - 0.03, 0.95), mat=T('chrome', (0.85, 0.88, 0.92), rim=0.3), outline=0.004, bevel=0.01)
    G.cyl('bt_tproll', 0.07, 0.34, (TX, hy - 0.08, 0.95), rot=(0, math.radians(90), 0), mat=T('cardboard', (0.80, 0.62, 0.40)), outline=0.005, verts=20)
    # ---- 1: bed + chamber pot
    x1, y1 = Z1
    wood1 = T('bedwood', (0.66, 0.42, 0.26), shade=0.66)
    G.box('b1_frame', (0.78, 1.02, 0.08), (x1, y1, 0.30), mat=wood1, outline=0.012, bevel=0.02)
    for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        G.box('b1_leg%d' % i, (0.06, 0.06, 0.26), (x1 + sx * 0.35, y1 + sy * 0.47, 0.16), mat=wood1, outline=0.006, bevel=0.01)
    G.box('b1_head', (0.78, 0.05, 0.40), (x1, y1 + 0.50, 0.50), mat=wood1, outline=0.008, bevel=0.02)
    G.box('b1_matt', (0.73, 0.96, 0.10), (x1, y1, 0.39), mat=T('matt', (0.97, 0.96, 0.93)), outline=0.008, bevel=0.03)
    G.box('b1_pillow', (0.62, 0.18, 0.08), (x1, y1 + 0.36, 0.48), mat=T('pillow', (1, 1, 1)), outline=0.006, bevel=0.035)
    G.box('b1_quilt', (0.76, 0.60, 0.06), (x1, y1 - 0.17, 0.47), mat=T('quilt1', (0.55, 0.72, 0.95), pattern='checker', col2=(1, 1, 1), scale=7), outline=0.008, bevel=0.03)
    R['pot'] = G.empty('bt_pot')
    porc = T('porc', (0.98, 0.98, 1.0), shade=0.8, rim=0.25); blue = T('porcblue', (0.25, 0.45, 0.85))
    G.cyl('bt_potbody', 0.11, 0.12, (0, 0, 0.06), mat=porc, parent=R['pot'], outline=0.006, r2=0.09, verts=24)
    G.cyl('bt_potrim', 0.125, 0.02, (0, 0, 0.125), mat=blue, parent=R['pot'], outline=0.005, verts=24)
    G.sphere('bt_pothandle', 0.045, (0.13, 0, 0.08), scale=(0.5, 0.25, 0.9), mat=porc, parent=R['pot'], outline=0.004)
    G.cyl('bt_potflower', 0.02, 0.005, (0, -0.105, 0.07), rot=(math.radians(90), 0, 0), mat=blue, parent=R['pot'], outline=0)
    # ---- 2: castle wall garderobe over a moat
    x2, y2 = Z2
    stone = T('stone', (0.72, 0.72, 0.76), shade=0.7); stone2 = T('stone2', (0.64, 0.64, 0.70), shade=0.7)
    water = T('moat', (0.35, 0.62, 0.78), shade=0.85, rim=0.2)
    R['moat'] = G.box('bt_moat', (1.5, 0.55, 0.04), (x2, y2 - 0.35, 0.075), mat=water, outline=0.006, bevel=0.01)
    n = 0
    for row in range(5):
        for col in range(4):
            off = 0.09 if row % 2 else 0
            bx = x2 - 0.55 + col * 0.36 + off
            if bx > x2 + 0.62:
                continue
            piece(R, 'gar', G.box('bt_stone%d%d' % (row, col), (0.34, 0.30, 0.19), (bx, y2 + 0.15, 0.15 + row * 0.2),
                                  mat=stone if (row + col) % 2 else stone2, outline=0.008, bevel=0.025), n // 2)
            n += 1
    for i, sx in enumerate((-0.18, 0.18)):
        piece(R, 'gar', G.box('bt_corbel%d' % i, (0.08, 0.30, 0.10), (x2 + sx, y2 - 0.12, 0.98), mat=stone2, outline=0.006, bevel=0.02), 10)
    piece(R, 'gar', G.box('bt_gseat', (0.50, 0.40, 0.08), (x2, y2 - 0.18, 1.06), mat=T('seatwood', (0.70, 0.46, 0.28)), outline=0.008, bevel=0.02), 11)
    piece(R, 'gar', G.cyl('bt_ghole', 0.08, 0.02, (x2, y2 - 0.20, 1.10), mat=E('hole', (0.08, 0.06, 0.06)), outline=0), 12)
    for i, sx in enumerate((-0.25, 0.25)):
        piece(R, 'gar', G.box('bt_gside%d' % i, (0.04, 0.40, 1.02), (x2 + sx, y2 - 0.18, 1.59), mat=stone, outline=0.006, bevel=0.01), 12)
    piece(R, 'gar', G.box('bt_groof', (0.58, 0.46, 0.06), (x2, y2 - 0.18, 2.13), mat=T('roofred', (0.75, 0.30, 0.25)), outline=0.008, bevel=0.01), 13)
    # pegs + hanging clothes (fleas leave them)
    R['clothes'] = []
    for i, (cx, col) in enumerate(((-0.52, (0.85, 0.30, 0.35)), (-0.36, (0.35, 0.55, 0.90)), (0.42, (0.40, 0.75, 0.45)))):
        G.cyl('bt_peg%d' % i, 0.012, 0.08, (x2 + cx, y2 - 0.02, 1.05), rot=(math.radians(90), 0, 0), mat=T('pegw', (0.55, 0.35, 0.2)), outline=0.003)
        c = G.box('bt_tunic%d' % i, (0.14, 0.03, 0.26), (x2 + cx, y2 - 0.07, 0.90), mat=T('tunic%d' % i, col, pattern='stripes', col2=tuple(v * 0.85 for v in col), scale=20),
                  outline=0.005, bevel=0.02)
        R['clothes'].append(c)
    R['fleas'] = [G.sphere('bt_flea%d' % i, 0.012, (0, 0, 0), mat=E('flea', (0.12, 0.08, 0.06)), outline=0) for i in range(14)]
    R['stink'] = [G.cyl('bt_stink%d' % i, 0.010, 0.22, (0, 0, 0), mat=E('stinkm', (0.55, 0.80, 0.30), 1.0), outline=0, verts=6) for i in range(5)]
    # ---- 3: king's close stool
    x3, y3 = Z3
    velvet = T('velvet', (0.55, 0.15, 0.30), shade=0.66); gold = T('gold', (1.0, 0.80, 0.30), shade=0.7, rim=0.35)
    piece(R, 'king', G.box('bt_stool', (0.42, 0.36, 0.34), (x3, y3, 0.23), mat=velvet, outline=0.008, bevel=0.03), 0)
    piece(R, 'king', G.box('bt_stooltrim', (0.44, 0.38, 0.04), (x3, y3, 0.40), mat=gold, outline=0.005, bevel=0.01), 1)
    piece(R, 'king', G.box('bt_stoolback', (0.42, 0.06, 0.40), (x3, y3 + 0.17, 0.62), mat=velvet, outline=0.008, bevel=0.03), 2)
    for i, sx in enumerate((-0.2, 0.2)):
        piece(R, 'king', G.sphere('bt_nail%d' % i, 0.025, (x3 + sx, y3 - 0.19, 0.30), mat=gold, outline=0.003), 3)
    piece(R, 'king', G.box('bt_carpet', (0.90, 0.80, 0.01), (x3, y3 - 0.1, 0.065), mat=T('carpet', (0.70, 0.18, 0.22), pattern='checker', col2=(0.85, 0.65, 0.25), scale=9), outline=0.004), 0)
    R['king'] = G.Human('king', shirt=(0.50, 0.20, 0.62), hair=(0.45, 0.28, 0.15), mustache=True, stripes=False)
    G.cyl('king_crown', 0.11, 0.09, (0, 0.0, 0.17), mat=gold, parent=R['king'].head, outline=0.006, verts=20)
    for i in range(6):
        a = i * math.pi / 3
        G.cyl('king_spike%d' % i, 0.02, 0.06, (0.10 * math.cos(a), 0.10 * math.sin(a), 0.24), mat=gold, parent=R['king'].head, outline=0.003, r2=0.003, verts=6)
    R['groom'] = G.Human('groom', shirt=(0.25, 0.30, 0.45), hair=(0.20, 0.12, 0.06), stripes=False)
    R['towel'] = G.box('bt_towel', (0.05, 0.12, 0.22), (0, 0, 0), mat=T('towel', (1, 1, 1), pattern='stripes', col2=(0.85, 0.9, 1.0), scale=20), outline=0.004, bevel=0.02)
    R['basin'] = G.cyl('bt_basin', 0.10, 0.05, (0, 0, 0), mat=T('brassb', (0.95, 0.75, 0.35), rim=0.3), outline=0.005, r2=0.06)
    R['bstool'] = G.cyl('bt_bstool', 0.12, 0.36, (x3 + 0.76, y3 - 0.22, 0.24), mat=T('oakst', (0.50, 0.30, 0.16), shade=0.66), outline=0.006, verts=16)
    # ---- 4: Roman latrine bench
    x4, y4 = Z4
    marble = T('marble', (0.96, 0.95, 0.92), shade=0.78); marble2 = T('marble2', (0.90, 0.88, 0.84), shade=0.78)
    piece(R, 'rom', G.box('bt_rback', (1.70, 0.10, 0.50), (x4, y4 + 0.30, 0.30), mat=marble2, outline=0.008, bevel=0.02), 0)
    piece(R, 'rom', G.box('bt_rbench', (1.70, 0.40, 0.08), (x4, y4 + 0.08, 0.36), mat=marble, outline=0.008, bevel=0.02), 1)
    for i in range(4):
        piece(R, 'rom', G.box('bt_rleg%d' % i, (0.06, 0.36, 0.30), (x4 - 0.80 + i * 0.533, y4 + 0.08, 0.18), mat=marble2, outline=0.006, bevel=0.01), 1)
        piece(R, 'rom', G.cyl('bt_rhole%d' % i, 0.07, 0.01, (x4 - 0.60 + i * 0.40, y4 + 0.10, 0.405), mat=E('hole', (0.08, 0.06, 0.06)), outline=0), 2)
        piece(R, 'rom', G.box('bt_rslot%d' % i, (0.04, 0.10, 0.01), (x4 - 0.60 + i * 0.40, y4 - 0.04, 0.405), mat=E('hole', (0.08, 0.06, 0.06)), outline=0), 2)
    piece(R, 'rom', G.box('bt_rchannel', (1.70, 0.14, 0.03), (x4, y4 - 0.26, 0.08), mat=water, outline=0.005, bevel=0.01), 3)
    piece(R, 'rom', G.cyl('bt_rbucket', 0.07, 0.12, (x4 + 0.95, y4 - 0.26, 0.12), mat=T('bucket', (0.55, 0.38, 0.22), pattern='stripes', col2=(0.45, 0.30, 0.18), scale=20), outline=0.005, r2=0.06), 4)
    R['sponge'] = G.empty('bt_sponge')
    G.cyl('bt_sstick', 0.012, 0.55, (0, 0, 0.27), mat=T('stickw', (0.70, 0.50, 0.30)), parent=R['sponge'], outline=0.004, verts=8)
    G.sphere('bt_ssponge', 0.06, (0, 0, 0.0), scale=(1.1, 1.0, 0.9), mat=T('sponge', (1.0, 0.85, 0.35), pattern='checker', col2=(0.95, 0.78, 0.30), scale=40),
             parent=R['sponge'], outline=0.005, seg=14, ring=10)
    # giant sponge for the ending (Gy-sized)
    R['gsponge'] = G.empty('bt_gsponge')
    G.cyl('bt_gstick', 0.08, 4.5, (0, 0, 2.3), mat=T('stickw', (0.70, 0.50, 0.30)), parent=R['gsponge'], outline=0.015, verts=12)
    G.sphere('bt_gspongem', 0.40, (0, 0, 0), scale=(1.15, 1.0, 0.85), mat=T('sponge', (1.0, 0.85, 0.35), pattern='checker', col2=(0.95, 0.78, 0.30), scale=10),
             parent=R['gsponge'], outline=0.015, seg=20, ring=14)
    return R


def _reset(R):
    SL._hide_all(R)
    import shots_week as SW
    SW._hide_new(R)
    for o in bpy.data.objects:
        if o.get('bath_hide'):
            o.hide_render = True
    for grp in ('gar', 'king', 'rom'):
        for o, loc, sc, _ in R['build'][grp]:
            o.location = loc; o.scale = sc; o.hide_render = False
    for c in R['clothes']:
        c.hide_render = False
    for n in ('king', 'groom'):
        G.set_visible(R[n].root, False)
    for o in R['fleas'] + R['stink']:
        o.hide_render = True
    G.set_visible(R['sponge'], False); G.set_visible(R['gsponge'], False)
    R['towel'].hide_render = True; R['basin'].hide_render = True; R['bstool'].hide_render = True


def update(R, shot, k):
    if shot not in SHOTS:
        return ST.update(R, shot, k)
    SL.update(R, 'S1a_dark', 0)
    _reset(R)
    t = k / FPS; x = smooth(k / (LOOP - 1)); p = k / (LOOP - 1)
    gy, cam = R['gy'], R['cam']
    h0, h1, h3, hN = R['hs']; king, groom = R['king'], R['groom']
    cam_ = SL._cam
    show = lambda h: G.set_visible(h.root, True)
    gy.root.location = ST.TANK_GY; gy.root.scale = (ST.GY_SCALE,) * 3
    bL = G.blink_curve(t, 1.9, 0.3); bR = G.blink_curve(t, 1.9, 0.15)
    talk = 0.25 + 0.3 * abs(math.sin(t * 9))
    gy.set(t, lidL=0.25 + 0.75 * bL, lidR=0.3 + 0.7 * bR, tilt=0.3, look=(0, 0.9), smile=1.6, head=(16, 0, 4 * math.sin(t * 1.3)),
           lean=10, armL=ST.ARML, armR=ST.ARMR)
    R['pot'].location = (Z1[0] + 0.10, Z1[1] - 0.05, 0.065); G.set_visible(R['pot'], True)
    x1, y1 = Z1; x2, y2 = Z2; x3, y3 = Z3; x4, y4 = Z4
    WIDE = ((TX + 0.9, -5.3, 1.35), (TX + 0.8, -5.0, 1.4))
    spots = [(-0.66, -0.12), (-0.22, -0.34), (0.22, -0.14), (0.66, -0.36)]

    def dancers(shake=1.0):
        for i, h in enumerate((h0, h1, h3, hN)):
            show(h); stand_at(h, (TX + spots[i][0], spots[i][1], 0.06), [10, -15, 20, -5][i])
            h.root.location.z += 0.03 * abs(math.sin(t * 9 + i * 1.7))
            h.set(t, blink=G.blink_curve(t, 1.5 + 0.2 * i, i), brow=0.6, brow_in=1.0, mouth=0.15, mouth_w=0.5,
                  arms=(-12, -12), shake=shake, look=(0.3 * math.sin(t * 2 + i), 0.2))

    def hide_builds():
        for grp in ('gar', 'king', 'rom'):
            for o, *_ in R['build'][grp]:
                o.hide_render = True
        for c in R['clothes']:
            c.hide_render = True

    def roman(on_bench=True, faces=None):
        for i, h in enumerate((h0, h1, h3, hN)):
            show(h); stand_at(h, (x4 - 0.60 + i * 0.40, y4 + 0.06, 0.40), 0)
            f = faces[i] if faces else dict(brow=0.2, mouth=0.25)
            h.set(t, blink=G.blink_curve(t, 1.6 + 0.3 * i, i), arms=(-10, -10), **f)

    if shot in ('B_hook', 'B_dance', 'B_paper'):
        hide_builds(); dancers()
        if shot == 'B_hook':
            cam_(cam, lerp(*WIDE, x), lerp((TX, 1.5, 2.35), (TX, 1.5, 2.45), x), 22, 11.0)
        elif shot == 'B_dance':
            cam_(cam, lerp((TX + 0.2, -2.05, 0.55), (TX + 0.15, -1.95, 0.55), x), (TX, -0.2, 0.45), 26, 3.5)
        else:
            for i, h in enumerate((h0, h1, h3, hN)):
                h.root.rotation_euler.z = math.radians(180 + [15, -10, 10, -15][i]); h.root.location.y += 0.25
                h.set(t, blink=G.blink_curve(t, 2.0, i), brow=1.0, brow_in=-0.2, mouth=0.7, look=(0, -0.6), head=(-15, 0, 0), arms=(-20, -20), shake=0.3)
            cam_(cam, lerp((TX + 0.35, -1.25, 1.25), (TX + 0.32, -1.15, 1.22), x), (TX, TD / 2 - 0.1, 0.80), 30, 4.0)
    elif shot in ('B_pot1', 'B_pot2'):
        hide_builds()
        show(h1); lie_at(h1, (x1, y1 - 0.44, 0.61), roll=10)
        if shot == 'B_pot1':
            u = smooth(min(1, p * 1.3))
            R['pot'].location = (x1 + 0.10, y1 - 0.05 - 0.78 * u, 0.065)
            h1.set(t, blink=G.blink_curve(t, 1.3), brow=0.5, mouth=0.2, look=(1, 0.4), head=(0, 0, -20 * u))
            cam_(cam, lerp((x1 + 1.35, y1 - 1.55, 0.75), (x1 + 1.25, y1 - 1.45, 0.72), x), (x1 + 0.3, y1 - 0.3, 0.25), 26, 4.0)
        else:
            R['pot'].location = (x1 + 0.10, y1 - 0.83, 0.065)
            show(h0); stand_at(h0, (x1 + 0.50, y1 - 0.95, 0.06), 60)
            h0.set(t, blink=G.blink_curve(t, 1.7), brow=1.0, brow_in=-0.3, mouth=0.6, mouth_w=0.7, look=(-1, 0.6), head=(12, 0, 8), arms=(70, 70))
            h1.set(t, blink=0.0, brow=-0.1, mouth=0.35, mouth_w=1.3, look=(1, 0.2), head=(0, 0, -25))
            cam_(cam, lerp((x1 + 0.35, y1 - 2.2, 0.85), (x1 + 0.32, y1 - 2.1, 0.85), x), (x1 + 0.45, y1 - 0.3, 0.38), 26, 3.5)
    elif shot in ('B_gar1', 'B_gar2', 'B_gar3'):
        if shot == 'B_gar1':
            apply_build(R, 'gar', min(1.0, p * 1.15), drop=0.7)
            for c in R['clothes']:
                c.hide_render = True
            cam_(cam, lerp((x2 - 0.9, y2 - 2.0, 1.2), (x2 - 0.82, y2 - 1.85, 1.18), x), (x2, y2, 0.75), 26, 4.0)
        else:
            show(h3); stand_at(h3, (x2, y2 - 0.20, 1.10), 0)
            h3.set(t, blink=G.blink_curve(t, 1.5), brow=0.9 if shot == 'B_gar2' else 0.3, brow_in=0.8, mouth=0.15, mouth_w=0.5, arms=(95, 95) if shot == 'B_gar2' else (-10, -10),
                   head=(0, 0, 6 * math.sin(t * 3)))
            for i, s in enumerate(R['stink']):
                s.hide_render = False
                ph = (t * 0.6 + i / 5.0) % 1.0
                s.location = (x2 - 0.16 + 0.08 * i + 0.03 * math.sin(t * 6 + i), y2 - 0.48, 1.15 + 0.45 * ph)
                s.rotation_euler = (0, math.radians(15 * math.sin(t * 5 + i)), 0); s.scale = (1, 1, 1 - ph)
            if shot == 'B_gar3':
                for i, fl in enumerate(R['fleas']):
                    fl.hide_render = False
                    c = R['clothes'][i % 3].location
                    ph = (t * 0.7 + i / 14.0) % 1.0
                    fl.location = (c.x + 0.4 * ph * math.cos(i * 2.1), c.y - 0.1 - 0.4 * ph, c.z + 0.1 + 0.5 * ph + 0.05 * math.sin(t * 20 + i))
                cam_(cam, lerp((x2 - 0.75, y2 - 1.15, 1.05), (x2 - 0.7, y2 - 1.05, 1.05), x), (x2 - 0.3, y2 - 0.07, 0.90), 28, 3.0)
            else:
                cam_(cam, lerp((x2 - 0.55, y2 - 1.85, 1.35), (x2 - 0.5, y2 - 1.75, 1.32), x), (x2, y2 - 0.1, 1.0), 26, 4.0)
    elif shot in ('B_king1', 'B_king2'):
        show(king); show(groom)
        stand_at(king, (x3, y3 - 0.02, 0.41), 0)
        stand_at(groom, (x3 + 0.42, y3 - 0.22, 0.07), -40)
        R['towel'].hide_render = False; R['basin'].hide_render = False
        R['towel'].location = (x3 + 0.83, y3 - 0.22, 0.27); R['towel'].rotation_euler = (0, 0, 0); R['basin'].location = (x3 + 0.76, y3 - 0.22, 0.44); G.set_visible(R['bstool'], True)
        if shot == 'B_king1':
            apply_build(R, 'king', min(1.0, p * 1.4), drop=0.6)
            q = max(0.0, p - 0.6) / 0.4
            king.root.location.z += 0.8 * (1 - smooth(q)); king.root.scale = (max(0.001, smooth(q)),) * 3
            king.set(t, blink=G.blink_curve(t, 1.4), brow=-0.2, mouth=0.3, mouth_w=1.2)
            groom.set(t, blink=G.blink_curve(t, 1.7), brow=0.6, mouth=0.15, look=(-1, 0), arms=(20, 20))
            cam_(cam, lerp((x3 + 1.05, y3 - 1.6, 0.95), (x3 + 0.98, y3 - 1.5, 0.93), x), (x3 + 0.15, y3, 0.5), 26, 4.0)
        else:
            king.root.scale = (1, 1, 1)
            king.set(t, blink=G.blink_curve(t, 2.2), brow=-0.3, mouth=0.35, mouth_w=1.3, head=(-8, 0, 5 * math.sin(t * 2)), arms=(-20, 25))
            groom.set(t, blink=G.blink_curve(t, 1.5), brow=0.9, brow_in=0.9, mouth=0.1, mouth_w=0.5, look=(-1, 0.3), arms=(25, 45), shake=0.3)
            cam_(cam, lerp((x3 + 0.9, y3 - 1.9, 0.95), (x3 + 0.85, y3 - 1.8, 0.95), x), (x3 + 0.2, y3 - 0.1, 0.62), 28, 3.5)
    elif shot in ('B_rom1', 'B_rom2', 'B_rom3'):
        if shot == 'B_rom1':
            apply_build(R, 'rom', min(1.0, p * 1.3), drop=0.6)
            cam_(cam, lerp((x4 - 0.3, y4 - 2.2, 1.25), (x4 - 0.25, y4 - 2.05, 1.22), x), (x4, y4, 0.35), 26, 4.0)
        elif shot == 'B_rom2':
            roman(faces=[dict(brow=0.1, mouth=0.3, mouth_w=1.2), dict(brow=0.8, brow_in=0.8, mouth=0.1),
                         dict(brow=0.0, mouth=0.35, mouth_w=1.3), dict(brow=0.9, mouth=0.5)])
            for i, h in enumerate((h0, h1, h3, hN)):
                h.set(t, blink=G.blink_curve(t, 1.6 + 0.3 * i, i), look=(0.8 * math.sin(t * 1.5 + i), 0), arms=(-10, -10),
                      brow=[0.1, 0.8, 0.0, 0.9][i], mouth=[0.3, 0.1, 0.35, 0.5][i])
            cam_(cam, lerp((x4 - 0.1, y4 - 2.9, 1.05), (x4 - 0.05, y4 - 2.75, 1.06), x), (x4, y4 + 0.05, 0.62), 26, 4.0)
        else:
            roman()
            G.set_visible(R['sponge'], True)
            u = smooth(p); idx = min(3, int(u * 3.99))
            R['sponge'].location = (x4 - 0.60 + u * 1.2 + 0.05, y4 - 0.42, 0.50 + 0.06 * math.sin(u * math.pi * 6))
            R['sponge'].rotation_euler = (math.radians(32), math.radians(12), 0)
            for i, h in enumerate((h0, h1, h3, hN)):
                near = abs((x4 - 0.60 + i * 0.40) - R['sponge'].location.x) < 0.25
                h.set(t, blink=0.0 if near else G.blink_curve(t, 1.6, i), brow=1.2 if near else 0.6, brow_in=-0.3 if near else 0.6,
                      mouth=0.8 if near else 0.2, mouth_w=0.8, look=(0.6, 0.4), arms=(80, 80) if near else (-10, -10))
            cam_(cam, lerp((x4 + 0.2, y4 - 2.5, 0.95), (x4 + 0.15, y4 - 2.4, 0.96), x), (x4 + 0.05, y4 - 0.05, 0.58), 26, 3.5)
    elif shot in ('B_gy1', 'B_gy2'):
        hide_builds()
        gy.set(t, lidL=0.15 + 0.85 * bL, lidR=0.2 + 0.8 * bR, tilt=0.1 if shot == 'B_gy1' else 0.5, look=(0, 0.8), smile=1.8, open_=talk,
               head=(14, 0, 5 * math.sin(t * 1.5)), lean=10, armL=ST.ARML, armR=(-100, -35, 0), glow=0.0 if shot == 'B_gy1' else 0.6)
        cam_(cam, lerp((TX + 0.6, -2.6, 3.0), (TX + 0.55, -2.4, 3.05), x), (TX + 0.2, 4.6, 4.5), 22, 11.0)
    elif shot in ('B_end', 'B_wide'):
        if shot == 'B_end':
            G.set_visible(R['gsponge'], True)
            u = smooth(min(1, p * 1.2))
            R['gsponge'].location = (TX - 0.18, 0.0, 3.4 - 1.85 * u)
            R['gsponge'].rotation_euler = (math.radians(-8), math.radians(10), 0)
            gy.set(t, lidL=0.1, lidR=0.15, look=(0, 1.0), smile=2.2, open_=0.15, head=(18, 0, 0), lean=12, armL=ST.ARML, armR=(-100, -20, 0), glow=0.8)
            huddle = [(-0.50, 0.05), (-0.18, 0.13), (0.12, 0.04), (-0.34, -0.26)]
            for i, h in enumerate((h0, h1, h3, hN)):
                show(h)
                v = smooth(min(1, max(0, (p - 0.25) * 2.0)))
                stand_at(h, (TX + huddle[i][0], huddle[i][1], 0.06), [160, 200, 170, 190][i])
                h.root.location.z += 0.03 * abs(math.sin(t * 14 + i))
                h.set(t, blink=0.0, brow=1.3, brow_in=-0.4, mouth=0.9 * v + 0.2, mouth_w=0.8, look=(0, -1), head=(-25 * v, 0, 0), arms=(100 * v, 100 * v), shake=0.7)
            for grp in ('gar', 'king', 'rom'):
                apply_build(R, grp, 1.0)
            cam_(cam, lerp((TX + 0.7, -4.6, 1.6), (TX + 0.6, -4.3, 1.7), x), lerp((TX, 1.0, 1.8), (TX, 1.0, 2.2), x), 22, 11.0)
        else:
            show(king); stand_at(king, (x3, y3 - 0.02, 0.41), 0); king.set(t, blink=G.blink_curve(t, 2), mouth=0.3, mouth_w=1.2)
            show(groom); stand_at(groom, (x3 + 0.42, y3 - 0.22, 0.07), -40); groom.set(t, blink=G.blink_curve(t, 1.5), brow=0.8, mouth=0.1)
            roman()
            cam_(cam, lerp(*WIDE, x), lerp((TX, 1.5, 2.35), (TX, 1.5, 2.45), x), 22, 11.0)
    return {}
