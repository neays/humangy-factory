# HUMANGY EP01 – "Your human won't sleep?" (Rai voice x1.12, 23 s, 690 frames @30)
import math, json, os, bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
import gylib as G
import shots_test8 as BASE

FPS = 30
N_FRAMES = 690
HERE = os.path.dirname(os.path.abspath(__file__))
_W = json.load(open(os.path.join(HERE, '..', 'voz', 'words_fast.json')))


def _clean(w):
    return w.replace('"', '').replace('...', '')


WORDS_T = [(_clean(w), s, e) for w, s, e in _W]
WORDS = [(w, s) for w, s, e in WORDS_T]
WORD_END = 23.0

# shot table (start seconds) – cuts land on line starts
SHOTS = [(0.00, 'A_drop'), (1.62, 'B_gy'), (3.62, 'C_franklin'), (5.62, 'D_adams'), (6.98, 'E_close'), (8.40, 'F_open'),
         (9.58, 'G_lecture'), (12.0, 'H_midnight'), (13.93, 'I_complain'), (16.78, 'J_six'), (18.30, 'K_asleep'),
         (20.70, 'L_gy'), (22.0, 'M_loop')]
CUTS = [int(round(s * FPS)) for s, _ in SHOTS] + [N_FRAMES]

EVENTS = [
    dict(kind='emoji', sym='?', t0=0.55, t1=1.62, anchor='h0_head', dy=-0.30),
    dict(kind='emoji', sym='?', t0=0.75, t1=1.62, anchor='h3_head', dy=-0.30),
    dict(kind='label', small='1776', big='Ben Franklin', color=(66, 133, 244), t0=3.90, t1=5.62),
    dict(kind='label', small='and', big='John Adams', color=(240, 120, 40), t0=6.0, t1=6.98),
    dict(kind='emoji', sym='!', t0=5.75, t1=6.98, anchor='ad_head', dy=-0.30),
    dict(kind='label', small='the', big='theory of colds', color=(40, 170, 120), t0=9.75, t1=12.0),
    dict(kind='emoji', sym='zzz', t0=11.1, t1=12.0, anchor='ad_head', dy=-0.30),
    dict(kind='emoji', sym='zzz', t0=11.4, t1=12.0, anchor='fr_head', dy=-0.30),
    dict(kind='badge', text='MIDNIGHT', t0=12.1, t1=13.93),
    dict(kind='emoji', sym='!', t0=12.9, t1=13.93, anchor='st_head', dy=-0.30),
    dict(kind='stamp', text='OBNOXIOUS', t0=15.5, t1=16.78),
    dict(kind='emoji', sym='drop', t0=14.2, t1=16.78, anchor='hN_head', dy=-0.28),
    dict(kind='card', top='UP TO', num='6', unit='per bed', pill='RURAL INNS', t0=17.0, t1=18.30),
    dict(kind='emoji', sym='zzz', t0=18.6, t1=20.70, anchor='hN_head', dy=-0.30),
    dict(kind='emoji', sym='?', t0=22.2, t1=23.0, anchor='h3_head', dy=-0.30),
]
SFX = [('pop', 0.55), ('pop', 0.75), ('boing', 1.30), ('whoosh', 1.55), ('whoosh', 3.55), ('pop', 3.90), ('boing', 5.70), ('pop', 5.75),
       ('whoosh', 6.92), ('thunk', 7.75), ('whoosh', 8.34), ('thunk', 9.05), ('whoosh', 9.52), ('pop', 9.75), ('snore', 11.1),
       ('whoosh', 11.94), ('creak', 12.15), ('pop', 12.1), ('pop', 12.9), ('whoosh', 13.87), ('drip', 14.2), ('stamp', 15.5),
       ('whoosh', 16.72), ('pop', 17.0), ('whoosh', 18.24), ('snore', 18.6), ('whoosh', 20.64), ('sparkle', 20.8), ('whoosh', 21.94),
       ('boing', 22.55)]

smooth, lerp = BASE.smooth, BASE.lerp


def talk(t):
    """mouth openness from voice word timings (lip flap)."""
    for w, s, e in WORDS_T:
        if s <= t <= e:
            return 0.35 + 0.35 * abs(math.sin((t - s) * 22))
    return 0.0


def night(f):
    t = f / FPS
    return 1.0 if 12.0 <= t < 13.93 else 0.0


def build():
    R = BASE.build()
    T = G.mat_toon
    H = G.Human
    R['fr'] = H('fr', shirt=(0.95, 0.93, 0.86), hair=(0.62, 0.60, 0.58), skin=(0.98, 0.80, 0.68), bald=True, glasses=True, stripes=False)
    R['ad'] = H('ad', shirt=(0.88, 0.90, 0.98), hair=(0.96, 0.96, 0.95), skin=(0.98, 0.78, 0.66), wig=True, stripes=False)
    R['st'] = H('st', shirt=(0.70, 0.55, 0.40), hair=(0.15, 0.10, 0.08), mustache=True, cap=(0.45, 0.35, 0.60), stripes=False)
    R['e1'] = H('e1', shirt=(0.98, 0.70, 0.70), hair=(0.55, 0.30, 0.15), cap=(0.70, 0.90, 0.70))
    R['e2'] = H('e2', shirt=(0.70, 0.85, 0.98), hair=(0.95, 0.85, 0.45), skin=(0.85, 0.62, 0.48))
    # candle in stranger's hand
    hnd = R['st'].arms[1]
    G.cyl('st_candle', 0.025, 0.10, (0, -0.05, -0.30), mat=T('candle', (0.99, 0.96, 0.86)), parent=hnd, outline=0.006)
    G.sphere('st_flame', 0.02, (0, -0.05, -0.37), scale=(0.8, 0.8, 1.6), mat=G.mat_emit('flame', (1.0, 0.75, 0.25), 2.0), parent=hnd, outline=0)
    # lump under quilt (hidden Adams)
    R['lump'] = G.sphere('lump', 0.22, (0.30, 0.55, 0.62), scale=(1.0, 1.6, 0.55), mat=T('quilt', (0.98, 0.62, 0.42), pattern='checker', col2=(0.99, 0.86, 0.55), scale=4.5), outline=0.012)
    # window sash (slides)
    R['sash'] = G.empty('sash', (-1.0, 1.29, 1.28))
    G.box('sash_glass', (0.54, 0.03, 0.46), (0, 0, 0), mat=T('glass', (0.72, 0.86, 0.98), shade=0.9), parent=R['sash'], outline=0.008, bevel=0.005)
    G.box('sash_bar', (0.54, 0.04, 0.03), (0, -0.005, 0), mat=T('trim', (0.98, 0.97, 0.94)), parent=R['sash'], outline=0.005, bevel=0.004)
    # door on left wall
    G.box('doorway', (0.04, 0.60, 1.15), (-1.64, -0.60, 0.575), mat=G.mat_emit('doorhole', (0.10, 0.08, 0.16)), outline=0)
    R['door'] = G.empty('door_hinge', (-1.62, -0.90, 0.0))
    G.box('door_panel', (0.05, 0.60, 1.12), (0.0, 0.30, 0.56), mat=T('door', (0.66, 0.44, 0.28)), parent=R['door'], outline=0.012, bevel=0.01)
    G.sphere('door_knob', 0.03, (0.05, 0.52, 0.55), mat=T('brass', (0.95, 0.75, 0.30)), parent=R['door'], outline=0.005)
    G.box('door_trim', (0.06, 0.70, 0.06), (-1.62, -0.60, 1.18), mat=T('trim', (0.98, 0.97, 0.94)), outline=0.008)
    return R


def shot_of(f):
    for i in range(len(SHOTS) - 1, -1, -1):
        if f >= CUTS[i]:
            return i, SHOTS[i][1], SHOTS[i][0]
    return 0, SHOTS[0][1], 0.0


def _cam(cam, eye, tgt, lens, fstop=4.0, roll=0.0, focus=None):
    G.look_at(cam, eye, tgt, roll=roll); cam.data.lens = lens
    G.dof(cam, focus or (Vector(eye) - Vector(tgt)).length, fstop)


def update(R, f):
    t = f / FPS
    idx, name, s0 = shot_of(f)
    u = t - s0
    dur = (CUTS[idx + 1] - CUTS[idx]) / FPS
    x = smooth(u / dur)
    hs, gy, hand, cam = R['hs'], R['gy'], R['hand'], R['cam']
    h0, h1, h3, hN = hs
    fr, ad, st, e1, e2 = R['fr'], R['ad'], R['st'], R['e1'], R['e2']
    four = name in ('A_drop', 'B_gy', 'I_complain', 'J_six', 'K_asleep', 'L_gy', 'M_loop')
    duo = name in ('C_franklin', 'D_adams', 'G_lecture', 'H_midnight')
    for h in hs:
        G.set_visible(h.root, four)
    G.set_visible(fr.root, duo or name == 'F_open')
    G.set_visible(ad.root, duo or name == 'E_close')
    G.set_visible(st.root, name == 'H_midnight')
    G.set_visible(e1.root, name == 'M_loop'); G.set_visible(e2.root, name == 'M_loop')
    G.set_visible(hand, name in ('A_drop', 'M_loop'))
    R['lump'].hide_render = name != 'C_franklin'
    XS = BASE.XS_FINAL
    lie = BASE.pose_lying

    # ---------- defaults: sash closed? (open after F) ----------
    sash_open = 1.0 if t >= 9.0 else (0.0 if t >= 7.6 else 1.0)
    if name == 'E_close':
        sash_open = 1 - smooth((u - 0.45) / 0.35)
    if name == 'F_open':
        sash_open = smooth((u - 0.35) / 0.3)
    R['sash'].location.z = 1.28 + 0.40 * sash_open
    R['door'].rotation_euler = (0, 0, 0)
    gy.set(t, lid=0.4, smile=1.2, head=(6, 0, 0), lean=6, armR=(0, 0, -12))

    if name == 'A_drop':
        BASE.update(R, int((t * 1.15) * FPS))          # reuse test choreography, slightly faster (lands ~1.3 s)
        BASE.update.__globals__  # noqa
        x0 = smooth(u / dur)
        _cam(cam, lerp((1.25, -1.45, 2.05), (1.6, -2.1, 2.5), x0), lerp((0.12, 0.45, 1.05), (0.05, 0.45, 0.80), x0), 26, 4.0, -2 + 2 * x0)
    elif name in ('B_gy', 'L_gy'):
        for h, xx in zip((h0, h1, hN, h3), XS):
            lie(h, xx)
        for i, h in enumerate((h0, h1, hN, h3)):
            h.set(t, blink=G.blink_curve(t, 2.5 + i * 0.3, i), brow=-0.6 if name == 'L_gy' else 0.3, brow_in=1.0 if h is hN else 0, mouth=0.2, look=(0, 1.0))
        smug = name == 'L_gy'
        gy.set(t, lidL=0.32 + 0.68 * G.blink_curve(t, 2.2, 0.3), lidR=0.4 + 0.6 * G.blink_curve(t, 2.2, 0.15),
               tilt=0.5 if smug else 0.1, look=(0.0, 0.9), smile=1.8, open_=talk(t), head=(6, 0, 10 if smug else -6), lean=6,
               armL=(0, 0, 10), armR=(-75, 0, -20) if not smug else (0, 0, -12), glow=0)
        _cam(cam, lerp((0.30, -0.70, 0.95), (0.34, -0.40, 1.0), x), lerp((0.6, 8.5, 8.4), (0.6, 8.5, 8.8), x), 19, 8.0, -3 + 2 * x, focus=11.5)
    elif name in ('C_franklin', 'D_adams'):
        lie(fr, -0.30, roll=30)
        talking = 0.0
        fr.set(t, blink=G.blink_curve(t, 2.4, 0.3), brow=0.3, mouth=0.15 + 0.1 * math.sin(t * 3), look=(0.4, 0.3), arms=(20, 20))
        if name == 'C_franklin':
            G.set_visible(ad.root, False)
            _cam(cam, lerp((0.15, -0.95, 1.50), (0.08, -0.70, 1.42), x), (-0.10, 0.60, 0.95), 30, 4.0)
        else:
            pop = smooth(u / 0.22)
            lie(ad, 0.30, lift=0.10 * pop, roll=40 * pop)
            ad.set(t, brow=1.0, mouth=0.7, look=(-0.8, 0.2), arms=(60 * pop, 60 * pop), blink=0)
            fr.set(t, brow=0.8, mouth=0.4, look=(0.9, 0.0), arms=(20, 20))
            _cam(cam, lerp((0.05, -1.05, 1.55), (0.07, -0.85, 1.50), smooth(u / 0.5)), (0.05, 0.60, 1.05), 30, 4.0)
    elif name == 'E_close':
        ad.root.location = (-0.78, 0.98, 0.0); ad.root.rotation_euler = (0, 0, math.radians(200))
        up = 150 - 40 * smooth((u - 0.4) / 0.4)
        ad.set(t, brow=-0.7, mouth=0.15, arms=(up, up), blink=G.blink_curve(t, 2.0, 0.2))
        _cam(cam, lerp((0.30, -0.05, 1.30), (0.20, 0.10, 1.28), x), (-0.90, 1.15, 1.10), 28, 4.0, 2)
    elif name == 'F_open':
        fr.root.location = (-1.18, 0.98, 0.0); fr.root.rotation_euler = (0, 0, math.radians(165))
        up = 110 + 40 * smooth((u - 0.2) / 0.3)
        fr.set(t, brow=0.6, mouth=0.5, arms=(up, up), blink=0)
        _cam(cam, lerp((0.10, 0.05, 1.25), (0.0, 0.20, 1.22), x), (-1.10, 1.15, 1.10), 28, 4.0, -2)
    elif name == 'G_lecture':
        lie(fr, -0.30, roll=30); lie(ad, 0.30, roll=10)
        sleepy = smooth((t - 10.6) / 0.8)
        both = smooth((t - 11.2) / 0.5)
        fr.set(t, blink=both, brow=0.5 * (1 - both), mouth=(0.25 + 0.35 * abs(math.sin(t * 11))) * (1 - both), look=(0.6, 0.0),
               arms=(20, 70 + 30 * math.sin(t * 6) * (1 - both)), head=(0, 0, 12 * (1 - both)))
        ad.set(t, blink=min(1, 0.35 + 0.65 * sleepy), brow=-0.3, mouth=0.1, look=(-0.4, 0.0), arms=(10, 10), head=(0, 0, -10 * sleepy))
        _cam(cam, lerp((0.05, -0.85, 1.62), (0.05, -0.62, 1.55), x), (0.0, 0.70, 0.92), 28, 4.0)
    elif name == 'H_midnight':
        lie(fr, -0.30, roll=10); lie(ad, 0.30, roll=10)
        fr.set(t, blink=1 - 0.9 * smooth((u - 1.0) / 0.2), brow=1.0 * smooth((u - 1.0) / 0.2), mouth=0.3, look=(-1, 0))
        ad.set(t, blink=1 - 0.9 * smooth((u - 1.1) / 0.2), brow=1.0 * smooth((u - 1.1) / 0.2), mouth=0.5, look=(-1, 0))
        R['door'].rotation_euler = (0, 0, math.radians(-75 * smooth(u / 0.5)))
        w = smooth((u - 0.3) / 1.5)
        st.root.location = (-1.55 + 1.0 * w, -0.60 + 0.35 * w, 0.0); st.root.rotation_euler = (0, 0, math.radians(110))
        st.root.location.z = 0.02 * abs(math.sin(u * 9))
        st.set(t, brow=0.4, mouth=0.1, arms=(10, 75), look=(0.3, 0), blink=G.blink_curve(t, 2.0))
        _cam(cam, lerp((0.95, 0.70, 1.55), (0.85, 0.55, 1.50), x), (-1.1, -0.40, 0.60), 24, 5.0, 3)
    elif name in ('I_complain', 'J_six', 'K_asleep'):
        for h, xx in zip((h0, h1, hN, h3), XS):
            lie(h, xx, roll=35 if (h is hN and name == 'I_complain') else 0)
        if name == 'I_complain':
            hN.set(t, brow=-0.5, brow_in=1.0, mouth=0.35 + 0.45 * abs(math.sin(t * 13)), arms=(130 + 20 * math.sin(t * 10), 130 + 20 * math.sin(t * 10 + 1)), shake=0.3, look=(0, 0.5))
            glare = smooth((t - 15.4) / 0.2)
            h0.set(t, brow=-1.0 * glare, mouth=0.1, look=(1, 0.2)); h1.set(t, brow=-1.0 * glare, mouth=0.1, look=(1, 0.2))
            h3.set(t, brow=-1.0 * glare, mouth=0.1, look=(-1, 0.2))
            _cam(cam, lerp((0.25, -0.80, 1.60), (0.22, -0.55, 1.52), x), (0.12, 0.80, 0.90), 28, 4.0)
        elif name == 'J_six':
            for i, h in enumerate((h0, h1, hN, h3)):
                h.set(t, blink=G.blink_curve(t, 2.0 + 0.4 * i, i), brow=0.2, brow_in=0.6, mouth=0.15, look=(0, 0.8))
            _cam(cam, lerp((1.3, -1.6, 2.3), (1.45, -1.85, 2.45), x), (0.0, 0.45, 0.6), 26, 5.0)
        else:
            for i, h in enumerate((h0, h1, hN, h3)):
                h.set(t, blink=1.0, brow=0.0, mouth=0.12 if h is hN else 0.2, mouth_w=1.4 if h is hN else 1.0, head=(0, 0, (8, -6, 10, -8)[i]))
            _cam(cam, lerp((0.20, -0.05, 1.35), (0.20, 0.25, 1.22), x), (0.19, 0.95, 0.80), 30, 3.0)
    elif name == 'M_loop':
        for h, xx in zip((h0, h1, hN, h3), XS):
            lie(h, xx)
        for h in (h0, h1, h3):
            h.set(t, brow=0.9, mouth=0.6, look=(0, 1))
        hN.set(t, brow_in=1.0, brow=0.6, mouth=0.7, look=(0, 1))
        d = smooth(u / 0.55)
        hand.location = (0.0, 0.42, 1.25 - 0.55 * d + 1.0)
        for e, dx in ((e1, -0.12), (e2, 0.14)):
            e.root.location = (dx, 0.42, 1.25 - 0.55 * d + (0.0 if u < 0.55 else -0.5 * smooth((u - 0.55) / 0.2)))
            e.root.rotation_euler = (math.radians(-12 + 10 * math.sin(t * 9 + dx * 20)), 0, 0)
            e.set(t, brow_in=1.0, brow=0.6, mouth=0.7, arms=(140 + 25 * math.sin(t * 14 + dx * 9), 140 + 25 * math.sin(t * 14 + 2)), shake=0.4)
        _cam(cam, (1.25, -1.45, 2.05), (0.12, 0.45, 1.05), 26, 4.0, -2)

    fl = bpy.data.objects['flame']; fl.scale = (0.8, 0.8, 1.5 + 0.2 * math.sin(t * 17) + 0.1 * math.sin(t * 29))
    S = G.S; out = {}
    for key, obj in (('h0_head', h0.head), ('h3_head', h3.head), ('hN_head', hN.head), ('gy_head', gy.head), ('fr_head', fr.head),
                     ('ad_head', ad.head), ('st_head', st.head)):
        p = world_to_camera_view(S, cam, obj.matrix_world.translation)
        out[key] = (p.x, 1 - p.y, p.z)
    out['_night'] = night(f)
    return out
