"""links.py: the crazy golf course, out in the garden on Christmas Eve."""
from kit import *
R.seed(5)
s = bl.reset()
bl._m.clear()

# ------------------------------------------------------------------------------------------------ colours
SNOW = M('snow', '#eef4fb', .8)
SNOW2 = M('snowtip', '#e9f1fa', .8, .05)
RED, WHITE = M('cred', '#c9202c', .3, .5), M('ccream', '#fbf5ea', .3, .5)
GREEN, BLUE, GOLD = M('cgreen', '#1f8a43', .3, .5), M('cblue', '#1787c4', .3, .5), M('gold', '#e0a93a', .25, .8)
LIME, PURP, ORAN = M('clime', '#8dc740', .4, .4), M('cpurp', '#b3238e', .35, .5), M('coran', '#f0731f', .4, .4)
WOOD, WOOD2 = M('wood', '#7a4e2c', .7, .05), M('wood2', '#5a371d', .75, .05)
IRON = M('iron', '#23272d', .45, .35)
STONE, STONE2 = M('stone', '#b7a88c', .9), M('stone2', '#93846a', .9)
BRICK, BRICK2, MORT = M('brick', '#a4452f', .9), M('brick2', '#8a3626', .9), M('mort', '#c9b9a4', .9)
GING, ICING = M('ging', '#a8662f', .8, .05), M('icing', '#fdf8f0', .5, .3)
COAL, CARROT = M('coal', '#14161a', .5, .3), M('carrot', '#ef7a1e', .6)
LEAF, LEAF2 = M('leaf', '#1f4d2a', .8), M('leaf2', '#2c6b38', .8)
GLOW, GLOW2 = M('glow', '#000', emit='#ffb860', estr=2.6), M('glow2', '#000', emit='#ffa040', estr=1.4)
LAMP = M('lamp', '#000', emit='#ffd9a0', estr=9)
NUM = M('num', '#000', emit='#fff3da', estr=.95)
EMBER = M('ember', '#000', emit='#ff7a2a', estr=3.2)
FELT = {}
for h in C:
    FELT[h['id']] = M('felt_' + h['id'], h['felt'], .95)
BULBS = []                                  # x, y, z, colour, which hole
POSTS = []


def bulb(x, y, z, k=0):
    o = S['o']
    BULBS.append((round(x + o[0], 3), round(y + o[1], 3), round(z + o[2], 3), k, S['g']))


def hol(i, g=True):
    h = C[i]
    at((h['at'][0], 0, h['at'][1]), 'h%d' % i if g else None)
    return h


# ------------------------------------------------------------------------------------------------ bits and pieces
def cane(x, z, h=1.5, r=.075, side=1, turn=0, a=RED, b=WHITE, y=0, hook=.24, stripe=.13):
    c, sn = math.cos(turn) * side, math.sin(turn) * side
    pts = [(x, y - .05, z), (x, y + h - hook, z)]
    for k in range(1, 9):
        t = math.pi * k / 8
        q = hook * (1 - math.cos(t))
        pts.append((x + c * q, y + h - hook + hook * math.sin(t), z + sn * q))
    pts.append((x + c * 2 * hook, y + h - hook - .10, z + sn * 2 * hook))
    striped('cane', pts, r, a, b, stripe, 10, 3)


def lolly(x, z, h=.9, r=.26, a=RED, b=WHITE, y=.05, turn=0):
    cy('lst', x, y - .1, z, .025, h, WHITE, 8)
    n = 5
    for k in range(n):
        q = r * (1 - k / n)
        o = cy('ld', x, y + h - .1 + r, z + .045 + k * .004, q, .09 + k * .008, a if k % 2 == 0 else b, 22, rot=(math.pi / 2, 0, turn))


def gift(x, z, w, h, c, rb, turn=0, y=0, d=None):
    d = d or w
    o = S['o']
    bx('gift', x, y + h / 2, z, w, h, d, c, .015, turn)
    bx('rib', x, y + h / 2, z, w * .16, h + .012, d + .012, rb, .004, turn)
    bx('rib', x, y + h / 2, z, w + .012, h + .012, d * .16, rb, .004, turn)
    for sg in (-1, 1):
        a = turn + sg * .6
        sp('bow', x + math.cos(a) * sg * w * .14, y + h + w * .07, z - math.sin(a) * sg * w * .14, w * .15, rb, 10, (1.2, .8, .55), (0, sg * .5, a))
    sp('bow', x, y + h + w * .05, z, w * .07, rb, 8)


def lamp(x, z, y=0, h=2.1, e=70):
    tall(x, z, .10)
    cy('lp', x, y - .05, z, .09, .14, IRON, 10, .06)
    cy('lp', x, y, z, .035, h, IRON, 8)
    cy('lp', x, y + h * .32, z, .055, .05, IRON, 8)
    cy('lp', x, y + h - .02, z, .10, .05, IRON, 6, .13)
    cy('lg', x, y + h + .03, z, .095, .26, LAMP, 6, .13)
    cy('lp', x, y + h + .29, z, .17, .12, IRON, 6, .03)
    sp('ls', x, y + h + .35, z, .15, SNOW2, 10, (1, .5, 1))
    if R.random() < .6:
        sp('bw', x - .06, y + h - .15, z + .06, .075, RED, 8, (1.1, .7, .5))
        sp('bw', x + .06, y + h - .15, z + .06, .075, RED, 8, (1.1, .7, .5))
    point('lpt', p3(x, y + h + .16, z), e, (1, .74, .42), 'a', .12).visible_glossy = False


def tall(x, z, r):
    """remember where the tall thin things are, so the game's camera can look past them"""
    o = S['o']
    POSTS.append((round(x + o[0], 2), round(z + o[2], 2), r))


def post(x, z, h=2.7):
    tall(x, z, .08)
    n = 9
    striped('post', [(x, -.05, z), (x, h, z)], .05, RED, WHITE, .16, 8)
    sp('kn', x, h + .05, z, .085, GOLD, 10)
    sp('kc', x, h + .11, z, .07, SNOW2, 8, (1, .5, 1))
    sp('ft', x, .03, z, .17, SNOW2, 10, (1, .4, 1))


STRIPS = []


def festoon(p, q, y=2.7, sag=.32, step=.29):
    d = math.hypot(q[0] - p[0], q[1] - p[1])
    n = max(3, round(d / step))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((p[0] + (q[0] - p[0]) * t, y - sag * 4 * t * (1 - t), p[1] + (q[1] - p[1]) * t))
    tu('wire', pts, .007, IRON, kind='POLY')
    for i, v in enumerate(pts[1:-1]):
        bulb(v[0], v[1] - .055, v[2], R.choice((0, 0, 0, 2, 3, 4, 5, 6)))
    o = S['o']
    STRIPS.append([(a[0] + o[0], a[1] + o[1] - .06, a[2] + o[2]) for a in pts])


def sign(x, z, n, col, turn=.25):
    cy('sg', x, -.05, z, .035, .95, WOOD, 8)
    bx('sg', x, 1.02, z + .02, .50, .50, .06, col, .03, turn, seg=2)
    bx('sg', x, 1.02, z + .008, .57, .57, .05, WHITE, .035, turn, seg=2)
    sn, cs = math.sin(turn), math.cos(turn)
    tx('sgn', str(n), x + .056 * sn, 1.02, z + .02 + .056 * cs, .42, NUM, .008, turn)
    sp('sgs', x, 1.315, z + .01, .2, SNOW2, 12, (1.45, .32, .35), (0, 0, turn))


def snowman(x, z, h=1.2, turn=.2, sc=RED, hat=True, y=0, arms=True):
    ux, uz = math.sin(turn), math.cos(turn)
    sx, sz = uz, -ux
    for r, c in ((.36, .30), (.27, .80), (.20, 1.20)):
        sp('sm', x, y + c * h, z, r * h, SNOW2, 36, (1, .92, 1))
    q = lambda f, k, u: (x + ux * f * h + sx * k * h, y + u * h, z + uz * f * h + sz * k * h)
    for sg in (-1, 1):
        sp('eye', *q(.178, sg * .07, 1.25), .024 * h, COAL, 8)
    cy('nose', *q(.17, 0, 1.2), .032 * h, .22 * h, CARROT, 8, .004, rot=(math.pi / 2, 0, turn))
    for k in range(-2, 3):
        sp('mth', *q(.182 - abs(k) * .004, k * .034, 1.125 + abs(k) * .012), .012 * h, COAL, 6)
    for k in range(3):
        sp('btn', *q(.262 - .012 * abs(k - 1), 0, .66 + k * .13), .024 * h, COAL, 8)
    la('scf', x, y + 1.035 * h, z, [(.14 * h, -.05 * h), (.20 * h, -.045 * h), (.215 * h, 0), (.20 * h, .045 * h), (.14 * h, .05 * h)], sc, 18)
    a = q(.275, .09, .88)
    bx('sct', *a, .10 * h, .34 * h, .03, sc, .01, turn)
    if hat:
        cy('hat', x, y + 1.345 * h, z, .235 * h, .03 * h, COAL, 18)
        cy('hat', x, y + 1.37 * h, z, .15 * h, .25 * h, COAL, 18, bev=.01)
        cy('hbd', x, y + 1.39 * h, z, .154 * h, .05 * h, sc, 18)
    else:
        sp('bob', x, y + 1.27 * h, z, .205 * h, sc, 16, (1, .82, 1))
        sp('bob', x, y + 1.47 * h, z, .07 * h, SNOW2, 10)
    if arms:
        for sg in (-1, 1):
            f = lambda k, u: (x + sx * sg * k * h, y + u * h, z + sz * sg * k * h)
            tu('arm', [f(.24, .92), f(.44, 1.04), f(.62, 1.2)], .016 * h, WOOD2)
            tu('arm', [f(.50, 1.08), f(.60, 1.07)], .011 * h, WOOD2)


def ginger(x, z, h=.8, y=0, turn=0):
    o = lambda a, b: (x + math.cos(turn) * a * h, y + b * h, z - math.sin(turn) * a * h)
    r = (math.pi / 2, 0, turn)
    cy('gm', *o(0, .80), .20 * h, .09 * h, GING, 18, rot=r, bev=.015)
    for (a, b, c, d, w) in ((-.02, .30, -.30, .62, .10), (.02, .30, .30, .62, .10)):
        pass
    bx('gm', *o(0, .42), .28 * h, .42 * h, .09 * h, GING, .04 * h, turn, seg=2)
    for sg in (-1, 1):
        for a, b, w, l, t in ((.24, .52, .13, .30, sg * 1.15), (.10, .12, .15, .34, sg * .22)):
            c = o(sg * a, b)
            ob = bx('gm', *c, w * h, l * h, .088 * h, GING, .05 * h, 0, seg=2)
            ob.rotation_euler = (0, t, turn)
        sp('gi', *o(sg * .07, .84), .024 * h, ICING, 8)
    f = lambda a, b: (x + math.cos(turn) * a * h + math.sin(turn) * .05 * h, y + b * h, z - math.sin(turn) * a * h + math.cos(turn) * .05 * h)
    for a, b in ((0, .52), (0, .42), (0, .32)):
        sp('gb', *f(a, b), .03 * h, R.choice((RED, GREEN, PURP)), 8)
    tu('gs', [f(-.08, .765), f(0, .735), f(.08, .765)], .011 * h, ICING)
    for sg in (-1, 1):
        sp('ge', *f(sg * .065, .845), .022 * h, COAL, 8)


def tree_xmas(x, z, h, y=0, lit=0):
    TREES.append((round(x + S['o'][0], 2), round(y, 2), round(z + S['o'][2], 2), round(h, 2), lit))


TREES = []


def bigbauble(x, z, r, m, y=0):
    sp('bb', x, y + r * .92, z, r, m, 20)
    cy('bc', x, y + r * 1.86, z, r * .22, r * .22, GOLD, 10)


# ------------------------------------------------------------------------------------------------ the nine holes
TILE = [BLUE, PURP, LIME, ORAN, RED, GREEN, BLUE, PURP, GOLD]
PAIRS = [(RED, WHITE), (WHITE, GREEN), (RED, WHITE), (BLUE, WHITE), (WHITE, RED), (GOLD, PURP), (GREEN, WHITE), (WOOD, WOOD2), (GOLD, RED)]


def edge_at(h, z, sg):
    """how far out the hole goes, at this distance along"""
    x = 0
    P = h['out']
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]
        if min(a[1], b[1]) - .9 <= z <= max(a[1], b[1]) + .9:
            for q in (a, b):
                if abs(q[1] - z) < .9 or (a[1] - z) * (b[1] - z) <= 0:
                    x = max(x, q[0] * sg)
    return x


def common(i, fz=(-1.0, -3.9, -7.1, -10.6), **k):
    h = hol(i)
    felt(h, FELT[h['id']], k.get('ice'), k.get('skip'))
    rail(h, *PAIRS[i], base=k.get('base'))
    if h.get('prof') or h.get('hump'):
        skirt(h, k.get('sk', SNOW2), only=lambda x, z: ground(h, x, z) > .02)
    sign(-edge_at(h, .4, -1) - .75, .05, i + 1, TILE[i])
    # lights on posts down both sides
    for sg in (-1, 1):
        P = []
        for z in fz:
            x = sg * (edge_at(h, z, sg) + (.95 if z > -2.2 else .62))
            if sg > 0 and k.get('rx'):
                x = k['rx'](z)
            if x is None:
                continue
            P.append((x, z))
            w = (round(x + h['at'][0], 1), round(z + h['at'][1], 1))
            post(x, z)
        for a, b in zip(P, P[1:]):
            festoon(a, b)
    return h


def h1():
    h = common(0)
    for b, sd in zip(h['blk'], (1, -1, 1, -1)):
        cane(b['x'], b['z'], 1.35 if b['z'] > -3 else 1.35, b['r'], sd, hook=.2)
    # a heart of two canes over the end
    for x, c in ((-1.75, RED), (1.9, GREEN)):
        gift(x, -9.2, .55, .45, c, WHITE, .3)
    gift(-1.9, -8.6, .36, .3, BLUE, GOLD, -.2)
    ginger(1.75, -4.9, .85, turn=-.35)
    lolly(-1.75, -4.9, .8, .24, PURP, WHITE)
    lolly(-1.95, -5.35, .6, .19, ORAN, WHITE)
    lamp(-2.3, -2.4)
    lamp(1.9, -7.4)


def h2():
    h = common(1, fz=(-1.0, -3.1), rx=lambda z: 1.67 if z < -2 else 2.0)
    # and round the corner
    P = [(1.67, -4.75), (3.7, -4.75), (6.2, -4.75), (6.2, -8.05), (3.4, -8.05), (.6, -8.05), (-1.67, -6.4)]
    for p in P:
        post(*p)
    festoon((1.67, -3.1), P[0])
    for a, b in zip(P, P[1:]):
        festoon(a, b)
    festoon(P[-1], (-1.67, -3.1))
    b = h['blk'][0]
    snowman(b['x'], b['z'], 1.2, .12, GREEN, True)
    # presents stacked behind the corner board
    gift(-1.35, -7.35, .7, .55, RED, GOLD, .75)
    gift(-.75, -8.0, .5, .42, BLUE, WHITE, .4)
    gift(-1.35, -7.35, .42, .34, GREEN, WHITE, .3, .55)
    gift(-1.9, -6.75, .42, .4, PURP, GOLD, .1)
    bigbauble(2.6, -4.1, .33, PURP)
    bigbauble(3.25, -3.7, .24, GOLD)
    lamp(5.0, -4.2)
    lamp(2.0, -8.2)
    lolly(2.2, -1.2, .8, .24, GREEN, WHITE)


def h3():
    h = common(2, fz=(-1.0, -3.3, -7.6, -10.9))
    # the windmill: a gingerbread one
    zf, zb = -4.1, -5.7
    zm, d = (zf + zb) / 2, zf - zb
    for sg in (-1, 1):
        bx('wm', sg * .80, .36, zm, .88, .84, d, GING, .03, seg=2)
        for k in range(5):
            sp('ic', sg * (.44 + k * .17), .80, zf + .02, .045, ICING, 8)
    bx('wm', 0, .93, zm, 2.52, .30, d + .02, GING, .03, seg=2)
    # an arch of icing over the way through
    pts = [(.36 * math.cos(math.pi * k / 10), .56 + .20 * math.sin(math.pi * k / 10), zf + .02) for k in range(11)]
    tu('ic', [(.37, .0, zf + .02)] + pts + [(-.37, .0, zf + .02)], .032, ICING, kind='POLY')
    for sg in (-1, 1):
        bx('wmt', sg * .30, .72, zm, .12, .14, d, GING, .01)
    la('tw', 0, 1.06, zm, [(1.02, 0), (.98, .1), (.74, 1.75), (.74, 1.86)], GING, 8)
    la('twi', 0, 2.88, zm, [(.72, 0), (.80, .0), (.82, .07), (.76, .12), (.3, .12)], ICING, 16)
    la('cap', 0, 2.96, zm, [(.84, 0), (.66, .34), (.3, .72), (.0, .86)], RED, 16)
    la('caps', 0, 3.02, zm, [(.80, .02), (.64, .36), (.3, .73), (.0, .89)], SNOW2, 16)
    for k in range(16):
        a = 2 * math.pi * k / 16
        sp('gd', .90 * math.cos(a), 1.14, zm + .90 * math.sin(a), .06, (RED, GREEN, GOLD, PURP)[k % 4], 8)
    for x, y in ((0, 2.3), (-.42, 1.55), (.42, 1.55)):
        yy = y
        zz = zm + (.80 if y > 2 else .86)
        bx('ww', x, yy, zz, .24, .30, .06, GLOW, .01, x * .55)
        bx('wf', x, yy, zz - .01, .32, .38, .06, ICING, .02, x * .55)
        bx('wb', x, yy, zz + .03, .02, .30, .03, ICING, .002, x * .55)
        bx('wb', x, yy, zz + .03, .24, .02, .03, ICING, .002, x * .55)
    cy('hub', 0, 1.62, zf - .55, .10, .75, WOOD2, 12, rot=(-math.pi / 2, 0, 0))
    lamp(-1.8, -3.4)
    lamp(2.35, -9.6)
    gift(-2.3, -7.2, .5, .42, BLUE, WHITE, .2)
    lolly(-2.1, -8.4, .8, .24)
    ginger(2.35, -7.9, .8, turn=-.4)


def h4():
    ice = (-1.75, -7.45)
    h = common(3, fz=(-.2, -3.0, -6.6, -10.4), ice=ice)
    # snow heaped along the banks
    for k in range(46):
        a = R.uniform(0, 2 * math.pi)
        x, z = 3.5 * math.cos(a) * R.uniform(1, 1.12), -4.7 + 3.2 * math.sin(a) * R.uniform(1, 1.12)
        if abs(x) < 1.5 or inside(h['out'], x, z):
            continue
        sp('hp', x, .02, z, R.uniform(.22, .5), SNOW2, 12, (1.2, .5, 1))
    # an igloo with a light on
    la('ig', -3.9, 0, -8.3, [(1.0, 0), (.98, .25), (.86, .55), (.62, .82), (.32, .97), (0, 1.02)], SNOW2, 20)
    la('igd', -3.45, 0, -7.45, [(.44, 0), (.42, .2), (.3, .4), (0, .48)], SNOW2, 14)
    sp('igo', -3.3, .14, -7.13, .27, GLOW2, 12, (1, 1, .35), (0, 0, .5))
    for y, r in ((.27, .985), (.55, .875), (.80, .655)):
        la('igl', -3.9, y, -8.3, [(r, -.008), (r + .012, 0), (r, .008)], M('icel', '#a9c4de', .6), 20)
    lamp(3.5, -1.9)
    lamp(-3.55, -2.6)
    lamp(1.75, -9.4)
    bx('ns', 2.6, .62, -.9, .85, .34, .05, WOOD, .02, -.2)
    tx('nst', 'THIN ICE', 2.6 + .03, .62, -.9 + .035, .17, NUM, .004, -.2)
    cy('nsp', 2.6, 0, -.93, .035, .6, WOOD2, 8)
    sp('nss', 2.6, .80, -.9, .2, SNOW2, 10, (2.2, .3, .3), (0, 0, -.2))


def h5():
    h = common(4, fz=(-1.0, -4.3, -8.4, -11.6), sk=GING)
    # a gingerbread house with the way up over its roof
    for sg in (-1, 1):
        x = sg * 1.27
        for zz in (-4.05, -5.3, -6.35):
            y = ground(h, 0, zz) * .5
            bx('gw', x, y, zz, .05, .30, .34, GLOW, .01)
            bx('gwf', x - sg * .008, y, zz, .05, .38, .42, ICING, .015)
        for k in range(22):
            z = -2.75 - k * .205
            sp('ic', x, ground(h, 0, z) - .05 - (.03 if k % 2 else 0), z, .06, ICING, 8, (.6, 1, 1))
    # the chimney: a ring of brick with a glow coming up it
    p = h['pipe']
    y = ground(h, p['x'], p['z'])
    n = 14
    for lv in range(2):
        for k in range(n):
            a = 2 * math.pi * (k + lv * .5) / n
            r = p['r'] + .075
            bx('br', p['x'] + r * math.cos(a), y - .10 + lv * .085, p['z'] + r * math.sin(a), .13, .08, .16, BRICK if (k + lv) % 3 else BRICK2, .012, -a)
    la('chi', p['x'], y - .55, p['z'], [(p['r'], .0), (p['r'], .57)], BRICK2, 24)
    cy('che', p['x'], y - .52, p['z'], p['r'], .02, EMBER, 20)
    point('chl', p3(p['x'], y - .1, p['z']), 14, (1, .5, .18), 'a', .1)
    # and the fireplace it comes out of, at the foot of the far side
    b = [q for q in h['blk'] if q['k'] == 'fire'][0]['p']
    zf = -7.62
    for sg in (-1, 1):
        bx('fp', sg * .29, .29, zf + .19, .14, .62, .40, STONE, .02)
        bx('st', sg * .20, .50, zf - .04, .09, .16, .04, RED if sg > 0 else GREEN, .02)
    bx('fpb', 0, .30, zf + .36, .50, .60, .06, COAL, 0)
    bx('fpl', 0, .53, zf + .17, .46, .14, .40, STONE, .02)
    bx('fpm', 0, .64, zf + .14, .86, .07, .52, WOOD, .015)
    v = [(-.36, 0, -7.2), (0, 0, -6.9), (.36, 0, -7.2), (.36, 0, -7.45), (-.36, 0, -7.45)]
    vs = [p3(a[0], .02, a[2]) for a in v] + [p3(a[0], .60, a[2]) for a in v]
    mesh_ob('fpk', vs, [(0, 1, 6, 5), (1, 2, 7, 6), (2, 3, 8, 7), (4, 0, 5, 9), (5, 6, 7, 8, 9)], STONE2)
    sp('fps', 0, .67, zf + .16, .3, SNOW2, 14, (1.35, .16, .8))
    sp('fpe', 0, .06, zf + .26, .17, EMBER, 12, (1.2, .5, .5))
    point('fpl', p3(0, .25, zf - .05), 9, (1, .5, .18), 'a', .1)
    lamp(-2.0, -1.4)
    lamp(2.45, -9.8)
    lamp(-2.45, -8.0)
    for k, (x, z) in enumerate(((-1.9, -5.6), (1.95, -4.6))):
        lolly(x, z, .9, .26, (PURP, GREEN)[k], WHITE, turn=.3 * (1 - 2 * k))
    gift(2.0, -6.4, .5, .42, BLUE, GOLD, .3)


def h6():
    h = common(5, fz=(-.9, -3.4))
    m = h['mov'][0]
    cx, cz, r = m['x'], m['z'], m['R']
    P = [(cx + 3.35 * math.sin(a), cz + 3.35 * math.cos(a)) for a in (.62, 1.45, 2.3, math.pi, -2.3, -1.45, -.62)]
    for p in P:
        post(*p)
    festoon((1.7, -3.4), P[0])
    festoon(P[-1], (-1.7, -3.4))
    for a, b in zip(P, P[1:]):
        festoon(a, b)
    # sleepers and rails, flush with the carpet
    for k in range(44):
        a = 2 * math.pi * k / 44
        bx('slp', cx + r * math.cos(a), .004, cz + r * math.sin(a), .42, .012, .09, WOOD, .003, -a)
    for q in (-.115, .115):
        n = 72
        tu('rl', [(cx + (r + q) * math.cos(2 * math.pi * k / n), .016, cz + (r + q) * math.sin(2 * math.pi * k / n)) for k in range(n)], .011, M('steel', '#c3ccd6', .3, .9), kind='POLY', cyclic=True)
    # a signal, and a platform with presents waiting for the train
    cy('sig', 1.55, 0, -4.35, .035, 1.3, IRON, 8)
    bx('sigb', 1.55, 1.34, -4.35, .20, .40, .12, COAL, .03)
    sp('sigr', 1.55, 1.43, -4.28, .055, M('sigr', '#000', emit='#ff3b2a', estr=5), 10)
    sp('sigg', 1.55, 1.27, -4.28, .055, M('sigg', '#0a2a12', .4), 10)
    bx('plt', -3.75, .11, -5.6, 1.2, .22, 2.0, WOOD, .02, .55)
    gift(-3.8, -5.5, .5, .42, RED, WHITE, .4, .22)
    gift(-3.4, -6.0, .36, .3, GREEN, GOLD, .1, .22)
    gift(-4.1, -4.95, .34, .34, BLUE, WHITE, .7, .22)
    lamp(-1.95, -4.3)
    lamp(3.1, -10.6)
    lamp(-3.2, -10.4)


def h7():
    h = common(6, fz=(-1.0, -3.6, -7.6, -11.2), skip=(-4.4005, -6.3005), sk=WOOD, base=lambda x, z: ground(C[6], x, z) if z > -4.4 else 0)
    # the dip, with the sleigh parked in it
    z0, z1, D = -4.42, -6.28, -1.15
    n = 16
    vs, fs = [], []
    for i in range(n + 1):
        x = -2.9 + 5.8 * i / n
        for (z, y) in ((z0, .0 if abs(x) > 1.06 else .40), (z0 - .02, -.35), (z0 - .16, D + .12), (z0 - .4, D), (z1 + .4, D), (z1 + .16, D + .12), (z1 + .02, -.35), (z1, -.01)):
            vs.append(p3(x, y + (.05 * noise.noise(Vector((x * 2, z * 3, 1))) if y < -.5 else 0), z))
    for i in range(n):
        for j in range(7):
            a = i * 8 + j
            fs.append((a, a + 1, a + 9, a + 8))
    mesh_ob('dip', vs, fs, SNOW2, True)
    for sg in (-1, 1):
        v = [p3(sg * 2.9, .1, z0), p3(sg * 2.9, D, z0), p3(sg * 2.9, D, z1), p3(sg * 2.9, .1, z1)]
        mesh_ob('dipe', v, [(0, 1, 2, 3)], SNOW2)
    # planks up the front of the jump
    bx('lip', 0, .425, -4.36, 2.14, .05, .10, RED, .01)
    zc = -5.3
    y = D + .22
    # the sleigh
    for sg in (-1, 1):
        zz = zc + sg * .30
        tu('run', [(-1.15, y - .02, zz), (-.7, y - .14, zz), (.6, y - .14, zz), (1.0, y - .05, zz), (1.18, y + .18, zz), (1.02, y + .30, zz)], .03, GOLD)
        for x in (-.6, .3):
            tu('rst', [(x, y - .14, zz), (x + .05, y + .12, zz * .5 + zc * .5)], .022, GOLD)
        pr = [(-.95, .10), (-1.02, .62), (-.86, .80), (-.70, .58), (-.45, .42), (.25, .36), (.62, .46), (.84, .30), (.76, .10)]
        a = [p3(px, y + py, zz) for px, py in pr]
        b = [p3(px, y + py, zz - sg * .05) for px, py in pr]
        k = len(pr)
        mesh_ob('sls', a + b, [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)], RED)
        tu('slt', [(px, y + py + .01, zz) for px, py in pr[1:-1]], .022, GOLD, kind='POLY')
    bx('slf', -.08, y + .14, zc, 1.55, .08, .60, RED, .02)
    bx('slk', -.92, y + .44, zc, .10, .62, .60, RED, .03)
    bx('sst', -.62, y + .32, zc, .42, .22, .54, M('seat', '#6b1420', .9), .05, seg=2)
    sp('sack', .10, y + .44, zc, .32, M('sack', '#8a6a44', .9), 16, (1.05, .85, .8))
    gift(.32, zc + .05, .22, .2, BLUE, GOLD, .3, y + .62)
    gift(-.02, zc - .05, .2, .18, GREEN, WHITE, -.2, y + .66)
    # two reindeer, waiting beside it
    for x, t in ((2.15, 0), (2.62, .1)):
        deer(x, -5.05 - (x - 2.15) * 1.2, .0, x < 2.4)
    lamp(-1.9, -3.4)
    lamp(2.3, -8.6)
    lamp(-2.3, -9.8)
    gift(-2.35, -8.0, .5, .42, PURP, WHITE, .2)


FUR, FUR2 = M('fur', '#8a5b35', .9), M('fur2', '#d9bf97', .9)


def deer(x, z, y=0, red=False, h=1.0, turn=-1.35):
    """looking across at the jump"""
    c, sn = math.cos(turn), math.sin(turn)
    q = lambda f, k, u: (x + (-sn * f + c * k) * h, y + u * h, z + (c * f + sn * k) * h)
    sp('dr', *q(0, 0, .62), .24 * h, FUR, 16, (.85, .85, 1.45), (0, 0, -turn))
    for f in (-.22, .22):
        for k in (-.11, .11):
            cy('drl', *q(f, k, 0), .034 * h, .52 * h, FUR, 8, .055 * h)
            cy('drh', *q(f, k, 0), .040 * h, .07 * h, COAL, 8)
    tu('drn', [q(.24, 0, .70), q(.36, 0, .92), q(.42, 0, 1.06)], .095 * h, FUR)
    sp('drd', *q(.50, 0, 1.12), .135 * h, FUR, 14, (.9, .9, 1.25), (0, 0, -turn))
    sp('drm', *q(.63, 0, 1.07), .085 * h, FUR2, 12)
    sp('drz', *q(.715, 0, 1.10), .045 * h, M('nosered', '#000', emit='#ff2a1c', estr=6) if red else COAL, 10)
    for k in (-1, 1):
        sp('dre', *q(.57, k * .085, 1.17), .020 * h, COAL, 8)
        sp('drr', *q(.42, k * .15, 1.19), .055 * h, FUR, 8, (1.3, .55, .5))
        a = q(.44, k * .06, 1.22)
        for g in (((.44, .06, 1.22), (.40, .13, 1.40), (.44, .22, 1.56), (.50, .22, 1.66)), ((.41, .13, 1.40), (.52, .16, 1.50)), ((.43, .20, 1.52), (.34, .27, 1.60))):
            tu('dra', [q(f, k * w, u) for f, w, u in g], .017 * h, FUR2)
    sp('drt', *q(-.36, 0, .72), .06 * h, FUR2, 8)
    la('drc', *q(.33, 0, .84), [(.10 * h, -.03), (.115 * h, 0), (.10 * h, .03)], RED, 14, (.5 * c, .5 * sn, 0))
    sp('drb', *q(.42, 0, .80), .03 * h, GOLD, 8)


def h8():
    h = common(7, fz=(-.4, -2.6, -5.8, -9.2))
    for b in h['blk']:
        if b['k'] == 'bush':
            o = sp('bsh', b['x'], .30, b['z'], b['r'] + .05, LEAF, 22, (1, 1.05, 1))
            disp(o, .10, .10)
            sp('bss', b['x'], .53, b['z'], b['r'] * .9, SNOW2, 16, (1, .42, 1))
            for k in range(16):
                a, t = R.uniform(0, 6.28), R.uniform(.12, .5)
                rr = (b['r'] + .05) * math.sqrt(max(0, 1 - ((t - .30) / .42) ** 2))
                sp('bry', b['x'] + rr * math.cos(a), t, b['z'] + rr * math.sin(a), .026, RED, 6)
        else:
            la('bwl', b['x'], 0, b['z'], [(.17, 0), (.175, .03), (.14, .11), (.125, .11), (.11, .04), (0, .035)], BLUE, 20)
            sp('bwf', b['x'], .055, b['z'], .115, M('kib', '#8b5a2b', .9), 12, (1, .4, 1))
            tx('bwt', 'MARLEY', b['x'], .052, b['z'] + .168, .055, WHITE, .003)
    # the way in: an arch with his name on
    zf = -8.92
    for sg in (-1, 1):
        cy('ap', sg * .80, 0, zf, .06, 1.12, WOOD, 10)
        sp('aps', sg * .80, 1.14, zf, .085, SNOW2, 8, (1, .5, 1))
    bx('apb', 0, 1.02, zf, 1.72, .30, .07, WOOD, .02)
    tx('apt', 'MARLEY', 0, 1.02, zf + .045, .23, NUM, .008)
    for sg in (-1, 1):
        bone(sg * .62, 1.02, zf + .05, .13, .35 * sg)
    sp('apn', 0, 1.18, zf, .3, SNOW2, 14, (2.7, .22, .22))
    # his kennel, behind
    kz = -11.75
    bx('kn', 0, .5, kz, 1.35, 1.05, 1.1, RED, .02)
    v = [(-.85, 1.0, kz + .72), (.85, 1.0, kz + .72), (.85, 1.0, kz - .72), (-.85, 1.0, kz - .72), (0, 1.62, kz + .72), (0, 1.62, kz - .72)]
    mesh_ob('knr', [p3(*a) for a in v], [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5), (0, 3, 2, 1)], WHITE)
    vs = [(-.90, .99, kz + .75), (0, 1.66, kz + .75), (.90, .99, kz + .75), (-.90, .99, kz - .75), (0, 1.66, kz - .75), (.90, .99, kz - .75)]
    o = mesh_ob('knsn', [p3(*a) for a in vs], [(0, 1, 4, 3), (1, 2, 5, 4)], SNOW2, True)
    so = o.modifiers.new('so', 'SOLIDIFY')
    so.thickness = .12
    so.offset = -1
    sp('knd', 0, .34, kz + .55, .34, COAL, 20, (1, 1.15, .06))
    bone(0, 1.13, kz + .74, .20, 0)
    for sg in (-1, 1):
        point('knl', p3(sg * .5, .9, kz + .95), 5, (1, .7, .4), 'a', .06)
        sp('knb', sg * .78, .86, kz + .60, .05, LAMP, 8)
    for x, z in ((-2.9, -3.0), (2.85, -4.4), (1.4, -10.8), (-1.5, -11.1), (2.95, -7.6)):
        sp('tb', x, .09, z, .08, M('tball', '#cfe032', .8), 12)
        bone(x + .4, .07, z + .3, .15, R.uniform(0, 3), True)
    lamp(-2.85, -4.4)
    lamp(2.9, -6.6)
    lamp(-2.35, -1.7)


BONE = M('bone', '#f3ead6', .7, .1)


def bone(x, y, z, r, turn=0, flat=False):
    ax = (math.cos(turn), math.sin(turn))
    f = (lambda a, b: (x + ax[0] * a - ax[1] * b, y, z - ax[1] * a - ax[0] * b)) if flat else (lambda a, b: (x + ax[0] * a - ax[1] * b, y + ax[1] * a + ax[0] * b, z))
    tu('bn', [f(-r * .8, 0), f(r * .8, 0)], r * .22, BONE)
    for sg in (-1, 1):
        for k in (-1, 1):
            sp('bn', *f(sg * r * .85, k * r * .2), r * .3, BONE, 8)


def h9():
    h = common(8, fz=(-.6, -3.0, -6.0, -8.6))
    for x, z, w, hh, c, rb, t in ((-1.6, -10.6, .8, .6, RED, GOLD, .2), (1.65, -10.7, .7, .75, GREEN, WHITE, -.25), (-2.4, -11.2, .55, .45, BLUE, WHITE, .5), (2.4, -11.5, .6, .5, PURP, GOLD, .1), (-1.6, -10.6, .46, .36, WHITE, RED, .6), (1.2, -11.6, .5, .4, ORAN, WHITE, .4), (-1.0, -11.7, .5, .5, GOLD, RED, 0)):
        gift(x, z, w, hh, c, rb, t, .6 if c is WHITE else 0)
    lamp(-1.8, -1.2)
    lamp(1.8, -1.2)


for f in (h1, h2, h3, h4, h5, h6, h7, h8, h9):
    f()
