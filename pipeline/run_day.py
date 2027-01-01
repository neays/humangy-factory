"""Produce all Shorts scheduled for one day. usage: python pipeline/run_day.py [YYYY-MM-DD]  (default: tomorrow, Bogota time)"""
import sys, os, glob, json, datetime, zipfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
sys.path.insert(0, HERE)


def unpack_plates():
    dest = os.path.join(ROOT, 'assets', 'plates')
    for z in sorted(glob.glob(os.path.join(ROOT, 'assets', 'plates_*.zip'))):
        with zipfile.ZipFile(z) as zf:
            zf.extractall(dest)
    print('plates:', len(os.listdir(dest)) if os.path.isdir(dest) else 0, 'shots', flush=True)


def main():
    if len(sys.argv) > 1 and sys.argv[1].strip():
        day = sys.argv[1].strip()
    else:
        now = datetime.datetime.utcnow() - datetime.timedelta(hours=5)
        day = (now + datetime.timedelta(days=1)).strftime('%Y-%m-%d')
    unpack_plates()
    import make_short
    eps = sorted(f for f in glob.glob(os.path.join(ROOT, 'episodes', '*.json')) if json.load(open(f)).get('publish', '').startswith(day))
    print('day', day, 'episodes', [os.path.basename(e) for e in eps], flush=True)
    out = os.path.join(ROOT, 'out', day)
    ok = 0
    for e in eps:
        try:
            meta = json.load(open(e))
            v = os.path.join(ROOT, meta['voice']) if meta.get('voice') else None
            w = os.path.join(ROOT, meta['words']) if meta.get('words') else None
            make_short.make(e, out, voice=v, words_json=w); ok += 1
        except Exception as ex:
            print('FAILED', e, repr(ex), flush=True)
    print('made %d/%d' % (ok, len(eps)))
    if ok < len(eps):
        sys.exit(1)


if __name__ == '__main__':
    main()
