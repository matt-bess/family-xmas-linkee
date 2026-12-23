"""Marley: a brown Sprocker lying by the fire, chin on his paws. Built from smooth-blended ellipsoids, then furred strand by strand.
Dog space: +x towards the nose, z up. pose: breath, head(pitch,yaw,lift), ear(l,r), tail, eyes(0 shut..1 open)."""
import sys, math, random
sys.path.insert(0, '/home/claude/set')
import numpy as np
from skimage.measure import marching_cubes
from bl import *

rng = np.random.default_rng(5)


def ell(p, c, r, rot=None):
    q = p - np.array(c)
    if rot is not None:
        q = q @ rot
    r = np.array(r)
    k0 = np.linalg.norm(q / r, axis=-1)
    k1 = np.linalg.norm(q / (r * r), axis=-1)
    return k0 * (k0 - 1) / np.maximum(k1, 1e-9)


def cap(p, a, b, ra, rb):
    a, b = np.array(a, float), np.array(b, float)
    ab = b - a
    t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(p - (a + t[..., None] * ab), axis=-1) - (ra + (rb - ra) * t)


def smin(ds, k):
    d = ds[0]
    for e in ds[1:]:
        h = np.clip(.5 + .5 * (e - d) / k, 0, 1)
        d = e * (1 - h) + d * h - k * h * (1 - h)
    return d


def rotz(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def roty(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def rotx(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


# ---- the parts, each a distance field in dog space
def f_body(p):
    d = smin([
        ell(p, (-.25, 0, .128), (.15, .138, .13)),
        ell(p, (-.07, .0, .125), (.17, .128, .122)),
        ell(p, (.12, 0, .135), (.14, .122, .132)),
        ell(p, (.235, 0, .152), (.10, .083, .095)),
        ell(p, (-.25, .118, .085), (.13, .058, .088)),
        ell(p, (-.25, -.118, .085), (.13, .058, .088)),
    ], .07)
    legs = [cap(p, (.13, sy * .105, .055), (.36, sy * .078, .034), .044, .031) for sy in (-1, 1)]
    paws = [ell(p, (.405, sy * .076, .03), (.052, .038, .03)) for sy in (-1, 1)]
    hind = [cap(p, (-.2, sy * .165, .035), (-.09, sy * .172, .03), .034, .027) for sy in (-1, 1)]
    return smin([d] + legs + paws + hind, .028)


HP = np.array([.27, 0, .165])       # neck pivot


def f_head(p):
    skull = ell(p, (.335, 0, .17), (.086, .073, .068))
    brow = [ell(p, (.385, sy * .03, .196), (.032, .028, .02)) for sy in (-1, 1)]
    cheek = [ell(p, (.365, sy * .04, .145), (.045, .034, .036)) for sy in (-1, 1)]
    muz = cap(p, (.40, 0, .142), (.485, 0, .128), .041, .031)
    lips = [ell(p, (.455, sy * .019, .118), (.045, .021, .026)) for sy in (-1, 1)]
    return smin([skull] + brow + cheek + [muz] + lips, .026)


def f_ear(sy):
    def f(p):
        # a floppy leaf shape hanging from the side of the skull, splayed on to the paw
        a = np.array((.318, sy * .062, .205))
        b = np.array((.345, sy * .128, .062))
        ab = b - a
        L = np.linalg.norm(ab)
        u = ab / L
        q = p - a
        t = q @ u
        n = np.cross(u, np.array((1.0, 0, 0)))
        n /= np.linalg.norm(n)
        w = np.cross(n, u)
        s = np.clip(t / L, 0, 1)
        wid = .026 + .034 * np.sin(np.pi * np.clip(s * .72 + .16, 0, 1)) ** 1
        dx = (q @ w) / wid
        dy = (q @ n) / .0085
        dz = np.where(t < 0, t / .02, np.where(t > L, (t - L) / .03, 0))
        r = np.sqrt(dx * dx + dy * dy + dz * dz)
        return (r - 1) * .0085
    return f


def f_tail(p):
    pts = [(-.37, 0, .12), (-.45, .03, .075), (-.52, .085, .045), (-.555, .155, .036)]
    rr = [.03, .024, .019, .011]
    return smin([cap(p, pts[i], pts[i + 1], rr[i], rr[i + 1]) for i in range(3)], .012)


def poly(f, lo, hi, h=.0042):
    ax = [np.arange(l, u, h) for l, u in zip(lo, hi)]
    g = np.stack(np.meshgrid(*ax, indexing='ij'), -1)
    d = f(g.reshape(-1, 3)).reshape(g.shape[:3])
    v, t, n, _ = marching_cubes(d, 0, spacing=(h, h, h))
    v = v + np.array(lo)
    return v, t


def grad(f, p, e=1e-3):
    g = np.stack([(f(p + np.eye(3)[i] * e) - f(p - np.eye(3)[i] * e)) for i in range(3)], -1)
    return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)


def scatter(v, t, n):
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    ar = np.linalg.norm(np.cross(b - a, c - a), axis=1)
    i = rng.choice(len(t), n, p=ar / ar.sum())
    r1, r2 = np.sqrt(rng.random(n)), rng.random(n)
    return (1 - r1)[:, None] * a[i] + (r1 * (1 - r2))[:, None] * b[i] + (r1 * r2)[:, None] * c[i]


NP = 7


def strands(root, nrm, flow, length, lift, wave, wfreq, floor=True, curl=0.0):
    """returns (N,NP,3)"""
    N = len(root)
    flow = flow - (flow * nrm).sum(1, keepdims=True) * nrm
    flow /= np.maximum(np.linalg.norm(flow, axis=1, keepdims=True), 1e-6)
    side = np.cross(nrm, flow)
    # clumping: neighbours share a phase, so locks form
    key = np.floor(root / .011).astype(int)
    h = (key[:, 0] * 73856093 ^ key[:, 1] * 19349663 ^ key[:, 2] * 83492791) & 0xffff
    ph = h / 65535 * 6.28
    dev = (h * 31 % 997) / 997 - .5
    out = np.zeros((N, NP, 3))
    L = length * rng.uniform(.75, 1.12, N)
    for k in range(NP):
        t = k / (NP - 1)
        up = lift * (1 - t * .75)
        p = root + nrm * (L * t * up)[:, None] + flow * (L * t * (1 - lift * .4 * (1 - t)))[:, None]
        w = np.sin(ph + t * wfreq) * wave * t * L
        p += side * (w + dev * .5 * t * L)[:, None]
        p[:, 2] -= L * t * t * .28
        if floor:
            p[:, 2] = np.maximum(p[:, 2], .0025 + .002 * t)
        out[:, k] = p
    return out


def xf(p, piv, M, off=(0, 0, 0)):
    return (p - piv) @ M.T + piv + np.array(off)


_cache = {}


def parts():
    if _cache:
        return _cache
    c = _cache
    def reg(name, f, lo, hi, n, flowf, lenf, lift, wave, wf, floor=True):
        v, t = poly(f, lo, hi)
        r = scatter(v, t, n)
        r = r[r[:, 2] > .004]
        nm = grad(f, r)
        fl = flowf(r, nm)
        L = lenf(r)
        c[name] = dict(v=v, t=t, s=strands(r, nm, fl, L, lift, wave, wf, floor), L=L)
    def fbody(r, n):
        f = np.tile(np.array([-1.0, 0, 0]), (len(r), 1))
        f[:, 2] -= .55 * np.clip(np.abs(r[:, 1]) / .12, 0, 1)
        leg = (r[:, 0] > .2) & (r[:, 2] < .08)
        f[leg] = np.array([.8, 0, -.4])
        return f
    def lbody(r):
        L = np.full(len(r), .024)
        L += .016 * np.clip((r[:, 0] - .1) / .12, 0, 1) * np.clip((.17 - r[:, 2]) / .1, 0, 1)      # bib
        L += .018 * np.clip((-.16 - r[:, 0]) / .12, 0, 1) * np.clip((np.abs(r[:, 1]) - .08) / .06, 0, 1)   # feathering
        L[(r[:, 0] > .33) & (r[:, 2] < .08)] = .009
        return L
    reg('body', f_body, (-.44, -.24, -.02), (.5, .24, .3), 52000, fbody, lbody, .42, .22, 7)
    nose = np.array([.52, 0, .135])
    def fhead(r, n):
        return r - nose
    def lhead(r):
        d = np.linalg.norm(r - nose, axis=1)
        return .0045 + .017 * np.clip((d - .05) / .14, 0, 1)
    reg('head', f_head, (.22, -.12, .06), (.56, .12, .28), 24000, fhead, lhead, .3, .1, 4)
    for sy, nm in ((-1, 'earR'), (1, 'earL')):
        def fear(r, n, sy=sy):
            return np.tile(np.array([.12, sy * .42, -1.0]), (len(r), 1))
        def lear(r):
            return .044 + .038 * np.clip((.17 - r[:, 2]) / .11, 0, 1)
        reg(nm, f_ear(sy), (.24, min(sy * .02, sy * .19), .02), (.43, max(sy * .02, sy * .19), .24), 15000, fear, lear, .24, .46, 13, False)
    # topknot: a mop of loose curls on the crown
    v, t = poly(f_head, (.22, -.12, .06), (.56, .12, .28)); q = scatter(v, t, 60000); q = q[(np.hypot((q[:, 0] - .318) / .056, q[:, 1] / .058) < 1) & (q[:, 2] > .19)][:5200]; nm = grad(f_head, q)
    fl = np.stack([.25 - (q[:, 0] - .318) * 4, q[:, 1] * 16 + rng.normal(0, .5, len(q)), np.full(len(q), .25)], -1); c['topknot'] = dict(s=strands(q, nm, fl, rng.uniform(.035, .07, len(q)), .75, .55, 15, floor=False))
    def ftail(r, n):
        return np.tile(np.array([-.75, .55, -.5]), (len(r), 1))
    def ltail(r):
        return .03 + .03 * np.clip((-.38 - r[:, 0]) / .1, 0, 1)
    reg('tail', f_tail, (-.62, -.07, -.01), (-.32, .21, .17), 9000, ftail, ltail, .25, .35, 8)
    return c


def furmat(kind='body'):
    root, tip, red, rnd = dict(body=(.62, .40, .74, .20), ear=(.60, .30, .90, .24), top=(.36, .11, .84, .2), white=(.02, .01, .3, .1), muz=(.52, .34, .74, .14))[kind]
    m = bpy.data.materials.new('fur_' + kind)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    h = nt.nodes.new('ShaderNodeBsdfHairPrincipled')
    h.parametrization = 'MELANIN'
    hi = nt.nodes.new('ShaderNodeHairInfo')
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.inputs['To Min'].default_value = root
    mr.inputs['To Max'].default_value = tip
    nt.links.new(hi.outputs['Intercept'], mr.inputs['Value'])
    nt.links.new(mr.outputs['Result'], h.inputs['Melanin'])
    h.inputs['Melanin Redness'].default_value = red
    h.inputs['Roughness'].default_value = .32
    h.inputs['Radial Roughness'].default_value = .45
    h.inputs['Coat'].default_value = .2
    h.inputs['Random Color'].default_value = rnd
    h.inputs['Random Roughness'].default_value = .2
    nt.links.new(h.outputs['BSDF'], out.inputs['Surface'])
    return m


def fur_ob(name, S, m, W, r0=.00062):
    N = len(S)
    hc = bpy.data.hair_curves.new(name)
    hc.add_curves([NP] * N)
    P = S.reshape(-1, 3)
    P = P @ np.array(W.to_3x3()).T + np.array(W.translation)
    hc.points.foreach_set('position', P.astype(np.float32).ravel())
    rad = np.tile(r0 * np.linspace(1, .12, NP), N).astype(np.float32)
    at = hc.attributes.get('radius') or hc.attributes.new('radius', 'FLOAT', 'POINT')
    at.data.foreach_set('value', rad)
    ob = bpy.data.objects.new(name, hc)
    link(ob)
    hc.materials.append(m)
    return ob


def make(loc=(0, 0, 0), yaw=0.0, scale=1.0, pose=None, fur=1.0):
    q = dict(breath=0, pitch=0, yaw=0, lift=0, ear=(0, 0), tail=0, eyes=0, roll=0)
    q.update(pose or {})
    C = parts()
    W = Matrix.Translation(loc) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Scale(scale, 4)
    skin = mat('dogskin', '#3a1d0f', .8)
    fm = furmat('body'); fe = furmat('ear'); ft = furmat('top'); fw = furmat('white')
    H = rotz(q['yaw']) @ roty(-q['pitch']) @ rotx(q['roll'])
    off = np.array((0, 0, q['lift']))
    def tf(name, p):
        p = np.array(p, float)
        if name == 'body':
            b = q['breath']
            k = np.exp(-((p[..., 0] + .02) / .19) ** 2) * b
            o = p.copy()
            o[..., 1] *= 1 + .05 * k
            o[..., 2] *= 1 + .055 * k
            # neck follows the head a little
            nk = np.clip((p[..., 0] - .16) / .12, 0, 1) * np.clip((p[..., 2] - .09) / .05, 0, 1)
            o[..., 2] += nk * q['lift'] * .8
            return o
        if name in ('head', 'topknot'):
            return xf(p, HP, H, off)
        if name in ('earL', 'earR'):
            sy = 1 if name == 'earL' else -1
            a = q['ear'][0 if sy > 0 else 1]
            piv = np.array((.318, sy * .062, .205))
            k = min(1, max(0, q['lift'] / .085)); u = np.array((.027, sy * .066, -.143)); u /= np.linalg.norm(u); t = sy * 1.15 * k; K = np.array([[0, -u[2], u[1]], [u[2], 0, -u[0]], [-u[1], u[0], 0]]); R = np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K
            p = xf(p, piv, R); p = piv + (p - piv) * np.array((1 + .15 * k, 1 + .12 * k, 1 - .22 * k)); a = a - .20 * k
            return xf(xf(p, piv, rotx(sy * a)), HP, H, off)
        if name == 'tail':
            piv = np.array((-.37, 0, .12))
            return xf(p, piv, rotz(q['tail']) @ roty(q.get('tup', 0)))
        return p
    obs = []
    for nm in ('body', 'head', 'earL', 'earR', 'tail'):
        d = C[nm]
        v = tf(nm, d['v'])
        vw = v @ np.array(W.to_3x3()).T + np.array(W.translation)
        o = mesh_ob('dog_' + nm, vw, [tuple(x) for x in d['t']], skin, True)
        obs.append(o)
        S = d['s']
        if fur < 1:
            S = S[:int(len(S) * fur)]
        P = tf(nm, S.reshape(-1, 3)).reshape(S.shape)
        if nm in ('earL', 'earR'):
            P[..., 2] = np.maximum(P[..., 2], .0025 + .002 * np.linspace(0, 1, NP)[None])
        if nm == 'body':
            b = S[:, 0]; w = (b[:, 0] > .185) & (np.abs(b[:, 1]) < .036 + .01 * np.sin(b[:, 2] * 90)) & (b[:, 2] < .165) & (b[:, 2] > .03)
            obs.append(fur_ob('fur_white', P[w], fw, W)); P = P[~w]
        if nm == 'head':
            b = S[:, 0]; w = b[:, 0] > .425; obs.append(fur_ob('fur_muz', P[w], furmat('muz'), W)); P = P[~w]
        obs.append(fur_ob('fur_' + nm, P, fe if nm in ('earL', 'earR', 'tail') else fm, W))
    S = C['topknot']['s']; obs.append(fur_ob('fur_top', tf('topknot', S.reshape(-1, 3)).reshape(S.shape), ft, W, .0005))
    # nose, eyes, collar
    def put(p):
        w = W @ Vector(tuple(xf(np.array(p, float), HP, H, off)))
        return w
    nm_ = mat('dognose', '#5a332b', .42, coat=.18, bump=.8, bscale=300, bdist=.0014)
    R3 = W.to_3x3() @ Matrix(H.tolist())
    e = R3.to_euler()
    ball('nose', .0150 * scale, put((.5125, 0, .1435)), nm_, 24, scale=(.62, 1.12, .74), rot=e)
    lip = [put(v) for v in ((.452, -.036, .121), (.480, -.029, .1135), (.503, -.012, .1145), (.508, 0, .118), (.503, .012, .1145), (.480, .029, .1135), (.452, .036, .121))]
    tube('lip', [tuple(v) for v in lip], .0017 * scale, mat('lipc', '#170805', .5))
    for sy in (-1, 1):
        ball('nostril', .0048 * scale, put((.529, sy * .008, .141)), mat('nstr', '#050202', .6), 10, rot=e)
        if q['eyes'] > .05:
            ball('eye', .0118 * scale, put((.4135, sy * .0358, .1808)), mat('eye', '#1a0a05', .04, coat=1), 24, rot=e)
            ball('iris', .0100 * scale, put((.4165, sy * .0366, .1811)), mat('iris', '#8f5522', .08, coat=1), 24, rot=e)
            ball('pupil', .0078 * scale, put((.4206, sy * .0374, .1814)), mat('pupil', '#040202', .03, coat=1), 20, rot=e)
            if q['eyes'] < .95:
                ball('lid', .0142 * scale, put((.4140, sy * .0366, .1822 + .0125 * q['eyes'])), skin, 24, scale=(1, 1.05, .82), rot=e); ball('lid', .0132 * scale, put((.4132, sy * .0362, .1702)), skin, 24, scale=(1, 1.05, .62), rot=e)
        else:
            pts = [put((.424 - .004 * abs(u), sy * (.0415 + .0135 * u), .1755 + .0035 * u * u - .0018)) for u in (-1, -.5, 0, .5, 1)]
            tube('lidline', [tuple(p) for p in pts], .0016 * scale, mat('lidl', '#0c0503', .5))
    red = mat('collar', '#c3121f', .5, coat=.2)
    piv = (.225, 0, .15)
    pts = []
    for k in range(24):
        a = 2 * math.pi * k / 24
        c = np.array((.232 + .012 * math.sin(a), .093 * math.cos(a), .152 + .098 * math.sin(a) + q['lift'] * .45))
        pts.append(tuple(W @ Vector(tuple(c))))
    tube('collar', pts, .0075 * scale, red, cyclic=True)
    # gold bone tag on the collar
    gold = mat('bone', '#f0b84a', .2, 1.0); e2 = (W.to_3x3() @ Matrix.Rotation(-.5, 3, 'Y')).to_euler(); tp = np.array((.318, 0, .062 + q['lift'] * .3))
    for dy in (-.012, .012):
        for dz in (-.0045, .0045):
            ball('bn', .0062 * scale, W @ Vector((tp[0], dy, tp[2] + dz)), gold, 14, scale=(.5, 1, 1), rot=e2)
    ball('bn', .0125 * scale, W @ Vector(tuple(tp)), gold, 16, scale=(.28, 1.05, .42), rot=e2)
    return obs


if __name__ == '__main__':
    import time
    from room import camera, cycles
    s = reset()
    a = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/set/m1.png'
    pose = eval(sys.argv[2]) if len(sys.argv) > 2 else {}
    t = time.time()
    make((0, 0, 0), math.radians(-122), 1.0, pose)
    print('dog', time.time() - t)
    box('fl', (4, 4, .02), (0, 0, -.01), mat('f', '#7a2a24', .9), 0)
    area('k', (-1.0, -1.7, 1.3), (0, 0, .1), .8, 60, (1, .8, .6), '')
    area('r', (1.0, 1.4, .5), (0, 0, .15), .5, 40, (1, .45, .15), '')
    area('f', (1.5, -2, 1.2), (0, 0, .1), 1.5, 10, (.6, .75, 1), '')
    camera(s, (0, -2.2, .85), (0, -.08, .12), 20, (720, 440))
    cycles(s, 48)
    s.render.filepath = a
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print('RENDER', time.time() - t)
