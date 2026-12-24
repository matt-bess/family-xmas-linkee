"""Turn the photo of Marley into an old oil painting"""
import cv2, numpy as np
x = cv2.imread('out/marley-photo.png')
h, w = x.shape[:2]
y = cv2.addWeighted(cv2.xphoto.oilPainting(x, 5, 1), .72, x, .28, 0).astype(np.float32)
r = np.random.default_rng(3)
n = r.normal(0, 1, (h, w)).astype(np.float32)
k = np.zeros((15, 15), np.float32)
cv2.line(k, (2, 12), (12, 2), 1, 1)
n = cv2.filter2D(n, -1, k / k.sum())
y *= 1 + .14 * n[..., None]
yy, xx = np.mgrid[0:h, 0:w]
d = (xx / w - .5) ** 2 * 3.0 + (yy / h - .45) ** 2 * 2.6
y = y * (1 - .5 * np.clip(d, 0, 1))[..., None] * np.array([.88, .97, 1.05]) + np.array([2, 6, 9])
y = np.clip(y * 1.12, 0, 255).astype(np.uint8)
cv2.imwrite('out/tex/marley.png', y)
cv2.imwrite('out/m.jpg', np.hstack([x, y])[::2, ::2])
