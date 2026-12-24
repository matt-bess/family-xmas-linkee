"""kit.py: the parts the crazy golf course is made from. Built on bl.py. Places are given in the game's own metres (x right, y up, z towards you);
Blender's are x, -z, y."""
import sys, json, subprocess, math
import os
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(HERE + '/../../..')
sys.path.insert(0, HERE + '/../art')
import numpy as np
from bl import *
import bl
OSW = HERE + '/../art/fonts/'
C = json.loads(subprocess.check_output(['node', '--input-type=module', '-e', "import{HOLES}from'" + REPO + "/tools/3d/src/games/course.js';console.log(JSON.stringify(HOLES))"]))
S = {'g': 'sc', 'o': (0, 0, 0)}          # which piece is being made, and where its middle is
_link = bl.link


def link(ob, coll=None):
    _link(ob, coll)
    ob['g'] = S['g']
    return ob


bl.link = link
GLOSS, EM = {}, {}


def M(name, col, rough=.6, gloss=0, emit=None, estr=1, **k):
    """a material that remembers how shiny it is, and whether it glows, for the game"""
    if emit:
        EM[name] = (emit, estr)
        m = mat(name, '#000000', .6, emit=emit, estr=estr, **k)
    else:
        m = mat(name, col, rough, **k)
    GLOSS[name] = gloss
    return m


def p3(x, y, z):
    o = S['o']
    return (x + o[0], -(z + o[2]), y + o[1])


def at(o, g=None):
    S['o'] = o
    if g:
        S['g'] = g


def bx(name, x, y, z, w, h, d, m, bev=.012, turn=0, tilt=(0, 0), seg=1):
    """a box: middle, then width, height, depth"""
    return box(name, (w, d, h), p3(x, y, z), m, bev, (tilt[0], tilt[1], turn), seg)


def sp(name, x, y, z, r, m, seg=14, sc=(1, 1, 1), rot=(0, 0, 0)):
    """a ball; sc is width, height, depth"""
    return ball(name, r, p3(x, y, z), m, seg, (sc[0], sc[2], sc[1]), rot)


def cy(name, x, y, z, r, h, m, seg=14, r2=None, bev=0, rot=(0, 0, 0)):
    return cyl(name, r, h, p3(x, y, z), m, rot, seg, bev, r2=r2)


def la(name, x, y, z, prof, m, seg=20, rot=(0, 0, 0)):
    return lathe(name, prof, m, seg, p3(x, y, z), rot)


def tu(name, pts, r, m, **k):
    k.setdefault('res', 3)
    o = tube(name, [p3(*p) for p in pts], r, m, **k)
    o.data.bevel_resolution = 1
    return o


def tx(name, s, x, y, z, size, m, ext=.012, turn=0, font='Oswald-Bold.ttf', flat=False):
    import os
    f = OSW + font
    o = text(name, s, size, p3(x, y, z), m, f if os.path.exists(f) else None, ext, 0, (0 if flat else math.pi / 2, 0, turn))
    o.data.resolution_u = 3
    return o


def striped(name, pts, r, a, b, stripe=.13, ring=10, sub=1):
    """a stick of rock: a round bar along pts with two stripes winding round it. Every ring of points is slid along the bar as it goes round,
    so that the edges of the stripes are edges of the model: clean lines, and far fewer points. sub: rings to a stripe, for bars that bend"""
    P = [Vector(p3(*p)) for p in pts]
    L = [0]
    for i in range(1, len(P)):
        L.append(L[-1] + (P[i] - P[i - 1]).length)
    tot = L[-1]

    def pos(s):
        for i in range(1, len(P)):
            if s <= L[i] or i == len(P) - 1:
                return P[i - 1].lerp(P[i], (s - L[i - 1]) / max(1e-6, L[i] - L[i - 1]))
    m = max(2, int(tot / .02))
    F, up = [], None                                       # which way is up, all along it
    for i in range(m + 1):
        s = tot * i / m
        d = (pos(min(tot, s + .01)) - pos(max(0, s - .01))).normalized()
        if up is None:
            up = d.orthogonal().normalized()
        up = (up - d * up.dot(d)).normalized()
        F.append((pos(s), up.copy(), d.cross(up)))

    def fr(s):
        u = s / tot * m
        i = min(m - 1, int(u))
        t = u - i
        return tuple(F[i][k].lerp(F[i + 1][k], t) for k in range(3))
    ds = stripe / sub
    n = int(math.ceil(tot / ds)) + 2 * sub
    vs, fs, mi = [], [], []
    for i in range(n + 1):
        for j in range(ring + 1):
            c, u, q = fr(min(tot, max(0, i * ds - 2 * stripe * j / ring)))
            t = 2 * math.pi * j / ring
            vs.append(c + (u * math.cos(t) + q * math.sin(t)) * r)
    w = ring + 1
    for i in range(n):
        for j in range(ring):
            fs.append((i * w + j, i * w + j + 1, (i + 1) * w + j + 1, (i + 1) * w + j))
            mi.append((i // sub) % 2)
    k = len(vs)
    for s in (0, tot):
        c, u, q = fr(s)
        vs.extend(c + (u * math.cos(2 * math.pi * j / ring) + q * math.sin(2 * math.pi * j / ring)) * r for j in range(ring))
    fs += [tuple(range(k + ring - 1, k - 1, -1)), tuple(range(k + ring, k + 2 * ring))]
    mi += [0, 0]
    ob = mesh_ob(name, vs, fs, a, True)
    ob.data.materials.append(b)
    ob.data.polygons.foreach_set('material_index', mi)
    tidy(ob)
    return ob


def tidy(ob, d=1e-4):
    """join points that are in the same place, and lose anything that's come to nothing"""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=d)
    bmesh.ops.dissolve_degenerate(bm, dist=d, edges=bm.edges[:])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(ob.data)
    bm.free()


# ------------------------------------------------ the ground, the same as golf.js has it
def ground(h, x, z):
    y = 0
    P = h.get('prof')
    if P:
        if z > P[0][0]:
            y = P[0][1]
        elif z < P[-1][0]:
            y = P[-1][1]
        else:
            for a, b in zip(P, P[1:]):
                if b[0] <= z <= a[0]:
                    y = a[1] + (b[1] - a[1]) * (z - a[0]) / ((b[0] - a[0]) or 1)
                    break
    for b in h.get('hump') or []:
        u, w = (x - b['x']) / b['rx'], (z - b['z']) / b['rz']
        d = 1 - u * u - w * w
        if d > 0:
            y += b['h'] * d * d
    return y


def inside(P, x, z):
    c = False
    j = len(P) - 1
    for i in range(len(P)):
        a, b = P[i], P[j]
        if (a[1] > z) != (b[1] > z) and x < (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) + a[0]:
            c = not c
        j = i
    return c


def felt(h, m, ice=None, skip=None):
    """the playing surface: the outline, cut into strips so that it can go up and down"""
    bm = bmesh.new()
    vs = [bm.verts.new((p[0], -p[1], 0)) for p in h['out']]
    bm.faces.new(vs)
    zs = [p[1] for p in h['out']]
    cuts = set(np.round(np.arange(min(zs), max(zs), .3), 3).tolist())
    for p in h.get('prof') or []:
        cuts.add(p[0])
    for b in h.get('hump') or []:
        cuts |= set(np.round(np.arange(b['z'] - b['rz'], b['z'] + b['rz'], .07), 3).tolist())
    if ice:
        cuts |= set(ice)
    if skip:
        cuts |= set(skip)
    for c in sorted(cuts):
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, -c, 0), plane_no=(0, 1, 0), dist=1e-5)
    if skip:
        kill = [f for f in bm.faces if skip[1] < -f.calc_center_median().y < skip[0]]
        bmesh.ops.delete(bm, geom=kill, context='FACES')
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    for v in bm.verts:
        z = -v.co.y
        v.co.z = ground(h, v.co.x, z)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for f in bm.faces:
        if f.normal.z < 0:
            f.normal_flip()
    me = bpy.data.meshes.new('felt')
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new('felt', me)
    ob.location = p3(0, 0, 0)
    link(ob)
    setmat(ob, m)
    if ice:
        ob.data.materials.append(mat('ice', '#bfe4f5', .12))
        for f in me.polygons:
            z = -f.center.y
            f.material_index = 1 if ice[1] < z < ice[0] else 0
    me.shade_smooth()
    return ob


def along(P, ds):
    """walk round a closed outline in even steps: places, the outward way, and how far along"""
    P = [Vector((p[0], p[1])) for p in P]
    n = len(P)
    ar = sum(P[i].x * P[(i + 1) % n].y - P[(i + 1) % n].x * P[i].y for i in range(n))
    sg = 1 if ar > 0 else -1
    L = [0]
    for i in range(n):
        L.append(L[-1] + (P[(i + 1) % n] - P[i]).length)
    m = max(8, round(L[-1] / ds))
    o = []
    k = 0
    for i in range(m):
        s = L[-1] * i / m
        while s > L[k + 1]:
            k += 1
        a, b = P[k % n], P[(k + 1) % n]
        t = (s - L[k]) / max(1e-6, L[k + 1] - L[k])
        d = (b - a).normalized()
        nr = Vector((d.y, -d.x)) * sg
        # near a corner, share the turn out
        e = .06
        if (s - L[k]) < e:
            c = (a - P[(k - 1) % n]).normalized()
            n0 = Vector((c.y, -c.x)) * sg
            w = .5 + .5 * (s - L[k]) / e
            nr = (nr * w + n0 * (1 - w)).normalized()
        elif (L[k + 1] - s) < e:
            c = (P[(k + 2) % n] - b).normalized()
            n0 = Vector((c.y, -c.x)) * sg
            w = .5 + .5 * (L[k + 1] - s) / e
            nr = (nr * w + n0 * (1 - w)).normalized()
        o.append((a.lerp(b, t), nr, s))
    return o, L[-1]


RAIL = [(0, -.06), (0, .105), (.018, .142), (.055, .158), (.092, .142), (.110, .105), (.110, -.06)]


def rail(h, a, b, stripe=.2, slant=.62, base=None, sub=4, prof=RAIL):
    """the rail round a hole, striped like rock. As with striped(), each ring of points slides along as it goes over, so the stripes are clean.
    Where the ground steps up or down it's cut, and the ends are filled in"""
    A, L = along(h['out'], .01)
    n = len(A)
    f = base or (lambda x, z: ground(h, x, z))
    Y = [f(p.x, p.y) for p, _, _ in A]
    k = max(2, 2 * round(L / stripe / 2))
    ds = L / k / sub
    N, Q = k * sub, len(prof)
    sh = [0]
    for i in range(1, Q):
        sh.append(sh[-1] + slant * math.hypot(prof[i][0] - prof[i - 1][0], prof[i][1] - prof[i - 1][1]))

    def at_(s, c):
        u = (s % L) / L * n
        i = int(u) % n
        t = u - int(u)
        p, q, y0, y1 = A[i], A[(i + 1) % n], Y[i], Y[(i + 1) % n]
        if abs(y0 - y1) > .1:
            t = round(t)
        v = p[0].lerp(q[0], t) + (p[1].lerp(q[1], t)).normalized() * prof[c][0]
        return (v.x, -v.y, y0 + (y1 - y0) * t + prof[c][1])
    J = [(i + .5) / n * L for i in range(n) if abs(Y[i] - Y[(i + 1) % n]) > .1]
    vs, fs, mi = [], [], []
    if not J:
        for i in range(N):
            vs += [at_(i * ds - sh[c], c) for c in range(Q)]
        for i in range(N):
            j = (i + 1) % N
            for c in range(Q - 1):
                fs.append((i * Q + c, j * Q + c, j * Q + c + 1, i * Q + c + 1))
                mi.append((i // sub) % 2)
    for a0, b0 in zip(J, J[1:] + [J[0] + L]) if J else []:
        e = .012
        i0, i1, k0 = int(a0 / ds), int(math.ceil((b0 + sh[-1]) / ds)), len(vs) // Q
        for i in range(i0, i1 + 1):
            vs += [at_(min(b0 - e, max(a0 + e, i * ds - sh[c])), c) for c in range(Q)]
        for i in range(i1 - i0):
            for c in range(Q - 1):
                q = (k0 + i) * Q + c
                fs.append((q, q + Q, q + Q + 1, q + 1))
                mi.append(((i + i0) // sub) % 2)
        for t in (k0, k0 + i1 - i0):
            fs.append(tuple(t * Q + c for c in range(Q)))
            mi.append(1)
    ob = mesh_ob('rail', vs, fs, a, True, p3(0, 0, 0))
    ob.data.materials.append(b)
    ob.data.polygons.foreach_set('material_index', mi)
    tidy(ob)
    ob.data.shade_smooth()
    return ob


def skirt(h, m, out=.10, lo=-.12, base=None, step=.12, only=None):
    """the sides of anything raised up"""
    A, L = along(h['out'], step)
    f = base or (lambda x, z: ground(h, x, z))
    vs, fs = [], []
    N = len(A)
    for p, nr, s in A:
        q = p + nr * out
        y = f(p.x, p.y)
        for t in (0, .33, .66, 1):
            vs.append((q.x, -q.y, lo + (y - .03 - lo) * t))
    for i in range(N):
        j = (i + 1) % N
        if max(vs[i * 4 + 3][2], vs[j * 4 + 3][2]) < .0 or only and not only(A[i][0].x, A[i][0].y):
            continue
        for c in range(3):
            fs.append((i * 4 + c, j * 4 + c, j * 4 + c + 1, i * 4 + c + 1))
    ob = mesh_ob('skirt', vs, fs, m, False, p3(0, 0, 0))
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    return ob
