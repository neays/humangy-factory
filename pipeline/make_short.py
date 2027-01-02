"""HUMANGY Short factory: episode JSON -> voice (ElevenLabs, word timestamps) -> edit on pre-rendered 3D plates -> MP4.

usage:
  python pipeline/make_short.py episodes/2027-01-01_a.json out/            (needs ELEVENLABS_API_KEY)
  python pipeline/make_short.py episodes/X.json out/ --voice local.wav --words local_words.json   (offline test)
"""
import sys, os, json, math, base64, subprocess, argparse, re
import numpy as np, cv2, shutil
from PIL import Image
from scipy.io import wavfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
sys.path.insert(0, HERE)
import overlay as OV
import sfx as AU

PLATES = os.path.join(ROOT, 'assets', 'plates')
FPS = 30
VOICE_ID = os.environ.get('HUMANGY_VOICE_ID', 'Cx1u6YPIa1SPiAbYj3gJ')      # "Rai" / "Cavendish" deadpan voice
MODELS = [os.environ.get('HUMANGY_MODEL', 'eleven_v4'), 'eleven_multilingual_v2']
SPEED = 1.12                                                                # style guide: voice ~1.12x
NIGHT = {'H1_awake', 'S1a_dark', 'S1b_wake', 'S1c_pray', 'S1d_eat', 'S1e_chat', 'S1f_neighbor', 'S1h_candle', 'S1i_ceiling',
         'S6a_street', 'S6b_tap', 'S6e_who', 'GY_street', 'GY_mary', 'W3_glow', 'C2_pull', 'K3_closed', 'L1_hall', 'L3_floor'}
ONEWAY = {'B_pot1', 'B_gar1', 'B_king1', 'B_rom1', 'B_rom3', 'B_end', 'T_box1', 'T_box2', 'T_pan1', 'T_cur1', 'T_pile1', 'S3b_climb', 'S3c_shut', 'S5c_roll', 'W2_slide', 'C2_pull', 'C3_sideboard', 'R3_key', 'K3_closed', 'R4_pad'}
COLORS = dict(blue=(66, 133, 244), orange=(240, 120, 40), green=(40, 170, 120), pink=(230, 80, 140), purple=(140, 90, 220))


# ------------------------------------------------------------------ voice
def tts(text, out_wav):
    """ElevenLabs TTS with character timestamps -> wav + word list [(word, start, end)]."""
    import requests
    key = os.environ['ELEVENLABS_API_KEY']
    last = None
    for model in MODELS:
        r = requests.post('https://api.elevenlabs.io/v1/text-to-speech/%s/with-timestamps' % VOICE_ID,
                          headers={'xi-api-key': key, 'Content-Type': 'application/json'},
                          json={'text': text, 'model_id': model, 'output_format': 'mp3_44100_128',
                                'voice_settings': {'stability': 0.5, 'similarity_boost': 0.75}}, timeout=180)
        if r.status_code == 200:
            break
        last = '%s %s' % (r.status_code, r.text[:300])
        print('TTS model %s failed: %s' % (model, last), flush=True)
    else:
        raise RuntimeError('ElevenLabs TTS failed: %s' % last)
    js = r.json()
    mp3 = out_wav[:-4] + '.mp3'
    open(mp3, 'wb').write(base64.b64decode(js['audio_base64']))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', mp3, '-ar', '48000', '-ac', '1', out_wav], check=True)
    al = js.get('alignment') or js.get('normalized_alignment')
    ch, st, en = al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']
    words, cur, s0, e0 = [], '', None, None
    for c, s, e in zip(ch, st, en):
        if c.isspace():
            if cur:
                words.append((cur, s0, e0)); cur = ''
            continue
        if not cur:
            s0 = s
        cur += c; e0 = e
    if cur:
        words.append((cur, s0, e0))
    return words


def speed_up(wav_in, wav_out, words, k=SPEED):
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wav_in, '-af', 'atempo=%.3f' % k, '-ar', '48000', wav_out], check=True)
    return [(w, s / k, e / k) for w, s, e in words]


# ------------------------------------------------------------------ timeline
def find_word(words, token, after=0):
    tok = token.split('#')[0]
    norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
    if '#' in token:                      # 'word#n' = n-th occurrence in the whole script
        n = int(token.split('#')[1]); hits = [i for i in range(len(words)) if norm(words[i][0]) == norm(tok)]
        if len(hits) >= n and hits[n - 1] >= after:
            return hits[n - 1]
    for i in range(after, len(words)):
        if norm(words[i][0]) == norm(tok):
            return i
    raise KeyError('anchor word not found: %r' % token)


def build_timeline(ep, words, end):
    tl, last = [], 0
    for j, (anchor, shot) in enumerate(ep['shots']):
        i = 0 if j == 0 else find_word(words, anchor, last)
        last = i
        st = 0.0 if j == 0 else max(0.0, words[i][1] - 0.05)
        tl.append([st, None, shot])
    for j in range(len(tl)):
        tl[j][1] = tl[j + 1][0] if j + 1 < len(tl) else end
    return tl


def build_events(ep, words, end):
    evs = []
    for e in ep.get('events', []):
        e = dict(e)
        t0 = words[find_word(words, e.pop('at'))][1] + 0.05
        if 'until' in e:
            t1 = words[find_word(words, e.pop('until'))][1]
        else:
            t1 = t0 + float(e.pop('dur', 2.5))
        e['t0'], e['t1'] = t0, min(t1, end)
        if 'color' in e and isinstance(e['color'], str):
            e['color'] = COLORS[e['color']]
        if e['kind'] == 'emoji':
            e.setdefault('anchor', 'fx'); e.setdefault('dy', 0)
        evs.append(e)
    return evs


# ------------------------------------------------------------------ picture
_cache = {}


def plate(shot, k):
    key = (shot, k)
    if key not in _cache:
        if len(_cache) > 240:
            _cache.clear()
        p = os.path.join(PLATES, shot, '%02d.jpg' % k)
        img = cv2.imread(p)
        if img is None:
            raise FileNotFoundError(p)
        _cache[key] = img
    return _cache[key]


_nf = {}


def plate_frames(shot):
    if shot not in _nf:
        _nf[shot] = len([f for f in os.listdir(os.path.join(PLATES, shot)) if f.endswith('.jpg')])
    return _nf[shot]


_rs = np.random.RandomState(11)
FLAKES = [(_rs.uniform(0, 1080), _rs.uniform(0, 1920), _rs.uniform(2.5, 9.0), _rs.uniform(90, 260), _rs.uniform(0, 6.28)) for _ in range(110)]


def snow_layer(img, t):
    over = img.copy()
    for x0, y0, r, v, ph in FLAKES:
        y = (y0 + v * t * (r / 6.0)) % 1960 - 20
        x = x0 + 18 * math.sin(t * 1.3 + ph)
        cv2.circle(over, (int(x), int(y)), int(r), (255, 255, 255), -1, cv2.LINE_AA)
    return cv2.addWeighted(over, 0.85, img, 0.15, 0)


def night_grade(img):
    f = img.astype(np.float32) / 255.0
    lum = f.max(axis=2, keepdims=True)
    glow = cv2.GaussianBlur(np.clip(lum - 0.88, 0, 1) * 6.0, (0, 0), 18)[..., None] * np.array([0.35, 0.75, 1.0], np.float32)
    tint = f * np.array([0.90, 0.62, 0.56], np.float32) + np.array([0.06, 0.02, 0.03], np.float32)
    return np.clip((tint + glow) * 255, 0, 255).astype(np.uint8)


def render_video(tl, words, events, end, out_mp4):
    caps = [(w.replace('"', ''), s) for w, s, e in words]
    OV.compose.ends = {(w.replace('"', ''), s): e for w, s, e in words}
    anch = {'fx': (0.5, 0.42, 1.0)}
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out_mp4], stdin=subprocess.PIPE)
    ti = 0
    for f in range(int(end * FPS)):
        t = f / FPS
        while ti + 1 < len(tl) and t >= tl[ti][1]:
            ti += 1
        st, en, shot = tl[ti]
        u = t - st; dur = max(0.5, en - st)
        nf = plate_frames(shot); pf = 24 if nf >= 48 else 12
        n = int(u * pf)
        if shot in ONEWAY:
            k = min(n, nf - 1)
        else:
            per = 2 * (nf - 1); m = n % per; k = m if m < nf else per - m
        img = plate(shot, k)
        z = 1.0 + 0.08 * (u / dur)
        h, w = img.shape[:2]; cw, ch = int(w / z), int(h / z)
        x0, y0 = (w - cw) // 2, (h - ch) // 2
        img = cv2.resize(img[y0:y0 + ch, x0:x0 + cw], (1080, 1920), interpolation=cv2.INTER_LANCZOS4)
        if shot in NIGHT:
            img = night_grade(img)
        for ev in events:
            if ev['kind'] == 'snow' and ev['t0'] <= t <= ev['t1']:
                img = snow_layer(img, t)
        base = Image.fromarray(img[..., ::-1]).convert('RGBA')
        base.alpha_composite(OV.compose(t, caps, end, events, anch))
        p.stdin.write(np.asarray(base.convert('RGB')).tobytes())
    p.stdin.close(); p.wait()


# ------------------------------------------------------------------ sound
def build_audio(voice_wav, tl, events, extra_sfx, end, out_wav):
    sr, v = wavfile.read(voice_wav); v = v.astype(np.float32); v = (v.mean(1) if v.ndim > 1 else v) / 32768
    n = int(end * AU.SR)
    voice = np.zeros(n, np.float32)
    m = min(n, len(v)); voice[:m] = v[:m]
    voice /= (np.abs(voice).max() + 1e-9); voice *= 0.85
    mus = AU.music(end)
    rms = lambda x: np.sqrt(np.mean(x ** 2) + 1e-12)
    mus = mus / (rms(mus) + 1e-9) * 0.12 * 10 ** (-15 / 20)          # music 15 dB under voice
    cues = [('whoosh', max(0.0, st - 0.06)) for st, en, sh in tl[1:]]
    cues += [('stamp' if e['kind'] == 'stamp' else 'pop', e['t0']) for e in events if e['kind'] != 'snow']
    cues += extra_sfx
    bus = np.zeros(n)
    for i, (k, t) in enumerate(cues):
        s = AU.sfx(k, i) * (0.45 if k == 'whoosh' else 0.8); o = int(t * AU.SR)
        if o < n:
            e = min(n, o + len(s)); bus[o:e] += s[:e - o]
    y = mus[:n] + bus + voice
    y = np.tanh(y * 1.1) / np.tanh(1.1); y = y / max(1.0, np.abs(y).max() / 0.95)
    wavfile.write(out_wav, AU.SR, (np.stack([y, y], 1) * 32767).astype(np.int16))


def make(ep_path, outdir, voice=None, words_json=None):
    ep = json.load(open(ep_path))
    os.makedirs(outdir, exist_ok=True)
    base = os.path.join(outdir, ep['id'])
    if voice:
        words = [tuple(w) for w in json.load(open(words_json))]
        raw = voice
    else:
        raw = base + '_voice_raw.wav'
        words = tts(ep['text'], raw)
        # cache the paid voice in the repo so re-renders don't spend credits again
        root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
        vdir = os.path.join(root, 'voices'); os.makedirs(vdir, exist_ok=True)
        shutil.copy(raw, os.path.join(vdir, ep['id'] + '_raw.wav'))
        json.dump(words, open(os.path.join(vdir, ep['id'] + '_words_raw.json'), 'w'))
        ep['voice'] = 'voices/%s_raw.wav' % ep['id']; ep['words'] = 'voices/%s_words_raw.json' % ep['id']
        json.dump(ep, open(ep_path, 'w'), ensure_ascii=False, indent=1)
    fast = base + '_voice.wav'
    words = speed_up(raw, fast, words, ep.get('speed', SPEED))
    json.dump(words, open(base + '_words.json', 'w'))
    end = words[-1][2] + ep.get('tail', 0.9)
    ONEWAY.update(ep.get('oneway', []))
    tl = build_timeline(ep, words, end)
    events = build_events(ep, words, end)
    extra = [(k, words[find_word(words, a)][1] + float(off)) for k, a, off in ep.get('sfx', [])]
    build_audio(fast, tl, events, extra, end, base + '_mix.wav')
    render_video(tl, words, events, end, base + '_video.mp4')
    final = base + '.mp4'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', base + '_video.mp4', '-i', base + '_mix.wav', '-c:v', 'copy', '-c:a', 'aac',
                    '-b:a', '192k', '-shortest', '-movflags', '+faststart', final], check=True)
    with open(base + '.txt', 'w') as fh:
        fh.write('TITLE: %s\nPUBLISH: %s\n\nDESCRIPTION:\n%s\n\nSOURCES:\n%s\n' % (ep['title'], ep.get('publish', ''), ep['description'], '\n'.join(ep.get('sources', []))))
    for tmp in (base + '_video.mp4', base + '_mix.wav'):
        if os.path.exists(tmp):
            os.remove(tmp)
    print('DONE', final, '%.1fs' % end, flush=True)
    return final


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('episode'); ap.add_argument('outdir')
    ap.add_argument('--voice'); ap.add_argument('--words')
    a = ap.parse_args()
    make(a.episode, a.outdir, a.voice, a.words)
