"""pub.py: The Marley Arms on Christmas Eve. A snug low-beamed pub with a long shuffleboard table down the middle, a log fire at the far end,
the bar along the right and a window seat on the left. The playing surface itself, the stones, the people and Marley are drawn by the game."""
from kit import *
TEX = HERE + '/out/tex/'
TY, BL, BW, GUT, GD, FR = .58, 5.2, .62, .095, .075, .078        # top of the board; its length and width; the gutter's width and depth; the frame
X0, ZB, ZF, CE = 2.7, -4.6, 4.9, 2.62                             # half the room's width, the far and near walls, the ceiling
BULBS, FLAMES, GLOWS = [], [], []                                 # fairy lights (x, y, z, colour, size), candle flames, soft glows
PAL = ['#ffb35c', '#ff4a35', '#46d06a', '#4aa8ff', '#ffd23f', '#ff6fb0']
BRAND = ['#19b0e6', '#b3238e', '#8dc740', '#f04323', '#46ac4d', '#ffd23f']


def tilemat(name, cols, rough=.85, var=.2, vs=14, bump=.4, bs=60, gloss=0.0, scale=(1, 1, 1)):
    """bricks, flags and boards: a colour picked for each one, then mottled"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    n, l = nt.nodes, nt.links
    b = n['Principled BSDF']
    b.inputs['Roughness'].default_value = rough
    a = n.new('ShaderNodeAttribute')
    a.attribute_name = 'rnd'
    cr = n.new('ShaderNodeValToRGB')
    e = cr.color_ramp.elements
    e[0].color = srgb(cols[0])
    e[1].color = srgb(cols[-1])
    for i, c in enumerate(cols[1:-1]):
        q = e.new((i + 1) / (len(cols) - 1))
        q.color = srgb(c)
    l.new(a.outputs['Fac'], cr.inputs['Fac'])
    tc = n.new('ShaderNodeAttribute')
    tc.attribute_name = 'lc'
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = scale
    l.new(tc.outputs['Vector'], mp.inputs['Vector'])
    ns = n.new('ShaderNodeTexNoise')
    ns.inputs['Scale'].default_value = vs
    ns.inputs['Detail'].default_value = 7
    l.new(mp.outputs['Vector'], ns.inputs['Vector'])
    mr = n.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = .3, .7
    mr.inputs['To Min'].default_value, mr.inputs['To Max'].default_value = 1 - var, 1 + var
    l.new(ns.outputs['Fac'], mr.inputs['Value'])
    hs = n.new('ShaderNodeHueSaturation')
    l.new(mr.outputs['Result'], hs.inputs['Value'])
    l.new(cr.outputs['Color'], hs.inputs['Color'])
    l.new(hs.outputs['Color'], b.inputs['Base Color'])
    nb = n.new('ShaderNodeTexNoise')
    nb.inputs['Scale'].default_value = bs
    nb.inputs['Detail'].default_value = 5
    l.new(tc.outputs['Vector'], nb.inputs['Vector'])
    bp = n.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = bump
    bp.inputs['Distance'].default_value = .004
    l.new(nb.outputs['Fac'], bp.inputs['Height'])
    l.new(bp.outputs['Normal'], b.inputs['Normal'])
    GLOSS[name], METAL[name] = gloss, 0
    bl._m[name] = m
    return m


def materials():
    global oak, oakd, maho, panel, plaster, brass, iron, soot, slate, snow, white, cream, red, green, needle, berry, flame, wax, glassd, leather, felt, gold, black, ember, logbark, logend, amber, cork
    oak = lambda ax='x': wood('oak', '#7d4f2b', '#3d2110', ax, .42, .28)
    oakd = lambda ax='x': wood('oakd', '#46291a', '#1d0f08', ax, .55, .12, bump=.5)
    maho = lambda ax='x': wood('maho', '#7a3018', '#34110a', ax, .22, .6, vs=1.8)
    panel = M('panel', '#2f6a59', .38, .3, bump=.03, bscale=120, bdist=.001)
    plaster = mat('plaster', '#d8b983', .85, col2='#c49f66', vscale=1.1, bump=.12, bscale=40, bdist=.004)
    brass = M('brass', '#d9a441', .22, 1, 1.0)
    gold = M('gold', '#e7b654', .3, 1, 1.0)
    iron = M('iron', '#1b1c1e', .45, .35)
    black = M('black', '#0c0c0e', .3, .5)
    soot = mat('soot', '#17110e', .9, bump=.5, bscale=40)
    slate = mat('slate', '#34383c', .45, var=.2, vscale=6, bump=.4, bscale=30, bdist=.003)
    snow = M('snow', '#eef4fb', .8, 0)
    white = M('white', '#f2ece0', .5, .15)
    cream = M('cream', '#efe0bf', .6, .1)
    red = M('red', '#b01420', .5, .15)
    green = M('green', '#1f5a2c', .4, .3)
    needle = M('needle', '#1f4f2b', .8, 0)
    berry = M('berry', '#c3121f', .2, .7)
    flame = M('flame', '#ffb35c', .4, 0, emit='#ffab4a', estr=30)
    wax = M('wax', '#fff1d6', .5, .1)
    glassd = M('glassd', '#22301f', .08, 1)
    leather = mat('leather', '#7b3f22', .42, col2='#552a14', vscale=5, bump=.35, bscale=160, bdist=.0015)
    felt = mat('felt', '#20332c', .97, var=.12, vscale=60)
    logbark = M('logbark', '#3a2418', .9, 0)
    logend = M('logend', '#b07a48', .8, 0)
    amber = M('amber', '#c8641a', .1, .8)
    cork = mat('cork', '#a9794a', .9, var=.2, vscale=80)
    ember = bpy.data.materials.new('ember')
    ember.use_nodes = True
    nt = ember.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = srgb('#1a0a05')
    ns = nt.nodes.new('ShaderNodeTexNoise')
    ns.inputs['Scale'].default_value = 34
    ns.inputs['Detail'].default_value = 5
    cr = nt.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].position, cr.color_ramp.elements[0].color = .46, (0, 0, 0, 1)
    cr.color_ramp.elements[1].position, cr.color_ramp.elements[1].color = .66, (1, .22, .03, 1)
    nt.links.new(ns.outputs['Fac'], cr.inputs['Fac'])
    nt.links.new(cr.outputs['Color'], b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = 8
    EM['ember'] = ('#ff5a14', 3.0)
    bl._m['ember'] = ember


# ------------------------------------------------------------------------------------------------ greenery and lights
def garland(pts, r=.05, lights=1, dens=210, sz=.062, berries=True, cols=None, step=.10):
    """fir along a line of places, bushy all round, with berries and fairy lights"""
    P = [Vector(p3(*p)) for p in pts]
    L = [0]
    for a, b in zip(P, P[1:]):
        L.append(L[-1] + (b - a).length)
    def at(s):
        for i in range(1, len(P)):
            if s <= L[i] or i == len(P) - 1:
                t = (s - L[i - 1]) / max(1e-6, L[i] - L[i - 1])
                return P[i - 1].lerp(P[i], t), (P[i] - P[i - 1]).normalized()
    vs, fs, rn = [], [], []
    n = int(L[-1] * dens)
    for k in range(n):
        p, d = at(L[-1] * (k + R.random()) / n)
        u = d.orthogonal().normalized()
        u = (u * math.cos(k * 2.4) + d.cross(u) * math.sin(k * 2.4)).normalized()
        o = p + u * r * R.uniform(.1, .5)
        c = R.random()
        for q in range(3):
            v = (u * R.uniform(.55, 1) + d * R.uniform(-.9, .9) + Vector((R.uniform(-.3, .3), R.uniform(-.3, .3), R.uniform(-.3, .3)))).normalized()
            s = v.cross(u + Vector((.01, .02, .03))).normalized() * sz * .085
            i = len(vs)
            vs += [o - s, o + s, o + v * sz * R.uniform(.7, 1.2)]
            fs.append((i, i + 1, i + 2))
            rn += [c * .5, c * .5, c * .5 + .5]
    with cls('V'):
        ob = mesh_ob('garland', vs, fs, needle, True)
        ob.data.attributes.new('rnd', 'FLOAT', 'POINT').data.foreach_set('value', rn)
        ob.data.attributes.new('lc', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.zeros(len(vs) * 3, np.float32))
        # something solid in the middle, so you can't see through it
        core = [at(L[-1] * i / max(4, int(L[-1] / .07)))[0] for i in range(max(4, int(L[-1] / .07)) + 1)]
        t = tube('core', core, r * .42, needle, res=1, kind='POLY')
        t.data.bevel_resolution = 0
        if berries:
            for k in range(int(L[-1] / .20)):
                p, d = at(L[-1] * (k + R.random()) / int(L[-1] / .20))
                for q in range(2):
                    ball('berry', .0095, p + Vector((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-1, .3))).normalized() * r * R.uniform(.7, 1), berry, 5)
    if lights:
        k = 0
        s = step / 2
        while s < L[-1]:
            p, d = at(s)
            q = p + Vector((R.uniform(-.7, .7), R.uniform(-.7, .7), R.uniform(-1, .2))) * r
            BULBS.append((q.x, q.z, -q.y, (cols or [0])[k % len(cols or [0])], .8))
            k += 1
            s += step


def swag(a, b, sag, n=14):
    return [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - sag * 4 * t * (1 - t), a[2] + (b[2] - a[2]) * t) for t in [i / n for i in range(n + 1)]]


def bow(x, y, z, s=1.0, m=None, turn=0):
    m = m or red
    c, q = math.cos(turn), math.sin(turn)
    f = lambda a, b, d: (x + a * c + d * q, y + b, z - a * q + d * c)
    with cls('V'):
        for g in (-1, 1):
            tu('bow', [f(0, 0, 0), f(g * .07 * s, .045 * s, .012 * s), f(g * .115 * s, .012 * s, .015 * s), f(g * .07 * s, -.028 * s, .012 * s), f(0, 0, 0)], .011 * s, m, res=3)
            tu('tail', [f(0, 0, 0), f(g * .035 * s, -.07 * s, .012 * s), f(g * .06 * s, -.15 * s, .008 * s)], .009 * s, m, res=3)
        sp('knot', *f(0, 0, .012 * s), .02 * s, m, 8)


def candle(x, y, z, h, r=.014):
    with cls('V'):
        la('stick', x, y, z, [(0, 0), (.036, 0), (.036, .006), (.012, .014), (.009, .045), (.022, .056), (.022, .066), (0, .066)], brass, 14)
        cy('wax', x, y + .064, z, r, h, wax, 12)
    with cls('E'):
        o = la('fl', x, y + .070 + h, z, [(0, 0), (.0055, .008), (.006, .014), (.003, .03), (0, .04)], flame, 8)
    FLAMES.append((x, y + .088 + h, z))
    point('cl', p3(x, y + .11 + h, z), 1.6, (1, .6, .26), 'lamp', .02)


def bauble(x, y, z, r, col, drop=0):
    with cls('V'):
        sp('baub', x, y, z, r, M('bb' + col, col, .12, .9, .35), 14)
        cy('cap', x, y + r * .93, z, r * .24, r * .3, brass, 8)
        if drop:
            cy('thr', x, y + r, z, .0018, drop, white, 4)


# ------------------------------------------------------------------------------------------------ the room
def shell():
    brd = tilemat('floorb', ['#5f3c22', '#744a2a', '#6a4326', '#80532f'], .4, .28, 3.2, .3, 60, .3, (12, .9, 12))
    rects = []
    x = 0
    while x < 2 * X0 - .01:
        w = min(.155 + .03 * R.random(), 2 * X0 - x)
        z = -R.random() * 1.5
        while z < ZF - ZB:
            l = 1.5 + R.random() * 1.2
            rects.append((x + .0015, max(0, z) + .0015, x + w - .0015, min(ZF - ZB, z + l) - .0015))
            z += l
        x += w
    with cls('A', .85):
        tiles('floor', (-X0, 0, ZF), (1, 0, 0), (0, 0, -1), [q for q in rects if q[3] - q[1] > .02], brd, .003, .003, soot)
    with cls('A', .45):
        quad('ceil', (-X0, CE, ZB), (X0, CE, ZB), (X0, CE, ZF), (-X0, CE, ZF), plaster)
    with cls('A', .7):
        for lo, hi in ((0, 1.09), (1.09, CE)):
            quad('wallL', (-X0, lo, ZF), (-X0, lo, ZB), (-X0, hi, ZB), (-X0, hi, ZF), plaster)
            quad('wallR', (X0, lo, ZB), (X0, lo, 1.10), (X0, hi, 1.10), (X0, hi, ZB), plaster)
            quad('wallR', (X0, lo, 1.10), (X0, lo, ZF), (X0, hi, ZF), (X0, hi, 1.10), plaster)
            quad('wallN', (X0, lo, ZF), (-X0, lo, ZF), (-X0, hi, ZF), (X0, hi, ZF), plaster)
            for a, b in ((-X0, -1.3), (1.3, X0)):
                quad('wallF', (a, lo, ZB), (b, lo, ZB), (b, hi, ZB), (a, hi, ZB), plaster)
    # panelling round the walls
    def run(a, b, h=1.08):
        """a, b: (x, z), going clockwise as seen from above, so that the panels face into the room"""
        dx, dz = b[0] - a[0], b[1] - a[1]
        l = math.hypot(dx, dz)
        ux, uz = dx / l, dz / l
        nx, nz = -uz, ux
        turn = math.atan2(-uz, ux)
        n = max(1, round(l / .52))
        f = lambda s, d: (a[0] + ux * s + nx * d, a[1] + uz * s + nz * d)
        def bar(s, y, w, hh, d, off, m, bev=.005):
            q = f(s, off)
            bx('p', q[0], y, q[1], w, hh, d, m, bev, turn)
        bar(l / 2, h / 2, l, h, .012, .006, panel, 0)
        bar(l / 2, h + .012, l, .045, .055, .026, panel, .012)
        bar(l / 2, h - .03, l, .025, .032, .02, panel, .006)
        bar(l / 2, .075, l, .15, .034, .018, panel, .008)
        for k in range(n + 1):
            bar(k * l / n, .6, .075, .78, .02, .02, panel, .004)
        for k in range(n):
            for y in (.24, .97):
                bar((k + .5) * l / n, y, l / n, .075, .02, .02, panel, .004)
            bar((k + .5) * l / n, .605, l / n - .17, .56, .018, .014, panel, .010)
    with cls('A', .62):
        run((-X0, ZB), (-1.3, ZB))
        run((1.3, ZB), (X0, ZB))
        run((-X0, ZF), (-X0, ZB))
        run((X0, ZB), (X0, ZF))
        run((.56, ZF), (-X0, ZF))
        run((X0, ZF), (.56 + .0, ZF)) if False else None
        run((X0, ZF), (.62, ZF))
    # timbers in the plaster, and the beams
    with cls('A', .7):
        for z in (-3.45, -2.35, -.75, .35, 1.75, 3.1, 4.25):
            bx('postL', -X0 + .012, 1.85, z, .035, 1.5, .11, oakd('z'), .008)
        for z in (1.5, 2.6, 3.7):
            bx('postR', X0 - .012, 1.85, z, .035, 1.5, .11, oakd('z'), .008)
        for x in (-2.62, -1.98, 1.98, 2.62):
            bx('postF', x, 1.85, ZB + .012, .11, 1.5, .035, oakd('z'), .008)
        for z, s in ((-2.9, 1), (2.42, -1)):
            bx('brace', -X0 + .010, 1.55, z, .03, 1.05, .09, oakd('z'), .008, 0, (s * .72, 0))
        for x in (-2.6, -1.4, 1.5, 2.6):
            bx('postN', x, 1.85, ZF - .012, .11, 1.5, .035, oakd('z'), .008)
        bx('plateL', -X0 + .02, CE - .07, .15, .06, .14, 9.5, oakd('y'), .012)
        bx('plateR', X0 - .02, CE - .07, .15, .06, .14, 9.5, oakd('y'), .012)
        for z in BEAMS:
            o = bx('beam', 0, CE - .10, z, 2 * X0, .22, .19, oakd('x'), .022, seg=2)
            disp(o, .02, .4)
        for x in (-.95, .95):
            for a, b in zip([ZB] + BEAMS, BEAMS + [ZF]):
                if b - a > .4:
                    bx('joist', x, CE - .045, (a + b) / 2, .09, .09, b - a - .19, oakd('y'), .01)
    with cls('A', 1.1):
        rm = imgmat('rug', TEX + 'rug.png', .95)
        XS = [-1.36, -.62, -.12, .12, .62, 1.36]
        ZS = [3.30, 2.85, 1.6, 0, -1.6, -2.85, -2.98]
        for xa, xb in zip(XS, XS[1:]):
            for za, zb in zip(ZS, ZS[1:]):
                o = quad('rug', (xa, .006, za), (xb, .006, za), (xb, .006, zb), (xa, .006, zb), rm)
                for k, (x, z) in enumerate(((xa, za), (xb, za), (xb, zb), (xa, zb))):
                    o.data.uv_layers['UVMap'].data[k].uv = ((x + 1.36) / 2.72, (3.30 - z) / 6.28)


BEAMS = [-3.72, -2.35, -.98, .40, 1.78, 3.16, 4.40]


def fireplace():
    bk = tilemat('brick', ['#6e3524', '#8d4a30', '#7b3b27', '#a05a3a', '#5a2a1e'], .85, .22, 22, .7, 70)
    bks = tilemat('brickS', ['#1d1310', '#2a1914', '#160f0d', '#241612'], .92, .35, 14, .8, 60)
    mort = mat('mort', '#8f7f68', .95, var=.2, vscale=30)
    zf, ow, oh, bw = ZB + .5, .74, .96, 1.3                      # front of the breast, half the opening's width, its height, half the breast's width
    with cls('A', 1.5):
        tiles('br', (-bw, 0, zf), (1, 0, 0), (0, 1, 0), brickrects(2 * bw, 1.30, hole=(bw - ow, 0, bw + ow, oh)), bk, .009, .007)
        # the mortar behind, with the opening left out
        for a, b, c, d in ((-bw, 0, -ow, 1.3), (ow, 0, bw, 1.3), (-ow, oh, ow, 1.3)):
            quad('mt', (a, b, zf), (c, b, zf), (c, d, zf), (a, d, zf), mort)
        for s in (-1, 1):
            o, u = ((-bw, 0, ZB), (0, 0, 1)) if s < 0 else ((bw, 0, zf), (0, 0, -1))
            tiles('brs', o, u, (0, 1, 0), brickrects(.5, 1.30), bk, .009, .007, mort)
        quad('chim', (-bw, 1.3, zf - .02), (bw, 1.3, zf - .02), (bw, CE, zf - .02), (-bw, CE, zf - .02), plaster)
        for s in (-1, 1):
            a, b = (ZB, zf - .02) if s < 0 else (zf - .02, ZB)
            quad('chims', (s * bw, 1.3, a), (s * bw, 1.3, b), (s * bw, CE, b), (s * bw, CE, a), plaster)
    # the firebox
    zb = ZB - .14
    with cls('A', 1.2):
        tiles('fb', (-ow, 0, zb), (1, 0, 0), (0, 1, 0), brickrects(2 * ow, oh + .12), bks, .008, .007, soot)
        tiles('fbl', (-ow, 0, zf), (0, 0, -1), (0, 1, 0), brickrects(zf - zb, oh + .12), bks, .008, .007, soot)
        tiles('fbr', (ow, 0, zb), (0, 0, 1), (0, 1, 0), brickrects(zf - zb, oh + .12), bks, .008, .007, soot)
        quad('fbt', (-ow, oh + .1, zb), (-ow, oh + .1, zf), (ow, oh + .1, zf), (ow, oh + .1, zb), soot)
        quad('fbf', (-ow, .004, zf), (ow, .004, zf), (ow, .004, zb), (-ow, .004, zb), slate)
    with cls('A', 1.3):
        bx('hearth', 0, .025, zf + .28, 2.5, .05, .66, slate, .012, seg=2)
        o = bx('bressumer', 0, oh + .105, zf + .04, 2.12, .25, .28, oakd('x'), .02, seg=2)
        disp(o, .012, .3)
        o = bx('mantel', 0, 1.335, zf + .09, 2.72, .07, .34, oak('x'), .014, seg=2)
    with cls('V'):
        tx('name', 'The Marley Arms', 0, oh + .112, zf + .188, .172, gold, .004, 0, font=XF + 'PlayfairSC-Black.ttf')
    # grate, logs, embers
    with cls('V'):
        for s in (-1, 1):
            la('dog', s * .36, .0, zf - .12, [(0, 0), (.02, 0), (.014, .02), (.012, .25), (.02, .27), (.012, .29), (0, .29)], iron, 10)
            sp('dogk', s * .36, .325, zf - .12, .032, brass, 12)
            cy('bar', s * .36, .13, zf - .10, .012, .42, iron, 8, rot=(math.pi / 2, 0, 0))
        for k in range(9):
            cy('bars', -.32 + k * .08, .13, zf - .16, .008, .32, iron, 6, rot=(math.pi / 2, 0, 0))
        for (x0, z0, y0, rr, ln, az, tl) in [(-.02, -.22, .20, .068, .72, .08, .03), (.05, -.36, .195, .060, .66, -.12, -.04), (-.03, -.28, .305, .056, .58, .32, .08), (.08, -.24, .385, .046, .46, -.5, .16)]:
            prof = [(0, 0), (rr * .96, 0), (rr, .01), (rr * 1.02, ln * .5), (rr, ln - .01), (rr * .96, ln), (0, ln)]
            lathe('log', prof, logbark, 16, (x0 - math.cos(az) * ln / 2, -(zf + z0) - math.sin(az) * ln / 2, y0 - math.sin(tl) * ln / 2), (0, math.pi / 2 - tl, az), wob=.12)
        # spare logs, stacked either side of the hearth
        for k in range(10):
            row = 0 if k < 4 else 1 if k < 7 else 2 if k < 9 else 3
            i = k - (0, 4, 7, 9)[row]
            x, y = 1.0 + i * .118 + row * .059, .10 + row * .10
            lathe('spare', [(0, 0), (.055, 0), (.055, .34), (0, .34)], logbark, 12, p3(x, y, zf + .42 + R.uniform(-.02, .02)), (math.pi / 2, 0, 0), wob=.15)
            cy('spe', x, y, zf + .424, .048, .004, logend, 12, rot=(-math.pi / 2, 0, 0))
        # poker and shovel
        for k, x in enumerate((-1.02, -.95)):
            cy('tool', x, .06, zf + .30, .007, .62, iron, 6, rot=(-.10, .06, 0))
            sp('tk', x - .0, .70, zf + .22, .018, brass, 8)
    with cls('E'):
        for k in range(70):
            a, r = R.random() * 6.28, abs(R.gauss(0, .13))
            sp('emb', r * math.cos(a) * 1.8, .145 + .05 * math.exp(-r * 6) + .02 * R.random(), zf - .30 + r * math.sin(a) * .7, .018 + .02 * R.random(), ember, 7, (1, .7, 1))
    # along the mantel: candles, a carriage clock, little houses
    y = 1.372
    z = zf + .09
    for x, h in ((-1.16, .20), (-1.04, .12), (1.04, .12), (1.16, .20)):
        candle(x, y, z, h)
    win = M('win', '#ffcf7a', .5, 0, emit='#ffb951', estr=6)
    def house(x, w, h, col, rf):
        with cls('V'):
            bx('h', x, y + h / 2, z + .02, w, h, .08, M('hs' + col, col, .4, .3), .003)
            v = [p3(x - w / 2 - .008, y + h, z + .07), p3(x + w / 2 + .008, y + h, z + .07), p3(x + w / 2 + .008, y + h, z - .03), p3(x - w / 2 - .008, y + h, z - .03), p3(x, y + h + w * .62, z + .07), p3(x, y + h + w * .62, z - .03)]
            mesh_ob('rf', v, [(0, 1, 4), (2, 3, 5), (1, 2, 5, 4), (3, 0, 4, 5), (0, 3, 2, 1)], M('rf' + rf, rf, .4, .3))
        with cls('E'):
            for i in range(2):
                for j in range(max(1, int(h / .055))):
                    bx('w', x + (i - .5) * w / 2, y + .028 + j * .045, z + .061, .013, .02, .003, win, 0)
    house(-.80, .11, .13, '#efe7d6', '#a8322a')
    house(-.67, .09, .18, '#7fb0b8', '#e8e3d8')
    house(-.55, .10, .11, '#d7685a', '#3e4a50')
    house(.55, .10, .14, '#e3c37a', '#7a2f28')
    house(.68, .09, .10, '#efe7d6', '#476a4c')
    house(.81, .11, .17, '#86a78a', '#efe7d6')
    # Marley, in oils
    fw, fh, cyy = .56, .685, 1.88
    zz = zf - .015
    with cls('A', 2.4):
        quad('oils', (-fw / 2, cyy - fh / 2, zz + .02), (fw / 2, cyy - fh / 2, zz + .02), (fw / 2, cyy + fh / 2, zz + .02), (-fw / 2, cyy + fh / 2, zz + .02), imgmat('marley', TEX + 'marley.png', .5))
    frame(0, cyy, zz, fw, fh, .062, gold, 0)
    with cls('V'):
        cy('plq', 0, cyy - fh / 2 - .034, zz + .048, .001, .001, gold, 3)
        tu('plamp', [(0, cyy + fh / 2 + .05, zz + .02), (0, cyy + fh / 2 + .13, zz + .10), (0, cyy + fh / 2 + .10, zz + .17)], .007, brass, res=4)
        cy('plampb', -.13, cyy + fh / 2 + .098, zz + .175, .020, .26, brass, 10, rot=(0, math.pi / 2, 0))
    area('pl', p3(0, cyy + fh / 2 + .085, zz + .17), p3(0, cyy - .05, zz), .22, 3.2, (1, .82, .55), 'lamp', .03, 150)
    garland(swag((-1.32, 1.36, zf + .235), (-.45, 1.36, zf + .25), .055, 8) + swag((-.45, 1.36, zf + .25), (.45, 1.36, zf + .25), .055, 8)[1:] + swag((.45, 1.36, zf + .25), (1.32, 1.36, zf + .235), .055, 8)[1:], .055, cols=[0, 0, 0, 4], step=.075)
    for x in (-.45, .45):
        bow(x, 1.36, zf + .30, .8)
    for i, (x, c) in enumerate(((-1.15, '#19b0e6'), (-.95, '#ffd23f'), (.95, '#46ac4d'), (1.15, '#f04323'))):
        stocking(x, 1.255, zf + .265, c)


def frame(x, y, z, w, h, t, m, turn, d=.045):
    """a picture frame, flat against a wall; turn: which way the wall faces"""
    c, s = math.cos(turn), math.sin(turn)
    with cls('V'):
        for a, b, ww, hh in ((0, h / 2 + t / 2, w + 2 * t, t), (0, -h / 2 - t / 2, w + 2 * t, t), (-w / 2 - t / 2, 0, t, h), (w / 2 + t / 2, 0, t, h)):
            bx('fr', x + a * c + d / 2 * s, y + b, z - a * s + d / 2 * c, ww, hh, d, m, .010, turn, seg=2)


def stocking(x, y, z, col):
    km, kc = M('knit' + col, col, .9, 0), white
    out = [(-.05, 0), (.05, 0), (.052, -.14), (.05, -.2), (.075, -.235), (.115, -.262), (.128, -.295), (.108, -.325), (.06, -.335), (.0, -.325), (-.045, -.29), (-.057, -.235), (-.052, -.14)]
    n = len(out)
    vs = [(px, d, pz) for d in (-.018, .018) for px, pz in out]
    fs = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    with cls('V'):
        o = mesh_ob('stk', vs, fs, km, True, p3(x, y, z), (.05, R.uniform(-.06, .06), 0))
        b = o.modifiers.new('b', 'BEVEL')
        b.width, b.segments, b.limit_method, b.angle_limit = .012, 2, 'ANGLE', math.radians(50)
        bx('cuff', x, y - .015, z + .002, .118, .062, .055, kc, .018, seg=2)


def tree():
    """the tree in the corner: the game shows a picture of it, so here it's only something for the light to land on"""
    x, z = -2.02, -3.92
    with cls('X'):
        m = mat('treeX', '#1d3f26', .9)
        la('treeX', x, 0, z, [(0, .30), (.62, .34), (.74, .45), (.50, 1.05), (.30, 1.6), (.06, 2.12), (0, 2.14)], m, 18)
        la('potX', x, 0, z, [(0, 0), (.17, 0), (.20, .28), (0, .28)], red, 18)


def bar():
    x1, x2, za, zb, h = 1.72, 2.12, -2.95, 1.05, .95
    L = zb - za
    with cls('A', 1.2):
        bx('front', x1 + .02, h / 2, (za + zb) / 2, .04, h - .04, L, maho('y'), .004)
        bx('end', (x1 + x2) / 2, h / 2, zb - .02, x2 - x1, h - .04, .04, maho('z'), .004)
        bx('endf', (x1 + x2) / 2, h / 2, za + .02, x2 - x1, h - .04, .04, maho('z'), .004)
        n = 8
        for k in range(n):
            z = za + (k + .5) * L / n
            bx('pan', x1 - .008, .50, z, .022, .52, L / n - .13, maho('y'), .012, seg=2)
        for k in range(n + 1):
            bx('pil', x1 - .010, .47, za + k * L / n, .032, .86, .075, maho('z'), .008)
        bx('plinth', x1 - .012, .06, (za + zb) / 2, .05, .12, L + .02, maho('y'), .008)
        bx('corn', x1 - .012, h - .075, (za + zb) / 2, .05, .05, L + .02, maho('y'), .014, seg=2)
    with cls('A', 1.7):
        bx('top', (x1 + x2) / 2 - .02, h, (za + zb) / 2, x2 - x1 + .12, .05, L + .10, maho('y'), .016, seg=2)
    with cls('V'):
        cy('foot', x1 - .13, .17, za + .05, .020, L - .1, brass, 10, rot=(math.pi / 2, 0, 0)).rotation_euler = (math.pi / 2, 0, 0)
        for k in range(5):
            z = za + .2 + k * (L - .4) / 4
            tu('ft', [(x1 - .13, .17, z), (x1 - .10, .08, z), (x1, .06, z)], .010, brass, res=3)
        cy('rail', x1 - .075, h - .01, za + .02, .014, L - .04, brass, 10, rot=(math.pi / 2, 0, 0))
        # hand pumps
        for k, c in enumerate(('#f2ece0', '#a8181f', '#1d4f8a', '#1f6a38')):
            z = -1.30 + k * .20
            la('pb', x1 + .20, h + .025, z, [(0, 0), (.045, 0), (.045, .02), (.026, .03), (.024, .12), (.032, .13), (.032, .15), (0, .15)], brass, 14)
            la('ph', x1 + .20, h + .17, z, [(0, 0), (.010, 0), (.014, .04), (.020, .12), (.018, .20), (.010, .23), (0, .235)], M('pump' + c, c, .15, .8), 14)
            tu('spout', [(x1 + .18, h + .13, z), (x1 + .10, h + .13, z), (x1 + .09, h + .09, z)], .009, brass, res=4)
        bx('drip', x1 + .12, h + .030, -1.0, .10, .012, .80, iron, .003)
    # glasses of ale and mince pies along the bar
    for z, k in ((-2.3, 1), (-2.05, 0), (-.05, 1), (.22, 0), (.62, 1)):
        pint(x1 + .12 + .1 * k, h + .025, z)
    pies(x1 + .17, h + .025, -1.72)
    # shelves behind, with bottles, and a warm light under each
    with cls('A', .9):
        bx('bback', X0 - .02, 1.65, (za + zb) / 2, .03, 1.15, L, maho('y'), 0)
        for y in (1.10, 1.42, 1.74):
            bx('shelf', X0 - .10, y, (za + zb) / 2, .20, .024, L, maho('y'), .004)
        for z in (za, za + L / 3, za + 2 * L / 3, zb):
            bx('shv', X0 - .10, 1.65, z, .20, 1.15, .035, maho('z'), .004)
        bx('shtop', X0 - .11, 2.16, (za + zb) / 2, .25, .09, L + .08, maho('y'), .016, seg=2)
        S['w'] = .5
        bx('bcab', X0 - .13, .52, (za + zb) / 2, .26, 1.04, L, maho('y'), .004)
    with cls('V'):
        cols = ['#2b4a1e', '#5a2a10', '#7a1420', '#1d3a5a', '#b87a1e', '#c9cfc2', '#173a2a', '#8a4a12', '#40205a']
        for y in (1.112, 1.432, 1.752):
            z = za + .09
            while z < zb - .08:
                if min(abs(z - q) for q in (za, za + L / 3, za + 2 * L / 3, zb)) > .055:
                    bottle(X0 - .10 + R.uniform(-.03, .03), y, z, R.uniform(.030, .040), R.uniform(.20, .275), R.choice(cols))
                z += R.uniform(.085, .115)
        # glasses hanging from the rack over the bar
        for k in range(16):
            z = za + .35 + k * .225
            if z < zb - .1:
                la('wine', x1 + .20, 1.985, z, [(0, 0), (.032, -.002), (.004, -.008), (.004, -.07), (.026, -.095), (.034, -.13), (.029, -.165)][::1], M('clear', '#cfd9d8', .05, 1), 12)
    with cls('A', 1.0):
        bx('rack', (x1 + x2) / 2 - .03, 2.02, (za + zb) / 2, .34, .045, L, maho('y'), .008)
        bx('fascia', x1 - .03, 2.13, (za + zb) / 2, .035, .24, L + .02, maho('y'), .008, seg=2)
        bx('fasc2', x1 - .045, 2.255, (za + zb) / 2, .06, .035, L + .05, maho('y'), .010, seg=2)
        bx('fasc3', x1 - .045, 2.01, (za + zb) / 2, .055, .03, L + .04, maho('y'), .010, seg=2)
        for z in (za + .02, zb - .02):
            bx('post', x1 + .02, 1.50, z, .06, 1.08, .06, maho('z'), .010, seg=2)
            bx('hang', x1 + .10, 2.38, z, .05, .5, .05, maho('z'), .006)
    with cls('V'):
        o = tx('fasct', 'Mulled wine  ·  Mince pies  ·  Good company', x1 - .052, 2.128, (za + zb) / 2, .135, gold, .003, 0, turn=-math.pi / 2, font=XF + 'PlayfairSC-Bold.ttf')
    garland([(x1 - .075, 2.29, zb + .02 - i * (L + .04) / 24) for i in range(25)], .045, cols=[0, 1, 2, 3, 4, 5], step=.095)
    for y in (1.40, 1.72):
        area('sh%d' % (y * 100), p3(X0 - .15, y - .02, (za + zb) / 2), p3(X0 - .10, .5, (za + zb) / 2), .06, 7, (1, .70, .36), 'lamp', L * .95)
    area('sh3', p3(X0 - .15, 2.10, (za + zb) / 2), p3(X0 - .10, .5, (za + zb) / 2), .06, 9, (1, .70, .36), 'lamp', L * .95)
    area('rackl', p3(x1 + .18, 1.985, -.95), p3(x1 + .18, .9, -.95), .10, 16, (1, .78, .48), 'lamp', L * .9)
    # stools
    for z in (-2.2, .35):
        stool(x1 - .36, z)
    # a string of cards along the front of the shelves would be too much: a wreath at the end instead
    wreath(x1 + .20, .62, zb + .035, .15, 0)


def stool(x, z):
    with cls('A', 1.1):
        la('seat', x, .68, z, [(0, 0), (.155, 0), (.165, .012), (.165, .03), (.155, .045), (0, .05)], leather, 24)
        for k in range(4):
            a = k * math.pi / 2 + .5
            cy('leg', x + .11 * math.cos(a), 0, z + .11 * math.sin(a), .018, .69, oak('z'), 8, r2=.014, rot=(.055 * math.sin(a), .055 * math.cos(a) * -1, 0))
        for k in range(4):
            a, b = k * math.pi / 2 + .5, (k + 1) * math.pi / 2 + .5
            tu('rung', [(x + .125 * math.cos(a), .26, z + .125 * math.sin(a)), (x + .125 * math.cos(b), .26, z + .125 * math.sin(b))], .010, oak('x'), res=1, kind='POLY')


def bottle(x, y, z, r, h, col):
    la('bot', x, y, z, [(0, 0), (r, 0), (r, h * .60), (r * .82, h * .70), (r * .36, h * .80), (r * .34, h * .97), (r * .42, h * .975), (r * .42, h), (0, h)], M('gl' + col, col, .08, .95), 10)
    lb = R.choice(['#efe3c4', '#e8d2a0', '#f4efe2', '#c9a14a', '#8c1f22'])
    cyl('lab', r * 1.02, h * .26, p3(x, y + h * .20, z), M('lab' + lb, lb, .7, .05), (0, 0, 0), 10)


def pint(x, y, z):
    with cls('V'):
        la('glass', x, y, z, [(0, 0), (.026, 0), (.028, .006), (.036, .125), (.0, .125)], amber, 14)
        la('head', x, y + .125, z, [(0, 0), (.036, 0), (.0375, .014), (.030, .021), (0, .022)], cream, 14)


def pies(x, y, z, n=6):
    with cls('V'):
        la('plate', x, y, z, [(0, 0), (.06, 0), (.105, .012), (.107, .015), (.06, .006), (0, .006)], white, 20)
        cr = M('crust', '#c98f45', .8, .05)
        for k in range(n):
            a = k * 6.283 / max(1, n - 1)
            q = 0 if k == n - 1 else .062
            yy = y + (.026 if k == n - 1 else .008)
            la('pie', x + q * math.cos(a), yy, z + q * math.sin(a), [(0, 0), (.021, 0), (.029, .018), (.027, .022), (0, .026)], cr, 12)
            la('sug', x + q * math.cos(a), yy + .0245, z + q * math.sin(a), [(0, .003), (.015, .0015), (.017, 0)], snow, 8)


def wreath(x, y, z, r, turn, lights=True):
    c, s = math.cos(turn), math.sin(turn)
    garland([(x + r * math.cos(a) * c, y + r * math.sin(a), z - r * math.cos(a) * s) for a in [i * 6.2832 / 20 for i in range(21)]], r * .30, 1 if lights else 0, 260, r * .36, True, [0], .09)
    bow(x, y - r * 1.0, z + r * .3, r * 4.2, None, turn)


def window_side():
    """the left wall: a leaded window with snow on the sill, the seat under it, tables, pictures and the dartboard"""
    x, za, zb, ya, yb = -X0, -2.25, -.85, 1.12, 2.06
    night = M('night', '#0a1428', .9, 0, emit='#20386e', estr=.9)
    with cls('E'):
        quad('sky', (x + .004, ya, zb), (x + .004, ya, za), (x + .004, yb, za), (x + .004, yb, zb), night)
    with cls('A', 1.2):
        for z in (za - .04, zb + .04):
            bx('jamb', x + .045, (ya + yb) / 2, z, .09, yb - ya + .18, .08, oakd('z'), .008)
        bx('head', x + .05, yb + .045, (za + zb) / 2, .10, .10, zb - za + .16, oakd('y'), .008)
        bx('sill', x + .09, ya - .03, (za + zb) / 2, .18, .05, zb - za + .20, oak('y'), .010)
        for z in (za + (zb - za) / 3, za + 2 * (zb - za) / 3):
            bx('mul', x + .035, (ya + yb) / 2, z, .05, yb - ya, .035, oakd('z'), .004)
    with cls('V'):
        # leading in diamonds
        n = 9
        ld = M('lead', '#2a2d30', .5, .3)
        w, h = zb - za, yb - ya
        for k in range(-7, 16):
            for sg in (-1, 1):
                a0 = k * .155
                pts = []
                for t in np.linspace(0, 1, 2):
                    pts.append((a0 + (h * .62 * t if sg > 0 else h * .62 * (1 - t)), h * t))
                (u0, v0), (u1, v1) = pts
                # keep it inside the window
                def clipu(u0, v0, u1, v1):
                    for lim, less in ((0, True), (w, False)):
                        if (u0 < lim) == less and (u1 < lim) == less and u0 != lim and u1 != lim:
                            return None
                        if (u0 < lim) == less and u0 != lim:
                            t = (lim - u0) / (u1 - u0)
                            u0, v0 = lim, v0 + (v1 - v0) * t
                        if (u1 < lim) == less and u1 != lim:
                            t = (lim - u0) / (u1 - u0)
                            u1, v1 = lim, v0 + (v1 - v0) * t
                    return u0, v0, u1, v1
                q = clipu(u0, v0, u1, v1)
                if q and abs(q[3] - q[1]) > .02:
                    tu('ld', [(x + .012, ya + q[1], za + q[0]), (x + .012, ya + q[3], za + q[2])], .0045, ld, res=1, kind='POLY')
        # snow piled in the corners
        for z in np.linspace(za + .03, zb - .03, 26):
            sp('sn', x + .012, ya + .008, z, .05 + .02 * math.sin(z * 9), snow, 8, (.5, .55 + .4 * abs(math.sin(z * 4.3)), 1))
        for z, k in ((za + .12, 0), (zb - .14, 1)):
            candle(x + .11, ya - .004, z, .13 - .03 * k)
    garland(swag((x + .11, yb + .09, za - .10), (x + .11, yb + .09, zb + .10), .10, 10), .042, cols=[0, 0, 4], step=.085)
    curt = mat('curtain', '#7c1620', .85, sheen=.4)
    with cls('A', .8):
        for z0, sg in ((za - .12, 1), (zb + .12, -1)):
            vs, fs = [], []
            m = 28
            for i in range(m + 1):
                u = i / m
                for j in range(9):
                    v = j / 8
                    pinch = 1 - .45 * math.exp(-((v - .42) / .16) ** 2)
                    zz = z0 - sg * .15 + sg * .30 * u * pinch
                    vs.append(p3(x + .10 + .022 * math.sin(u * 30) * pinch + .02, .98 + (yb + .06 - .98) * v, zz))
            for i in range(m):
                for j in range(8):
                    a = i * 9 + j
                    fs.append((a, a + 9, a + 10, a + 1) if sg < 0 else (a, a + 1, a + 10, a + 9))
            mesh_ob('curt', vs, fs, curt, True)
    with cls('V'):
        cy('pole', x + .13, yb + .10, za - .34, .013, zb - za + .68, brass, 8, rot=(math.pi / 2, 0, 0)).rotation_euler = (math.pi / 2, 0, 0)
    # the seat under the window
    sa, sb = -3.05, .22
    with cls('A', 1.1):
        bx('seat', x + .24, .40, (sa + sb) / 2, .46, .045, sb - sa, oak('y'), .010, seg=2)
        bx('sfr', x + .45, .20, (sa + sb) / 2, .03, .38, sb - sa, oak('y'), .004)
        bx('sbk', x + .05, .74, (sa + sb) / 2, .05, .62, sb - sa, oak('y'), .010)
        for z in (sa, sb):
            bx('sarm', x + .24, .42, z, .46, .74, .05, oak('z'), .014, seg=2)
        for k in range(5):
            bx('spil', x + .468, .20, sa + .1 + k * (sb - sa - .2) / 4, .012, .34, .06, oak('z'), .003)
        cush = mat('cush', '#7a1a22', .9, sheen=.3, var=.1, vscale=30)
        for k in range(3):
            q = (sb - sa - .12) / 3
            bx('cu', x + .245, .455, sa + .06 + (k + .5) * q, .40, .075, q - .015, cush, .030, seg=3)
    for z, m, t in ((sa + .30, 'tartan_g', .25), (-.85, 'tartan_r', -.2), (sb - .32, 'tartan_g', -.3)):
        cushion(x + .17, .64, z, .34, imgmat(m, TEX + m + '.png', .95) if m not in bl._m else bl._m[m], t)
    rtable(-1.86, -2.35, .55)
    pint(-1.93, .60, -2.30)
    pint(-1.76, .60, -2.45)
    candle(-1.86, .60, -2.24, .07)
    rtable(-1.86, -.42, .55)
    pint(-1.80, .60, -.52)
    pies(-1.94, .60, -.36, 5)
    # pictures and the dartboard
    print_(x, 1.62, -3.10 + .0, 'robin', .30, .37)
    print_(x, 1.66, .72, 'sleigh', .34, .42)
    print_(x, 1.62, 2.10, 'stag', .34, .42)
    dz, dy = 1.42, 1.62
    with cls('A', 1.4):
        bx('dback', x + .025, dy, dz, .03, .66, .66, cork, .004)
        q = .285
        quad('darts', (x + .062, dy - q, dz + q), (x + .062, dy - q, dz - q), (x + .062, dy + q, dz - q), (x + .062, dy + q, dz + q), imgmat('darts', TEX + 'darts.png', .8))
    with cls('V'):
        for ddz, ddy, c in ((.02, .012, '#d8302a'), (-.055, .035, '#1d6fb8'), (.075, -.09, '#d8302a')):
            cy('dart', x + .062, dy + ddy, dz + ddz, .004, .07, brass, 6, rot=(0, math.pi / 2 + .1, 0))
            cy('fl', x + .13, dy + ddy + .008, dz + ddz, .012, .03, M('fl' + c, c, .5, .1), 4, rot=(0, math.pi / 2 + .1, 0))
    barrel(-1.95, 2.95)
    candle(-1.95, .74, 2.95, .10)
    pint(-1.84, .74, 2.84)


def print_(x, y, z, name, w, h, turn=None):
    s = 1 if x < 0 else -1
    turn = math.pi / 2 if x < 0 else -math.pi / 2
    with cls('A', 1.6):
        X = x + s * .022
        if s > 0:
            quad(name, (X, y - h / 2, z + w / 2), (X, y - h / 2, z - w / 2), (X, y + h / 2, z - w / 2), (X, y + h / 2, z + w / 2), imgmat(name, TEX + name + '.png', .7))
        else:
            quad(name, (X, y - h / 2, z - w / 2), (X, y - h / 2, z + w / 2), (X, y + h / 2, z + w / 2), (X, y + h / 2, z - w / 2), imgmat(name, TEX + name + '.png', .7))
    frame(x, y, z, w, h, .03, M('frm', '#2b1810', .35, .4), turn, .035)


def cushion(x, y, z, w, m, t):
    vs, fs, uv = [], [], []
    n = 12
    for s in (1, -1):
        for i in range(n + 1):
            for j in range(n + 1):
                a, b = i / n * 2 - 1, j / n * 2 - 1
                e = (1 - abs(a) ** 3.0) * (1 - abs(b) ** 3.0)
                k = 1 - .06 * (a * a * b * b)
                vs.append((s * .070 * max(0, e) ** .5, a * w / 2 * k, b * w / 2 * k))
                uv.append((i / n, j / n))
    N = (n + 1) ** 2
    for q in range(2):
        for i in range(n):
            for j in range(n):
                a = q * N + i * (n + 1) + j
                f = (a, a + n + 1, a + n + 2, a + 1)
                fs.append(f if q == 0 else f[::-1])
    with cls('A', 1.2):
        o = mesh_ob('cushion', vs, fs, m, True, p3(x, y, z), (t, -.28, 0))
        u = o.data.uv_layers.new(name='UVMap')
        for p in o.data.polygons:
            for li in p.loop_indices:
                u.data[li].uv = uv[o.data.loops[li].vertex_index]


def rtable(x, z, h):
    with cls('A', 1.3):
        la('rt', x, h, z, [(0, 0), (.24, 0), (.262, .012), (.265, .03), (.255, .045), (0, .045)], maho('x'), 32)
        la('rs', x, 0, z, [(0, 0), (.17, 0), (.17, .02), (.05, .05), (.035, .10), (.030, .30), (.045, .42), (.030, .50), (.08, h), (0, h)], M('ciron', '#23262a', .5, .25), 20)


def barrel(x, z):
    with cls('A', 1.1):
        la('barrel', x, 0, z, [(0, 0), (.20, 0), (.235, .12), (.262, .36), (.235, .60), (.20, .72), (.19, .72), (.19, .70), (0, .70)], oak('z'), 30)
        la('btop', x, .70, z, [(0, 0), (.27, 0), (.275, .012), (.27, .035), (0, .035)], oak('x'), 30)
    with cls('V'):
        for y, r in ((.05, .219), (.17, .247), (.55, .247), (.67, .219)):
            la('hoop', x, y, z, [(r - .006, -.018), (r + .005, -.018), (r + .008, .018), (r - .006, .018)], iron, 26)


def near_wall():
    """behind you: the door with a wreath, coats, and a board full of cards"""
    z = ZF
    with cls('A', .9):
        bx('door', .06, 1.02, z - .03, .94, 2.04, .05, oak('z'), .006)
        for x in (-.45, .57):
            bx('dj', x, 1.06, z - .035, .09, 2.12, .08, oakd('z'), .010)
        bx('dh', .06, 2.10, z - .035, 1.12, .10, .08, oakd('x'), .010)
        for y in (.40, 1.0):
            bx('dp', .06, y, z - .062, .72, .42, .02, oak('z'), .012, seg=2)
        bx('hookb', -1.55, 1.62, z - .02, 1.1, .10, .03, oak('x'), .008)
        bx('nb', 1.62, 1.62, z - .015, .86, .62, .025, cork, .004)
    frame(1.62, 1.62, z - .0, .86, .62, .035, M('frm', '#2b1810', .35, .4), math.pi, .04)
    with cls('E'):
        quad('dwin', (.24, 1.36, z - .058), (-.12, 1.36, z - .058), (-.12, 1.80, z - .058), (.24, 1.80, z - .058), bl._m['night'])
    with cls('V'):
        for k in range(1, 3):
            bx('dwb', -.12 + k * .12, 1.58, z - .064, .012, .44, .012, iron, 0)
        bx('dwc', .06, 1.58, z - .064, .36, .012, .012, iron, 0)
        cols = ['#c8202a', '#1f6a38', '#f2ece0', '#19b0e6', '#e7b654', '#b3238e', '#17324a']
        for i in range(5):
            for j in range(3):
                c = cols[(i * 3 + j * 2) % 7]
                bx('card', 1.28 + i * .17, 1.44 + j * .19, z - .034, .115, .15, .004, M('cd' + c, c, .6, .1), 0, math.pi, (0, R.uniform(-.09, .09)))
        for k in range(5):
            x = -2.0 + k * .23
            tu('hook', [(x, 1.61, z - .035), (x, 1.59, z - .085), (x, 1.63, z - .10)], .008, brass, res=3)
        for x, c, l in ((-2.0, '#1d3a5a', .62), (-1.77, '#7a1420', .50), (-1.31, '#3b5a2e', .66)):
            m = M('coat' + c, c, .9, 0)
            la('coat', x, 1.60 - l, z - .11, [(0, 0), (.13, 0), (.12, l * .5), (.085, l * .85), (.03, l), (0, l)], m, 14).scale = (1, .55, 1)
        cy('scarf', -1.54, 1.10, z - .09, .035, .50, M('scarf', '#e7b654', .9, 0), 8)
    wreath(.06, 1.05, z - .10, .19, math.pi)
    barrel(2.0, 2.75)
    pint(2.08, .74, 2.66)
    pint(1.90, .74, 2.86)
    candle(2.0, .74, 2.76, .12)


def armchair():
    """the best seat in the house, by the fire"""
    x, z, t = 1.98, -3.72, -.62
    c, s = math.cos(t), math.sin(t)
    f = lambda a, y, d: (x + a * c + d * s, y, z - a * s + d * c)
    with cls('A', 1.1):
        for a, y, d, w, h, dd, b in ((0, .30, 0, .62, .20, .60, .05), (0, .43, .03, .46, .12, .50, .055), (0, .76, -.27, .62, .78, .15, .065), (-.29, .47, .02, .13, .34, .56, .055), (.29, .47, .02, .13, .34, .56, .055), (-.29, .92, -.17, .09, .40, .20, .04), (.29, .92, -.17, .09, .40, .20, .04)):
            q = f(a, y, d)
            bx('arm', q[0], q[1], q[2], w, h, dd, leather, b, t, seg=3)
        for a in (-.24, .24):
            for d in (-.24, .24):
                q = f(a, .0, d)
                cy('al', q[0], 0, q[2], .022, .21, oak('z'), 10, r2=.030)
    q = f(.05, .60, -.13)
    cushion(q[0], q[1], q[2], .32, bl._m['tartan_r'], 0)
    bpy.context.scene.objects[-1].rotation_euler = (0, -.25, t + math.pi / 2 + math.pi)


def lamps():
    """three shades over the table, and little lamps round the walls"""
    en = M('enamel', '#17503c', .18, .8)
    hot = M('hot', '#ffe2b0', .5, 0, emit='#ffd9a0', estr=16)
    for z in (-1.75, 0, 1.75):
        with cls('V'):
            la('shade', 0, 2.06, z, [(.205, 0), (.200, .012), (.150, .070), (.070, .118), (.045, .128), (.045, .165), (.020, .180), (0, .182)], en, 28)
            la('shb', 0, 2.06, z, [(.198, .004), (.145, .066), (.068, .112), (0, .116)], M('shin', '#fff3da', .6, 0), 28)
            la('shr', 0, 2.06, z, [(.200, -.004), (.209, -.004), (.209, .010), (.200, .010)], brass, 28)
            cy('cord', 0, 2.24, z, .005, CE - 2.24, black, 6)
            la('rose', 0, CE - .03, z, [(0, 0), (.030, 0), (.050, .03), (0, .03)], brass, 16)
        with cls('E'):
            sp('bulb', 0, 2.105, z, .040, hot, 12)
        GLOWS.append((0, 2.10, z, 1.0))
        area('pend%d' % (z * 10), p3(0, 2.075, z), p3(0, 0, z), .30, 26, (1, .84, .60), 'lamp', None, 150).data.shape = 'DISK'
        point('pup', p3(0, 2.02, z), 1.2, (1, .84, .6), 'lamp', .10)
    sh = M('sconce', '#ffe0a8', .6, 0, emit='#ffcf8a', estr=3.2)
    for x, y, z, nx, nz in ((-X0, 1.72, .05, 1, 0), (-X0, 1.72, 2.85, 1, 0), (X0, 1.72, 1.75, -1, 0), (X0, 1.72, 3.6, -1, 0), (-1.62, 1.66, ZB, 0, 1), (1.62, 1.66, ZB, 0, 1), (-.72, 1.75, ZF, 0, -1), (.95, 1.9, ZF, 0, -1)):
        with cls('V'):
            sp('sb', x + nx * .015, y - .07, z + nz * .015, .035, brass, 12, (1, 1.3, 1))
            tu('sa', [(x + nx * .02, y - .07, z + nz * .02), (x + nx * .09, y - .10, z + nz * .09), (x + nx * .12, y - .02, z + nz * .12)], .008, brass, res=4)
            la('sc', x + nx * .12, y - .02, z + nz * .12, [(0, 0), (.02, 0), (.022, .012), (0, .012)], brass, 12)
        with cls('E'):
            la('ss', x + nx * .12, y, z + nz * .12, [(.075, 0), (.050, .115)], sh, 18)
        GLOWS.append((x + nx * .12, y + .055, z + nz * .12, .55))
        point('sl', p3(x + nx * .13, y + .05, z + nz * .13), 9.5, (1, .70, .38), 'lamp', .06)


def table():
    """everything but the playing surface: the trough it sits in, the rail round it, and the legs"""
    a, b = BW / 2 + GUT, BL / 2 + GUT + .03
    o, p = a + FR, b + FR
    with cls('A', 2.2):
        # the bottom of the gutter, and the inside of the frame
        i, j = BW / 2 - .02, BL / 2 - .02
        for x0, z0, x1, z1 in ((-a, b, -i, -b), (i, b, a, -b), (-i, b, i, j), (-i, -j, i, -b)):
            quad('gbot', (x0, TY - GD, z0), (x1, TY - GD, z0), (x1, TY - GD, z1), (x0, TY - GD, z1), felt)
        for s in (-1, 1):
            bx('in', s * (a + .004), TY - GD / 2 + .008, 0, .008, GD + .036, 2 * b, felt, 0)
            bx('ine', 0, TY - GD / 2 + .008, s * (b + .004), 2 * a, GD + .036, .008, felt, 0)
        # the sides of the board itself, below its polished top
        for s in (-1, 1):
            bx('bs', s * (BW / 2 - .004), TY - GD / 2 - .012, 0, .008, GD - .012, BL, oak('y'), 0)
            bx('be', 0, TY - GD / 2 - .012, s * (BL / 2 - .004), BW, GD - .012, .008, oak('x'), 0)
    with cls('A', 2.4):
        for s in (-1, 1):
            bx('rail', s * (a + FR / 2 + .006), TY - .012, 0, FR, .080, 2 * p - .02, maho('y'), .014, seg=3)
            bx('raile', 0, TY - .012, s * (b + FR / 2 + .006), 2 * a - .0, .080, FR, maho('x'), .014, seg=3)
    with cls('A', 1.3):
        for s in (-1, 1):
            bx('apron', s * (a + .045), TY - .155, 0, .035, .21, 2 * b + .02, maho('y'), .006)
            bx('aprone', 0, TY - .155, s * (b + .045), 2 * a + .06, .21, .035, maho('x'), .006)
            bx('bead', s * (a + .066), TY - .245, 0, .025, .028, 2 * b + .08, maho('y'), .010, seg=2)
            bx('beade', 0, TY - .245, s * (b + .066), 2 * a + .13, .028, .025, maho('x'), .010, seg=2)
            for k in range(6):
                bx('apan', s * (a + .066), TY - .150, -b + (k + .5) * 2 * b / 6, .012, .115, 2 * b / 6 - .14, maho('y'), .008, seg=2)
            bx('apane', 0, TY - .150, s * (b + .066), 2 * a - .12, .115, .012, maho('x'), .008, seg=2)
        for z in (-2.05, 2.05):
            for x in (-.30, .30):
                la('leg', x, 0, z, [(0, 0), (.055, 0), (.065, .02), (.065, .05), (.045, .07), (.040, .10), (.062, .16), (.070, .22), (.055, .27), (.055, TY - .24), (0, TY - .24)], maho('z'), 20)
            bx('st', 0, .085, z, .60, .05, .07, maho('x'), .012, seg=2)
        bx('str', 0, .085, 0, .08, .05, 4.1, maho('y'), .012, seg=2)
    with cls('V'):
        for sx in (-1, 1):
            for sz in (-1, 1):
                bx('cap', sx * (a + FR / 2 + .006), TY - .010, sz * (b + FR / 2 + .006), FR + .014, .088, FR + .014, brass, .014, seg=2)
        bx('plate', 0, TY - .150, b + .075, .30, .075, .004, brass, .001)
        tx('plt', 'The Marley Arms', 0, TY - .148, b + .078, .038, black, .0004, 0, font=XF + 'PlayfairSC-Bold.ttf')
    # fairy lights tucked under the rail
    d = .105
    for s in (-1, 1):
        n = int(2 * p / d)
        for k in range(n + 1):
            BULBS.append((s * (o + .012), TY - .068, -p + 2 * p * k / n, 0, .62))
        n = int(2 * o / d)
        for k in range(1, n):
            BULBS.append((-o + 2 * o * k / n, TY - .068, s * (p + .012), 0, .62))


def ceiling_bits():
    """garlands along the beams, baubles hanging, and mistletoe"""
    for i, z in enumerate(BEAMS[1:6]):
        pts = []
        for a, b in ((-2.62, -1.35), (-1.35, 0), (0, 1.35), (1.35, 2.62)):
            q = swag((a, CE - .20, z + .105), (b, CE - .20, z + .105), .085, 7)
            pts += q if not pts else q[1:]
        garland(pts, .045, dens=170, cols=[0, 1, 0, 2, 0, 3, 0, 4, 0, 5], step=.10)
        for x in (-1.35, 0, 1.35):
            bow(x, CE - .20, z + .15, .62)
    k = 0
    for z in BEAMS[0:6]:
        for x in (-2.2, -1.65, -.85, .85, 1.35):
            if R.random() < .82:
                d = R.uniform(.10, .30)
                bauble(x + R.uniform(-.12, .12), CE - .21 - d, z + R.uniform(-.05, .05), R.uniform(.035, .055), BRAND[k % 6], d)
                k += 1
    with cls('V'):
        ml = M('mist', '#7d9a4a', .7, .05)
        x, y, z = .0, 2.20, -3.02
        cy('ms', x, y + .05, z, .003, .40, red, 5)
        for q in range(46):
            a, b = R.uniform(0, 6.28), R.uniform(-1.2, .9)
            c = math.cos(b)
            sp('ml', x + .075 * c * math.cos(a), y + .075 * math.sin(b), z + .075 * c * math.sin(a), .030, ml, 6, (1.0, .28, .55), (R.uniform(0, 6), R.uniform(0, 6), R.uniform(0, 6)))
        for q in range(12):
            a, b = R.uniform(0, 6.28), R.uniform(-1.2, .9)
            sp('mb', x + .082 * math.cos(b) * math.cos(a), y + .082 * math.sin(b), z + .082 * math.cos(b) * math.sin(a), .010, white, 6)
    bow(.0, 2.30, -3.02, .7)


def lights():
    """the fire, what the fairy lights give off, and a breath of moonlight"""
    zf = ZB + .5
    for x, y, e, r in ((-.16, .40, 15, .10), (.14, .44, 15, .10), (0, .28, 12, .12)):
        point('fire', p3(x, y, zf - .22), e, (1, .42, .13), 'fire', r)
    area('firef', p3(0, .50, zf - .20), p3(0, .62, 2), 1.0, 60, (1, .46, .16), 'fire', .6, 170)
    area('moon', p3(-X0 + .10, 1.6, -1.55), p3(.4, .4, -1.2), 1.2, 5, (.45, .62, 1), 'lamp', .85, 160)
    for i, b in enumerate(BULBS):
        if i % 5 == 0:
            c = srgb(PAL[b[3]])[:3]
            point('fb', p3(b[0], b[1] - .01, b[2] + .02), .55 * b[4], c, 'fairy', .02)
    for y, e in ((.7, 7), (1.2, 8), (1.75, 5)):
        point('tl', p3(-1.62 - .2 * y / 2, y, -3.45), e, (1, .66, .34), 'fairy', .25)


def build():
    s = reset()
    bl._m.clear()
    R.seed(11)
    vl = s.view_layers[0]
    for g in ('lamp', 'fire', 'fairy'):
        vl.lightgroups.add(name=g)
    materials()
    shell()
    fireplace()
    tree()
    window_side()
    bar()
    near_wall()
    armchair()
    table()
    lamps()
    ceiling_bits()
    lights()
    w = bpy.data.worlds.new('w')
    s.world = w
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs['Color'].default_value = (.35, .42, .60, 1)
    w.node_tree.nodes['Background'].inputs['Strength'].default_value = .030
    w.lightgroup = 'lamp'
    settle()
    return s


def board_stand_in():
    """the playing surface, for the light and for looking at"""
    with cls('X'):
        m = mat('board', '#d9a765', .25, wood=True, col2='#b57f45', scale=(13, 1.0, 13), vscale=2.0)
        bx('board', 0, TY - .010, 0, BW, .020, BL, m, 0)
