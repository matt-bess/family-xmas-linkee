"""kit.py: the parts the shuffleboard pub is made from. Built on ../art/bl.py. Places are given in the game's own metres (x right, y up,
z towards you); Blender's are x, -z, y. Every piece belongs to a class:
  A  painted from the big picture (walls, floor, furniture): gets a place in the atlas, w says how sharp it needs to be
  V  small or shiny things (bottles, baubles, brass, greenery): a colour at each corner
  E  glows, and isn't lit (flames, bulbs, the night outside)
  X  only there for the light to fall on (the tree, which is a picture in the game)"""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(HERE + '/../../..')
sys.path.insert(0, HERE + '/../art')
import numpy as np
from bl import *
import bl
FONTS = HERE + '/../art/fonts/'
XF = '/home/claude/build/fonts/'
R = random.Random(11)
S = {'cls': 'A', 'w': 1.0}
_link = bl.link


def link(ob, coll=None):
    _link(ob, coll)
    ob['cls'] = S['cls']
    ob['w'] = S['w']
    return ob


bl.link = link


class cls:
    """with cls('V'): everything made in here is that class"""
    def __init__(self, c, w=1.0):
        self.n = {'cls': c, 'w': w}

    def __enter__(self):
        self.o = dict(S)
        S.update(self.n)

    def __exit__(self, *a):
        S.update(self.o)


# for the game: how shiny a small thing is, and whether it's metal, or glows
GLOSS, METAL, EM = {}, {}, {}


def M(name, col, rough=.6, gloss=0.0, metal=0.0, emit=None, estr=1, **k):
    if emit:
        EM[name] = (emit, estr)
        k['emit'] = emit
        k['estr'] = estr
    m = mat(name, col, rough, metal, **k)
    GLOSS[name] = gloss
    METAL[name] = metal
    return m


AX = {'x': (1.1, 13, 13), 'y': (13, 1.1, 13), 'z': (13, 13, 1.1)}      # which way the grain runs, in Blender's axes


def wood(name, col, dark, ax='x', rough=.45, gloss=.25, ovar=.26, vs=2.2, bump=.3):
    n = name + '_' + ax
    GLOSS[n] = gloss
    METAL[n] = 0
    return mat(n, col, rough, wood=True, col2=dark, scale=AX[ax], vscale=vs, bump=bump, ovar=ovar)


def p3(x, y, z):
    return (x, -z, y)


def bx(name, x, y, z, w, h, d, m, bev=.008, turn=0, tilt=(0, 0), seg=1):
    """a box: middle, then width, height, depth"""
    return box(name, (w, d, h), p3(x, y, z), m, bev, (tilt[0], tilt[1], turn), seg)


def sp(name, x, y, z, r, m, seg=14, sc=(1, 1, 1), rot=(0, 0, 0)):
    return ball(name, r, p3(x, y, z), m, seg, (sc[0], sc[2], sc[1]), rot)


def cy(name, x, y, z, r, h, m, seg=16, r2=None, bev=0, rot=(0, 0, 0)):
    """a round bar standing on x, y, z"""
    return cyl(name, r, h, p3(x, y, z), m, rot, seg, bev, r2=r2)


def la(name, x, y, z, prof, m, seg=24, rot=(0, 0, 0), smooth=True):
    return lathe(name, prof, m, seg, p3(x, y, z), rot, smooth=smooth)


def tu(name, pts, r, m, **k):
    k.setdefault('res', 4)
    o = tube(name, [p3(*p) for p in pts], r, m, **k)
    o.data.bevel_resolution = k.get('bres', 1)
    return o


def tx(name, s, x, y, z, size, m, ext=.006, bev=.0, turn=0, font=None, tilt=0, align='CENTER'):
    o = text(name, s, size, p3(x, y, z), m, font or FONTS + 'Oswald-Bold.ttf', ext, bev, (math.pi / 2 + tilt, 0, turn), align)
    o.data.resolution_u = 2
    return o


def quad(name, a, b, c, d, m):
    """four corners (game places), anticlockwise from the bottom left as you look at it, with a picture laid across it"""
    ob = mesh_ob(name, [p3(*q) for q in (a, b, c, d)], [(0, 1, 2, 3)], m)
    u = ob.data.uv_layers.new(name='UVMap')
    for i, t in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        u.data[i].uv = t
    return ob


def tiles(name, org, ux, uy, rects, m, lift=.006, inset=.005, back=None):
    """bricks, flags or boards: each is a flat top with sloping edges. org: a corner; ux, uy: which way across and up (game directions);
    rects: (u0, v0, u1, v1). Each gets its own number, so its colour can differ from its neighbour's"""
    O, U, V3_ = Vector(p3(*org)), Vector(p3(*ux)), Vector(p3(*uy))
    N = U.cross(V3_).normalized()
    vs, fs, rn, lc = [], [], [], []
    for (u0, v0, u1, v1) in rects:
        r, ou, ov = R.random(), R.uniform(0, 40), R.uniform(0, 40)
        l = lift * R.uniform(.7, 1.15)
        i = len(vs)
        g = min(inset, (u1 - u0) * .3, (v1 - v0) * .3)
        for (a, b, h) in ((u0, v0, 0), (u1, v0, 0), (u1, v1, 0), (u0, v1, 0), (u0 + g, v0 + g, l), (u1 - g, v0 + g, l), (u1 - g, v1 - g, l), (u0 + g, v1 - g, l)):
            vs.append(O + U * a + V3_ * b + N * h)
            lc.append((a + ou, b + ov, r * 9))
            rn.append(r)
        fs += [(i + 4, i + 5, i + 6, i + 7), (i, i + 1, i + 5, i + 4), (i + 1, i + 2, i + 6, i + 5), (i + 2, i + 3, i + 7, i + 6), (i + 3, i, i + 4, i + 7)]
    ob = mesh_ob(name, vs, fs, m)
    at = ob.data.attributes.new('rnd', 'FLOAT', 'POINT')
    at.data.foreach_set('value', rn)
    at = ob.data.attributes.new('lc', 'FLOAT_VECTOR', 'POINT')
    at.data.foreach_set('vector', np.array(lc, np.float32).ravel())
    if back:
        S0 = dict(S)
        S['w'] = S['w'] * .12
        u0, v0, u1, v1 = min(r[0] for r in rects), min(r[1] for r in rects), max(r[2] for r in rects), max(r[3] for r in rects)
        mesh_ob(name + 'b', [O + U * a + V3_ * b + N * .0005 for a, b in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))], [(0, 1, 2, 3)], back)
        S.update(S0)
    return ob


def brickrects(w, h, bw=.215, bh=.068, gap=.010, hole=None, u0=0, v0=0):
    """a wall of bricks, leaving a hole (u0, v0, u1, v1) out"""
    o = []
    row = 0
    z = v0
    while z < h - .01:
        t = u0 - (bw / 2 if row % 2 else 0)
        while t < w - .005:
            a, b, c, d = max(t, u0) + gap / 2, z + gap / 2, min(t + bw, w) - gap / 2, min(z + bh, h) - gap / 2
            t += bw
            if c - a < .02:
                continue
            if hole and a < hole[2] and c > hole[0] and b < hole[3] and d > hole[1]:
                if a < hole[0] - .02:
                    o.append((a, b, hole[0], d))
                if c > hole[2] + .02:
                    o.append((hole[2], b, c, d))
                continue
            o.append((a, b, c, d))
        z += bh
        row += 1
    return o


def imgmat(name, path, rough=.7, gloss=.0):
    """a picture, laid on with the piece's own UVs"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = rough
    im = nt.nodes.new('ShaderNodeTexImage')
    im.image = bpy.data.images.load(path)
    uv = nt.nodes.new('ShaderNodeUVMap')
    uv.uv_map = 'UVMap'
    nt.links.new(uv.outputs['UV'], im.inputs['Vector'])
    nt.links.new(im.outputs['Color'], b.inputs['Base Color'])
    GLOSS[name] = gloss
    METAL[name] = 0
    bl._m[name] = m
    return m


def settle():
    """every piece keeps its own grain when they're all joined up: its own coordinates and its own number go with it"""
    dg = bpy.context.evaluated_depsgraph_get()
    todo = [ob for ob in bpy.context.scene.objects if ob.type in ('MESH', 'CURVE', 'FONT') and ob.get('cls') in ('A', 'V', 'E')]
    made = []
    for ob in todo:
        if ob.type != 'MESH' or ob.modifiers or ob.data.users > 1:
            me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
            made.append((ob, me))
    gone = []
    for ob, me in made:
        n = bpy.data.objects.new(ob.name, me)
        n.matrix_world = ob.matrix_world.copy()
        _link(n)
        for k in ('cls', 'w'):
            n[k] = ob[k]
        gone.append(ob)
    bpy.data.batch_remove(gone)
    for ob in bpy.context.scene.objects:
        if ob.type != 'MESH' or ob.get('cls') not in ('A', 'V', 'E'):
            continue
        me = ob.data
        if 'lc' not in me.attributes:
            c = np.empty(len(me.vertices) * 3, np.float32)
            me.vertices.foreach_get('co', c)
            c = c.reshape(-1, 3) * np.array(ob.scale, np.float32) + np.array([R.uniform(0, 30) for _ in range(3)], np.float32)
            me.attributes.new('lc', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', c.ravel())
            me.attributes.new('rnd', 'FLOAT', 'POINT').data.foreach_set('value', np.full(len(me.vertices), R.random(), np.float32))
    for m in bpy.data.materials:
        nt = m.node_tree
        if not nt:
            continue
        for n in list(nt.nodes):
            if n.type == 'TEX_COORD':
                a = nt.nodes.new('ShaderNodeAttribute')
                a.attribute_name = 'lc'
                for l in list(n.outputs['Object'].links):
                    nt.links.new(a.outputs['Vector'], l.to_socket)
            elif n.type == 'OBJECT_INFO':
                a = nt.nodes.new('ShaderNodeAttribute')
                a.attribute_name = 'rnd'
                for l in list(n.outputs['Random'].links):
                    nt.links.new(a.outputs['Fac'], l.to_socket)
