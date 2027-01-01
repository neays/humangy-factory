# HUMANGY week scenes: extends shots_long with 6 new topics (plates @12fps, 24 frames)
import math, bpy
from mathutils import Vector
import gylib as G
import shots_long as SL
from shots_long import lie_at, stand_at, smooth, lerp, FPS, LOOP, BX, GX, PX, SX

NEW = ['W1_coals', 'W2_slide', 'W3_glow', 'W4_scorch',
       'C1_under', 'C2_pull', 'C3_sideboard', 'C4_dinner',
       'R1_ropes', 'R2_sag', 'R3_key', 'R4_pad',
       'P1_porcelain', 'P2_close', 'P3_cold',
       'K1_curtains', 'K2_servants', 'K3_closed',
       'L1_hall', 'L2_lord', 'L3_floor']
ONEWAY = {'W2_slide', 'C2_pull', 'C3_sideboard', 'R3_key', 'K3_closed', 'R4_pad'}
NIGHT = {'W3_glow', 'C2_pull', 'K3_closed', 'L1_hall', 'L3_floor'}
HX = 150.0   # great hall set


def build():
    R = SL.build()
    T = G.mat_toon; E = G.mat_emit
    copper = T('copper', (0.85, 0.48, 0.28), shade=0.62, rim=0.2)
    wood = T('wood', (0.78, 0.52, 0.32), shade=0.68)
    # warming pan (one rig, moved per shot)
    R['pan'] = G.empty('pan')
    G.cyl('pan_body', 0.16, 0.06, (0, 0, 0), mat=copper, parent=R['pan'], outline=0.01)
    G.cyl('pan_lid', 0.165, 0.015, (0, 0, 0.035), mat=T('brasslid', (0.95, 0.75, 0.35), rim=0.2), parent=R['pan'], outline=0.008)
    G.cyl('pan_handle', 0.018, 1.0, (0.62, 0, 0.02), rot=(0, math.radians(90), 0), mat=wood, parent=R['pan'], outline=0.006)
    R['coals'] = [G.sphere('coal%d' % i, 0.03, (0.05 * math.cos(i * 1.3), 0.05 * math.sin(i * 1.3), 0.03), mat=E('coal', (1.0, 0.40, 0.08), 2.0), parent=R['pan'], outline=0) for i in range(7)]
    R['panglow'] = G.sphere('pan_glow', 0.28, (0, 0, 0.1), scale=(1.2, 1.2, 0.5), mat=E('panglowm', (1.0, 0.55, 0.2), 0.35), parent=R['pan'], outline=0)
    R['scorch'] = G.cyl('scorch', 0.14, 0.01, (0.15, 0.25, 0.675), mat=E('scorchm', (0.35, 0.22, 0.12)), outline=0)
    R['smoke'] = [G.sphere('smoke%d' % i, 0.05, (0, 0, 0), mat=T('smokem', (0.85, 0.85, 0.88), shade=0.9), outline=0.004) for i in range(3)]
    # sideboard with chamber pot (box-bed farmhouse wall, dining corner)
    sbx = BX - 1.2
    G.box('sb_body', (0.9, 0.40, 0.75), (sbx, -1.3, 0.375), mat=T('mahog', (0.50, 0.22, 0.14), shade=0.66), outline=0.015, bevel=0.02)
    R['sb_door'] = G.empty('sb_hinge', (sbx + 0.42, -1.505, 0.10))
    G.box('sb_doorp', (0.40, 0.03, 0.42), (-0.20, 0, 0.22), mat=T('mahog2', (0.60, 0.28, 0.18), shade=0.66), parent=R['sb_door'], outline=0.008, bevel=0.008)
    G.sphere('sb_knob', 0.02, (-0.36, -0.03, 0.22), mat=T('brass', (0.95, 0.75, 0.30)), parent=R['sb_door'], outline=0.004)
    G.box('sb_hole', (0.36, 0.02, 0.40), (sbx + 0.22, -1.495, 0.32), mat=E('sbin', (0.18, 0.08, 0.05)), outline=0)
    R['sb_pot'] = G.cyl('sb_pot', 0.10, 0.12, (sbx + 0.22, -1.56, 0.18), mat=T('pot', (0.96, 0.96, 0.98)), outline=0.008, r2=0.085)
    G.box('sb_top', (1.0, 0.45, 0.04), (sbx, -1.3, 0.77), mat=T('mahog', (0.50, 0.22, 0.14)), outline=0.01)
    for i, dx in enumerate((-0.3, 0.0, 0.3)):
        G.cyl('sb_dish%d' % i, 0.07, 0.03, (sbx + dx, -1.3, 0.80), mat=T('plate', (0.95, 0.95, 0.97)), outline=0.005)
    # rope bed frame (main room, replaces mattress when shown)
    R['ropebed'] = G.empty('ropebed', (0, 0.46, 0.0))
    ropem = T('rope2', (0.85, 0.72, 0.48), shade=0.7)
    for i in range(9):
        G.cyl('rb_x%d' % i, 0.012, 1.55, (-0.0, -0.55 + i * 0.17, 0.30), rot=(0, math.radians(90), 0), mat=ropem, parent=R['ropebed'], outline=0.004)
    for i in range(9):
        G.cyl('rb_y%d' % i, 0.012, 1.45, (-0.68 + i * 0.17, 0.0, 0.31), rot=(math.radians(90), 0, 0), mat=ropem, parent=R['ropebed'], outline=0.004)
    R['bedkey'] = G.empty('bedkey')
    G.box('bk_bar', (0.30, 0.04, 0.04), (0, 0, 0), mat=wood, parent=R['bedkey'], outline=0.006, bevel=0.01)
    G.cyl('bk_peg', 0.02, 0.12, (0, 0, -0.07), mat=wood, parent=R['bedkey'], outline=0.005)
    R['pad'] = G.box('leather_pad', (1.5, 1.4, 0.05), (0, 0.46, 0.36), mat=T('leather', (0.55, 0.32, 0.18), shade=0.66), outline=0.01, bevel=0.02)
    # porcelain pillow (pillow set)
    R['porc'] = G.empty('porc', (PX, 0.62, 0.0))
    G.box('porc_body', (0.34, 0.16, 0.14), (0, 0, 0.07), mat=G.mat_toon('porcm', (0.92, 0.95, 0.98), pattern='stripes', col2=(0.30, 0.45, 0.80), scale=14), parent=R['porc'], outline=0.01, bevel=0.03)
    # curtains for great bed (4 panels that slide)
    R['curt'] = []
    cm = T('curtg', (0.75, 0.18, 0.22), pattern='stripes', col2=(0.85, 0.30, 0.30), scale=10)
    for i, (cx, cy, rot) in enumerate(((GX - 0.8, -1.40, 0), (GX + 0.8, -1.40, 0), (GX - 1.62, 0.2, 90), (GX + 1.62, 0.2, 90))):
        c = G.box('curt%d' % i, (1.6 if rot == 0 else 3.0, 0.04, 2.1), (cx, cy, 1.4), rot=(0, 0, math.radians(rot)), mat=cm, outline=0.01, bevel=0.01)
        R['curt'].append((c, cx, cy, rot))
    # great hall set (hay sacks, long table, lord's bed)
    G.box('hx_floor', (9, 6, 0.12), (HX, 0, -0.06), mat=T('stonefloor', (0.80, 0.76, 0.72), pattern='checker', col2=(0.72, 0.68, 0.64), scale=3), outline=0.02)
    G.box('hx_wall', (9, 0.15, 4.5), (HX, 3.0, 2.25), mat=T('stone', (0.62, 0.60, 0.62)), outline=0.02)
    G.box('hx_hearth', (1.6, 0.6, 1.4), (HX - 2.5, 2.6, 0.7), mat=T('stone', (0.62, 0.60, 0.62)), outline=0.02, bevel=0.03)
    G.box('hx_fire', (0.9, 0.12, 0.5), (HX - 2.5, 2.28, 0.35), mat=E('fire', (1.0, 0.55, 0.15), 1.6), outline=0)
    for i in range(3):
        G.box('hx_banner%d' % i, (0.6, 0.04, 1.2), (HX - 0.5 + i * 1.2, 2.9, 2.6), mat=T('banner%d' % i, ((0.80, 0.25, 0.25), (0.25, 0.45, 0.80), (0.85, 0.70, 0.20))[i]), outline=0.01)
    hay = T('hay', (0.92, 0.80, 0.42), pattern='stripes', col2=(0.82, 0.68, 0.32), scale=20)
    R['hay'] = []
    for i in range(6):
        x = HX - 2.2 + (i % 3) * 1.1; y = -0.9 + (i // 3) * 1.2
        R['hay'].append((G.box('hay%d' % i, (0.55, 1.0, 0.16), (x, y, 0.08), mat=hay, outline=0.01, bevel=0.05, segs=3), x, y))
    G.box('hx_dais', (1.8, 1.6, 0.35), (HX + 2.6, 1.6, 0.175), mat=T('wood', (0.78, 0.52, 0.32)), outline=0.015, bevel=0.02)
    G.box('hx_lordbed', (1.2, 1.3, 0.25), (HX + 2.6, 1.6, 0.50), mat=T('quiltb', (0.35, 0.40, 0.75), pattern='checker', col2=(0.85, 0.78, 0.45), scale=3), outline=0.012, bevel=0.04)
    for dx in (-0.6, 0.6):
        G.cyl('hx_post%.1f' % dx, 0.04, 1.6, (HX + 2.6 + dx, 0.95, 1.15), mat=T('oak', (0.50, 0.30, 0.16)), outline=0.008)
    G.box('hx_canopy', (1.3, 1.4, 0.08), (HX + 2.6, 1.6, 1.95), mat=T('curtg', (0.75, 0.18, 0.22)), outline=0.01)
    for o in ('pan',):
        pass
    return R


def _hide_new(R):
    G.set_visible(R['pan'], False)
    R['scorch'].hide_render = True
    for s in R['smoke']:
        s.hide_render = True
    G.set_visible(R['ropebed'], False); G.set_visible(R['bedkey'], False); R['pad'].hide_render = True
    G.set_visible(R['porc'], False)
    for c, cx, cy, rot in R['curt']:
        c.hide_render = True
    R['sb_door'].rotation_euler = (0, 0, 0)
    for n in ('mattress', 'quilt'):
        bpy.data.objects[n].hide_render = False
    for i in range(4):
        bpy.data.objects['pillow%d' % i].hide_render = False
    G.set_visible(R['taka'], True)
    for i in range(9):
        bpy.data.objects['rb_x%d' % i].location.z = 0.30
    bpy.data.objects['pot'].location = (0.55, -0.55, 0.065); bpy.data.objects['pot_rim'].location = (0.55, -0.55, 0.13)
    for c in R['coals']:
        c.hide_render = False


def update(R, shot, k):
    _hide_new(R)
    if shot in SL.SHOTS:
        return SL.update(R, shot, k)
    anchors = SL.update(R, 'S1a_dark', 0)          # reset everything to a known state
    SL._hide_all(R)
    t = k / FPS; x = smooth(k / (LOOP - 1))
    hs, gy, hand, cam = R['hs'], R['gy'], R['hand'], R['cam']
    h0, h1, h3, hN = hs
    fr, ad, st, e1, e2 = R['fr'], R['ad'], R['st'], R['e1'], R['e2']
    show = lambda h: G.set_visible(h.root, True)
    cam_ = SL._cam
    XS = SL.BASE.XS_FINAL; lie = SL.BASE.pose_lying
    if shot.startswith('W'):
        pan = R['pan']; G.set_visible(pan, True)
        if shot == 'W1_coals':
            show(st); stand_at(st, (BX - 1.25, 0.55, 0), 180)
            st.set(t, blink=G.blink_curve(t, 1.7), brow=0.3, mouth=0.15, arms=(10, 70), head=(-20, 0, 0))
            pan.location = (BX - 1.2, 0.85, 0.30); pan.rotation_euler = (0, 0, math.radians(-90))
            for i, c in enumerate(R['coals']):
                c.hide_render = i > int(t * 4)
            cam_(cam, lerp((BX - 0.35, 0.35, 0.95), (BX - 0.40, 0.42, 0.93), x), (BX - 1.2, 0.88, 0.32), 28, 4.0)
        else:
            for h, xx in zip((h0, h1, hN, h3), XS):
                show(h); lie(h, xx)
            for i, h in enumerate((h0, h1, hN, h3)):
                h.set(t, blink=G.blink_curve(t, 2.0 + 0.3 * i, i), brow=0.6 if shot != 'W4_scorch' else 1.0, brow_in=0.5, mouth=0.3 if shot != 'W4_scorch' else 0.7, look=(0.3, 0.2))
            p = smooth(t / 1.6) if shot == 'W2_slide' else 1.0
            pan.location = (0.95 - 0.8 * p, 0.15, 0.58); pan.rotation_euler = (0, 0, 0)
            if shot == 'W4_scorch':
                R['scorch'].hide_render = False
                for i, s in enumerate(R['smoke']):
                    s.hide_render = False; ph = (t * 0.8 + i * 0.33) % 1.0
                    s.location = (0.15 + 0.05 * math.sin(i + t * 3), 0.25, 0.70 + 0.4 * ph); s.scale = (0.35 + 0.5 * ph,) * 3
            if shot == 'W3_glow':
                cam_(cam, lerp((0.55, -0.45, 1.0), (0.50, -0.35, 0.98), x), (0.15, 0.15, 0.6), 30, 3.5)
            elif shot == 'W4_scorch':
                cam_(cam, lerp((0.30, -0.95, 1.60), (0.28, -0.80, 1.55), x), (0.10, 0.50, 0.75), 28, 4.0)
            else:
                cam_(cam, lerp((1.3, -1.6, 2.1), (1.4, -1.8, 2.2), x), (0.2, 0.3, 0.6), 26, 5.0)
    elif shot.startswith('C'):
        if shot in ('C1_under', 'C2_pull'):
            for h, xx in zip((h0, h1, hN, h3), XS):
                show(h); lie(h, xx, roll=35 if (h is hN and shot == 'C2_pull') else 0)
            for i, h in enumerate((h0, h1, h3)):
                h.set(t, blink=1.0, mouth=0.15)
            pot = bpy.data.objects['pot']; rim = bpy.data.objects['pot_rim']
            if shot == 'C2_pull':
                p = smooth(t / 1.2)
                pot.location = (0.55, -0.55 - 0.35 * p, 0.065); rim.location = (0.55, -0.55 - 0.35 * p, 0.13)
                hN.set(t, blink=G.blink_curve(t, 1.5), brow=0.6, brow_in=0.6, mouth=0.2, look=(0.5, -1), arms=(20, 60))
                cam_(cam, lerp((1.3, -1.7, 1.2), (1.25, -1.6, 1.15), x), (0.4, -0.2, 0.4), 28, 4.0)
            else:
                pot.location = (0.55, -0.55, 0.065); rim.location = (0.55, -0.55, 0.13)
                hN.set(t, blink=1.0, mouth=0.15)
                cam_(cam, lerp((0.9, -1.4, 0.35), (0.85, -1.3, 0.33), x), (0.55, -0.55, 0.12), 26, 3.0)
        else:
            sbx = BX - 1.2
            if shot == 'C3_sideboard':
                R['sb_door'].rotation_euler = (0, 0, math.radians(-100 * smooth((t - 0.3) / 0.6)))
                cam_(cam, lerp((sbx + 0.3, -2.6, 0.75), (sbx + 0.28, -2.45, 0.72), x), (sbx + 0.15, -1.4, 0.35), 28, 4.0)
            else:
                for h, (px, py, yaw) in zip((h0, h1, fr), ((BX - 1.2, -0.05, 180), (BX - 0.6, -0.30, 90), (BX - 0.9, -0.62, 0))):
                    show(h); stand_at(h, (px, py, 0.0), yaw)
                    h.set(t, blink=G.blink_curve(t, 1.8, px), brow=0.3, mouth=0.2 + 0.3 * abs(math.sin(t * 7 + px)), arms=(15, 40))
                R['sb_door'].rotation_euler = (0, 0, math.radians(-100))
                cam_(cam, lerp((BX + 0.5, -2.4, 1.5), (BX + 0.45, -2.25, 1.45), x), (BX - 1.0, -0.8, 0.6), 26, 5.0)
    elif shot.startswith('R'):
        bpy.data.objects['mattress'].hide_render = True; bpy.data.objects['quilt'].hide_render = True
        for i in range(4):
            bpy.data.objects['pillow%d' % i].hide_render = True
        G.set_visible(R['ropebed'], True)
        if shot == 'R1_ropes':
            cam_(cam, lerp((0.6, -1.0, 1.6), (0.55, -0.9, 1.55), x), (0.0, 0.45, 0.3), 26, 5.0)
        elif shot == 'R2_sag':
            show(hN); lie_at(hN, (0.0, 0.10, 0.30 - 0.06 * abs(math.sin(t * 3))), roll=5)
            for i in range(9):
                o = bpy.data.objects['rb_x%d' % i]; o.location.z = 0.30 - 0.05 * math.exp(-((i - 4) ** 2) / 6)
            hN.set(t, brow=0.5, brow_in=1.0, mouth=0.4, look=(0, 1), arms=(40, 40))
            cam_(cam, lerp((0.9, -0.9, 0.9), (0.85, -0.8, 0.88), x), (0.0, 0.45, 0.3), 28, 4.0)
        elif shot == 'R3_key':
            show(st); stand_at(st, (-0.95, 0.2, 0), 270)
            st.set(t, blink=G.blink_curve(t, 1.5), brow=-0.4, mouth=0.3, arms=(10, 80), head=(-15, 0, 0))
            G.set_visible(R['bedkey'], True); R['bedkey'].location = (-0.80, 0.25, 0.33); R['bedkey'].rotation_euler = (0, 0, math.radians(220 * smooth(t / 1.6)))
            cam_(cam, lerp((-0.55, 0.95, 0.85), (-0.58, 0.88, 0.83), x), (-0.80, 0.25, 0.33), 28, 3.5)
        else:
            R['pad'].hide_render = False
            p = smooth(t / 1.2); R['pad'].location.z = 0.36 + 0.5 * (1 - p)
            cam_(cam, lerp((0.8, -1.2, 1.4), (0.75, -1.1, 1.35), x), (0.0, 0.45, 0.35), 26, 5.0)
    elif shot.startswith('P'):
        mk = R['maiko']; show(mk); G.set_visible(R['taka'], False); G.set_visible(R['porc'], True)
        lie_at(mk, (PX, -0.05, 0.08), roll=6)
        if shot == 'P3_cold':
            mk.set(t, blink=0, brow=0.6, brow_in=1.0, mouth=0.3, shake=0.6, look=(0, 0.3), arms=(25, 25))
        else:
            mk.set(t, blink=1.0, brow=0.1, mouth=0.12, head=(0, 0, 3 * math.sin(t * 2)))
        if shot == 'P2_close':
            cam_(cam, lerp((PX + 0.45, 0.15, 0.55), (PX + 0.42, 0.20, 0.52), x), (PX, 0.60, 0.12), 30, 3.0)
        else:
            cam_(cam, lerp((PX + 1.1, -1.0, 1.0), (PX + 1.0, -0.9, 0.98), x), (PX, 0.4, 0.25), 28, 4.0)
    elif shot.startswith('K'):
        people = [h0, h1, hN, h3]
        for i, h in enumerate(people):
            show(h); lie_at(h, (GX - 0.6 + i * 0.4, 0.85, 0.55), roll=30)
            h.set(t, blink=G.blink_curve(t, 1.7 + 0.2 * i, i * 0.3), brow=0.3, mouth=0.15, look=(0.3 * (-1) ** i, 0.3))
        for c, cx, cy, rot in R['curt']:
            c.hide_render = False
            if rot == 0:
                op = 0.0 if shot == 'K3_closed' and False else 1.0
                cl = smooth(t / 1.2) if shot == 'K3_closed' else 0.0
                side = -1 if cx < GX else 1
                c.location.x = cx + side * 0.75 * (1 - cl)
        if shot == 'K2_servants':
            for h, (px, py) in zip((st, e1, e2), ((GX - 1.2, -2.0), (GX + 0.1, -2.1), (GX + 1.3, -2.0))):
                show(h); lie_at(h, (px, py + 0.4, 0.02), roll=0, yaw=90)
                h.set(t, blink=1.0, mouth=0.15, head=(0, 0, 8))
            cam_(cam, lerp((GX + 2.8, -4.6, 2.2), (GX + 2.6, -4.3, 2.1), x), (GX, -1.0, 0.6), 26, 6.0)
        elif shot == 'K3_closed':
            cam_(cam, lerp((GX + 0.3, -4.0, 1.6), (GX + 0.25, -3.8, 1.55), x), (GX, -1.4, 1.2), 26, 6.0)
        else:
            cam_(cam, lerp((GX + 2.6, -4.6, 2.8), (GX + 2.3, -4.2, 2.7), x), (GX, 0.3, 1.0), 26, 8.0)
    elif shot.startswith('L'):
        people = [h0, h1, hN, h3, e1, e2]
        for i, h in enumerate(people):
            hb, hx_, hy_ = R['hay'][i]
            show(h); lie_at(h, (hx_, hy_ - 0.35, 0.16), roll=8)
            h.set(t, blink=1.0 if shot != 'L3_floor' or h is not hN else G.blink_curve(t, 1.5),
                  brow=0.0 if h is not hN else 0.5, brow_in=0.8 if h is hN else 0, mouth=0.15, head=(0, 0, (8, -6, 10, -8, 5, -5)[i]))
        show(fr); lie_at(fr, (HX + 2.6, 1.1, 0.62), roll=30)
        fr.set(t, blink=1.0 if shot != 'L2_lord' else G.blink_curve(t, 1.8), brow=0.3, mouth=0.15)
        if shot == 'L1_hall':
            cam_(cam, lerp((HX + 0.8, -4.2, 3.0), (HX + 0.6, -3.9, 2.9), x), (HX - 0.5, 0.0, 0.2), 24, 8.0)
        elif shot == 'L2_lord':
            cam_(cam, lerp((HX + 1.4, -1.0, 1.4), (HX + 1.5, -0.85, 1.38), x), (HX + 2.6, 1.4, 0.7), 28, 5.0)
        else:
            cam_(cam, lerp((HX - 0.6, -2.6, 1.1), (HX - 0.65, -2.45, 1.08), x), (HX - 1.1, -0.6, 0.2), 28, 4.0)
    S = G.S
    from bpy_extras.object_utils import world_to_camera_view
    out = {}
    for key, obj in (('hN_head', hN.head),):
        p = world_to_camera_view(S, cam, obj.matrix_world.translation); out[key] = (p.x, 1 - p.y, p.z)
    return out
