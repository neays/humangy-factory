# HUMANGY test 8 s: "Your human won't sleep? Put four in one bed."
# Scene is built ONCE; update(f) poses everything for frame f (30 fps). Returns overlay anchors.
import math, bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
import gylib as G

FPS = 30
N_FRAMES = 240
CUTS = [0, 77, 158, 240]          # S1 0-2.57s, S2 2.57-5.27s, S3 5.27-8.0s

# words (start time s) – every voice word is on screen
WORDS = [("Your", 0.00), ("human", 0.22), ("won't", 0.50), ("sleep?", 0.78), ("Put", 1.45), ("four", 1.70),
         ("in", 1.98), ("one", 2.12), ("bed.", 2.34), ("Strangers", 2.95), ("keep", 3.42), ("them", 3.62),
         ("warm.", 3.84), ("Humans", 4.42), ("love", 4.78), ("company.", 5.02), ("Goodnight,", 5.85),
         ("tiny", 6.40), ("friends.", 6.66)]
WORD_END = 7.5

# graphics events (time s)
EVENTS = [
    dict(kind='emoji', sym='?', t0=0.85, t1=2.5, anchor='h0_head', dy=-0.30),
    dict(kind='emoji', sym='?', t0=1.05, t1=2.5, anchor='h3_head', dy=-0.30),
    dict(kind='label', small='the', big='shared bed', color=(66, 133, 244), t0=2.72, t1=5.25),
    dict(kind='card', top='STRANGERS', num='4', unit='per bed', pill='SO COZY', t0=3.30, t1=5.25),
    dict(kind='emoji', sym='drop', t0=3.55, t1=5.25, anchor='hN_head', dy=-0.28),
    dict(kind='emoji', sym='!', t0=6.55, t1=8.0, anchor='gy_head', dy=-0.30),
]
SFX = [('pop', 0.85), ('pop', 1.05), ('boing', 1.50), ('squish', 1.75), ('whoosh', 2.50), ('pop', 2.72), ('pop', 3.30),
       ('drip', 3.55), ('whoosh', 5.20), ('sparkle', 6.50), ('pop', 6.55)]


def smooth(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def lerp(a, b, x):
    return tuple(ai + (bi - ai) * x for ai, bi in zip(a, b))


def build():
    G.reset_scene()
    G.world((0.92, 0.88, 0.95), 0.30)
    G.sun((52, 0, -38), 4.2, 10)
    T = G.mat_toon
    # ---------- Gy's giant room (background) ----------
    G.box('gy_table', (40, 30, 0.6), (0, 8, -0.32), mat=T('table', (0.98, 0.84, 0.74), pattern='planks', col2=(0.88, 0.70, 0.60), scale=0.9), outline=0)
    G.box('gy_wall', (90, 0.5, 90), (0, 26, 40), mat=T('gywall', (0.80, 0.74, 0.93), pattern='stripes', col2=(0.86, 0.81, 0.96), scale=0.6), outline=0)
    G.box('gy_ceiling', (90, 60, 0.5), (0, 0, 42), mat=T('gyceil', (0.88, 0.82, 0.97)), outline=0)
    G.cyl('gy_mug', 2.2, 4.5, (-7.5, 9, 2.0), mat=T('mug', (0.99, 0.80, 0.30)), outline=0.06)
    G.box('gy_book1', (5, 3.4, 1.0), (7.5, 8, 0.5), mat=T('book1', (0.35, 0.65, 0.95)), outline=0.05, bevel=0.1)
    G.box('gy_book2', (4.4, 3.0, 0.9), (7.3, 8.2, 1.4), mat=T('book2', (0.98, 0.45, 0.42)), outline=0.05, bevel=0.1)
    G.sphere('gy_lamp', 2.6, (10, 16, 9), mat=G.mat_emit('lampglow', (1.0, 0.95, 0.80), 1.2), outline=0)
    # ---------- dollhouse inn room ----------
    G.box('floor', (3.4, 2.8, 0.12), (0, 0, -0.06), mat=T('floor', (0.96, 0.78, 0.62), pattern='planks', col2=(0.82, 0.60, 0.46), scale=3.2), outline=0.02, bevel=0.01)
    G.box('wall_back', (3.4, 0.12, 2.0), (0, 1.40, 1.0), mat=T('wallb', (0.74, 0.90, 0.84), pattern='stripes', col2=(0.84, 0.95, 0.91), scale=5), outline=0.02, bevel=0.01)
    G.box('wall_left', (0.12, 2.8, 2.0), (-1.70, 0, 1.0), mat=T('walll', (0.99, 0.90, 0.78), pattern='stripes', col2=(0.99, 0.95, 0.86), scale=5), outline=0.02, bevel=0.01)
    G.box('trim_b', (3.42, 0.16, 0.10), (0, 1.36, 0.05), mat=T('trim', (0.98, 0.97, 0.94)), outline=0.01)
    G.box('trim_t', (3.44, 0.18, 0.08), (0, 1.40, 2.02), mat=T('trim', (0.98, 0.97, 0.94)), outline=0.012)
    # window with night sky (inn at night)
    G.box('win_frame', (0.70, 0.06, 0.62), (-1.0, 1.33, 1.28), mat=T('trim', (0.98, 0.97, 0.94)), outline=0.012)
    G.box('win_glass', (0.58, 0.07, 0.50), (-1.0, 1.32, 1.28), mat=G.mat_emit('night', (0.25, 0.30, 0.62)), outline=0)
    G.sphere('win_moon', 0.07, (-0.86, 1.28, 1.40), mat=G.mat_emit('moon', (1.0, 0.96, 0.7), 1.3), outline=0)
    G.box('win_bar', (0.03, 0.08, 0.50), (-1.0, 1.31, 1.28), mat=T('trim', (0.98, 0.97, 0.94)), outline=0.006)
    for sx in (-1.42, -0.58):
        G.box('curtain%.1f' % sx, (0.16, 0.05, 0.75), (sx, 1.28, 1.25), mat=T('curt', (0.98, 0.55, 0.60), pattern='stripes', col2=(0.99, 0.70, 0.72), scale=30), outline=0.01, bevel=0.03)
    # picture frame
    G.box('pic', (0.40, 0.04, 0.30), (0.95, 1.33, 1.45), mat=T('picf', (0.62, 0.40, 0.24)), outline=0.01)
    G.box('pic_in', (0.32, 0.05, 0.22), (0.95, 1.32, 1.45), mat=T('picin', (0.62, 0.85, 0.65)), outline=0)
    # bed (fits 4 tiny humans)
    wood = T('wood', (0.78, 0.52, 0.32), shade=0.68)
    G.box('bed_head', (1.62, 0.10, 0.95), (0, 1.22, 0.48), mat=wood, outline=0.015, bevel=0.03)
    G.box('bed_foot', (1.62, 0.10, 0.50), (0, -0.30, 0.25), mat=wood, outline=0.015, bevel=0.03)
    for sx in (-0.80, 0.80):
        for sy in (1.22, -0.30):
            G.cyl('bed_post%.1f%.1f' % (sx, sy), 0.05, 1.05 if sy > 0 else 0.62, (sx, sy, (1.05 if sy > 0 else 0.62) / 2), mat=wood, outline=0.012)
            G.sphere('bed_knob%.1f%.1f' % (sx, sy), 0.065, (sx, sy, 1.08 if sy > 0 else 0.65), mat=wood, outline=0.012)
    G.box('mattress', (1.55, 1.48, 0.22), (0, 0.46, 0.32), mat=T('matt', (0.97, 0.96, 0.93)), outline=0.014, bevel=0.06)
    G.box('quilt', (1.62, 1.12, 0.30), (0, 0.20, 0.52), mat=T('quilt', (0.98, 0.62, 0.42), pattern='checker', col2=(0.99, 0.86, 0.55), scale=4.5), outline=0.014, bevel=0.05, segs=4)
    for i, sx in enumerate((-0.57, -0.19, 0.19, 0.57)):
        G.sphere('pillow%d' % i, 0.17, (sx, 1.04, 0.62), scale=(1.0, 0.45, 0.6), mat=T('pillow', (0.99, 0.99, 0.97)), outline=0.012)
    # chamber pot under bed (historic inn detail)
    G.cyl('pot', 0.12, 0.13, (0.55, -0.55, 0.065), mat=T('pot', (0.96, 0.96, 0.98)), outline=0.01, r2=0.10)
    G.cyl('pot_rim', 0.13, 0.02, (0.55, -0.55, 0.13), mat=T('pot', (0.96, 0.96, 0.98)), outline=0.008)
    # nightstand + candle (warm glow)
    G.box('stand', (0.36, 0.32, 0.42), (1.18, 0.95, 0.21), mat=wood, outline=0.014, bevel=0.02)
    G.cyl('candle', 0.04, 0.16, (1.15, 0.92, 0.50), mat=T('candle', (0.99, 0.96, 0.86)), outline=0.008)
    G.cyl('holder', 0.08, 0.02, (1.15, 0.92, 0.43), mat=T('brass', (0.95, 0.75, 0.30)), outline=0.008)
    G.sphere('flame', 0.03, (1.15, 0.92, 0.62), scale=(0.8, 0.8, 1.5), mat=G.mat_emit('flame', (1.0, 0.75, 0.25), 2.0), outline=0)
    G.sphere('flame_glow', 0.11, (1.15, 0.92, 0.62), mat=G.mat_emit('flameglow', (1.0, 0.85, 0.45), 0.35), outline=0)
    # stool with folded clothes, rug, wardrobe
    G.cyl('stool', 0.16, 0.06, (-1.15, -0.55, 0.32), mat=wood, outline=0.01)
    for a in range(3):
        ang = a * 2.1
        G.cyl('stleg%d' % a, 0.025, 0.32, (-1.15 + 0.1 * math.cos(ang), -0.55 + 0.1 * math.sin(ang), 0.15), mat=wood, outline=0.008)
    G.box('clothes', (0.22, 0.18, 0.08), (-1.15, -0.55, 0.39), mat=T('clothes', (0.45, 0.62, 0.90)), outline=0.008, bevel=0.03)
    G.cyl('rug', 0.55, 0.012, (0.1, -0.75, 0.006), scale=(1.4, 0.7, 1), mat=T('rug', (0.62, 0.78, 0.98), pattern='stripes', col2=(0.80, 0.88, 1.0), scale=12), outline=0.01)
    G.box('wardrobe', (0.40, 0.70, 1.30), (-1.45, 0.75, 0.65), mat=T('wardrobe', (0.70, 0.50, 0.36)), outline=0.015, bevel=0.03)
    G.box('ward_door', (0.02, 0.30, 1.0), (-1.24, 0.92, 0.70), mat=T('ward2', (0.80, 0.60, 0.44)), outline=0.008)
    G.box('ward_door2', (0.02, 0.30, 1.0), (-1.24, 0.58, 0.70), mat=T('ward2', (0.80, 0.60, 0.44)), outline=0.008)
    # ---------- humans (HUMANGY design) ----------
    hs = [
        G.Human('h0', shirt=(0.62, 0.80, 0.98), hair=(0.20, 0.12, 0.06), cap=(0.62, 0.80, 0.98)),
        G.Human('h1', shirt=(0.98, 0.80, 0.50), hair=(0.82, 0.55, 0.22), mustache=True, skin=(0.96, 0.74, 0.58)),
        G.Human('h3', shirt=(0.80, 0.68, 0.96), hair=(0.12, 0.08, 0.06), skin=(0.74, 0.52, 0.38), cap=(0.98, 0.70, 0.75)),
        G.Human('hN', shirt=(0.70, 0.92, 0.72), hair=(0.40, 0.24, 0.12), cap=(0.98, 0.95, 0.60)),   # the new one
    ]
    # ---------- Gy, giant, behind the dollhouse ----------
    gy = G.Gy(9.0, (0.6, 9.5, -3.4))
    # giant hand that drops the human (separate rig so it can enter from above)
    hand = G.empty('bighand', (0.15, 0.45, 2.6))
    pk = G.mat_toon('gy_skin', G.C['gy_pink'], rim=0.16)
    G.sphere('bh_palm', 0.38, (0, 0.10, 0.45), scale=(1.0, 0.8, 0.9), mat=pk, parent=hand, outline=0.02)
    G.cyl('bh_arm', 0.30, 3.0, (0, 0.30, 2.0), mat=pk, parent=hand, outline=0.02)
    G.cyl('bh_sleeve', 0.42, 0.6, (0, 0.30, 1.0), mat=G.mat_toon('c_teal', G.C['teal'], rim=0.1), parent=hand, outline=0.02)
    for i, (fx, fz, rot) in enumerate(((-0.12, 0.08, 20), (0.12, 0.08, -20))):
        G.cyl('bh_f%d' % i, 0.085, 0.42, (fx, 0.0, fz), rot=(0, math.radians(rot), 0), mat=pk, parent=hand, outline=0.015)
        G.sphere('bh_ft%d' % i, 0.09, (fx * 0.55, 0.0, -0.12), mat=pk, parent=hand, outline=0.015)
    cam = G.camera(30)
    G.setup_render(720, 1280, 1)
    return dict(hs=hs, gy=gy, hand=hand, cam=cam)


XS_FINAL = [-0.57, -0.19, 0.19, 0.57]   # order in bed: h0, h1, hN, h3


def pose_lying(h, x, lift=0.0, roll=0.0):
    h.root.location = (x, 0.36, 0.42 + lift)
    h.root.rotation_euler = (math.radians(-55 + roll), 0, 0)


def update(R, f):
    t = f / FPS
    hs, gy, hand, cam = R['hs'], R['gy'], R['hand'], R['cam']
    h0, h1, h3, hN = hs
    sq = smooth((t - 1.62) / 0.35)                      # squish after landing
    xs0 = [-0.50, -0.05, None, 0.48]
    x_h0 = xs0[0] + (XS_FINAL[0] - xs0[0]) * sq
    x_h1 = xs0[1] + (XS_FINAL[1] - xs0[1]) * sq
    x_h3 = xs0[3] + (XS_FINAL[3] - xs0[3]) * sq
    pose_lying(h0, x_h0); pose_lying(h1, x_h1); pose_lying(h3, x_h3)
    # --- dropped human
    drop = smooth(t / 1.45)
    if t < 1.5:
        hz = 1.25 - 0.75 * drop
        hand.location = (0.16, 0.42, hz + 1.02)
        hN.root.rotation_euler = (math.radians(-12 + 10 * math.sin(t * 9)), math.radians(8 * math.sin(t * 7)), 0)
        hN.root.location = (0.16 + 0.03 * math.sin(t * 6), 0.42, hz)
        hN.set(t, brow_in=1.0, brow=0.6, mouth=0.7 + 0.2 * math.sin(t * 20), arms=(140 + 25 * math.sin(t * 14), 140 + 25 * math.sin(t * 14 + 2)), shake=0.4)
    else:
        u = t - 1.5
        hand.location = (0.16, 0.42 + 0.3 * u, 1.50 + 3.0 * smooth(u / 0.7))
        for c in [hand] + list(hand.children):
            c.hide_render = u > 0.8
        bounce = abs(math.sin(min(u, 0.6) / 0.6 * math.pi * 2)) * 0.10 * max(0, 1 - u / 0.6)
        pose_lying(hN, 0.16 + (XS_FINAL[2] - 0.16) * sq, lift=bounce + 0.04)
        hN.set(t, brow_in=1.0, brow=0.2, mouth=0.55 + 0.15 * math.sin(t * 6), look=(0.0, 0.6) if t < 5.3 else (0.0, 1.0),
               arms=(15, 15), blink=G.blink_curve(t, 2.3, 0.4))
    # --- reactions of the 3 strangers
    shock = smooth((t - 0.5) / 0.25)
    h0.set(t, blink=G.blink_curve(t, 2.7, 0.2) if t > 1.2 else 0, brow=0.9 * shock - 1.0 * smooth((t - 2.8) / 0.3), mouth=0.6 * shock * (1 - smooth((t - 2.8) / 0.4)) + 0.1,
           look=(0.6, 0.8) if t < 1.6 else (0.8, 0.2), head=(0, 0, 10 * sq))
    h1.set(t, blink=G.blink_curve(t, 3.3, 1.0), brow=0.8 * shock, mouth=0.75 * shock, look=(0.3, 1.0) if t < 1.6 else (1.0, 0.0), head=(0, 0, 15 * sq))
    h3.set(t, blink=G.blink_curve(t, 2.9, 1.6), brow=0.5 * shock - 1.2 * smooth((t - 3.0) / 0.3), brow_in=0, mouth=0.5 * shock + 0.05,
           look=(-0.8, 0.8) if t < 1.6 else (-1.0, 0.0), head=(0, 0, -12 * sq))
    # --- Gy giant
    gl = smooth((t - 6.5) / 0.15) * (1 - smooth((t - 7.6) / 0.3))
    lidL = 0.32 + 0.68 * G.blink_curve(t, 2.6, 0.9, 0.18)
    lidR = 0.36 + 0.64 * G.blink_curve(t, 2.6, 0.75, 0.18)
    tender = smooth((t - 5.6) / 0.6)
    gy.set(t, lidL=lidL, lidR=lidR, tilt=0.35 * tender, look=(0.0, 0.9), smile=1.8, open_=0.35 * tender * (0.6 + 0.4 * math.sin(t * 9)) if 5.8 < t < 7.3 else 0.0,
           head=(6, 0, 8 * tender), lean=6, armL=(0, 0, 10), armR=(0, 0, -12), glow=gl, bob=1)
    # --- camera per shot
    if f < CUTS[1]:          # S1 high angle, pulling back/up, slight orbit
        x = smooth(t / 2.57)
        eye = lerp((1.25, -1.45, 2.05), (1.85, -2.55, 2.85), x)
        tgt = lerp((0.12, 0.45, 1.05), (0.0, 0.45, 0.70), x)
        G.look_at(cam, eye, tgt, roll=-2 + 2 * x); cam.data.lens = 26; G.dof(cam, (Vector(eye) - Vector(tgt)).length, 4.0)
    elif f < CUTS[2]:        # S2 low at foot of bed, push in on squished faces
        x = smooth((t - 2.57) / 2.7)
        eye = lerp((0.05, -0.62, 1.78), (0.07, -0.36, 1.66), x)
        tgt = (0.02, 0.78, 0.70)
        G.look_at(cam, eye, tgt, roll=1.5 * x); cam.data.lens = 24; G.dof(cam, (Vector(eye) - Vector(tgt)).length, 3.5)
    else:                    # S3 low angle up at giant Gy over the wall, push in
        x = smooth((t - 5.27) / 2.73)
        eye = lerp((0.30, -0.70, 0.95), (0.33, -0.35, 1.00), x)
        tgt = lerp((0.6, 8.5, 8.4), (0.6, 8.5, 8.9), x)
        G.look_at(cam, eye, tgt, roll=-3 + 2 * x); cam.data.lens = 19; G.dof(cam, 11.5, 8.0)
    # flicker candle
    fl = bpy.data.objects['flame']; fl.scale = (0.8, 0.8, 1.5 + 0.2 * math.sin(t * 17) + 0.1 * math.sin(t * 29))
    # anchors (normalized screen coords, origin top-left) for overlays
    S = G.S; out = {}
    for key, obj in (('h0_head', h0.head), ('h3_head', h3.head), ('hN_head', hN.head), ('gy_head', gy.head)):
        p = world_to_camera_view(S, cam, obj.matrix_world.translation)
        out[key] = (p.x, 1 - p.y, p.z)
    return out
