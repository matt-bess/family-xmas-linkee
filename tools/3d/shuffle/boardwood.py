"""boardwood.py: the polished maple of the board. One picture, half the board long, that the game lays down twice (the second time mirrored)."""
import numpy as np, cv2, os
HERE = os.path.dirname(os.path.abspath(__file__))
W, H, N = 1024, 4096, 9
r = np.random.default_rng(12)


def noise(sy, sx, seed):
    q = np.random.default_rng(seed).normal(0, 1, (max(2, sy), max(2, sx))).astype(np.float32)
    return cv2.resize(q, (W, H), interpolation=cv2.INTER_CUBIC)


out = np.zeros((H, W, 3), np.float32)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
sw = W / N
tones = np.array([[.80, .56, .30], [.74, .49, .25], [.84, .61, .35], [.77, .53, .28], [.70, .46, .235]], np.float32)
warp = noise(9, 7, 1) * 16 + noise(26, 14, 2) * 4
for k in range(N):
    a, b = int(round(k * sw)), int(round((k + 1) * sw))
    # each strip is a few lengths butted together
    cuts = [0] + sorted(r.integers(500, H - 500, 2).tolist()) + [H]
    for j, (y0, y1) in enumerate(zip(cuts, cuts[1:])):
        if y1 - y0 < 40:
            continue
        s = int(r.integers(1, 1e6))
        t = tones[r.integers(0, 5)] * r.uniform(.93, 1.06)
        u = xx[y0:y1, a:b] + warp[y0:y1, a:b] * r.uniform(.6, 1.5) + r.uniform(0, 900)
        v = yy[y0:y1, a:b]
        # growth rings seen lengthways: broad arches in some, straight lines in others
        c = r.uniform(-1, 1) * 60
        ring = u * r.uniform(.05, .11) + ((v - (y0 + y1) / 2) / 900) ** 2 * r.uniform(-6, 6) + .55 * np.sin(v / r.uniform(260, 520) + c)
        g = .5 + .5 * np.sin(ring * 2 * np.pi * .55)
        g = g ** 2.2
        fine = cv2.resize(np.random.default_rng(s).normal(0, 1, ((y1 - y0) // 42 + 2, (b - a) // 1 + 1)).astype(np.float32), (b - a, y1 - y0), interpolation=cv2.INTER_LINEAR)
        fleck = cv2.resize((np.random.default_rng(s + 1).random(((y1 - y0) // 14 + 1, (b - a) // 1 + 1)) > .985).astype(np.float32), (b - a, y1 - y0), interpolation=cv2.INTER_LINEAR)
        m = 1 - .17 * g + .035 * fine - .20 * fleck
        out[y0:y1, a:b] = t * m[..., None] * (1 - .05 * g[..., None] * np.array([0, .5, 1.0], np.float32))
        out[y0:min(H, y0 + 2), a:b] *= .55
    out[:, a:a + 2] *= .62
soft = noise(7, 3, 5)[..., None] * .025 + 1
out = np.clip(out * soft, 0, 1)
enc = (np.sqrt(out) * 255 + .5).astype(np.uint8)[..., ::-1]
cv2.imwrite(HERE + '/../../../3d/pubset/maple.webp', enc, [cv2.IMWRITE_WEBP_QUALITY, 82])
cv2.imwrite(HERE + '/out/maple.jpg', cv2.resize(enc.transpose(1, 0, 2), (2048, 512)))
print(os.path.getsize(HERE + '/../../../3d/pubset/maple.webp') // 1024, 'KB')
