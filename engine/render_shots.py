# Render 3D plates for one scene module. python engine/render_shots.py SCENE_MODULE OUTDIR shot1,shot2 [still_k]
import sys, os, time, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cv2, bpy
import gylib as G
from worker_post import fxaa
mod, out, shots = sys.argv[1], sys.argv[2], sys.argv[3].split(',')
still = int(sys.argv[4]) if len(sys.argv) > 4 else None
SC = importlib.import_module(mod)
R = SC.build(); tmp = '/tmp/rs_%d.bmp' % os.getpid(); G.S.render.filepath = tmp
G.S.render.resolution_x = 1080; G.S.render.resolution_y = 1920
for sh in shots:
    d = os.path.join(out, sh); os.makedirs(d, exist_ok=True); T = time.time()
    for k in ([still] if still is not None else range(SC.LOOP)):
        f = os.path.join(d, '%02d.jpg' % k)
        if os.path.exists(f) and still is None:
            continue
        SC.update(R, sh, k); bpy.ops.render.render(write_still=True)
        cv2.imwrite(f, fxaa(cv2.imread(tmp)), [cv2.IMWRITE_JPEG_QUALITY, 93])
    print('PLATE %s %.1fs' % (sh, time.time() - T), flush=True)
