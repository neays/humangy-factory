# HUMANGY: extra Gy plates (Gy visiting every set, varied angles). Extends shots_week.
import math
import gylib as G
import shots_long as SL
import shots_week as SW
from shots_long import lie_at, stand_at, smooth, lerp, FPS, LOOP, BX, GX, PX, SX

GYS = ['GY_street', 'GY_tatami', 'GY_eyes', 'GY_low', 'GY_confused', 'GY_fork', 'GY_great', 'GY_mary']
NIGHT = {'GY_street', 'GY_mary'}
ONEWAY = set()
HOME = (0.6, 9.5, -3.4)


def build():
    return SW.build()


def update(R, shot, k):
    if shot not in GYS:
        R['gy'].root.location = HOME
        return SW.update(R, shot, k)
    SW.update(R, 'S1a_dark', 0)
    SL._hide_all(R); SW._hide_new(R)
    t = k / FPS; x = smooth(k / (LOOP - 1))
    gy, cam = R['gy'], R['cam']
    h0, h1, h3, hN = R['hs']
    cam_ = SL._cam
    show = lambda h: G.set_visible(h.root, True)
    XS = SL.BASE.XS_FINAL; lie = SL.BASE.pose_lying
    blinkL = G.blink_curve(t, 1.9, 0.3); blinkR = G.blink_curve(t, 1.9, 0.15)
    talk = 0.25 + 0.3 * abs(math.sin(t * 9))
    gy.root.location = HOME

    def bed_four(sleep=True):
        for i, (h, xx) in enumerate(zip((h0, h1, hN, h3), XS)):
            show(h); lie(h, xx, roll=0)
            h.set(t, blink=1.0 if sleep else G.blink_curve(t, 2 + 0.3 * i, i), mouth=0.15, head=(0, 0, (8, -6, 10, -8)[i]))

    if shot == 'GY_street':          # Gy looms over the rooftops, knocker-upper looks up
        gy.root.location = (SX + 0.4, 8.6, 0.8)
        kn = R['knock']; show(kn); stand_at(kn, (SX + 1.25, -1.3, 0), 200)
        kn.set(t, blink=G.blink_curve(t, 1.6), brow=0.9, mouth=0.45, head=(35, 0, 0), arms=(10, 120))
        gy.set(t, lidL=0.15 + 0.85 * blinkL, lidR=0.2 + 0.8 * blinkR, look=(0.2, 1.0), smile=1.6, open_=talk,
               head=(14, 0, 6 * math.sin(t * 1.5)), lean=10, armR=(-40, 0, -15))
        cam_(cam, lerp((SX + 1.9, -3.2, 0.5), (SX + 1.8, -3.0, 0.52), x), (SX + 0.8, 6.0, 9.0), 14, 11.0)
    elif shot == 'GY_mary':          # Gy with fork raised, copying the pea shooter
        gy.root.location = (SX - 0.6, 8.6, 0.8)
        ma = R['mary']; show(ma); stand_at(ma, (SX + 1.0, -1.3, 0), 160)
        ma.set(t, blink=G.blink_curve(t, 1.8), brow=0.8, mouth=0.5, arms=(10, 10), head=(35, 0, -10))
        gy.set(t, lidL=0.05 + 0.9 * blinkL, lidR=0.1 + 0.9 * blinkR, look=(0.4, 0.8), smile=2.0, open_=0.5 * abs(math.sin(t * 4)),
               head=(10, 0, -8), lean=8, armR=(-150 + 10 * math.sin(t * 6), 0, -10))
        cam_(cam, lerp((SX + 1.7, -3.2, 0.5), (SX + 1.6, -3.0, 0.5), x), (SX + 0.2, 6.0, 9.0), 14, 11.0)
    elif shot == 'GY_tatami':        # Gy peeks over the shoji at the sleeping maiko
        gy.root.location = (PX + 0.2, 8.4, -3.9)
        mk = R['maiko']; show(mk)
        for o in R['rice']:
            o.hide_render = False
        lie_at(mk, (PX, -0.05, 0.10), roll=10)
        mk.set(t, blink=1.0, brow=0.2, mouth=0.12, head=(0, 0, 4 * math.sin(t * 2)))
        gy.set(t, lidL=0.35 + 0.65 * blinkL, lidR=0.4 + 0.6 * blinkR, tilt=0.5, look=(0, 1.0), smile=1.8,
               head=(18, 10 * math.sin(t * 1.2), 0), lean=12, armL=(-30, 0, 10), armR=(-30, 0, -10))
        cam_(cam, lerp((PX + 0.35, -1.15, 0.45), (PX + 0.32, -1.05, 0.46), x), (PX + 0.0, 4.5, 3.6), 15, 11.0)
    elif shot == 'GY_eyes':          # extreme close-up: eyes dart around
        bed_four()
        gy.set(t, lidL=0.05 + 0.95 * blinkL, lidR=0.1 + 0.9 * G.blink_curve(t, 1.9, 0.9), look=(math.sin(t * 3.1) * 0.9, 0.5 + 0.3 * math.sin(t * 2)),
               smile=1.2, head=(6, 0, 0), lean=6)
        cam_(cam, lerp((0.7, -1.5, 11.5), (0.65, -0.8, 11.7), x), (0.3, 9.0, 13.6), 24, 14.0)
    elif shot == 'GY_low':           # heroic low angle, arms up, fork high
        bed_four()
        gy.set(t, lidL=0.1 + 0.9 * blinkL, lidR=0.1 + 0.9 * blinkR, look=(0, 0.6), smile=2.0, open_=0.6,
               head=(-4, 0, 5 * math.sin(t * 3)), lean=-2, armL=(-165 + 10 * math.sin(t * 5), 0, 25), armR=(-165 - 10 * math.sin(t * 5), 0, -25))
        cam_(cam, lerp((0.3, -1.1, 0.3), (0.32, -1.0, 0.32), x), (0.6, 8.0, 9.0), 16, 11.0, 4)
    elif shot == 'GY_ots':           # over Gy's shoulder, looking down at the tiny humans
        bed_four(sleep=False)
        gy.set(t, lid=0.35, look=(0, 1.0), smile=1.5, head=(20, 0, 0), lean=14)
        cam_(cam, lerp((9.0, 15.0, 19.0), (8.6, 14.6, 18.6), x), (0.2, 0.6, 0.6), 24, 18.0, focus=24.0)
    elif shot == 'GY_confused':      # head tilt, one lid droops, mouth "o"
        bed_four(sleep=False)
        gy.set(t, lidL=0.05 + 0.95 * blinkL, lidR=0.55, tilt=-0.3, look=(0.5, 0.6), smile=-0.4, open_=0.45,
               head=(4, 22, 0), lean=4, armR=(-150, 0, -40))
        cam_(cam, lerp((0.4, -0.9, 3.2), (0.45, -0.7, 3.3), x), (0.6, 9.0, 10.0), 20, 11.0)
    elif shot == 'GY_fork':          # fork pointed at camera, proud
        bed_four()
        gy.set(t, lidL=0.2 + 0.8 * blinkL, lidR=0.25 + 0.75 * blinkR, look=(0, 0.3), smile=1.9, open_=talk,
               head=(2, 0, 6 * math.sin(t * 2)), lean=4, armR=(-85, 0, 0))
        cam_(cam, lerp((1.6, -0.6, 4.5), (1.5, -0.3, 4.6), x), (0.8, 9.0, 8.5), 20, 11.0)
    elif shot == 'GY_great':         # Gy admires the Great Bed
        gy.root.location = (GX + 0.5, 9.2, -3.2)
        for i, h in enumerate((h0, h1, hN, h3)):
            show(h); lie_at(h, (GX - 1.1 + 0.75 * i, 0.5, 0.78), roll=0)
            h.set(t, blink=1.0, mouth=0.15, head=(0, 0, (8, -6, 10, -8)[i]))
        gy.set(t, lidL=0.2 + 0.8 * blinkL, lidR=0.25 + 0.75 * blinkR, tilt=0.35, look=(0, 0.9), smile=2.0, open_=talk,
               head=(14, 0, 5 * math.sin(t * 1.4)), lean=10, armL=(0, 60, 0))
        cam_(cam, lerp((GX + 2.6, -4.0, 1.0), (GX + 2.4, -3.7, 1.0), x), (GX + 0.2, 5.0, 5.5), 15, 11.0)
    return {}
