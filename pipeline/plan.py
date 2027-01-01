"""Plan the 3D render jobs for one day: prints a GitHub matrix of {scene, shots} chunks.
usage: python pipeline/plan.py [YYYY-MM-DD]  -> writes day=... and matrix=... to $GITHUB_OUTPUT"""
import sys, os, glob, json, datetime
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
day = sys.argv[1].strip() if len(sys.argv) > 1 and sys.argv[1].strip() else \
    (datetime.datetime.utcnow() - datetime.timedelta(hours=5) + datetime.timedelta(days=1)).strftime('%Y-%m-%d')
jobs = []
for f in sorted(glob.glob(os.path.join(ROOT, 'episodes', '*.json'))):
    e = json.load(open(f))
    if not e.get('publish', '').startswith(day) or not e.get('scene'):
        continue
    shots = []
    for _, s in e['shots']:
        if s not in shots:
            shots.append(s)
    for i in range(0, len(shots), 2):
        jobs.append({'scene': e['scene'], 'shots': ','.join(shots[i:i + 2]), 'name': '%s_%d' % (e['id'], i // 2)})
if not jobs:
    jobs = [{'scene': 'none', 'shots': 'none', 'name': 'none'}]
out = os.environ.get('GITHUB_OUTPUT')
line = 'day=%s\nmatrix=%s\n' % (day, json.dumps({'include': jobs}))
print(line)
if out:
    open(out, 'a').write(line)
