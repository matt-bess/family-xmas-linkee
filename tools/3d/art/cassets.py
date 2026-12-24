"""Pack the court renders for the page. usage: cassets.py plate.npz [env.npz]"""
import numpy as np, cv2, json, sys, os
OUT = '/home/claude/v3/gset/'
os.makedirs(OUT, exist_ok=True)
d = np.load(sys.argv[1])
M = {'flood': 4.0, 'fairy': 9.0, 'env': 10.0}
def enc(x, m): return (np.sqrt(np.clip(x, 0, m) / m) * 255 + .5).astype(np.uint8)[..., ::-1]
J = lambda q: [cv2.IMWRITE_JPEG_QUALITY, q, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444, cv2.IMWRITE_JPEG_PROGRESSIVE, 1]
for g in ('flood', 'fairy'):
    x = d[g].astype(np.float32)
    cv2.imwrite(OUT + g + '.jpg', enc(x, M[g]), J(90))
    print(g, x.shape, 'top', round(float(np.percentile(x, 99.9)), 2), os.path.getsize(OUT + g + '.jpg') // 1024, 'KB')
h, w = d['flood'].shape[:2]
if len(sys.argv) > 2:
    e = np.load(sys.argv[2])
    env = (e['flood'].astype(np.float32) + e['fairy'].astype(np.float32))
else:   # a stand-in until the real one is rendered: sky above, snow and court below
    H = 256
    v = np.linspace(1, -1, H)[:, None, None]
    sky, gr = np.array([.05, .10, .28]), np.array([.30, .36, .42])
    env = np.where(v > 0, sky * (1 - .5 * v), gr * (.6 + .4 * -v)) * np.ones((H, 512, 1))
    for a, y in ((60, 62), (200, 62), (310, 62), (450, 62)):
        env[y:y + 10, a:a + 16] = [9, 8, 6.8]
    env = env.astype(np.float32)
cv2.imwrite(OUT + 'env.jpg', enc(env, M['env']), J(90))
B = json.load(open('/home/claude/set/court_bulbs.json'))
json.dump(dict(M=M, fov=39.5, aspect=round(w / h, 6), bulbs=B), open(OUT + 'meta.json', 'w'), separators=(',', ':'))
print(len(B), 'bulbs', 'aspect', w / h)
