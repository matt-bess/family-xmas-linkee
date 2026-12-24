"""yard.py: everything round the holes: the snow, paths, fence, house, trees, and the things that move."""
from links import *

# ------------------------------------------------------------------------------------------------ the snow
X0, X1, Z0, Z1 = -19.0, 19.0, -31.0, 28.5
OUTL = [np.array([[p[0] + h['at'][0], p[1] + h['at'][1]] for p in h['out']]) for h in C]
PATHS = [[(-15.5, 26.5), (-13.2, 23.4), (-9.6, 24.2), (-5.9, 23.8), (-2.4, 24.2), (3.0, 24.0), (9.6, 24.2), (14.0, 22.5), (14.6, 14.0), (12.0, 9.4), (10.2, 8.9), (5.0, 9.0), (0, 8.9), (-5.2, 9.0), (-10.2, 8.9), (-14.8, 6.0), (-15.2, -4.0), (-12.8, -6.6), (-10.2, -6.8), (-5.0, -6.7), (0, -6.7), (5.0, -6.8), (10.2, -6.8), (14.6, -8.5), (15.0, -20.0), (9.0, -24.6), (6.4, -27.4)],
         [(-5.9, 23.8), (-6.2, 16.0), (-5.6, 9.2)], [(4.9, 9.0), (5.2, 2.0), (5.3, -6.6)], [(-5.0, 9.0), (-5.4, 1.0), (-5.2, -6.6)]]


def seg_d(P, Q, px, pz):
    d = np.full(px.shape, 1e9, np.float32)
    n = len(P)
    for a, b in Q:
        ax, az = P[a]
        bx_, bz = P[b]
        dx, dz = bx_ - ax, bz - az
        t = np.clip(((px - ax) * dx + (pz - az) * dz) / (dx * dx + dz * dz + 1e-9), 0, 1)
        d = np.minimum(d, np.hypot(px - ax - dx * t, pz - az - dz * t))
    return d


def lane_d(px, pz):
    """how far from the nearest hole's edge; less than nothing if it's on one"""
    best = np.full(px.shape, 1e9, np.float32)
    for P in OUTL:
        n = len(P)
        d = seg_d(P, [(i, (i + 1) % n) for i in range(n)], px, pz)
        c = np.zeros(px.shape, bool)
        j = n - 1
        for i in range(n):
            (ax, az), (bx_, bz) = P[i], P[j]
            if az != bz:
                c ^= ((az > pz) != (bz > pz)) & (px < (bx_ - ax) * (pz - az) / (bz - az) + ax)
            j = i
        best = np.minimum(best, np.where(c, -d, d))
    return best


def path_d(px, pz):
    d = np.full(px.shape, 1e9, np.float32)
    for P in PATHS:
        d = np.minimum(d, seg_d(P, [(i, i + 1) for i in range(len(P) - 1)], px, pz))
    return d


def nz2(px, pz, f, sd):
    return np.array([noise.noise(Vector((x * f, z * f, sd))) for x, z in zip(px.ravel(), pz.ravel())], np.float32).reshape(px.shape)


DX = .2
gx = np.arange(X0, X1 + 1e-6, DX, np.float32)
gz = np.arange(Z0, Z1 + 1e-6, DX, np.float32)
GX, GZ = np.meshgrid(gx, gz)
LD, PD = lane_d(GX, GZ), path_d(GX, GZ)
n1, n2 = nz2(GX, GZ, .28, 3), nz2(GX, GZ, 1.5, 9)
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
edge = np.minimum(np.minimum(GX - X0, X1 - GX), np.minimum(GZ - Z0, Z1 - GZ))
H = .06 + .10 * (n1 + .4) + .022 * n2 + .16 * np.exp(-((LD - .62) / .34) ** 2) * (.75 + .5 * n2)
H = H * (1 - .8 * (1 - sm(.35, .85, PD))) + .012 * n2 * (PD < .8)
H += .055 * np.exp(-((PD - .95) / .22) ** 2) * (LD > .4)
H = np.where(LD < .16, -.30, np.where(LD < .5, H * .55 + .03, H))
H += .9 * sm(2.5, 0, edge) * (.5 + .5 * n1)
# the dip at Santa's sleigh is made separately
hx, hz = C[6]['at'][:2]
dip = (np.abs(GX - hx) < 2.86) & (GZ - hz < -4.40) & (GZ - hz > -6.30)
H = np.where(dip, -3, H)
NX, NZ = len(gx), len(gz)
v = np.stack([GX, -GZ, H], -1).reshape(-1, 3)
f = []
for j in range(NZ - 1):
    for i in range(NX - 1):
        a = j * NX + i
        q = (a, a + NX, a + NX + 1, a + 1)
        if max(H.flat[k] for k in q) < -.2:
            continue
        f.append(q)
at((0, 0, 0), 'snow')
mesh_ob('snow', v, f, SNOW, True)
hgt = lambda x, z: float(H[min(NZ - 1, max(0, round((z - Z0) / DX))), min(NX - 1, max(0, round((x - X0) / DX)))])

# ------------------------------------------------------------------------------------------------ paths: stepping stones and little lanterns
at((0, 0, 0), 'sc')
for P in PATHS:
    L = 0
    for a, b in zip(P, P[1:]):
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        while L < d:
            t = L / d
            x, z = a[0] + (b[0] - a[0]) * t + R.uniform(-.1, .1), a[1] + (b[1] - a[1]) * t + R.uniform(-.1, .1)
            if lane_d(np.array([x]), np.array([z]))[0] > .5:
                la('stn', x, hgt(x, z) - .02, z, [(.30, 0), (.285, .035), (.22, .05), (0, .052)], STONE if R.random() < .6 else STONE2, 11, (0, 0, R.uniform(0, 3))).scale = (1.1, .85, 1)
            L += .92
        L -= d
for x, z in ((-7.2, 24.9), (-.2, 25.0), (6.6, 25.0), (-7.6, 8.0), (2.8, 8.0), (-2.9, 8.0), (7.4, 7.9), (-7.4, -5.8), (2.6, -5.8), (-2.6, -5.8), (7.4, -5.8), (-13.8, 2.2), (14.2, 3.0), (-13.8, -13.0), (14.2, -14.4)):
    y = hgt(x, z)
    bx('lnt', x, y + .02, z, .17, .05, .17, RED, .01)
    bx('lnt', x, y + .15, z, .12, .20, .12, LAMP, .01)
    for a in (-.065, .065):
        for b in (-.065, .065):
            bx('lnt', x + a, y + .15, z + b, .016, .22, .016, RED, 0)
    bx('lnt', x, y + .27, z, .18, .03, .18, RED, .008)
    sp('lnt', x, y + .30, z, .09, SNOW2, 10, (1, .5, 1))
    point('lnp', p3(x, y + .42, z), 9, (1, .66, .32), 'a', .06)

# ------------------------------------------------------------------------------------------------ a picket fence, and trees beyond it
FEN = M('fence', '#d9d2c4', .75, .05)


def pickets(x0, z0, x1, z1, h=.8):
    d = math.hypot(x1 - x0, z1 - z0)
    n = int(d / .26)
    a = -math.atan2(z1 - z0, x1 - x0)
    for i in range(n + 1):
        t = i / n
        x, z = x0 + (x1 - x0) * t, z0 + (z1 - z0) * t
        y = hgt(x, z) - .05
        big = i % 9 == 0
        bx('pk', x, y + h / 2 + (.06 if big else 0), z, .13, h + (.12 if big else 0), .045, FEN, 0, a)
        if big or R.random() < .5:
            sp('pks', x, y + h + (.13 if big else .01), z, .075, SNOW2, 6, (1, .5, .7), (0, 0, a))
    m = max(2, int(d / 3))
    for i in range(m):
        t0, t1 = i / m, (i + 1) / m
        xa, za, xb, zb = x0 + (x1 - x0) * t0, z0 + (z1 - z0) * t0, x0 + (x1 - x0) * t1, z0 + (z1 - z0) * t1
        for u in (.24, .58):
            ya, yb = hgt(xa, za) + u, hgt(xb, zb) + u
            tu('rl', [(xa, ya, za), (xb, yb, zb)], .028, FEN, kind='POLY')


pickets(-17.2, 26.8, -17.2, -27.0)
pickets(17.2, 26.8, 17.2, -27.0)
pickets(-17.2, -27.0, 4.6, -27.0)
pickets(8.2, -27.0, 17.2, -27.0)
for x, z, h, lit in ((-14.7, 17.6, 3.4, 1), (-13.6, 11.2, 2.6, 0), (14.4, 11.8, 2.8, 0), (5.9, 14.7, 2.9, 1), (-6.0, 11.9, 2.2, 0), (14.9, -1.0, 3.0, 1), (-14.9, -.8, 3.1, 0), (5.2, -1.6, 2.3, 0), (-5.4, -2.6, 2.6, 1), (-14.6, -10.4, 3.3, 1), (14.7, -11.2, 2.9, 0), (5.4, -12.6, 2.6, 0), (-5.6, -13.2, 2.4, 0), (-14.6, -20.6, 3.6, 0), (14.4, -22.0, 3.8, 1), (-6.6, -23.4, 3.0, 0), (6.4, -20.4, 2.7, 0),
                     (-19.6, 20, 5.2, 0), (-20.4, 13, 6.0, 0), (-19.4, 6.4, 5.0, 0), (-21, 0, 6.4, 0), (-19.6, -6, 5.4, 0), (-20.8, -13, 6.2, 0), (-19.4, -19, 5.0, 0), (-20.6, -25.4, 6.6, 0), (19.6, 18, 5.6, 0), (20.6, 11, 6.2, 0), (19.4, 4.4, 5.0, 0), (21, -2.4, 6.4, 0), (19.6, -9, 5.4, 0), (20.6, -16, 6.4, 0), (19.6, -22.8, 5.6, 0),
                     (-16.2, -31.5, 6.2, 0), (-11.4, -33.2, 7.0, 0), (-6.4, -31.2, 5.6, 0), (-1.6, -33.4, 7.2, 0), (18.0, -31.0, 6.6, 0), (22.6, -34, 7.4, 0), (-22.4, -35, 7.6, 0)):
    tree_xmas(x, z, h, hgt(x, z) if abs(x) < 19 and z > -31 else .5, lit)
TREES.append((0.0, 0.0, -22.5, 9.6, 9))

# ------------------------------------------------------------------------------------------------ odds and ends in the gaps
for x, z, t in ((-6.3, 20.6, .5), (5.4, 20.4, -.4)):
    cane(x, z, 1.9, .10, 1 if x < 0 else -1, 0, y=hgt(x, z), hook=.32, stripe=.18)
    cane(x + .75 * (1 if x < 0 else -1), z - .3, 1.5, .085, 1 if x < 0 else -1, 0, GREEN, WHITE, y=hgt(x, z), hook=.26, stripe=.16)
for x, z, r, m in ((-6.7, 18.0, .42, BLUE), (-6.0, 17.4, .30, RED), (5.0, 17.9, .36, GOLD), (5.3, 5.6, .4, RED), (4.9, 4.8, .28, GOLD), (-5.1, 5.4, .38, GREEN), (-5.5, 4.6, .26, PURP), (-5.6, -9.4, .4, GOLD), (-5.2, -10.1, .28, BLUE), (5.6, -9.2, .36, PURP), (5.1, -9.9, .27, GREEN)):
    bigbauble(x, z, r, m, hgt(x, z) - .03)
snowman(-15.0, 22.0, 1.05, .8, BLUE, False, hgt(-15, 22))
snowman(14.7, 19.0, 1.15, -.7, PURP, True, hgt(14.7, 19))
snowman(-13.9, -3.0, .9, .9, ORAN, False, hgt(-13.9, -3.0))
snowman(5.4, -16.2, 1.0, -.2, RED, True, hgt(5.4, -16.2))
ginger(-6.4, 14.0, 1.1, hgt(-6.4, 14), .25)
ginger(5.6, 11.6, 1.0, hgt(5.6, 11.6), -.2)
ginger(-5.4, .4, 1.0, hgt(-5.4, .4), .1)
ginger(5.3, 1.6, 1.1, hgt(5.3, 1.6), -.15)
for k, (x, z) in enumerate(((-5.9, 7.2), (5.7, 7.3), (-13.4, 8.2), (13.6, 8.0), (-5.8, -8.0), (5.6, -7.8), (-13.4, -7.8), (13.8, -7.4), (-14.3, 24.6), (14.6, 24.4))):
    lolly(x, z, 1.0, .28, (RED, GREEN, PURP, BLUE, ORAN)[k % 5], WHITE, hgt(x, z), .15 * (-1) ** k)
    lolly(x + .5, z + .25, .72, .2, (GOLD, RED, BLUE, GREEN, PURP)[k % 5], WHITE, hgt(x, z), .15 * (-1) ** k)
for x, z in ((-13.7, 14.8), (13.9, 16.2), (-13.6, -16.4), (13.7, -17.6)):
    y = hgt(x, z)
    for k, (a, b) in enumerate(((-.2, 0), (.2, 0), (0, .3))):
        cy('log', x - .5, y + .16 + b, z + a, .16, 1.0, WOOD2, 12, rot=(0, math.pi / 2, 0))
        cy('loge', x + .5, y + .16 + b, z + a, .13, .01, M('logend', '#d8b581', .8), 12, rot=(0, math.pi / 2, 0))
    sp('logs', x, y + .60, z, .3, SNOW2, 12, (1.6, .3, .6))

# ------------------------------------------------------------------------------------------------ the house, beyond the back fence
HX, HZ = 9.0, -33.0
W, HH, D = 12.4, 4.6, 5.0
FR = M('frame', '#f1efe8', .5, .1)
RF = M('roof', '#54463c', .9)
at((HX, 0, HZ), 'sc')
bx('hs', 0, HH / 2 - .1, -D / 2, W, HH, D, STONE, .02)
ov, rh, rz = .55, 2.9, HH - .12
v = [(-W / 2 - ov, rz, ov), (W / 2 + ov, rz, ov), (W / 2 + ov, rz, -D - ov), (-W / 2 - ov, rz, -D - ov), (-W / 2 - ov, rz + rh, -D / 2), (W / 2 + ov, rz + rh, -D / 2)]
mesh_ob('rf', [p3(*a) for a in v], [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (0, 3, 2, 1)], RF)
A, B_ = 40, 10
vs, fs = [], []
for j in range(B_ + 1):
    for i in range(A + 1):
        u, t = i / A, j / B_
        x = -W / 2 - ov - .05 + (W + 2 * ov + .1) * u
        th = .10 + .16 * min(1, 8 * u, 8 * (1 - u)) ** .5 * (1 + .4 * noise.noise(Vector((x * .7, t * 5, 2))))
        vs.append(p3(x, rz + rh * t + th - (.08 if j == 0 else 0), ov + .06 - (D / 2 + ov + .06) * t))
for j in range(B_):
    for i in range(A):
        a = j * (A + 1) + i
        fs.append((a, a + 1, a + A + 2, a + A + 1))
o = mesh_ob('rs', vs, fs, SNOW2, True)
so = o.modifiers.new('so', 'SOLIDIFY')
so.thickness = .10
for dx in (-4.2, 4.4):
    bx('ch', dx, rz + rh + .1, -D / 2, .8, 1.9, .8, BRICK, .02)
    bx('ch', dx, rz + rh + 1.05, -D / 2, .95, .12, .95, RF, .02)
    sp('chs', dx, rz + rh + 1.12, -D / 2, .5, SNOW2, 14, (.95, .22, .95))


def window(x, y, w, h, g=GLOW, cols=2, rows=2):
    z = .02
    bx('wn', x, y, z, w, h, .03, g, 0)
    for sg in (-1, 1):
        bx('wn', x + sg * (w / 2 + .03), y, z + .03, .09, h + .18, .10, FR, .008)
        bx('wn', x, y + sg * (h / 2 + .03), z + .03, w + .18, .09, .10, FR, .008)
        bx('wn', x + sg * w * .41, y, z + .02, w * .17, h, .02, M('curt', '#8d1c24', .8), 0)
    for i in range(1, cols):
        bx('wn', x - w / 2 + w * i / cols, y, z + .03, .045, h, .06, FR, 0)
    for i in range(1, rows):
        bx('wn', x, y - h / 2 + h * i / rows, z + .03, w, .045, .06, FR, 0)
    sp('ws', x, y - h / 2 - .06, z + .10, .5, SNOW2, 14, (w + .25, .12, .20))


window(-3.4, 1.62, 2.6, 1.7, GLOW, 3, 2)
window(3.7, 1.62, 1.7, 1.5, GLOW2)
for dx, g in ((-4.4, GLOW2), (-1.7, GLOW), (1.5, GLOW2), (4.3, GLOW)):
    window(dx, 3.55, 1.1, 1.15, g)
bx('dr', .9, 1.0, .05, 1.05, 2.15, .10, M('door', '#1c4f38', .4, .3), .01)
bx('drf', .9, 2.25, .05, 1.05, .28, .05, GLOW, 0)
for k in range(26):
    a = 2 * math.pi * k / 26
    sp('wr', .9 + .28 * math.cos(a), 1.5 + .28 * math.sin(a), .13, .085, LEAF, 7)
for k in range(8):
    a = 2 * math.pi * k / 8
    bulb(.9 + .28 * math.cos(a), 1.5 + .28 * math.sin(a), .24, 2 if k % 2 else 3)
n = 60
for i in range(n + 1):
    x = -W / 2 - ov + (W + 2 * ov) * i / n
    for j in range(1 + int((.10, .30, .18, .40, .14, .26)[i % 6] / .12)):
        bulb(x, rz - .06 - j * .115, ov + .10, 7)
point('prch', p3(.9, 2.4, .8), 60, (1, .70, .38), 'a', .08)
area('wsp', p3(-3.4, 1.6, .3), p3(-3.4, 0, 5), 1.6, 110, (1, .62, .28), 'a', 1.2, 160)

# ------------------------------------------------------------------------------------------------ things that move. Each is made round its own middle
DY = ['sails', 'loco', 'wag0', 'wag1', 'wag2', 'penguin', 'santa', 'flag', 'putter', 'bauble', 'star']


def dyn(n):
    at((0, 0, 0), 'd:' + n)


dyn('sails')
m = C[2]['mov'][0]
for k in range(4):
    a = 2 * math.pi * k / 4
    q = lambda r, w, zz=0: (math.sin(a) * r + math.cos(a) * w, -math.cos(a) * r + math.sin(a) * w, zz)
    striped('sl', [q(.06, 0), q(m['len'], 0)], .034, RED, WHITE, .16, 1, 8, .04)
    for w in (-m['w'] / 2, m['w'] / 2):
        tu('sl', [q(.34, w, .01), q(m['len'] - .02, w, .01)], .014, WHITE, kind='POLY')
    for i in range(6):
        r = .34 + (m['len'] - .36) * i / 5
        tu('sl', [q(r, -m['w'] / 2, .01), q(r, m['w'] / 2, .01)], .012, WHITE, kind='POLY')
    vs = [q(.34, -m['w'] / 2, -.012), q(m['len'] - .02, -m['w'] / 2, -.012), q(m['len'] - .02, m['w'] / 2, -.012), q(.34, m['w'] / 2, -.012)]
    o = mesh_ob('slc', [p3(*c) for c in vs], [(0, 1, 2, 3)], (RED, GREEN)[k % 2])
    so = o.modifiers.new('so', 'SOLIDIFY')
    so.thickness = .012
cy('slh', 0, 0, -.05, .12, .17, GOLD, 16, bev=.03, rot=(math.pi / 2, 0, 0))


def wheel(x, z, r=.06, c=BLUE):
    for sg in (-1, 1):
        cy('wh', x, r, sg * z + (.0 if sg > 0 else -.0), r, .03, c, 14, bev=.006, rot=(math.pi / 2, 0, 0))
        cy('whh', x, r, sg * z + sg * .012, r * .35, .035, GOLD, 8, rot=(math.pi / 2, 0, 0))


dyn('loco')                                 # facing +x
bx('lc', -.02, .10, 0, .54, .06, .24, COAL, .01)
cy('lb', -.10, .225, 0, .105, .34, RED, 18, bev=.012, rot=(0, math.pi / 2, 0))
for x in (-.02, .10, .22):
    cy('lbb', x, .225, 0, .109, .018, GOLD, 18, rot=(0, math.pi / 2, 0))
cy('lf', .235, .225, 0, .085, .012, COAL, 18, rot=(0, math.pi / 2, 0))
sp('lfl', .252, .225, 0, .04, LAMP, 10, (.5, 1, 1))
cy('lch', .15, .30, 0, .032, .14, COAL, 12, .05)
cy('lcg', .15, .44, 0, .055, .02, GOLD, 12)
sp('ldm', .03, .325, 0, .05, GOLD, 12)
bx('lcb', -.19, .28, 0, .19, .34, .25, GREEN, .012)
bx('lcr', -.19, .465, 0, .25, .035, .30, RED, .012)
sp('lcs', -.19, .485, 0, .12, SNOW2, 10, (1, .22, 1.1))
for sg in (-1, 1):
    bx('lcw', -.19, .33, sg * .126, .11, .11, .006, GLOW, 0)
for x in (.16, .0, -.19):
    wheel(x, .125, .066)
for k in range(5):
    bx('cow', .29 + abs(k - 2) * -.018, .055, (k - 2) * .045, .06, .05, .018, GOLD, .004)

for i, (c, t) in enumerate(((BLUE, 0), (PURP, 1), (GREEN, 2))):
    dyn('wag%d' % i)
    bx('wg', 0, .10, 0, .44, .05, .22, COAL, .01)
    for sg in (-1, 1):
        bx('wgs', 0, .19, sg * .115, .44, .15, .022, c, .008)
        bx('wgs', sg * .21, .19, 0, .022, .15, .25, c, .008)
        bx('wgg', 0, .262, sg * .117, .46, .018, .028, GOLD, .004)
        bx('wgg', sg * .212, .262, 0, .028, .018, .26, GOLD, .004)
    for x in (-.14, .14):
        wheel(x, .125, .055, RED)
    if t == 0:
        gift(-.09, 0, .15, .16, RED, GOLD, .2, .14)
        gift(.09, .02, .13, .13, WHITE, GREEN, -.3, .14)
    elif t == 1:
        for k in range(15):
            sp('spr', R.uniform(-.16, .16), .235 + R.uniform(0, .07), R.uniform(-.07, .07), .042, LIME if k % 3 else LEAF2, 8)
    else:
        la('pud', 0, .20, 0, [(.0, 0), (.09, .02), (.125, .08), (.11, .15), (.06, .19), (0, .2)], M('pud', '#4a2a18', .5, .2), 16)
        la('pudt', 0, .20, 0, [(.112, .135), (.115, .15), (.06, .2), (0, .212)], ICING, 16)
        for k in range(3):
            sp('pudb', .02 * math.cos(k * 2.1), .425, .02 * math.sin(k * 2.1), .018, RED, 8)

dyn('penguin')                              # facing +x
PENG, BEL = M('peng', '#1d2733', .5, .25), M('belly', '#f6f4ee', .6)
la('pg', 0, .03, 0, [(0, 0), (.13, .01), (.19, .10), (.20, .22), (.165, .36), (.125, .43), (.13, .50), (.115, .58), (.06, .635), (0, .65)], PENG, 20)
sp('pgb', .055, .23, 0, .165, BEL, 16, (1, 1.18, .95))
sp('pgf', .055, .535, 0, .095, BEL, 14, (.9, .82, 1.0))
cy('pgk', .115, .525, 0, .034, .09, ORAN, 8, .006, rot=(0, math.pi / 2, 0))
for sg in (-1, 1):
    sp('pge', .132, .565, sg * .042, .015, COAL, 8)
    sp('pgw', -.02, .27, sg * .20, .13, PENG, 12, (.55, 1.05, .22), (sg * .35, 0, 0))
    bx('pgt', .05, .02, sg * .075, .20, .03, .07, ORAN, .012)
    bx('pgs', .05, .0, sg * .075, .27, .025, .012, M('steel2', '#c3ccd6', .3, .9), .003)
la('pgc', 0, .435, 0, [(.115, -.035), (.155, -.02), (.16, .01), (.12, .03)], RED, 18)
bx('pgct', .10, .33, .09, .035, .20, .07, RED, .01)
la('pgh', 0, .60, 0, [(.115, 0), (.125, .012), (.115, .05), (.07, .11), (0, .13)], GREEN, 18)
la('pghr', 0, .60, 0, [(.118, -.012), (.135, .0), (.135, .03), (.118, .04)], WHITE, 18)
sp('pghb', 0, .745, 0, .04, WHITE, 10)

dyn('santa')                                # looking up at the ball, facing +z
SKIN = M('skin', '#f0b48c', .6, .05)
sp('sb', 0, .16, 0, .27, RED, 20, (1.05, .95, .85))
sp('sh', 0, .50, .02, .165, SKIN, 18)
for a, b, r in ((0, .41, .13), (-.09, .44, .10), (.09, .44, .10), (-.13, .52, .07), (.13, .52, .07), (0, .33, .10)):
    sp('sbd', a, b, .10, r, WHITE, 12, (1, 1, .8))
for sg in (-1, 1):
    sp('smu', sg * .05, .475, .185, .045, WHITE, 10, (1.3, .7, .7), (0, sg * -.3, 0))
    sp('sey', sg * .06, .54, .175, .017, COAL, 8)
    sp('seb', sg * .062, .585, .165, .026, WHITE, 8, (1.5, .5, .6))
sp('sno', 0, .51, .195, .032, M('nosep', '#e07a5f', .5, .2), 10)
la('shr', 0, .575, .01, [(.155, 0), (.185, .015), (.185, .055), (.155, .07)], WHITE, 18)
la('sht', 0, .625, .01, [(.16, 0), (.14, .08), (.085, .17), (.03, .235), (0, .24)], RED, 18)
sp('shb', .03, .865, .01, .05, WHITE, 10)
for sg in (-1, 1):
    tu('sar', [(sg * .22, .26, .03), (sg * .36, .36, .10), (sg * .36, .56, .13)], .065, RED)
    sp('smt', sg * .36, .60, .13, .07, GREEN, 10)
    la('scu', sg * .36, .53, .125, [(.07, -.02), (.082, 0), (.07, .025)], WHITE, 12)

dyn('flag')
cy('fgp', 0, 0, 0, .014, 1.25, WHITE, 8)
sp('fgb', 0, 1.27, 0, .032, GOLD, 10)
vs, fs = [], []
for i in range(9):
    for j in range(4):
        u, w = i / 8, j / 3
        vs.append(p3(.012 + u * .46, 1.22 - w * .30 * (1 - u * .0) - (.0), .035 * math.sin(u * 5) * u))
for i in range(8):
    for j in range(3):
        a = i * 4 + j
        fs.append((a, a + 1, a + 5, a + 4))
o = mesh_ob('fgc', vs, fs, RED, True)
so = o.modifiers.new('so', 'SOLIDIFY')
so.thickness = .008
sp('fgs', .24, 1.07, .02, .055, WHITE, 10, (1, 1, .35))

dyn('putter')                               # the grip is at the middle, the head hangs down -y and faces +x
cy('pts', 0, -.78, 0, .012, .72, M('steel3', '#cfd6de', .25, .9), 8)
striped('ptg', [(0, -.22, 0), (0, .06, 0)], .022, RED, WHITE, .07, 1, 8, .02)
bx('pth', .012, -.795, .055, .045, .06, .20, M('head', '#2b333d', .35, .6), .015, seg=2)
bx('ptf', .036, -.795, .055, .008, .05, .18, GOLD, .003)

dyn('bauble')                               # white, coloured in by the game. The middle's at the bottom
sp('bl', 0, .30, 0, .30, M('blank', '#ffffff', .2, 1), 28)
cy('blc', 0, .585, 0, .065, .06, GOLD, 14)
o = tu('blr', [(.0 + .035 * math.cos(2 * math.pi * k / 10), .67 + .035 * math.sin(2 * math.pi * k / 10), 0) for k in range(10)], .008, GOLD, kind='POLY', cyclic=True)

dyn('star')
vs, fs = [], []
for k in range(10):
    a, r = math.pi * k / 5 + math.pi / 2, .42 if k % 2 == 0 else .18
    vs.append(p3(r * math.cos(a), r * math.sin(a), 0))
vs += [p3(0, 0, .11), p3(0, 0, -.11)]
for k in range(10):
    fs += [(k, (k + 1) % 10, 10), ((k + 1) % 10, k, 11)]
mesh_ob('str', vs, fs, M('starm', '#ffd34d', .3, .6))
at((0, 0, 0), 'sc')
print('made', len(bpy.data.objects), 'things,', len(BULBS), 'bulbs,', len(TREES), 'trees')
