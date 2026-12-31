# HUMANGY overlays at 1080x1920 (PIL): captions, item labels, data cards, pop emojis. Cached layers.
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import numpy as np, math
from functools import lru_cache

W, H = 1080, 1920
import os
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'fonts') + '/'
BOLD = FD + 'Poppins-Bold.ttf'
MED = FD + 'Poppins-Medium.ttf'
CAP_Y = int(H * 0.725)


def font(sz, path=BOLD):
    return ImageFont.truetype(path, sz)


@lru_cache(maxsize=256)
def caption_layer(word):
    """One word, white Poppins Bold, soft blurred shadow, centred, baseline ~72% height."""
    f = font(86)
    img = Image.new('RGBA', (W, 260), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    bb = d.textbbox((0, 0), word, font=f)
    x = (W - (bb[2] - bb[0])) // 2 - bb[0]; y = 130 - (bb[3] + bb[1]) // 2
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    ds.text((x, y + 5), word, font=f, fill=(20, 10, 20, 170))
    sh = sh.filter(ImageFilter.GaussianBlur(9))
    d2 = ImageDraw.Draw(sh); d2.text((x, y), word, font=f, fill=(255, 255, 255, 255))
    return sh


@lru_cache(maxsize=32)
def label_layer(small, big, color):
    """'the' + big colored name, thick white stroke + dark shadow, slight tilt (top-left)."""
    fs, fb = font(46), font(104)
    img = Image.new('RGBA', (900, 300), (0, 0, 0, 0))
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0))
    for layer, off, fill, sw in ((sh, (6, 9), (30, 20, 40, 200), 14), (img, (0, 0), None, 14)):
        d = ImageDraw.Draw(layer)
        d.text((40 + off[0], 40 + off[1]), small, font=fs, fill=fill or (40, 30, 50, 255), stroke_width=9, stroke_fill=fill or (255, 255, 255, 255))
        d.text((40 + off[0], 92 + off[1]), big, font=fb, fill=fill or (*color, 255), stroke_width=sw, stroke_fill=fill or (255, 255, 255, 255))
    sh = sh.filter(ImageFilter.GaussianBlur(4))
    sh.alpha_composite(img)
    return sh.rotate(6, resample=Image.BICUBIC, expand=False)


@lru_cache(maxsize=32)
def card_layer(top, num, unit, pill):
    w, h = 330, 330
    img = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0))
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((26, 30, 26 + w - 12, 30 + 230), 30, fill=(0, 0, 0, 110))
    sh = sh.filter(ImageFilter.GaussianBlur(8)); img.alpha_composite(sh)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((20, 20, 20 + w - 20, 20 + 225), 30, fill=(38, 44, 66, 255), outline=(255, 255, 255, 255), width=7)
    cx = 20 + (w - 20) // 2
    for txt, f, col, y in ((top, font(34), (140, 200, 255), 70), (num, font(110), (255, 98, 82), 145), (unit, font(36), (255, 255, 255), 212)):
        bb = d.textbbox((0, 0), txt, font=f); d.text((cx - (bb[2] - bb[0]) // 2 - bb[0], y - (bb[3] + bb[1]) // 2), txt, font=f, fill=(*col, 255))
    f = font(38); bb = d.textbbox((0, 0), pill, font=f); pw = bb[2] - bb[0] + 50
    d.rounded_rectangle((cx - pw // 2, 262, cx + pw // 2, 322), 14, fill=(240, 74, 60, 255), outline=(255, 255, 255, 255), width=5)
    d.text((cx - (bb[2] - bb[0]) // 2 - bb[0], 292 - (bb[3] + bb[1]) // 2), pill, font=f, fill=(255, 255, 255, 255))
    return img


@lru_cache(maxsize=16)
def emoji_layer(sym):
    s = 200
    img = Image.new('RGBA', (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    if sym in ('?', '!'):
        col = (255, 160, 40) if sym == '?' else (240, 60, 60)
        f = font(150); bb = d.textbbox((0, 0), sym, font=f)
        d.text(((s - (bb[2] - bb[0])) // 2 - bb[0], (s - (bb[3] + bb[1])) // 2), sym, font=f, fill=(*col, 255), stroke_width=10, stroke_fill=(255, 255, 255, 255))
    elif sym == 'zzz':
        img = Image.new('RGBA', (260, 220), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
        for txt, sz, x, y in (('z', 60, 30, 130), ('z', 80, 90, 70), ('Z', 105, 160, 0)):
            d.text((x, y), txt, font=font(sz), fill=(130, 170, 255, 255), stroke_width=8, stroke_fill=(255, 255, 255, 255))
    elif sym == 'drop':
        pts = []
        for i in range(60):
            a = i / 60 * 2 * math.pi
            r = 42
            x = 100 + r * math.sin(a); y = 120 - r * math.cos(a)
            if math.cos(a) > 0.2:
                k = (math.cos(a) - 0.2) / 0.8; x = 100 + (x - 100) * (1 - k); y = 120 - r - 60 * k
            pts.append((x, y))
        d.polygon(pts, fill=(120, 195, 255, 255), outline=(255, 255, 255, 255), width=8)
        d.ellipse((82, 108, 96, 128), fill=(235, 248, 255, 255))
    return img


@lru_cache(maxsize=16)
def badge_layer(text):
    f = font(54); tmp = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    bb = tmp.textbbox((0, 0), text, font=f); tw = bb[2] - bb[0]
    w, h = tw + 150, 110
    img = Image.new('RGBA', (w + 30, h + 30), (0, 0, 0, 0))
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((15, 20, 15 + w, 20 + h), 26, fill=(0, 0, 0, 120))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((12, 12, 12 + w, 12 + h), 26, fill=(255, 248, 232, 255), outline=(60, 45, 40, 255), width=5)
    cx, cy = 12 + 60, 12 + h // 2
    d.ellipse((cx - 28, cy - 28, cx + 28, cy + 28), fill=(255, 196, 60, 255))
    d.ellipse((cx - 14, cy - 36, cx + 34, cy + 18), fill=(255, 248, 232, 255))
    d.text((12 + 110 - bb[0], cy - (bb[3] + bb[1]) // 2), text, font=f, fill=(55, 40, 35, 255))
    return img


@lru_cache(maxsize=16)
def stamp_layer(text):
    f = font(120); tmp = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    bb = tmp.textbbox((0, 0), text, font=f); tw, th = bb[2] - bb[0], bb[3] - bb[1]
    w, h = tw + 90, th + 80
    img = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0))
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((20, 28, 20 + w, 28 + h), 28, fill=(0, 0, 0, 140))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((16, 16, 16 + w, 16 + h), 28, fill=(236, 62, 52, 255), outline=(255, 255, 255, 255), width=10)
    d.text((16 + 45 - bb[0], 16 + 40 - bb[1]), text, font=f, fill=(255, 255, 255, 255))
    return img.rotate(-8, resample=Image.BICUBIC, expand=True)


def pop_scale(age):
    """0 -> 1.15 -> 1.0 over ~0.2 s"""
    if age < 0: return 0.0
    if age < 0.10: return 1.15 * (age / 0.10)
    if age < 0.20: return 1.15 - 0.15 * ((age - 0.10) / 0.10)
    return 1.0


def _paste_scaled(base, layer, cx, cy, sc):
    if sc <= 0.01: return
    w, h = layer.size
    lw, lh = max(1, int(w * sc)), max(1, int(h * sc))
    l2 = layer.resize((lw, lh), Image.BICUBIC) if sc != 1 else layer
    base.alpha_composite(l2, (int(cx - lw / 2), int(cy - lh / 2)))


def compose(t, words, word_end, events, anchors):
    """Return RGBA 1080x1920 overlay for time t."""
    base = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for ev in events:
        if not (ev['t0'] <= t < ev['t1']): continue
        age = t - ev['t0']; sc = pop_scale(age)
        out = min(1.0, (ev['t1'] - t) / 0.12)
        sc *= out if out < 1 else 1
        if ev['kind'] == 'label':
            _paste_scaled(base, label_layer(ev['small'], ev['big'], ev['color']), 470, 330, sc)
        elif ev['kind'] == 'card':
            _paste_scaled(base, card_layer(ev['top'], ev['num'], ev['unit'], ev['pill']), 820, 1110, sc * 1.2)
        elif ev['kind'] == 'badge':
            _paste_scaled(base, badge_layer(ev['text']), 540, 330, sc)
        elif ev['kind'] == 'stamp':
            k = 1.0 + max(0.0, 0.5 * (1 - age / 0.15)) if age < 0.15 else 1.0
            _paste_scaled(base, stamp_layer(ev['text']), 540, 1080, k if age < 0.15 else sc)
        elif ev['kind'] == 'emoji':
            a = anchors.get(ev['anchor'])
            if a is None or a[2] <= 0: continue
            bob = 8 * math.sin(age * 8)
            _paste_scaled(base, emoji_layer(ev['sym']), a[0] * W, (a[1] + ev['dy'] * 0.35) * H + bob - 40, sc * 0.75)
    cur = None; nxt = 1e9
    for i, (w, ts) in enumerate(words):
        if t >= ts:
            cur = w; nxt = words[i + 1][1] if i + 1 < len(words) else 1e9
    ends = compose.__dict__.get('ends')
    if cur and ends is not None:
        e = ends.get((cur, [ts for w2, ts in words if w2 == cur and ts <= t][-1]))
        if e is not None and t > e + 0.45 and t < nxt:
            cur = None
    if cur and t < word_end:
        base.alpha_composite(caption_layer(cur), (0, CAP_Y - 130))
    return base
