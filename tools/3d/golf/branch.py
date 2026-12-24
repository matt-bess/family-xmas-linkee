"""branch.py: one fir branch, heavy with snow, as a cut-out picture. The game makes its trees from hundreds of them.  python3 branch.py"""
from kit import *
import random, cv2, os
s = bl.reset()
bl._m.clear()
OUT = REPO + '/3d/golfset/'
os.makedirs(OUT, exist_ok=True)
G1, G2 = mat('n1', '#2c6a3c', .7), mat('n2', '#4c8a4e', .7)
SN = mat('sn', '#f3f8ff', .8)
WD = mat('wd', '#4a2f1b', .8)
rr = random.Random(4)
vs, fs, mi = [], [], []


def needle(p, d, L, k, wd=.0052):
    side = d.cross(Vector((0, 0, 1)))
    if side.length < 1e-4:
        side = Vector((1, 0, 0))
    side.normalize()
    i = len(vs)
    vs.extend([p - side * wd, p + side * wd, p + d * L * .7 + side * wd * .7, p + d * L, p + d * L * .7 - side * wd * .7])
    fs.append((i, i + 1, i + 2, i + 3, i + 4))
    mi.append(k)


TW = []


def stem(p0, dr, L, lv):
    TW.append((p0, dr, L, lv))
    n = int(L * 640)
    for k in range(n):
        t = k / n
        p = p0 + dr * (L * t)
        a = rr.random() * 2 * math.pi
        u = Vector((-dr.y, dr.x, 0)).normalized()
        w = Vector((0, 0, 1))
        rad = u * math.cos(a) + w * math.sin(a)
        d = (dr * .85 + rad * .80).normalized()
        needle(p + Vector((0, 0, .01 * math.sin(a))), d, .085 * (1 - .45 * t) * rr.uniform(.8, 1.15) * (1 if lv else .85), 0 if rr.random() < .6 else 1)
    if lv:
        m = int(L / .058)
        for k in range(m):
            t = .10 + .86 * (k + .5) / m
            sg = 1 if k % 2 else -1
            stem(p0 + dr * (L * t), (dr + Vector((0, sg * rr.uniform(.85, 1.1), 0))).normalized(), L * .44 * (1.08 - t) * rr.uniform(.85, 1.1), lv - 1)


stem(Vector((0.02, 0, 0)), Vector((1, 0, 0)), .92, 1)
ob = mesh_ob('br', vs, fs, G1)
ob.data.materials.append(G2)
ob.data.polygons.foreach_set('material_index', mi)
cyl('st', .012, .86, (0, 0, -.01), WD, (0, math.pi / 2, 0), 8, r2=.003)
# snow lying along every twig, patchy, thicker near the trunk
def dust(p0, dr, L, big):
    n = int(L * 95)
    gap = 0
    for k in range(n):
        t = (k + rr.random()) / n
        if gap > 0:
            gap -= 1
            continue
        if rr.random() < .10:
            gap = rr.randint(1, 4)
            continue
        p = p0 + dr * (L * t)
        r = (.0135 if big else .0100) * rr.uniform(.6, 1.35) * (1.25 - .55 * t)
        o = ball('sp', r, (p.x + rr.gauss(0, .004), p.y + rr.gauss(0, .006), .022 + r * .4 + rr.uniform(0, .008)), SN, 14, (rr.uniform(1.0, 1.9), rr.uniform(.8, 1.3), .7), (0, 0, math.atan2(dr.y, dr.x) + rr.uniform(-.5, .5)))
        only_smooth(o)


def only_smooth(o):
    for q in o.data.polygons:
        q.use_smooth = True


for p0, dr, L, lv in TW:
    dust(p0, dr, L, lv)
w = bpy.data.worlds.new('w')
s.world = w
w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (.62, .76, 1, 1)
w.node_tree.nodes['Background'].inputs['Strength'].default_value = .55
sd = bpy.data.lights.new('k', 'SUN')
sd.energy, sd.color, sd.angle = 1.9, (1, .90, .74), .3
so = bpy.data.objects.new('k', sd)
so.rotation_euler = (math.radians(38), math.radians(18), 0)
s.collection.objects.link(so)
cd = bpy.data.cameras.new('c')
co = bpy.data.objects.new('c', cd)
s.collection.objects.link(co)
cd.type = 'ORTHO'
cd.ortho_scale = 1.0
co.location = (.5, 0, 3)
s.camera = co
s.render.resolution_x, s.render.resolution_y = 1024, 636
s.render.film_transparent = True
s.cycles.samples = 40
s.cycles.use_denoising = True
s.view_settings.view_transform = 'Standard'
s.render.image_settings.file_format = 'PNG'
s.render.image_settings.color_mode = 'RGBA'
s.render.filepath = '/tmp/branch.png'
bpy.ops.render.render(write_still=True)
a = cv2.imread('/tmp/branch.png', cv2.IMREAD_UNCHANGED)
# spread the colours out under the clear parts, so edges don't pick up a dark line when it's drawn small
rgb, al = a[:, :, :3].astype(np.float32), a[:, :, 3:].astype(np.float32) / 255
c, k = rgb * al, al.copy()
for r in (3, 7, 15, 31, 63, 127):
    b, q = cv2.GaussianBlur(c, (0, 0), r), cv2.GaussianBlur(k, (0, 0), r)[..., None]
    m = (k < .02)
    c = np.where(m, b / np.maximum(q, 1e-3) * np.clip(q * 50, 0, 1), c)
    k = np.where(m, np.clip(q * 50, 0, 1), k)
out = np.where(al > .02, rgb, c / np.maximum(k, 1e-3))
im = np.dstack([np.clip(out, 0, 255), np.clip(al * 255 * 1.25, 0, 255)]).astype(np.uint8)
im = cv2.resize(im, (512, 318), interpolation=cv2.INTER_AREA)
cv2.imwrite(OUT + 'branch.webp', im, [cv2.IMWRITE_WEBP_QUALITY, 86])
cv2.imwrite('/tmp/branch_on.png', (im[:, :, :3] * (im[:, :, 3:] / 255.) + np.array([60, 30, 16]) * (1 - im[:, :, 3:] / 255.)).astype(np.uint8))
print('branch', im.shape, os.path.getsize(OUT + 'branch.webp') // 1024, 'KB')
