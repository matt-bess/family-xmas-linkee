"""The finished piano picture, and what shiny things on it reflect."""
import sys, time, os, json, numpy as np, cv2
sys.path.insert(0, '/home/claude/set')
import pshoot, piano, room, shoot
from bl import *
t = time.time(); s = pshoot.setup(1024, 512, 48); json.dump(dict(bulbs=[[round(v, 4) for v in b] for b in piano.BULBS], tree=[[round(v, 4) for v in b] for b in room.BULBS], flames=[[round(v, 4) for v in b] for b in piano.FLAMES + room.FLAMES], panes=[[round(v, 4) for v in b] for b in room.PANES], cam=dict(loc=piano.CAM['loc'], pitch=piano.CAM['pitch'], vfov=piano.CAM['vfov']), y0=piano.Y0, keyz=piano.KEYZ, lidz=piano.LIDZ, outline=[[round(v, 4) for v in p] for p in piano.outline(10, .014)]), open('piano_points.json', 'w'))
cam = s.camera; extra = []; warm = mat('sbw', '#ffd7a0', .5, emit='#ffcf96', estr=5.0); cool = mat('sbc', '#bcd4ff', .5, emit='#a8c8ff', estr=2.6)
for n, sz, l, m in (('s1', (1.1, .04, 1.5), (-1.9, -6.9, 1.9), warm), ('s2', (.9, .04, 1.5), (2.1, -6.9, 1.8), cool)): o = box(n, sz, l, m, 0); o.lightgroup = 'room'; extra.append(o)
ec = bpy.data.cameras.new('env'); eo = bpy.data.objects.new('env', ec); link(eo); eo.location = (0, -4.0, 1.45); eo.rotation_euler = (math.pi / 2, 0, 0); ec.type = 'PANO'
try: ec.panorama_type = 'EQUIRECTANGULAR'
except Exception: ec.cycles.panorama_type = 'EQUIRECTANGULAR'
s.camera = eo; d = shoot.grab(s, '/tmp/penv.exr'); np.savez('penv.npz', **d); cv2.imwrite('penv.jpg', shoot.look(d, (1, 1, 1, 1), 1.5)); print('ENV', round(time.time() - t), flush=True)
for o in extra: bpy.data.objects.remove(o)
t = time.time(); s.camera = cam; s.render.resolution_x, s.render.resolution_y = 2880, 1580; s.cycles.samples = 72; s.cycles.adaptive_threshold = .035
d = shoot.grab(s, '/tmp/pplate.exr'); np.savez('pplate.npz', **d); cv2.imwrite('pplate.jpg', shoot.look(d, (1, 1, 1, 1), 1.5)); print('PLATE', round(time.time() - t), flush=True)
