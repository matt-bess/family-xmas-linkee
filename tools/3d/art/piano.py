"""The same sitting room, seen from the piano stool: a black baby grand with its lid down, facing the fire. The keys are left out here
(the page draws them, so they can move). Units are metres. Piano coordinates: x across, y away from the player, from the front edge of the
keys; Y0 puts it in the room."""
import sys, math, random
sys.path.insert(0, '/home/claude/set')
from bl import *
import room
Y0 = -4.35
KEYZ, LIDZ = .735, 1.008
CAM = dict(loc=(0, -5.78, 1.78), pitch=-15.2, vfov=47.5)
# the outline of the case, clockwise from the front left, seen from above
def outline(n=14, grow=0.0):
    P = [(-.745, .30), (-.745, 1.02)]
    def bez(a, b, c, d, k):
        return [tuple((1 - t) ** 3 * a[i] + 3 * (1 - t) ** 2 * t * b[i] + 3 * (1 - t) * t * t * c[i] + t ** 3 * d[i] for i in (0, 1)) for t in [(j + 1) / k for j in range(k)]]
    P += bez((-.745, 1.02), (-.745, 1.40), (-.66, 1.60), (-.40, 1.60), n)
    P += bez((-.40, 1.60), (-.12, 1.60), (.02, 1.46), (.12, 1.22), n)
    P += bez((.12, 1.22), (.24, .92), (.70, 1.02), (.745, .62), n + 4)
    P += [(.745, .30)]
    if grow:
        Q = []
        m = len(P)
        for i in range(m):
            a, b, c = P[i - 1], P[i], P[(i + 1) % m]
            tx, ty = c[0] - a[0], c[1] - a[1]
            if i == 0: tx, ty = 0, 1
            if i == m - 1: tx, ty = 0, -1
            l = math.hypot(tx, ty) or 1
            Q.append((b[0] - ty / l * grow, b[1] + tx / l * grow))
        Q[0] = (Q[0][0], P[0][1] - grow); Q[-1] = (Q[-1][0], P[-1][1] - grow)
        P = Q
    return P
def slab(name, pts, z0, z1, m, bevel=.004, inner=None):
    """a flat shape with thickness; inner cuts a hole (a rim)"""
    n = len(pts); V, F = [], []
    if inner is None:
        for z in (z0, z1): V += [(x, y + Y0, z) for x, y in pts]
        F = [tuple(range(n))[::-1] if True else 0, tuple(range(n, 2 * n))]
        F += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    else:
        for z in (z0, z1):
            for q in (pts, inner): V += [(x, y + Y0, z) for x, y in q]
        for i in range(n):
            j = (i + 1) % n
            F += [(i, j, 2 * n + j, 2 * n + i), (n + j, n + i, 3 * n + i, 3 * n + j), (2 * n + i, 2 * n + j, 3 * n + j, 3 * n + i), (j, i, n + i, n + j)]
    ob = mesh_ob(name, V, F, m, False)
    import bmesh
    b = bmesh.new(); b.from_mesh(ob.data); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(ob.data); b.free()
    if bevel:
        md = ob.modifiers.new('b', 'BEVEL'); md.width = bevel; md.segments = 3; md.limit_method = 'ANGLE'; md.angle_limit = math.radians(40); md.harden_normals = False
    for p in ob.data.polygons: p.use_smooth = False
    return ob
def prof(name, yz, x0, x1, m, bevel=.004):
    """a side profile (y, z) given thickness in x"""
    n = len(yz); V = [(x0, y + Y0, z) for y, z in yz] + [(x1, y + Y0, z) for y, z in yz]; F = [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]
    ob = mesh_ob(name, V, F, m, False)
    import bmesh
    b = bmesh.new(); b.from_mesh(ob.data); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(ob.data); b.free()
    md = ob.modifiers.new('b', 'BEVEL'); md.width = bevel; md.segments = 3; md.limit_method = 'ANGLE'; md.angle_limit = math.radians(35)
    return ob
FLAMES = []
BULBS = []
def build(q=1.0):
    s = room.build()
    ebony = mat('ebony', '#060607', .09, coat=1.0); satin = mat('satin', '#0b0b0d', .34); wood = mat('keybed', '#a9794a', .5, wood=True, col2='#7a5430', scale=(12, 1.2, 12), vscale=2); felt = mat('felt', '#8c1420', .95, sheen=.8); gold = mat('pgold', '#d9a441', .2, 1.0); wax = mat('pwax', '#fff1d6', .45, sss=.8, sssr=(.02, .012, .006)); fl = mat('pflame', '#ffb35c', .4, emit='#ffab4a', estr=34)
    O = outline()
    slab('rim', O, .655, .985, ebony, .005, inner=outline(grow=-.05)); slab('sound', outline(grow=-.03), .70, .72, wood, 0)
    slab('lid', outline(grow=.014), .985, LIDZ, ebony, .006)
    # the front: key bed, slip, cheeks, arms, fallboard, shelf
    box('bed', (1.49, .36, .055), (0, Y0 + .165, .6625), ebony, .004); box('bedtop', (1.26, .165, .006), (0, Y0 + .085, .693), wood, 0); box('slip', (1.33, .020, .085), (0, Y0 - .012, .682), ebony, .006)
    for sx in (-1, 1):
        box('cheek', (.040, .165, .075), (sx * .640, Y0 + .078, .722), ebony, .006)
        prof('arm', [(-.030, .635), (-.030, .800), (-.022, .842), (.006, .872), (.060, .890), (.130, .905), (.200, .935), (.262, .985), (.32, .985), (.32, .635)], sx * .702 - .043, sx * .702 + .043, ebony, .010)
    box('fall', (1.33, .018, .215), (0, Y0 + .185, .838), ebony, .006, (-.16, 0, 0)); box('felt', (1.232, .012, .010), (0, Y0 + .1585, KEYZ + .003), felt, .003)
    box('shelf', (1.33, .16, .016), (0, Y0 + .262, .952), satin, .004); box('desk', (.84, .13, .012), (0, Y0 + .268, .967), ebony, .004)
    text('maker', 'Marley & Son', .052, (0, Y0 + .1725, .846), gold, '/home/claude/set/fonts/' + SCRIPT, .0012, .0004, rot=(math.pi / 2 - .16, 0, 0))
    # legs, wheels, pedals
    for lx, ly in ((-.63, .24), (.63, .24), (-.26, 1.36)):
        box('leg', (.105, .105, .16), (lx, Y0 + ly, .575), ebony, .010); prof2 = lathe('legl', [(0, 0), (.030, 0), (.036, .06), (.046, .40), (.050, .44), (0, .44)], ebony, 40, (lx, Y0 + ly, .075)); cyl('cast', .026, .05, (lx - .012, Y0 + ly, .028), gold, rot=(0, math.pi / 2, 0), seg=24, bevel=.004); cyl('castp', .012, .045, (lx, Y0 + ly, .042), gold, seg=16)
    for sx in (-1, 1): box('lyre', (.022, .03, .50), (sx * .075, Y0 + .42, .39), ebony, .006)
    box('lyreb', (.24, .10, .05), (0, Y0 + .40, .125), ebony, .010)
    for k in (-1, 0, 1): box('ped', (.026, .13, .010), (k * .06, Y0 + .30, .098), gold, .004)
    # candles on the back left corner, and holly between them
    for cx, cy, h in ((-.615, 1.10, .20), (-.545, 1.30, .27), (-.640, 1.31, .13)):
        lathe('cst', [(0, 0), (.040, 0), (.042, .005), (.016, .012), (.013, .030), (.020, .038), (.020, .046), (0, .046)], gold, 36, (cx, Y0 + cy, LIDZ)); cyl('cwx', .0125, h, (cx, Y0 + cy, LIDZ + .046), wax, seg=24, bevel=.003); z = LIDZ + .046 + h
        cyl('wick', .0012, .008, (cx, Y0 + cy, z), satin, seg=8); o = lathe('fl', [(0, 0), (.0042, .006), (.0058, .013), (.0036, .026), (0, .040)], fl, 20, (cx, Y0 + cy, z + .004)); o.lightgroup = 'room'; point('fll', (cx, Y0 + cy, z + .02), 1.1, (1, .62, .28), 'room', .012); FLAMES.append((cx, Y0 + cy, z + .018))
    leafm = mat('hleaf', '#1f5a2c', .28, coat=.5); berr = mat('hberry', '#c3121f', .16, coat=.8); r = random.Random(4)
    for k in range(17):
        a = r.uniform(0, 6.28); cx, cy = -.60 + r.uniform(-.085, .085), 1.215 + r.uniform(-.13, .13); L, W = r.uniform(.052, .070), r.uniform(.020, .027); V, F = [], []; n = 12
        for i in range(n + 1):
            t = i / n; w = W * math.sin(math.pi * min(1, t * 1.02)) ** .7 * (1 + .34 * (1 if i % 3 == 1 else -.35)); z = .010 + .016 * math.sin(math.pi * t); ca, sa = math.cos(a), math.sin(a)
            for v, zz in ((-w, .006), (0, 0), (w, .006)): V.append((cx + (t * L) * ca - v * sa, Y0 + cy + (t * L) * sa + v * ca, LIDZ + z + zz * (1 if i % 3 == 1 else .3)))
        for i in range(n):
            b = 3 * i; F += [(b, b + 1, b + 4, b + 3), (b + 1, b + 2, b + 5, b + 4)]
        mesh_ob('hl', V, F, leafm, True)
        if k % 2 == 0: ball('hb', .0085, (cx + r.uniform(-.02, .02), Y0 + cy + r.uniform(-.02, .02), LIDZ + .010), berr, 14)
    # fairy lights laid round the edge of the lid, so the lacquer picks them up
    E = outline(24, grow=-.040); E = E[1:-1]; wire = mat('pwire', '#1d3a20', .6); cols = ['#ffb35c', '#ff4a35', '#46d06a', '#4aa8ff', '#ffd23f', '#ff6fb0']; bm = [mat('pb%d' % i, c, .25, emit=c, estr=8) for i, c in enumerate(cols)]
    L = [0]
    for a, b in zip(E, E[1:]): L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    tot = L[-1]; n = 150; hooks = 13; pts = []
    def at(d):
        for i in range(len(L) - 1):
            if L[i + 1] >= d: u = (d - L[i]) / max(1e-6, L[i + 1] - L[i]); return (E[i][0] + (E[i + 1][0] - E[i][0]) * u, E[i][1] + (E[i + 1][1] - E[i][1]) * u)
        return E[-1]
    for i in range(n + 1):
        d = tot * i / n; x, y = at(d); u = d / tot * hooks * 6.283; k = .016 * math.sin(u) + .007 * math.sin(u * 2.7 + 1); x2, y2 = at(min(tot, d + .02)); tx, ty = x2 - x, y2 - y; l = math.hypot(tx, ty) or 1; pts.append((x - ty / l * k, Y0 + y + tx / l * k, LIDZ + .005 + .004 * abs(math.sin(u * 1.9))))
    tube('pwire', pts, .0022, wire, kind='POLY')
    for i in range(2, n, 3):
        x, y, z = pts[i]; o = ball('pbulb', .0082, (x, y, z + .006), bm[(i // 3) % 6], 12, scale=(1, 1, 1.35)); o.lightgroup = 'tree'; BULBS.append((x, y, z + .006, (i // 3) % 6))
    return s
SCRIPT = 'GochiHand.ttf'
def camera(s, res, vfov=None):
    c = CAM; p = math.radians(c['pitch']); l = c['loc']; return room.camera(s, l, (l[0], l[1] + math.cos(p) * 4, l[2] + math.sin(p) * 4), vfov or c['vfov'], res)
