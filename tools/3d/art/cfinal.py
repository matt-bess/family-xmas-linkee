import sys, time, os, json, numpy as np, cv2
sys.path.insert(0, '/home/claude/set')
import cshoot, court
from bl import *
t = time.time()
s = cshoot.setup(1024, 512, 40)
json.dump(court.BULBS, open('/home/claude/set/court_bulbs.json', 'w'))
cam = s.camera
ec = bpy.data.cameras.new('env'); eo = bpy.data.objects.new('env', ec); link(eo); eo.location = (.2, -2.5, 1.3); eo.rotation_euler = (math.pi / 2, 0, 0)
ec.type = 'PANO'; ec.clip_end = 400
try: ec.panorama_type = 'EQUIRECTANGULAR'
except Exception: ec.cycles.panorama_type = 'EQUIRECTANGULAR'
s.camera = eo
d = cshoot.grab(s, '/tmp/cenv.exr'); np.savez('/home/claude/set/cenv.npz', **d); cv2.imwrite('/home/claude/set/cenv.jpg', cshoot.look(d, (1, 1), 1.5)); print('ENV', round(time.time() - t), flush=True)
t = time.time(); s.camera = cam; s.render.resolution_x, s.render.resolution_y = 2880, 1580; s.cycles.samples = 80; s.cycles.adaptive_threshold = .035
d = cshoot.grab(s, '/tmp/cplate.exr'); np.savez('/home/claude/set/cplate.npz', **d); cv2.imwrite('/home/claude/set/cplate.jpg', cshoot.look(d, (1, 1), 1.4)); print('PLATE', round(time.time() - t), flush=True)
