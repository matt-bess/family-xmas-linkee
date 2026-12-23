"""The Christmas Eve living room. Units are metres; back wall is y=0, the camera looks along +y.
Light groups: fire, tree (all fairy lights), moon (window), room (lamp, candles, soft fill)."""
import sys, math, random
sys.path.insert(0, '/home/claude/set')
from bl import *

BRAND = dict(L='#19b0e6', I='#b3238e', N='#8dc740', K='#2b2b2e', E1='#f04323', E2='#46ac4d')
ORD = ['L', 'I', 'N', 'K', 'E1', 'E2']
OSW = '/home/claude/set/fonts/Oswald-Bold.ttf'


def build(marley=None, quality=1.0):
    s = reset()
    import bl
    bl._m.clear()
    R.seed(7)
    vl = s.view_layers[0]
    for g in ('fire', 'tree', 'moon', 'room'):
        vl.lightgroups.add(name=g)
    # ------------------------------------------------ materials
    wall = mat('wall', '#21424b', .62, bump=.06, bscale=220, bdist=.001, var=.05, vscale=1.4)
    dado = mat('dado', '#1c3a43', .38, bump=.03, bscale=120, bdist=.001)
    breast = mat('breast', '#2a4f58', .6, bump=.06, bscale=220, bdist=.001, var=.05, vscale=1.2)
    plaster = mat('plaster', '#d9cdb8', .85, bump=.1, bscale=90)
    oak = mat('oak', '#8a5a33', .42, wood=True, col2='#4a2a14', scale=(1.2, 14, 14), vscale=2.2, bump=.35)
    oakd = mat('oakd', '#5b3820', .5, wood=True, col2='#2a170b', scale=(1.0, 12, 12), vscale=2.4, bump=.5)
    floorm = mat('floorm', '#7a4e2b', .3, wood=True, col2='#4c2c15', scale=(14, 1.1, 14), vscale=2.0, bump=.22, ovar=.34)
    stone = mat('stone', '#b7a88e', .75, col2='#8f8068', vscale=9, bump=.5, bscale=45, bdist=.004)
    slate = mat('slate', '#2c2f33', .45, var=.2, vscale=6, bump=.4, bscale=30, bdist=.003)
    brick = mat('brick', '#5a2c1f', .85, col2='#2a1511', vscale=16, bump=.7, bscale=70, bdist=.004)
    soot = mat('soot', '#14100e', .9, bump=.5, bscale=40)
    iron = mat('iron', '#17181a', .45, .85, bump=.2, bscale=80, bdist=.001)
    brass = mat('brass', '#d9a441', .22, 1.0)
    wax = mat('wax', '#fff1d6', .45, sss=.8, sssr=(.02, .012, .006))
    cream = mat('cream', '#f4ead6', .55)
    white = mat('white', '#f2efe8', .5)
    glass = mat('glass', '#ffffff', .02, trans=1.0, ior=1.45)
    snow = mat('snow', '#eef4fb', .7, bump=.3, bscale=30, bdist=.01, sss=.2)
    velvet = mat('velvet', '#6d1019', .75, sheen=1.0, sheenr=.35, sheent='#ff9a8a', var=.12, vscale=3)
    green = mat('greenvel', '#2f5a3a', .7, sheen=.9, sheenr=.35, sheent='#c7f0c0', var=.08, vscale=4)
    leather = mat('leather', '#7b4524', .42, col2='#5a2e15', vscale=5, bump=.35, bscale=160, bdist=.0015)
    needles = mat('needles', '#1d4a28', .5, sheen=.2)
    needles2 = mat('needles2', '#2b6237', .5, sheen=.2)
    twig = mat('twig', '#4a2f1b', .8)
    berry = mat('berry', '#c3121f', .18, coat=.6)
    warmbulb = mat('warmbulb', '#ffb35c', .3, emit='#ffb35c', estr=42)

    # ------------------------------------------------ shell
    W, H, D = 3.75, 2.92, 7.0
    # back wall in pieces around the window (x 1.72..3.08, z .98..2.42)
    wx0, wx1, wz0, wz1 = 1.78, 3.06, .98, 2.4
    for nm, x0, x1, z0, z1 in [('bw1', -W, wx0, 0, H), ('bw2', wx1, W, 0, H), ('bw3', wx0, wx1, 0, wz0), ('bw4', wx0, wx1, wz1, H)]:
        box(nm, (x1 - x0, .2, z1 - z0), ((x0 + x1) / 2, .1, (z0 + z1) / 2), wall, 0)
    for sx in (-1, 1):
        box('side%d' % sx, (.2, D, H), (sx * (W + .1), -D / 2, H / 2), wall, 0)
    box('ceil', (2 * W + .4, D, .1), (0, -D / 2, H + .05), plaster, 0)
    # floorboards
    x = -W
    i = 0
    while x < W:
        w = .15 + .03 * R.random()
        y = 0
        yy = -D
        off = R.random() * 1.6
        y1 = 0
        y0 = -off - .8
        while y1 > -D:
            b = box('fb%d' % i, (w - .004, y1 - y0 - .004, .02), (x + w / 2, (y0 + y1) / 2, -.01), floorm, .003, seg=1)
            i += 1
            y1 = y0
            y0 = y1 - (1.4 + R.random() * 1.2)
        x += w
    # panelling (dado) on the back wall, rail and skirting
    def panel_run(xa, xb, y=0.0):
        n = max(1, round((xb - xa) / .58))
        pw = (xb - xa) / n
        box('dback', (xb - xa, .02, .92), ((xa + xb) / 2, y - .01, .46), dado, 0)
        box('drail', (xb - xa, .055, .05), ((xa + xb) / 2, y - .028, .945), dado, .012)
        box('drail2', (xb - xa, .035, .025), ((xa + xb) / 2, y - .02, .905), dado, .008)
        box('skirt', (xb - xa, .035, .16), ((xa + xb) / 2, y - .02, .08), dado, .01)
        box('skirt2', (xb - xa, .045, .03), ((xa + xb) / 2, y - .024, .17), dado, .01)
        for k in range(n + 1):
            box('stile', (.085, .022, .72), (xa + k * pw, y - .025, .54), dado, .006)
        for k in range(n):
            cx = xa + (k + .5) * pw
            for z in (.22, .86):
                box('rail', (pw, .022, .08), (cx, y - .025, z), dado, .006)
            box('raised', (pw - .2, .02, .44), (cx, y - .018, .54), dado, .012)
    panel_run(-W, -1.02)
    panel_run(1.02, W)
    # crown moulding
    for a, b in ((-W, -1.0), (1.0, W)):
        box('crown', (b - a, .1, .06), ((a + b) / 2, -.05, H - .03), dado, .02)
        box('crown2', (b - a, .06, .05), ((a + b) / 2, -.03, H - .085), dado, .02)
    # ceiling beams
    for y in (-.42, -1.55, -2.7, -3.9):
        ob = box('beam', (2 * W, .2, .2), (0, y, H - .08), oakd, .02)
        disp(ob, .02, .4)

    # ------------------------------------------------ chimney breast and fireplace
    cbw = .98
    fw, fh = .47, .84       # half-width and top of the opening
    dp = -.36
    box('cbL', (cbw - fw, .36, H), (-(cbw + fw) / 2, dp / 2, H / 2), breast, .004)
    box('cbR', (cbw - fw, .36, H), ((cbw + fw) / 2, dp / 2, H / 2), breast, .004)
    box('cbT', (2 * fw, .36, H - fh), (0, dp / 2, (H + fh) / 2), breast, 0)
    # firebox lined with bricks
    def bricks(cx, cy, w, h, axis, z0=.05):
        bh, bw = .062, .2
        z = z0
        row = 0
        while z < h:
            t = -w / 2 - (bw / 2 if row % 2 else 0)
            while t < w / 2:
                a, b = max(t, -w / 2), min(t + bw, w / 2)
                if b - a > .02:
                    sz = ((b - a) - .008, .03, bh - .008)
                    p = (cx + (a + b) / 2, cy, z + bh / 2)
                    r = 0
                    if axis == 'x':
                        sz = (.03, (b - a) - .008, bh - .008)
                        p = (cx, cy + (a + b) / 2, z + bh / 2)
                    ob = box('brk', sz, p, brick, .006, seg=1)
                    ob.rotation_euler = (R.uniform(-.02, .02), R.uniform(-.02, .02), R.uniform(-.02, .02))
                t += bw
            z += bh
            row += 1
    box('fbback', (2 * fw + .1, .04, 1.1), (0, .1, .5), soot, 0)
    box('fbl', (.04, .5, 1.1), (-fw - .02, -.12, .5), soot, 0)
    box('fbr', (.04, .5, 1.1), (fw + .02, -.12, .5), soot, 0)
    box('fbt', (2 * fw + .1, .5, .04), (0, -.1, 1.04), soot, 0)
    bricks(0, .07, 2 * fw, fh + .06, 'z')
    bricks(-fw + .015, -.13, .4, fh + .06, 'x')
    bricks(fw - .015, -.13, .4, fh + .06, 'x')
    # stone surround
    for sx in (-1, 1):
        box('pil', (.2, .09, .92), (sx * (fw + .1), dp - .045, .52), stone, .012)
        box('pilb', (.25, .13, .14), (sx * (fw + .1), dp - .065, .13), stone, .014)
        box('pilc', (.25, .13, .08), (sx * (fw + .1), dp - .065, .96), stone, .014)
        box('pilp', (.12, .02, .6), (sx * (fw + .1), dp - .095, .53), stone, .01)
    box('lintel', (2 * fw + .4, .09, .2), (0, dp - .045, .94), stone, .012)
    box('key', (.16, .12, .22), (0, dp - .06, .935), stone, .014)
    box('hearth', (1.9, .62, .06), (0, dp - .27, .03), slate, .012)
    m = box('mantel', (2.2, .3, .11), (0, dp - .1, 1.24), oak, .02)
    disp(m, .012, .3)
    box('mant2', (2.05, .22, .05), (0, dp - .07, 1.165), oak, .012)
    # grate, logs and embers
    for sx in (-1, 1):
        for k in range(3):
            cyl('leg', .012, .12, (sx * .24, -.02 - k * .11, .06), iron, seg=10)
        cyl('dog', .014, .3, (sx * .27, dp - .02, .06), iron, seg=12)
        ball('dogk', .026, (sx * .27, dp - .02, .38), brass, 20)
    for k in range(9):
        cyl('bar', .008, .3, (-.24 + k * .06, dp + .02, .16), iron, rot=(-math.pi / 2, 0, 0), seg=8)
    bark = mat('bark', '#3a2418', .9, col2='#140c08', scale=(8, 1, 8), vscale=6, bump=1, bscale=22, bdist=.012)
    logend = mat('logend', '#a06a3a', .8, col2='#6e431f', vscale=20, bump=.4)
    ember = mat('ember', '#1a0a05', .9)
    # embers: noise-driven emission
    nt = ember.node_tree
    b = nt.nodes['Principled BSDF']
    ns = nt.nodes.new('ShaderNodeTexNoise')
    ns.inputs['Scale'].default_value = 34
    ns.inputs['Detail'].default_value = 5
    cr = nt.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].position = .5
    cr.color_ramp.elements[0].color = (0, 0, 0, 1)
    cr.color_ramp.elements[1].position = .68
    cr.color_ramp.elements[1].color = (1, .22, .03, 1)
    nt.links.new(ns.outputs['Fac'], cr.inputs['Fac'])
    nt.links.new(cr.outputs['Color'], b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = 9
    for (x0, y0, z0, rr, ln, az, tl) in [(-.02, -.1, .22, .062, .62, .08, .03), (.05, -.23, .215, .055, .56, -.12, -.04), (-.03, -.17, .315, .052, .5, .32, .08), (.08, -.12, .39, .042, .4, -.5, .16)]:
        prof = [(0, 0), (rr * .96, 0), (rr, .01), (rr * 1.02, ln * .5), (rr, ln - .01), (rr * .96, ln), (0, ln)]
        o = lathe('log', prof, bark, 28, (x0 - math.cos(az) * ln / 2, y0 - math.sin(az) * ln / 2, z0 - math.sin(tl) * ln / 2), (0, math.pi / 2 - tl, az), wob=.12)
        o.lightgroup = 'fire'
    for k in range(90):
        a = R.random() * 2 * math.pi
        r = abs(R.gauss(0, .12))
        o = ball('emb', .016 + .018 * R.random(), (r * math.cos(a) * 1.7, -.15 + r * math.sin(a) * .7, .085 + .06 * math.exp(-r * 6) + .02 * R.random()), ember, 8, scale=(1, 1, .7), rot=(R.random() * 3, R.random() * 3, 0))
        o.lightgroup = 'fire'
    # log basket beside the hearth
    for k in range(9):
        lx = -.86 + (k % 3) * .105 + (.05 if k // 3 == 1 else 0)
        lz = .12 + (k // 3) * .095
        o = lathe('blog', [(0, 0), (.05, 0), (.05, .34), (0, .34)], bark, 20, (lx, -.52 - R.random() * .02, lz), (math.pi / 2, 0, 0), wob=.15)
        o2 = cyl('bend', .044, .004, (lx, -.865 - .02, lz), logend, rot=(-math.pi / 2, 0, 0), seg=20)

    # ------------------------------------------------ fir branch used for tree, garland and wreath
    def branch(name, ln, dens, nl, mm, droop=0.0, seed=1):
        rr = random.Random(seed)
        vs, fs = [], []
        def needle(p, d, up, L):
            side = d.cross(up)
            if side.length < 1e-4:
                side = Vector((1, 0, 0))
            side.normalize()
            w = .0011
            i0 = len(vs)
            vs.extend([p - side * w, p + side * w, p + d * L])
            fs.append((i0, i0 + 1, i0 + 2))
        def stem(p0, dr, L, lv):
            n = int(L * dens)
            for k in range(n):
                t = (k + rr.random()) / n
                p = p0 + dr * (L * t) + Vector((0, 0, -droop * (L * t) ** 2))
                a = rr.random() * 2 * math.pi
                u = dr.orthogonal().normalized()
                v = dr.cross(u)
                rad = u * math.cos(a) + v * math.sin(a)
                d = (dr * .75 + rad * .85).normalized()
                needle(p, d, rad.cross(dr), nl * (1 - .35 * t) * rr.uniform(.8, 1.15))
            # twig as a thin 3-sided prism
            i0 = len(vs)
            u = dr.orthogonal().normalized()
            v = dr.cross(u)
            for q, w in ((p0, .003), (p0 + dr * L + Vector((0, 0, -droop * L * L)), .0008)):
                for a in (0, 2.1, 4.2):
                    vs.append(q + (u * math.cos(a) + v * math.sin(a)) * w)
            for a in range(3):
                b2 = (a + 1) % 3
                fs.append((i0 + a, i0 + b2, i0 + 3 + b2, i0 + 3 + a))
            if lv:
                m2 = int(L / .055)
                for k in range(m2):
                    t = .14 + .8 * (k + .5) / m2
                    sg = 1 if k % 2 else -1
                    p = p0 + dr * (L * t) + Vector((0, 0, -droop * (L * t) ** 2))
                    dd = (dr + Vector((0, sg * .95, rr.uniform(-.15, .2)))).normalized()
                    stem(p, dd, L * .42 * (1.1 - t), lv - 1)
        stem(Vector((0, 0, 0)), Vector((1, 0, 0)), ln, 1)
        ob = mesh_ob(name, vs, fs, mm)
        ob.hide_render = True
        return ob
    br = [branch('br%d' % k, 1.0, 420, .042, [needles, needles2][k % 2], .16, k + 3) for k in range(4)]
    brs = [branch('brs%d' % k, .3, 900, .026, [needles, needles2][k % 2], .1, k + 13) for k in range(3)]

    def bulb_at(p, c=None, r=.0075):
        o = ball('fl', r, p, c or warmbulb, 8)
        o.lightgroup = 'tree'
        BULBS.append((*p, 0 if c is None else 1))
        return o
    global BULBS
    BULBS = []

    # ------------------------------------------------ the tree
    tx, ty, th, tr = -2.28, -1.02, 2.42, .98
    lathe('trunk', [(0, 0), (.055, 0), (.045, 1), (.012, th), (0, th)], twig, 14, (tx, ty, .1))
    lathe('pot', [(0, 0), (.2, 0), (.215, .02), (.25, .3), (.265, .3), (.265, .33), (.235, .33), (.22, .28), (0, .28)], mat('pot', '#8c2f1f', .7, bump=.4, bscale=30), 40, (tx, ty, 0))
    nlay = 26
    for k in range(nlay):
        t = k / (nlay - 1)
        z = .42 + t * (th - .5)
        ln = tr * (1 - t) ** .86 + .07
        nb = int(15 - 8 * t)
        for j in range(nb):
            a = 2 * math.pi * (j + .5 * (k % 2) + R.uniform(-.2, .2)) / nb + k * .7
            tilt = .06 + .55 * t + R.uniform(-.1, .1)
            sc = ln * R.uniform(.86, 1.08)
            inst(R.choice(br), (tx, ty, z), (R.uniform(-.3, .3), -tilt + .28 * (1 - t), a), (sc, max(.55, sc) * .95, max(.6, sc)))
    # lights spiral round it
    bm_cols = {}
    def baub(col, rough=.12, metal=1.0):
        key = col + str(rough)
        if key not in bm_cols:
            bm_cols[key] = mat('bb' + key, col, rough, metal, coat=.5)
        return bm_cols[key]
    def surf(t, a, out=1.0):
        rad = (tr * (1 - t) ** .86 + .05) * out
        z = .40 + t * (th - .5) - .10 * (1 - t)
        return (tx + rad * math.cos(a), ty + rad * math.sin(a), z)
    NL = 330
    for k in range(NL):
        t = 1 - math.sqrt(1 - (k / NL) * .985)
        a = k * 2.399963 * 1.0 + R.uniform(-.1, .1)
        bulb_at(surf(t, a, R.uniform(.78, .97)), r=.0068)
    cols = ['#19b0e6', '#b3238e', '#8dc740', '#f04323', '#46ac4d', '#ffd23f', '#d8d8dc', '#c3121f']
    for k in range(84):
        t = 1 - math.sqrt(1 - ((k + .5) / 84) * .97)
        a = k * 2.399963 + .8
        r = R.uniform(.026, .046) * (1 - .35 * t)
        p = surf(t, a, R.uniform(.86, .99))
        c = cols[k % 8]
        ball('baub', r, (p[0], p[1], p[2] - .05), baub(c, .1 if k % 3 else .42), 28)
        cyl('cap', r * .22, r * .3, (p[0], p[1], p[2] - .05 + r * .93), brass, seg=12)
    # star
    sv, sf = [], []
    for k in range(10):
        a = math.pi / 2 + k * math.pi / 5
        rr = .13 if k % 2 == 0 else .055
        sv.append((rr * math.cos(a), 0, rr * math.sin(a)))
    sv += [(0, -.035, 0), (0, .035, 0)]
    for k in range(10):
        sf += [(k, (k + 1) % 10, 10), ((k + 1) % 10, k, 11)]
    st = mesh_ob('star', sv, sf, mat('starm', '#ffd36b', .25, .6, emit='#ffc04d', estr=5), False, (tx, ty, th + .14))
    st.lightgroup = 'tree'
    BULBS.append((tx, ty, th + .14, 2))
    point('treeglow1', (tx + .15, ty - .45, 1.1), 4, (1, .62, .28), 'tree', .3)
    point('treeglow2', (tx, ty - .3, 1.8), 1.6, (1, .62, .28), 'tree', .2)

    # ------------------------------------------------ garland, wreath
    def garland(p0, p1, sag, n, lights=True, scale=1.0, berries=True):
        for k in range(n):
            t = (k + .5) / n
            x = p0[0] + (p1[0] - p0[0]) * t
            y = p0[1] + (p1[1] - p0[1]) * t
            z = p0[2] + (p1[2] - p0[2]) * t - sag * 4 * t * (1 - t)
            for q in range(2):
                inst(R.choice(brs), (x, y + R.uniform(-.015, .015), z), (R.uniform(0, 6.28), R.uniform(-.55, .55), R.choice((0, math.pi)) + R.uniform(-.6, .6)), scale * R.uniform(.55, .85))
            if berries and k % 3 == 0:
                for q in range(3):
                    ball('berry', .009, (x + R.uniform(-.03, .03), y - .035 + R.uniform(-.015, .01), z + R.uniform(-.025, .03)), berry, 12)
            if lights and k % 2 == 0:
                bulb_at((x + R.uniform(-.02, .02), y - .045 + R.uniform(-.01, .01), z + R.uniform(-.03, .03)), r=.006)
    gy = dp - .24
    for a, b in ((-1.1, -.37), (-.37, .37), (.37, 1.1)):
        garland((a, gy, 1.285), (b, gy, 1.285), .075, 26)
    garland((-1.1, gy, 1.28), (-1.13, gy, .72), 0, 18)
    garland((1.1, gy, 1.28), (1.13, gy, .72), 0, 18)
    red = mat('ribbon', '#b5101c', .38, sheen=.5, bump=.1, bscale=200, bdist=.0008)
    def bow(p, sc=1.0, mm=None, coll=None):
        mm = mm or red
        for sg in (-1, 1):
            tube('bowl', [(0, 0, 0), (sg * .07 * sc, -.012 * sc, .045 * sc), (sg * .115 * sc, -.015 * sc, .012 * sc), (sg * .07 * sc, -.012 * sc, -.028 * sc), (0, 0, 0)], .011 * sc, mm, loc=p).scale = (1, 1, 1)
            tube('bowt', [(0, 0, 0), (sg * .035 * sc, -.012 * sc, -.07 * sc), (sg * .06 * sc, -.008 * sc, -.15 * sc)], .009 * sc, mm, loc=p)
        ball('bowk', .02 * sc, (p[0], p[1] - .014 * sc, p[2]), mm, 16, scale=(1, .8, .9))
    for x in (-1.1, -.37, .37, 1.1):
        bow((x, gy - .06, 1.29), .8)
    # wreath over the mantel
    wc = (0, dp - .07, 2.02)
    for k in range(96):
        a = 2 * math.pi * k / 96
        rr = .29 + R.uniform(-.03, .03)
        inst(R.choice(brs), (wc[0] + rr * math.cos(a), wc[1] + R.uniform(-.02, .02), wc[2] + rr * math.sin(a)), (R.uniform(0, 6.28), -a - math.pi / 2 + R.uniform(-.5, .5), R.uniform(-.3, .3)), R.uniform(.5, .8))
        if k % 4 == 0:
            bulb_at((wc[0] + rr * math.cos(a), wc[1] - .05, wc[2] + rr * math.sin(a)), r=.006)
        if k % 8 == 3:
            for q in range(3):
                ball('berry', .011, (wc[0] + rr * math.cos(a) + R.uniform(-.02, .02), wc[1] - .05, wc[2] + rr * math.sin(a) + R.uniform(-.02, .02)), berry, 12)
    bow((0, wc[1] - .05, wc[2] - .29), 1.7)

    # ------------------------------------------------ things on the mantel
    flame = mat('flame', '#ffb04a', .5, emit='#ffb04a', estr=30)
    def candle(p, h, r=.018):
        lathe('holder', [(0, 0), (.036, 0), (.036, .006), (.012, .014), (.009, .05), (.024, .062), (.024, .072), (0, .072)], brass, 28, p)
        cyl('wax', r, h, (p[0], p[1], p[2] + .07), wax, seg=24, bevel=.003)
        o = lathe('flame', [(0, 0), (.0055, .008), (.006, .014), (.003, .03), (0, .04)], flame, 12, (p[0], p[1], p[2] + .078 + h))
        o.lightgroup = 'room'
        FLAMES.append((p[0], p[1], p[2] + .095 + h))
        point('cl', (p[0], p[1], p[2] + .11 + h), .55, (1, .6, .26), 'room', .012)
    global FLAMES
    FLAMES = []
    mz = 1.298
    my = dp - .1
    for x, h in ((-.92, .2), (-.8, .13), (.82, .13), (.94, .2)):
        candle((x, my, mz), h)
    # little ceramic houses with lit windows
    win = mat('win', '#ffcf7a', .5, emit='#ffb951', estr=7)
    def house(x, w, h, col, roofcol):
        mm = mat('hs' + col, col, .3, coat=.5)
        rf = mat('rf' + roofcol, roofcol, .35, coat=.5)
        d = .07
        box('hbody', (w, d, h), (x, my + .02, mz + h / 2), mm, .004)
        v = [(-w / 2 - .008, -d / 2 - .008, 0), (w / 2 + .008, -d / 2 - .008, 0), (w / 2 + .008, d / 2 + .008, 0), (-w / 2 - .008, d / 2 + .008, 0), (0, -d / 2 - .008, w * .62), (0, d / 2 + .008, w * .62)]
        o = mesh_ob('roof', v, [(0, 1, 4), (2, 3, 5), (1, 2, 5, 4), (3, 0, 4, 5), (0, 3, 2, 1)], rf, False, (x, my + .02, mz + h))
        box('snowcap', (.012, d + .02, .008), (x, my + .02, mz + h + w * .62), snow, .004)
        nx = 2 if w < .09 else 3
        for i in range(nx):
            for j in range(max(1, int(h / .055))):
                o = box('w', (.013, .003, .02), (x + (i - (nx - 1) / 2) * w / nx, my + .02 - d / 2 - .001, mz + .028 + j * .045), win, 0)
                o.lightgroup = 'room'
    house(-.52, .1, .13, '#efe7d6', '#a8322a')
    house(-.39, .08, .17, '#7fb0b8', '#e8e3d8')
    house(-.27, .09, .11, '#d7685a', '#3e4a50')
    house(.3, .09, .14, '#e3c37a', '#7a2f28')
    house(.42, .08, .1, '#efe7d6', '#476a4c')
    house(.54, .1, .16, '#86a78a', '#efe7d6')
    # carriage clock at five to midnight
    box('clk', (.14, .08, .19), (0, my + .02, mz + .1), brass, .012)
    cyl('clkf', .052, .006, (0, my - .02, mz + .115), cream, rot=(math.pi / 2, 0, 0), seg=40)
    for ang, ln, w in ((-30, .036, .004), (-2.5, .025, .005)):
        a = math.radians(ang)
        box('hand', (w, .002, ln), (math.sin(a) * ln / 2, my - .028, mz + .115 + math.cos(a) * ln / 2), iron, 0, rot=(0, a, 0))
    # stockings: six, in the letter colours, L I N K E E on the cuffs
    def stocking(x, key):
        col = BRAND[key]
        km = mat('knit' + key, col, .85, weave=95, wbump=.9, sheen=.6, sheenr=.5)
        kc = mat('cuff', '#f5efe4', .9, weave=70, wbump=1, sheen=.7, sheenr=.5)
        out = [(-.05, 0), (.05, 0), (.052, -.14), (.05, -.2), (.075, -.235), (.115, -.262), (.128, -.295), (.108, -.325), (.06, -.335), (.0, -.325), (-.045, -.29), (-.057, -.235), (-.052, -.14)]
        vs, fs = [], []
        n = len(out)
        for y in (-.016, .016):
            vs += [(px, y, pz) for px, pz in out]
        fs.append(tuple(range(n - 1, -1, -1)))
        fs.append(tuple(range(n, 2 * n)))
        for i in range(n):
            j = (i + 1) % n
            fs.append((i, j, n + j, n + i))
        o = mesh_ob('stk', vs, fs, km, True, (x, gy - .035, 1.195), (.05, R.uniform(-.06, .06), 0))
        bv = o.modifiers.new('b', 'BEVEL')
        bv.width = .012
        bv.segments = 3
        bv.angle_limit = math.radians(50)
        bv.limit_method = 'ANGLE'
        cf = box('cuff', (.118, .052, .062), (x, gy - .037, 1.172), kc, .02, rot=(.05, 0, 0), seg=4)
        text('stl', key[0], .06, (x, gy - .066, 1.17), mat('stlt' + key, col, .8), OSW, .002, .0006)
        tube('loop', [(x - .045, gy - .03, 1.2), (x - .05, gy - .01, 1.235), (x - .045, gy + .0, 1.2)], .004, kc)
    for i, k in enumerate(ORD):
        stocking(-.8 + i * .32, k)

    # ------------------------------------------------ window and the snowy night outside
    fr = mat('winframe', '#efeae0', .4, coat=.2)
    ww, wh = wx1 - wx0, wz1 - wz0
    wcx, wcz = (wx0 + wx1) / 2, (wz0 + wz1) / 2
    for sx in (-1, 1):
        box('jamb', (.09, .1, wh + .16), (wcx + sx * (ww / 2 + .02), -.03, wcz), fr, .01)
        box('rev', (.02, .26, wh), (wcx + sx * (ww / 2 - .01), .1, wcz), fr, 0)
    box('head', (ww + .24, .12, .12), (wcx, -.04, wz1 + .05), fr, .012)
    box('sill', (ww + .3, .22, .05), (wcx, -.07, wz0 - .03), fr, .014)
    sash = .045
    for sx in (-1, 1):
        box('sv', (sash, .04, wh), (wcx + sx * (ww / 2 - sash / 2 - .015), .12, wcz), fr, .006)
    for z in (wz0 + .03, wz1 - .03, wcz + .02):
        box('sh', (ww, .045, sash if z != wcz + .02 else .055), (wcx, .12, z), fr, .006)
    for sx in (-1, 1):
        box('mun', (.022, .03, wh), (wcx + sx * ww / 6.3, .12, wcz), fr, .004)
    # snow piled on the sill and glazing bars outside
    for (x, w, z, h) in [(wcx, ww - .06, wz0 + .055, .055), (wcx - .3, .5, wz0 + .075, .06), (wcx + .02, ww - .1, wcz + .058, .02)]:
        o = ball('sn', 1, (x, .16, z), snow, 32, scale=(w / 2, .05, h))
    PANES.clear()
    gx = [wx0 + .05, wcx - ww / 6.3 - .011, wcx - ww / 6.3 + .011, wcx + ww / 6.3 - .011, wcx + ww / 6.3 + .011, wx1 - .05]
    for i in range(3):
        for z0, z1 in ((wz0 + .055, wcz - .008), (wcz + .05, wz1 - .052)):
            PANES.append((gx[2 * i], gx[2 * i + 1], z0, z1, .13))
    # outside
    night = mat('night', '#000000', 1, emit='#16315f', estr=.55)
    nt = night.node_tree
    em = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sp = nt.nodes.new('ShaderNodeSeparateXYZ')
    cr = nt.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].position = .2
    cr.color_ramp.elements[0].color = srgb('#5a86c9')
    cr.color_ramp.elements[1].position = .75
    cr.color_ramp.elements[1].color = srgb('#0a1838')
    nt.links.new(tc.outputs['Generated'], sp.inputs['Vector'])
    nt.links.new(sp.outputs['Y'], cr.inputs['Fac'])
    nt.links.new(cr.outputs['Color'], em.inputs['Emission Color'])
    o = mesh_ob('sky', [(-12, 0, -2), (22, 0, -2), (22, 0, 12), (-12, 0, 12)], [(0, 1, 2, 3)], night, False, (0, 16, 0))
    # generated Y runs 0..1 with height on this plane once we swap axes
    nt.links.new(sp.outputs['Z'], cr.inputs['Fac'])
    o.lightgroup = 'moon'
    gv, gf = [], []
    nx, ny = 46, 34
    for j in range(ny):
        for i2 in range(nx):
            X, Y = -8 + 24 * i2 / (nx - 1), .4 + 15 * j / (ny - 1)
            gv.append((X, Y, .1 + .35 * noise.noise(Vector((X * .3, Y * .3, 0))) + .05 * Y))
    for j in range(ny - 1):
        for i2 in range(nx - 1):
            a = j * nx + i2
            gf.append((a, a + 1, a + nx + 1, a + nx))
    mesh_ob('ground', gv, gf, snow, True)
    snowtip = mat('snowtip', '#cfe0f0', .8, sss=.1)
    for (X, Y, hh) in [(3.55, 5.2, 2.9), (6.25, 6.1, 2.5), (9.35, 11.4, 3.7), (5.35, 12.8, 3.0), (8.2, 14.4, 3.4), (10.4, 13.6, 4.0), (6.4, 14.8, 2.8)]:
        zb = .3 + .05 * Y
        nl = 13
        for k in range(nl):
            t = k / (nl - 1)
            r = hh * .26 * (1 - t) ** .9 + .05
            z = zb + .22 + t * hh * .92
            o = lathe('xt', [(0, r * .95), (r * .35, r * .62), (r * .7, r * .3), (r * .96, .02), (r, -.03), (r * .8, .02), (0, .22 * r)], needles, 44, (X, Y, z), (0, 0, R.random() * 6), wob=.34)
            o = lathe('xs', [(0, r * 1.0), (r * .34, r * .69), (r * .66, r * .4), (r * .86, r * .17), (r * .7, r * .26), (0, r * .7)], snowtip, 44, (X, Y, z + .02), (0, 0, R.random() * 6), wob=.42)
    # a cottage with its lights on
    cot = mat('cot', '#8a7a68', .9)
    box('cott', (1.5, 1, .9), (7.35, 10.8, 1.0), cot, 0)
    v = [(-.9, -.65, 0), (.9, -.65, 0), (.9, .65, 0), (-.9, .65, 0), (-.9, 0, .75), (.9, 0, .75)]
    mesh_ob('croof', v, [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)], snow, False, (7.35, 10.8, 1.45))
    box('chim', (.2, .2, .6), (7.8, 10.8, 2.15), cot, 0)
    for dx in (-.45, 0, .45):
        o = box('cw', (.2, .02, .26), (7.35 + dx, 10.29, 1.05), mat('cwin', '#ffb951', .5, emit='#ffa63d', estr=5), 0)
        o.lightgroup = 'moon'
    area('moonL', (4.6, 3.2, 4.6), (1.4, -2.2, .3), .7, 420, (.42, .6, 1), 'moon')
    area('moonsky', (wcx, 1.2, 2.6), (wcx - .5, -2, 1), 1.6, 26, (.35, .52, 1), 'moon')
    sd = bpy.data.lights.new('moonsun', 'SUN')
    sd.energy = .55
    sd.color = (.5, .66, 1)
    sd.angle = .03
    so = bpy.data.objects.new('moonsun', sd)
    so.rotation_euler = (math.radians(52), math.radians(8), math.radians(30))
    link(so)
    so.lightgroup = 'moon'
    # curtains
    def curtain(x0, x1, folds, m):
        nx, nz = 90, 24
        vs, fs = [], []
        for j in range(nz + 1):
            t = j / nz
            z = 2.56 * (1 - t) + .02 * t
            pinch = 1 - .34 * math.exp(-((z - 1.12) / .28) ** 2)
            for i in range(nx + 1):
                u = i / nx
                xm = x0 if abs(x0) < abs(x1) and False else (x0 + x1) / 2
                X = xm + (x0 + (x1 - x0) * u - xm) * pinch
                ph = u * folds * 2 * math.pi
                Y = -.16 + .042 * math.sin(ph + .3 * math.sin(z * 2.2)) + .012 * math.sin(ph * 2.3 + z)
                vs.append((X, Y, z))
        for j in range(nz):
            for i in range(nx):
                a = j * (nx + 1) + i
                fs.append((a, a + 1, a + nx + 2, a + nx + 1))
        o = mesh_ob('curt', vs, fs, m, True)
        sd = o.modifiers.new('s', 'SOLIDIFY')
        sd.thickness = .006
    curtain(1.40, 1.86, 5, velvet)
    curtain(2.99, 3.46, 5, velvet)
    cyl('pole', .016, 2.3, (1.28, -.16, 2.6), brass, rot=(0, math.pi / 2, 0), seg=20)
    for x in (1.26, 3.6):
        ball('fin', .036, (x, -.16, 2.6), brass, 20)
    for x0, x1 in ((1.46, 1.8), (3.05, 3.4)):
        tube('tie', [((x0 + x1) / 2 - .17, -.15, 1.13), ((x0 + x1) / 2, -.235, 1.1), ((x0 + x1) / 2 + .17, -.15, 1.13)], .014, brass)

    # ------------------------------------------------ picture frames either side of the chimney (photos are added live)
    FR = [(1.2, 2.13, .3, .24), (1.2, 1.76, .24, .3), (1.2, 1.33, .3, .24), (-1.27, 1.95, .24, .3), (-1.27, 1.5, .3, .24)]
    mt = mat('mount', '#efe9dc', .9)
    dk = mat('photo', '#101417', .35, coat=.8)
    for k, (x, z, w, h) in enumerate(FR):
        for sx in (-1, 1):
            box('pf', (.022, .025, h + .044), (x + sx * (w / 2 + .011), -.016, z), [brass, oakd, brass, oakd, brass][k], .005)
        for sz in (-1, 1):
            box('pf', (w + .044, .025, .022), (x, -.016, z + sz * (h / 2 + .011)), [brass, oakd, brass, oakd, brass][k], .005)
        box('pm', (w, .004, h), (x, -.008, z), mt, 0)
        box('pp', (w - .05, .004, h - .05), (x, -.0105, z), dk, 0)

    # ------------------------------------------------ rug, armchair, side table
    rm = mat('rug', '#8e1f22', .95, sheen=.7, sheenr=.6, bump=1, bscale=240, bdist=.006)
    nt = rm.node_tree
    b = nt.nodes['Principled BSDF']
    # pattern painted in object space: borders and a field of little stars
    tc = nt.nodes.new('ShaderNodeTexCoord')
    vm = nt.nodes.new('ShaderNodeTexVoronoi')
    vm.inputs['Scale'].default_value = 7.5
    vm.inputs['Randomness'].default_value = 0
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Rotation'].default_value = (0, 0, math.pi / 4)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    nt.links.new(mp.outputs['Vector'], vm.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.interpolation = 'CONSTANT'
    e = cr.color_ramp.elements
    e[0].position = 0
    e[0].color = srgb('#e8d9b5')
    e[1].position = .17
    e[1].color = srgb('#1d3a44')
    x = e.new(.27)
    x.color = srgb('#e8d9b5')
    x = e.new(.31)
    x.color = srgb('#8a1c20')
    nt.links.new(vm.outputs['Distance'], cr.inputs['Fac'])
    nt.links.new(cr.outputs['Color'], b.inputs['Base Color'])
    rcx, rcy, rw, rd = .02, -1.95, 2.7, 1.62
    r0 = box('rug', (rw - .3, rd - .3, .022), (rcx, rcy, .012), rm, .006)
    bd1 = mat('rugb1', '#1d3a44', .95, sheen=.6, bump=1, bscale=240, bdist=.006)
    bd2 = mat('rugb2', '#e8d9b5', .95, sheen=.6, bump=1, bscale=240, bdist=.006)
    bd3 = mat('rugb3', '#8a1c20', .95, sheen=.6, bump=1, bscale=240, bdist=.006)
    box('rugo', (rw, rd, .020), (rcx, rcy, .0105), bd1, .006)
    box('rugo2', (rw - .1, rd - .1, .021), (rcx, rcy, .011), bd2, .006)
    box('rugo3', (rw - .14, rd - .14, .0215), (rcx, rcy, .0113), bd3, .006)
    fv, ff = [], []
    for k in range(260):
        for sx in (-1, 1):
            y = rcy - rd / 2 + rd * (k + R.random() * .5) / 260
            i0 = len(fv)
            x0 = rcx + sx * rw / 2
            q = R.uniform(-.02, .02)
            fv += [(x0, y - .0016, .012), (x0, y + .0016, .012), (x0 + sx * .055, y + q, .003)]
            ff.append((i0, i0 + 1, i0 + 2))
    mesh_ob('fringe', fv, ff, bd2)

    # armchair
    def soft(name, size, loc, m, bev, rot=(0, 0, 0), puff=0):
        o = box(name, size, loc, m, bev, rot, seg=5)
        return o
    ax, ay, az = 2.02, -1.5, 0
    ar = math.radians(-32)
    def P(x, y, z):
        c, s2 = math.cos(ar), math.sin(ar)
        return (ax + x * c - y * s2, ay + x * s2 + y * c, z)
    soft('seatb', (.72, .74, .26), P(0, 0, .27), leather, .06, (0, 0, ar))
    soft('cush', (.56, .6, .17), P(0, -.06, .45), leather, .07, (0, 0, ar))
    soft('backr', (.74, .2, .74), P(0, .33, .66), leather, .09, (-.16, 0, ar))
    for sx in (-1, 1):
        soft('arm', (.17, .74, .3), P(sx * .4, -.02, .5), leather, .075, (0, 0, ar))
        soft('wing', (.13, .3, .5), P(sx * .37, .24, .84), leather, .06, (-.12, 0, ar))
        for sy in (-1, 1):
            cyl('leg', .022, .15, P(sx * .3, sy * .3, 0), oakd, seg=14, r2=.03)
    # buttons
    for bx in (-.2, 0, .2):
        for bz in (.66, .84):
            ball('btn', .016, P(bx, .222 + (bz - .66) * .16, bz), leather, 12, scale=(1, .5, 1))
    # cushion with a knitted star, and a tartan throw over the arm
    ck = mat('cushk', '#efe7d8', .9, weave=60, wbump=1, sheen=.6)
    cv, cf = [], []
    nq = 22
    for sgn in (-1, 1):
        for j in range(nq + 1):
            for i in range(nq + 1):
                u, v = 2 * i / nq - 1, 2 * j / nq - 1
                pin = 1 - .09 * (1 - abs(u) ** 3) * 0 - .07 * (abs(u * v)) ** 2
                puff = (max(0, 1 - u ** 4) * max(0, 1 - v ** 4)) ** .5
                cv.append((u * .2 * (1 - .07 * (1 - v * v)), sgn * .075 * puff, v * .2 * (1 - .07 * (1 - u * u))))
    for sgn in range(2):
        o0 = sgn * (nq + 1) ** 2
        for j in range(nq):
            for i in range(nq):
                a = o0 + j * (nq + 1) + i
                q = (a, a + 1, a + nq + 2, a + nq + 1)
                cf.append(q if sgn == 0 else q[::-1])
    mesh_ob('cushion', cv, cf, ck, True, P(-.03, .13, .7), (-.3, .14, ar))
    text('cl', 'L', .21, P(-.055, .058, .705), mat('cush_l', BRAND['L'], .85), OSW, .004, .002, rot=(math.pi / 2 - .3, .14, ar))
    # side table, lamp, mince pie, sherry and a carrot for Rudolph
    sx0, sy0 = 2.86, -1.02
    cyl('stt', .24, .025, (sx0, sy0, .56), oak, seg=48, bevel=.006)
    cyl('stp', .022, .54, (sx0, sy0, .02), oakd, seg=20)
    cyl('stf', .16, .025, (sx0, sy0, 0), oakd, seg=40, bevel=.008, r2=.13)
    lathe('lampb', [(0, 0), (.06, 0), (.062, .01), (.03, .03), (.055, .09), (.06, .13), (.035, .19), (.012, .22), (.012, .3), (0, .3)], mat('lampc', '#1f6f7d', .15, coat=1), 40, (sx0 + .06, sy0 + .07, .585))
    shade = mat('shade', '#f6e2bd', .8, trans=.0, emit='#ffbe73', estr=1.4)
    o = lathe('shade', [(.15, 0), (.105, .19), (.103, .19), (.148, 0)], shade, 48, (sx0 + .06, sy0 + .07, .82))
    o.lightgroup = 'room'
    point('lampL', (sx0 + .06, sy0 + .07, .9), 9, (1, .68, .36), 'room', .05)
    cyl('plate', .085, .008, (sx0 - .1, sy0 - .07, .585), white, seg=40, bevel=.003, r2=.095)
    lathe('mpie', [(0, 0), (.028, 0), (.037, .02), (.039, .022), (.03, .026), (0, .028)], mat('pastry', '#d9a35c', .6, col2='#b97a35', vscale=40), 28, (sx0 - .12, sy0 - .08, .593))
    lathe('carrot', [(0, 0), (.004, .004), (.014, .09), (.012, .11), (0, .113)], mat('carrot', '#ee7a1c', .5, bump=.4), 16, (sx0 - .03, sy0 - .11, .605), (0, math.pi / 2, .5))
    lathe('sherry', [(0, 0), (.026, 0), (.026, .002), (.003, .006), (.003, .045), (.02, .062), (.022, .09), (.0205, .09), (.0185, .064), (0, .05)], glass, 32, (sx0 - .15, sy0 + .06, .585))
    lathe('sherryl', [(0, .051), (.0175, .064), (.0185, .078), (0, .078)], mat('sherryl', '#a8541a', .05, trans=.8), 32, (sx0 - .15, sy0 + .06, .585))

    # ------------------------------------------------ Marley's leaves and ball
    lfc = ['#c4611b', '#a8431a', '#d98a24', '#8a4a1e', '#c98a2e']
    LV = [(-.1, -1.36), (.02, -1.52), (-.24, -1.5), (1.18, -1.42), (1.3, -1.6), (.92, -1.68), (-.42, -1.3), (.3, -1.74), (1.46, -1.38), (.62, -1.8), (-.02, -1.18)]
    for k, (x, y) in enumerate(LV):
        lm = mat('leaf%d' % (k % 5), lfc[k % 5], .6, var=.25, vscale=30)
        lv, lf = [], []
        n = 18
        sz = R.uniform(.045, .065)
        for i in range(n + 1):
            t = i / n
            w = sz * .52 * math.sin(math.pi * t) ** .8 * (1 + .28 * math.cos(t * math.pi * 7))
            zc = .014 * math.sin(math.pi * t) + .01 * t
            lv += [(t * sz * 1.6 - sz * .8, -w, zc + .012 * R.random()), (t * sz * 1.6 - sz * .8, 0, zc * .6), (t * sz * 1.6 - sz * .8, w, zc + .012 * R.random())]
        for i in range(n):
            a = 3 * i
            lf += [(a, a + 1, a + 4, a + 3), (a + 1, a + 2, a + 5, a + 4)]
        mesh_ob('leaf', lv, lf, lm, True, (x, y, .026), (R.uniform(-.2, .2), R.uniform(-.15, .15), R.uniform(0, 6.28)))
    ball('tennis', .033, (1.36, -1.22, .035), mat('tennis', '#c9dc3a', .95, sheen=1, bump=1, bscale=300, bdist=.004), 28)

    # ------------------------------------------------ presents
    PR = [(-1.72, -1.75, .34, .28, .2, 'E1', .3), (-2.12, -1.95, .3, .3, .3, 'L', -.2), (-2.62, -1.85, .36, .26, .22, 'I', .12), (-2.0, -1.62, .22, .22, .16, 'N', .5), (-1.45, -1.32, .24, .2, .26, 'E2', -.3), (-2.9, -1.4, .3, .3, .36, 'gold', .1), (-1.64, -1.72, .2, .18, .12, 'K', .7)]
    zz = {6: .2}
    for k, (x, y, w, d, h, c, a) in enumerate(PR):
        col = '#e0b04a' if c == 'gold' else BRAND[c]
        z0 = zz.get(k, 0)
        pm = mat('wrap' + c, col, .32, .15 if c != 'gold' else .7, coat=.35, bump=.12, bscale=14, bdist=.004)
        rb = mat('rib' + ('w' if k % 2 else 'g'), '#f4f0e6' if k % 2 else '#e3b445', .3, .0 if k % 2 else .8)
        box('gift', (w, d, h), (x, y, z0 + h / 2), pm, .008, (0, 0, a))
        box('rb1', (w + .004, .028, h + .004), (x, y, z0 + h / 2), rb, .002, (0, 0, a))
        box('rb2', (.028, d + .004, h + .004), (x, y, z0 + h / 2), rb, .002, (0, 0, a))
        for q in range(4):
            b2 = a + math.pi / 4 + q * math.pi / 2
            tube('gb', [(0, 0, 0), (.05 * math.cos(b2), .05 * math.sin(b2), .045), (.085 * math.cos(b2 + .25), .085 * math.sin(b2 + .25), .028), (.04 * math.cos(b2 + .3), .04 * math.sin(b2 + .3), .006), (0, 0, 0)], .0085, rb, loc=(x, y, z0 + h + .006))

    # ------------------------------------------------ lights
    area('fire1', (0, -.14, .3), (0, -3, .55), .5, 95, (1, .36, .09), 'fire', .3)
    area('fire2', (0, -.2, .34), (0, -.3, 3), .4, 14, (1, .33, .08), 'fire', .2)
    point('fire3', (.05, -.3, .42), 16, (1, .38, .1), 'fire', .1)
    area('fill', (-1.6, -5.6, 2.7), (0, -.6, 1.1), 2.4, 120, (1, .82, .62), 'room')
    area('fill2', (2.6, -5.2, 2.2), (1.4, -1, 1), 1.6, 34, (.8, .86, 1), 'room')

    if marley:
        marley()

    # world: almost black, a touch of blue
    w = bpy.data.worlds.new('w')
    s.world = w
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (.012, .018, .03, 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = .4
    w.lightgroup = 'room'
    return s


PANES = []


def camera(s, loc=(0, -5.6, 1.95), tgt=(0, 0, 1.12), vfov=44, res=(960, 480), fstop=None, focus=4.6):
    cd = bpy.data.cameras.new('cam')
    ob = bpy.data.objects.new('cam', cd)
    link(ob)
    ob.location = loc
    v = Vector(tgt) - Vector(loc)
    ob.rotation_euler = v.to_track_quat('-Z', 'Y').to_euler()
    cd.sensor_fit = 'VERTICAL'
    cd.angle_y = math.radians(vfov)
    if fstop:
        cd.dof.use_dof = True
        cd.dof.aperture_fstop = fstop
        cd.dof.focus_distance = focus
    s.camera = ob
    s.render.resolution_x, s.render.resolution_y = res
    s.render.resolution_percentage = 100
    return ob


def cycles(s, spp=48, denoise=True, bounces=7):
    c = s.cycles
    c.samples = spp
    c.use_denoising = denoise
    c.use_adaptive_sampling = True
    c.adaptive_threshold = .02
    c.max_bounces = bounces
    c.diffuse_bounces = 4
    c.glossy_bounces = 4
    c.transmission_bounces = 6
    c.caustics_reflective = False
    c.caustics_refractive = False
    c.sample_clamp_indirect = 6
    c.sample_clamp_direct = 0
    c.blur_glossy = .6
    s.view_settings.view_transform = 'AgX'
    s.view_settings.look = 'AgX - Medium High Contrast'
    s.render.threads_mode = 'AUTO'


if __name__ == '__main__':
    import time
    a = sys.argv[1:]
    out = a[0] if a else '/home/claude/set/prev.png'
    spp = int(a[1]) if len(a) > 1 else 24
    w = int(a[2]) if len(a) > 2 else 960
    t = time.time()
    s = build()
    camera(s, res=(w, w // 2))
    cycles(s, spp)
    s.render.filepath = out
    print('BUILD', time.time() - t, len(bpy.data.objects))
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print('RENDER', time.time() - t)
