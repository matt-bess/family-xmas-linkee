"""tree.py: the Christmas tree in the corner of the pub, path-traced once as a cut-out picture that turns to face the camera. usage: tree.py [w h spp]"""
import sys, time
from kit import *
import look, cv2
t0 = time.time()
W, H, SPP = (int(q) for q in sys.argv[1:4]) if len(sys.argv) > 3 else (760, 1240, 90)
s = reset()
bl._m.clear()
R.seed(5)
nd = [mat('n1', '#20502c', .55, sheen=.2), mat('n2', '#2e6a3b', .55, sheen=.2), mat('n3', '#183f24', .6)]
twig = mat('twig', '#4a2f1b', .8)
gold = mat('gold', '#e7b654', .2, 1.0)


def branch(name, ln, dens, nl, m, droop, seed):
    rr = random.Random(seed)
    vs, fs = [], []

    def stem(p0, dr, L, lv):
        n = int(L * dens)
        for k in range(n):
            t = (k + rr.random()) / n
            p = p0 + dr * (L * t) + Vector((0, 0, -droop * (L * t) ** 2))
            a = rr.random() * 6.283
            u = dr.orthogonal().normalized()
            v = dr.cross(u)
            rad = u * math.cos(a) + v * math.sin(a)
            d = (dr * .75 + rad * .85).normalized()
            side = d.cross(rad.cross(dr))
            side.normalize()
            i0 = len(vs)
            q = nl * (1 - .35 * t) * rr.uniform(.8, 1.15)
            vs.extend([p - side * .0014, p + side * .0014, p + d * q])
            fs.append((i0, i0 + 1, i0 + 2))
        if lv:
            m2 = int(L / .055)
            for k in range(m2):
                t = .14 + .8 * (k + .5) / m2
                sg = 1 if k % 2 else -1
                p = p0 + dr * (L * t) + Vector((0, 0, -droop * (L * t) ** 2))
                stem(p, (dr + Vector((0, sg * .95, rr.uniform(-.15, .2)))).normalized(), L * .42 * (1.1 - t), lv - 1)
    stem(Vector((0, 0, 0)), Vector((1, 0, 0)), ln, 1)
    o = mesh_ob(name, vs, fs, m)
    o.hide_render = True
    return o


br = [branch('br%d' % k, 1.0, 380, .046, nd[k % 3], .18, k + 3) for k in range(5)]
th, tr = 2.12, .74
lathe('trunk', [(0, 0), (.05, 0), (.04, 1), (.01, th), (0, th)], twig, 12, (0, 0, .1))
lathe('pot', [(0, 0), (.17, 0), (.185, .02), (.215, .26), (.23, .26), (.23, .29), (.20, .29), (.19, .25), (0, .25)], mat('pot', '#8a1a20', .35, coat=.4), 40)
n = 27
for k in range(n):
    t = k / (n - 1)
    z = .38 + t * (th - .46)
    ln = tr * (1 - t) ** .86 + .06
    for j in range(int(15 - 8 * t)):
        nb = int(15 - 8 * t)
        a = 6.283 * (j + .5 * (k % 2) + R.uniform(-.2, .2)) / nb + k * .7
        sc = ln * R.uniform(.84, 1.10)
        o = inst(R.choice(br), (0, 0, z), (R.uniform(-.3, .3), -(.06 + .55 * t + R.uniform(-.1, .1)) + .30 * (1 - t), a), (sc, max(.55, sc) * .95, max(.6, sc)))
        o.hide_render = False
bulb = [mat('b%d' % i, c, .3, emit=c, estr=e) for i, (c, e) in enumerate((('#ffb35c', 40), ('#ff4a35', 26), ('#46d06a', 22), ('#4aa8ff', 26), ('#ffd23f', 34)))]


def surf(t, a, out=1.0):
    r = (tr * (1 - t) ** .86 + .04) * out
    return Vector((r * math.cos(a), r * math.sin(a), .37 + t * (th - .46) - .09 * (1 - t)))


for k in range(300):
    t = 1 - math.sqrt(1 - (k / 300) * .985)
    a = k * 2.399963
    p = surf(t, a, R.uniform(.80, .98))
    o = ball('fl', .0072, p, bulb[0 if k % 5 else 1 + (k // 5) % 4], 8)
cols = ['#19b0e6', '#b3238e', '#8dc740', '#f04323', '#ffd23f', '#d8d8dc', '#c3121f']
for k in range(76):
    t = 1 - math.sqrt(1 - ((k + .5) / 76) * .96)
    p = surf(t, k * 2.399963 + .8, R.uniform(.90, 1.02))
    r = R.uniform(.028, .044) * (1 - .3 * t)
    c = cols[k % 7]
    ball('ba', r, (p[0], p[1], p[2] - .05), mat('m' + c + str(k % 3 == 0), c, .42 if k % 3 == 0 else .10, 1.0, coat=.5), 24)
    cyl('cap', r * .22, r * .3, (p[0], p[1], p[2] - .05 + r * .93), gold, seg=10)
# red ribbon wound round, and a star
rb = mat('rib', '#b0131f', .4, sheen=.6)
tube('rib', [surf(t, t * 6.283 * 4.2 + .6, 1.0) for t in np.linspace(.02, .93, 120)], .012, rb, res=2)
sv, sf = [], []
for k in range(10):
    a = math.pi / 2 + k * math.pi / 5
    q = .125 if k % 2 == 0 else .052
    sv.append((q * math.cos(a), 0, q * math.sin(a)))
sv += [(0, -.034, 0), (0, .034, 0)]
for k in range(10):
    sf += [(k, (k + 1) % 10, 10), ((k + 1) % 10, k, 11)]
mesh_ob('star', sv, sf, mat('star', '#ffd36b', .25, .6, emit='#ffc04d', estr=4), False, (0, 0, th + .13))
area('key', (1.9, -2.6, 2.5), (0, 0, 1.0), 1.2, 62, (1, .80, .55), 'l')
area('left', (-1.5, -2.0, 1.6), (0, 0, 1.0), .8, 12, (1, .72, .42), 'l')
area('fire', (2.3, -.6, .5), (0, 0, .9), .9, 34, (1, .48, .18), 'l')
for q in (.6, 1.1, 1.6):
    point('g', (.0, -.12, q), 1.6, (1, .66, .34), 'l', .1)
look.cycles(s, SPP)
s.render.film_transparent = True
s.render.resolution_x, s.render.resolution_y = W, H
cd = bpy.data.cameras.new('c')
co = bpy.data.objects.new('c', cd)
s.collection.objects.link(co)
hh = 2.36
co.location = (0, -5.0, 1.30)
co.rotation_euler = (Vector((0, 0, hh / 2 - .01)) - co.location).to_track_quat('-Z', 'Y').to_euler()
cd.sensor_fit = 'VERTICAL'
cd.angle_y = 2 * math.atan(hh / 2 / 5.0)
s.camera = co
import OpenEXR, os
i = s.render.image_settings
i.file_format, i.color_mode = 'OPEN_EXR', 'RGBA'
s.render.filepath = HERE + '/out/tree.exr'
print('built', round(time.time() - t0), flush=True)
bpy.ops.render.render(write_still=True)
ch = OpenEXR.File(HERE + '/out/tree.exr', separate_channels=True).parts[0].channels
k = {q[-1]: v.pixels for q, v in ch.items()}
x = np.stack([k[c] for c in 'RGB'], -1).astype(np.float32)
a = np.clip(k['A'].astype(np.float32), 0, 1)
c = x / np.maximum(a, .02)[..., None]
# the colour carries on a little past the edge, so there's no dark rim
m = (a > .35).astype(np.uint8)
d, lab = cv2.distanceTransformWithLabels(1 - m, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
ys, xs = np.nonzero(m)
idx = np.zeros(lab.max() + 1, np.int64)
idx[lab[ys, xs]] = np.arange(len(ys))
f = c[ys[idx[lab]], xs[idx[lab]]]
c = np.where(m[..., None] > 0, c, f)
e = np.sqrt(np.clip(c, 0, 3) / 3)
cv2.imwrite(REPO + '/3d/pubset/tree.webp', (np.dstack([e[..., ::-1], a]) * 255 + .5).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 84])
cv2.imwrite(HERE + '/out/tree.jpg', ((look.tone(c * a[..., None], 1.42) * .9 + .1)[..., ::-1] * 255).clip(0, 255).astype(np.uint8))
print('tree', os.path.getsize(REPO + '/3d/pubset/tree.webp') // 1024, 'KB', round(time.time() - t0), 's')
