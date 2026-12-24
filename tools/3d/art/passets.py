"""Pack the piano renders for the page. usage: passets.py plate.npz [env.npz]"""
import numpy as np, cv2, json, sys, os
OUT = '/home/claude/v3/pset/'; os.makedirs(OUT, exist_ok=True); d = np.load(sys.argv[1]); P = json.load(open('/home/claude/set/piano_points.json')); Y0 = P['y0']
M = dict(room=3.0, fire=5.0, tree=9.0, env=11.0); enc = lambda x, m: (np.sqrt(np.clip(x, 0, m) / m) * 255 + .5).astype(np.uint8)[..., ::-1]; J = lambda q: [cv2.IMWRITE_JPEG_QUALITY, q, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444, cv2.IMWRITE_JPEG_PROGRESSIVE, 1]
f = lambda q, k: q[k].astype(np.float32); L = dict(room=f(d, 'room') + f(d, 'moon'), fire=f(d, 'fire'), tree=f(d, 'tree'))
for g, x in L.items(): cv2.imwrite(OUT + g + '.jpg', enc(x, M[g]), J(90)); print(g, x.shape, 'top', round(float(np.percentile(x, 99.9)), 2), os.path.getsize(OUT + g + '.jpg') // 1024, 'KB')
h, w = L['room'].shape[:2]
if len(sys.argv) > 2: e = np.load(sys.argv[2]); env = sum(f(e, k) for k in ('room', 'moon', 'fire', 'tree'))
else: env = np.ones((256, 512, 3), np.float32) * np.array([.10, .09, .08], np.float32); env[60:110, 380:440] = [4, 3.2, 2.4]; env[130:160, 120:140] = [6, 3, 1]
cv2.imwrite(OUT + 'env.jpg', enc(env, M['env']), J(90)); c = lambda b: [round(b[0], 4), round(b[2], 4), round(Y0 - b[1], 4)] + list(b[3:])
json.dump(dict(M=M, fov=P['cam']['vfov'], aspect=round(w / h, 6), cam=[P['cam']['loc'][0], P['cam']['loc'][2], round(Y0 - P['cam']['loc'][1], 4)], pitch=P['cam']['pitch'], tree=[c(b) for b in P['tree']], bulbs=[c(b) for b in P['bulbs']], flames=[c(b) for b in P['flames']], panes=P['panes'], y0=Y0, keyz=P['keyz'], lidz=P['lidz'], outline=P['outline']), open(OUT + 'meta.json', 'w'), separators=(',', ':')); print('aspect', w / h)
