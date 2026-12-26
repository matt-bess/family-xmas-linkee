"""The living room tree had no lights on its top fifth, just under the star (Matt, 26 Dec). This strings some up to it without a new render: more bulbs
in set/meta.json and pset/meta.json, and in set/tree.jpg the dots themselves and the light they throw on the needles. Run once, from tools/3d."""
import json, math, numpy as np, scipy.ndimage as nd
from PIL import Image
AX, AY, TOP = -2.28, -1.02, 2.45
new = []
for i in range(34):
    t = (i + .5) / 34; z = 2.03 + (TOP - .035 - 2.03) * (1 - (1 - t) ** 1.25); a = i * 2.39996 + .4; r = .035 + .235 * (TOP - z) / .42; r *= .90 + .14 * ((i * 7919) % 100) / 100
    new.append([round(AX + math.cos(a) * r, 4), round(AY + math.sin(a) * r, 4), round(z, 4), 0])
P = '../../3d/set/'; m = json.load(open(P + 'meta.json'))
if any(b[3] == 0 and b[2] > 2.06 and b[0] < -1.5 for b in m['bulbs']): raise SystemExit('already done')
im = Image.open(P + 'tree.jpg'); q = im.info.get('icc_profile'); T = np.asarray(im.convert('RGB')).astype(np.float32); R = np.asarray(Image.open(P + 'room.jpg').convert('RGB')).astype(np.float32); H, W = T.shape[:2]
px = lambda b: (W / 2 * (1 + b[0] / (b[1] + 5.456) / (2 * math.tan(math.radians(22)))), H / 2 * (1 - (b[2] - 1.29) / (b[1] + 5.456) / math.tan(math.radians(22))))
# does that camera land on the bulbs that are there already?
chk = [b for b in m['bulbs'] if b[0] < -1.2 and b[1] < -1.1]; hit = np.mean([T[int(y) - 4:int(y) + 5, int(x) - 4:int(x) + 5].max() > 200 for x, y in map(px, chk)]); print('bulbs found where expected', round(float(hit), 2))
box = (slice(200, 700), slice(330, 760)); t, r0 = T[box], R[box]; g = lambda x, s: np.stack([nd.gaussian_filter(x[..., c], s) for c in range(3)], -1)
# how bright the needles are where there are lights, against how bright they are by room light alone
dots = nd.maximum_filter((t.max(-1) > 110).astype(np.float32), 9)[..., None]; w = 1 - dots; num, den = g(t * w, 16), g(r0 * w, 16) + .5; ref = (slice(310, 420), slice(100, 270)); k = np.median((num / den)[ref], axis=(0, 1)); print('needles, lit against unlit', k, 'and at the top now', np.median((num / den)[slice(80, 150), slice(165, 200)], axis=(0, 1)))
yy, xx = np.mgrid[200:700, 330:760]; F = np.zeros(t.shape[:2], np.float32); V = [px(b) for b in new if b[1] < AY + .03]
for x, y in V: F += np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * 20 ** 2))
F = np.clip(F / 1.5, 0, 1); cx = px([AX, AY, 0])[0]; half = np.clip((yy - 246) / 170, 0, 1) * 95 + 12; F *= np.clip((half * 1.5 - np.abs(xx - cx)) / 25, 0, 1) * np.clip((yy - 240) / 14, 0, 1); lum = r0 * np.maximum(k, .5) * F[..., None]
out = np.maximum(t, t * (1 - F[..., None]) + np.maximum(lum, t * F[..., None]))
for x, y in V:
    d = np.hypot(xx - x, yy - y); out = np.maximum(out, np.clip(4.6 - d, 0, 1)[..., None] * np.array([255, 214, 120], np.float32)); out = out + np.exp(-(d / 11) ** 2)[..., None] * np.array([20, 13, 4], np.float32)
T[box] = np.clip(out, 0, 255); Image.fromarray(T.astype(np.uint8)).save(P + 'tree.jpg', quality=90, optimize=True, progressive=True)
m['bulbs'] += new; json.dump(m, open(P + 'meta.json', 'w'), separators=(',', ':'))
Q = '../../3d/pset/meta.json'; p = json.load(open(Q)); p['tree'] += [[b[0], b[2], round(-b[1] - 4.35, 4), 0] for b in new]; json.dump(p, open(Q, 'w'), separators=(',', ':')); print(len(new), 'more bulbs')
