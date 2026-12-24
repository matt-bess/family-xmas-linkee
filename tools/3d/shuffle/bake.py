"""bake.py: turn the pub into something a browser can draw quickly, with the path-traced light laid into it. usage: bake.py [fast]
Makes 3d/pubset/: pub.bin and pub.json (shapes), paint.webp (what colour everything is), lamp.webp, fire.webp, fairy.webp (the light, a layer each,
so the game can make the fire flicker or turn the lamps down), board.webp (the light on the table) and env.jpg (what shiny things reflect)."""
import sys, time, os, json, ctypes
t0 = time.time()
from pub import *
import look, cv2
from mathutils.bvhtree import BVHTree
FAST = 'fast' in sys.argv
OUT = os.environ.get('PUBOUT', REPO + '/3d/pubset/')
WK = HERE + '/out/'
os.makedirs(OUT, exist_ok=True)
PA, LI = (2048, 1024) if FAST else (4096, 2048)                     # how big the paint and the light pictures are
SPP = 12 if FAST else 64


def stamp(*a):
    print(*a, round(time.time() - t0), 's', flush=True)


s = build()
board_stand_in()
stamp('built')
C = s.cycles
look.cycles(s, SPP, False)
C.use_adaptive_sampling = False


def only(L):
    bpy.ops.object.select_all(action='DESELECT')
    for o in L:
        o.select_set(True)
    bpy.context.view_layer.objects.active = L[0]


def world_faces(o):
    me, m = o.data, np.array(o.matrix_world)
    n = len(me.vertices)
    c = np.empty(n * 3)
    me.vertices.foreach_get('co', c)
    return c.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]


# ------------------------------------------------ leave out whatever can't be seen from anywhere the camera goes
G = {'A': [], 'V': [], 'E': []}
for o in s.objects:
    if o.type == 'MESH' and o.get('cls') in G:
        G[o['cls']].append(o)
stand = [o for o in s.objects if o.type == 'MESH' and o.get('cls') == 'X' and o.name.startswith('board')]
V, F, O = [], [], []
nv = 0
for o in G['A'] + G['V'] + stand:
    co = world_faces(o)
    for p in o.data.polygons:
        F.append([nv + i for i in p.vertices])
    V.append(co)
    nv += len(co)
V = np.concatenate(V)
tree_ = BVHTree.FromPolygons([tuple(v) for v in V], F, epsilon=0)
rg = np.random.default_rng(5)
EYES = [p3(*e) for e in [(0, 1.75, 4.4), (0, 1.0, 3.6), (0, .75, 2.4), (0, 1.3, 1.0), (0, 1.5, -1.0), (0, 1.1, -1.6), (0, .8, -2.2), (-1.7, 1.75, 4.2), (1.5, 1.7, 4.2), (.4, .8, -3.3), (-.5, 1.2, -3.2), (1.4, .9, -2.0), (-1.4, .9, -2.0), (1.3, 1.6, .5), (-1.3, 1.6, .5), (0, 2.0, -2.4), (.9, 1.1, 2.6), (-.9, 1.1, 2.6)]]
EYES += [p3(rg.uniform(-1.6, 1.6), rg.uniform(.68, 2.15), rg.uniform(-3.2, 4.6)) for _ in range(34)]
EYES = [Vector(e) for e in EYES]
kept = cut = 0
for c in ('A', 'V'):
    for o in G[c]:
        me = o.data
        co = world_faces(o)
        if len(me.polygons) == 0:
            continue
        kill = []
        for p in me.polygons:
            q = co[list(p.vertices)]
            m = q.mean(0)
            n = np.cross(q[1] - q[0], q[2] - q[0]) if len(q) == 3 else np.cross(q[2] - q[0], q[3] - q[1])
            l = np.linalg.norm(n)
            if l < 1e-12:
                kill.append(p.index)
                continue
            n = Vector(n / l)
            pts = [m] + ([m * .25 + w * .75 for w in q] if l > .0008 else []) + ([m * .55 + w * .45 for w in q] + [(q[i] * .97 + m * .03 + q[(i + 1) % len(q)]) / 2 for i in range(len(q))] if l > .02 else [])
            seen = False
            for w in pts:
                w = Vector(w) + n * .0012
                for e in EYES:
                    d = e - w
                    if o.name.startswith(('garland', 'ld', 'curt')) is False and d.dot(n) <= 0:
                        continue
                    L = d.length
                    if tree_.ray_cast(w, d / L, L)[0] is None:
                        seen = True
                        break
                if seen:
                    break
            if not seen:
                kill.append(p.index)
        kept += len(me.polygons) - len(kill)
        cut += len(kill)
        o['kill'] = kill
stamp('seen', kept, 'faces, hidden', cut)
# the hidden ones still cast shadows while the light's worked out, but don't get painted: they go into a piece of their own
hid = []
for c in ('A', 'V'):
    for o in list(G[c]):
        k = list(o['kill']) if 'kill' in o else []
        if not k:
            continue
        me = o.data
        if len(k) == len(me.polygons):
            hid.append(o)
            G[c].remove(o)
            continue
        n = o.copy()
        n.data = me.copy()
        s.collection.objects.link(n)
        ks = set(k)
        for ob, keep in ((o, False), (n, True)):
            b = bmesh.new()
            b.from_mesh(ob.data)
            b.faces.ensure_lookup_table()
            bmesh.ops.delete(b, geom=[f for f in b.faces if (f.index in ks) != keep], context='FACES')
            b.to_mesh(ob.data)
            b.free()
        hid.append(n)
stamp('split')


def join(L, name):
    for o in L:
        me = o.data
        if o.data.users > 1:
            o.data = me.copy()
        w = me.attributes.get('w') or o.data.attributes.new('w', 'FLOAT', 'FACE')
        w.data.foreach_set('value', np.full(len(o.data.polygons), float(o['w']), np.float32))
        if not o.data.uv_layers.get('UVMap'):
            o.data.uv_layers.new(name='UVMap')
    only(L)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.name = name
    return o


A = join(G['A'], 'ALLA')
VV = join(G['V'], 'ALLV')
EE = join(G['E'], 'ALLE')
EE.visible_diffuse = EE.visible_glossy = EE.visible_shadow = False
stamp('joined', len(A.data.polygons), len(VV.data.polygons), len(EE.data.polygons))

# ------------------------------------------------ a place in the picture for every face
only([A])
me = A.data
lm = me.uv_layers.new(name='LM')
me.uv_layers.active = lm
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=0, area_weight=0, correct_aspect=True, scale_to_bounds=False)
bpy.ops.object.mode_set(mode='OBJECT')
stamp('unwrapped')
lm = me.uv_layers['LM']
n = len(me.loops)
uv = np.empty(n * 2, np.float32)
lm.data.foreach_get('uv', uv)
uv = uv.reshape(-1, 2)
fw = np.empty(len(me.polygons), np.float32)
me.attributes['w'].data.foreach_get('value', fw)
lt = np.empty(len(me.polygons), np.int32)
me.polygons.foreach_get('loop_total', lt)
uv *= np.repeat(fw, lt)[:, None]
lm.data.foreach_set('uv', uv.ravel())
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.select_all(action='SELECT')
bpy.ops.uv.pack_islands(udim_source='CLOSEST_UDIM', rotate=True, rotate_method='CARDINAL', scale=True, margin_method='FRACTION', margin=2.6 / LI if FAST else 2.2 / LI, shape_method='CONCAVE' if 'aabb' not in sys.argv else 'AABB')
bpy.ops.object.mode_set(mode='OBJECT')
lm = me.uv_layers['LM']
lm.data.foreach_get('uv', uv.ravel())
uv = np.empty(n * 2, np.float32)
lm.data.foreach_get('uv', uv)
uv = uv.reshape(-1, 2)
ar = np.empty(len(me.polygons), np.float32)
me.polygons.foreach_get('area', ar)
st = np.r_[0, np.cumsum(lt)[:-1]]
ua = 0
for i in range(len(lt)):
    q = uv[st[i]:st[i] + lt[i]]
    x, y = q[:, 0], q[:, 1]
    ua += abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))) / 2
stamp('packed: %.0f%% of the picture used, about %.0f points a metre' % (ua * 100, PA * math.sqrt(ua / (ar * fw ** 2).sum())), uv.min(), uv.max())

if 'pack' in sys.argv:
    sys.exit()


# ------------------------------------------------ painting
def target(o, name, size, w=None):
    im = bpy.data.images.new(name, size, w or size, alpha=False, float_buffer=True)
    im.colorspace_settings.name = 'Non-Color'
    for ms in o.material_slots:
        nt = ms.material.node_tree
        q = nt.nodes.get('BAKE') or nt.nodes.new('ShaderNodeTexImage')
        q.name = 'BAKE'
        q.image = im
        for z in nt.nodes:
            z.select = False
        q.select = True
        nt.nodes.active = q
    return im


def pixels(im):
    w, h = im.size
    x = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(x)
    return x.reshape(h, w, 4)[::-1, :, :3].copy()                   # top row first


def bake(o, im, spp, f, margin=0):
    only([o])
    C.samples = spp
    b = s.render.bake
    b.target, b.use_clear, b.margin = 'IMAGE_TEXTURES', True, margin
    bpy.ops.object.bake(type='DIFFUSE', pass_filter=f, target='IMAGE_TEXTURES', margin=margin, use_clear=True)
    return pixels(im)


def lights_on(g):
    for o in s.objects:
        if o.type == 'LIGHT':
            o.hide_render = o.lightgroup != g
    s.world.node_tree.nodes['Background'].inputs['Strength'].default_value = .030 if g == 'lamp' else 0


# which points of the picture belong to something
def coverage(size):
    m = np.zeros((size, size), np.uint8)
    P = np.round(uv * size * 16).astype(np.int32)
    P[:, 1] = size * 16 - P[:, 1]
    for i in range(len(lt)):
        cv2.fillPoly(m, [P[st[i]:st[i] + lt[i]] - 8], 1, lineType=cv2.LINE_8, shift=4)
    return m


def spread(x, m):
    """fill the gaps between pieces with the nearest colour, so nothing dark creeps in at the edges"""
    d, lab = cv2.distanceTransformWithLabels(1 - m, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    ys, xs = np.nonzero(m)
    idx = np.zeros(lab.max() + 1, np.int64)
    idx[lab[ys, xs]] = np.arange(len(ys))
    k = idx[lab]
    return x[ys[k], xs[k]]


sys.path.insert(0, HERE + '/../art')
import oidn
enc = lambda x, m: (np.sqrt(np.clip(x, 0, m) / m) * 255 + .5).astype(np.uint8)[..., ::-1]
MX = {'paint': 1.0, 'lamp': 7.0, 'fire': 7.0, 'fairy': 2.5}
im = target(A, 'paint', PA)
x = bake(A, im, 4, {'COLOR'})
mp = coverage(PA)
got = (x.sum(-1) > 0).astype(np.uint8) & mp
x = spread(x, got)
np.save(WK + 'paint.npy', x.astype(np.float16))
cv2.imwrite(OUT + 'paint.webp', enc(x, 1.0), [cv2.IMWRITE_WEBP_QUALITY, 86])
stamp('paint', os.path.getsize(OUT + 'paint.webp') // 1024, 'KB')
im = target(A, 'light', LI)
ml = coverage(LI)
for g in ('lamp', 'fire', 'fairy'):
    lights_on(g)
    x = bake(A, im, SPP, {'DIRECT', 'INDIRECT'})
    k = (x.sum(-1) > 0).astype(np.uint8) | cv2.erode(ml, np.ones((3, 3), np.uint8))
    x = spread(x, k)
    x = oidn.denoise(x)
    np.save(WK + g + '.npy', x.astype(np.float16))
    cv2.imwrite(OUT + g + '.webp', enc(x, MX[g]), [cv2.IMWRITE_WEBP_QUALITY, 90])
    stamp(g, 'top', round(float(np.percentile(x, 99.9)), 2), os.path.getsize(OUT + g + '.webp') // 1024, 'KB')

# the light on the board itself
bd = stand[0]
only([bd])
while bd.data.uv_layers:
    bd.data.uv_layers.remove(bd.data.uv_layers[0])
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
u = bd.data.uv_layers.new(name='LM')
for p in bd.data.polygons:
    for li in p.loop_indices:
        c = bd.data.vertices[bd.data.loops[li].vertex_index].co
        u.data[li].uv = ((c.x + BW / 2) / BW, (c.y + BL / 2) / BL) if p.normal.z > .5 else (-1, -1)
im = target(bd, 'boardl', 128, 1024)
row = []
for g in ('lamp', 'fire', 'fairy'):
    lights_on(g)
    x = bake(bd, im, SPP * 2, {'DIRECT', 'INDIRECT'})
    x = oidn.denoise(x)
    row.append(x)
np.save(WK + 'board.npy', np.stack(row))
MX['board'] = 6.0
cv2.imwrite(OUT + 'board.webp', enc(np.concatenate(row, 1), MX['board']), [cv2.IMWRITE_WEBP_QUALITY, 96])
stamp('board', [round(float(r.max()), 2) for r in row])

# ------------------------------------------------ small things: the light at each corner
ALB = {}
for m in bpy.data.materials:
    b = m.node_tree and m.node_tree.nodes.get('Principled BSDF')
    if b:
        ALB[m.name] = np.array(b.inputs['Base Color'].default_value[:3], np.float32)


def vbake(o, spp):
    me = o.data
    a = me.color_attributes.get('light') or me.color_attributes.new('light', 'FLOAT_COLOR', 'CORNER')
    me.color_attributes.active_color = a
    only([o])
    C.samples = spp
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, target='VERTEX_COLORS', margin=0, use_clear=True)
    c = np.empty(len(me.loops) * 4, np.float32)
    me.color_attributes['light'].data.foreach_get('color', c)
    c = c.reshape(-1, 4)[:, :3]
    # the light at each point rather than each corner, so that neighbours can share it
    nl = len(me.loops)
    vi = np.empty(nl, np.int32)
    me.loops.foreach_get('vertex_index', vi)
    nr = np.empty(nl * 3, np.float32)
    me.corner_normals.foreach_get('vector', nr)
    key = np.stack([vi, *(np.round(nr.reshape(-1, 3) * 12).astype(np.int32)).T], 1)
    _, inv = np.unique(key, axis=0, return_inverse=True)
    inv = inv.ravel()
    k = np.bincount(inv).astype(np.float32)
    return np.stack([np.bincount(inv, c[:, i]) / k for i in range(3)], 1)[inv].astype(np.float32)


# metal bounces no soft light, so it's painted as if it weren't metal while the light's measured
for m in bpy.data.materials:
    b = m.node_tree and m.node_tree.nodes.get('Principled BSDF')
    if b and any(sl.material == m for sl in VV.material_slots):
        b.inputs['Metallic'].default_value = 0
LV = {}
for g in ('lamp', 'fire', 'fairy'):
    lights_on(g)
    LV[g] = vbake(VV, 16 if FAST else 80)
stamp('small things lit', {k: round(float(np.percentile(v, 99.5)), 2) for k, v in LV.items()})
blob, meta = bytearray(), {}


def put(b):
    while len(blob) % 4:
        blob.append(0)
    o = len(blob)
    blob.extend(b)
    return o


def geom(o):
    me = o.data
    me.calc_loop_triangles()
    n = len(me.loops)
    vi = np.empty(n, np.int32)
    me.loops.foreach_get('vertex_index', vi)
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get('co', co)
    co = co.reshape(-1, 3)[vi]
    nr = np.empty(n * 3, np.float32)
    me.corner_normals.foreach_get('vector', nr)
    nr = nr.reshape(-1, 3)
    tl = np.empty(len(me.loop_triangles) * 3, np.int32)
    me.loop_triangles.foreach_get('loops', tl)
    pm = np.empty(len(me.polygons), np.int32)
    me.polygons.foreach_get('material_index', pm)
    l2 = np.empty(len(me.polygons), np.int32)
    me.polygons.foreach_get('loop_total', l2)
    nm = [m.name if m else '?' for m in me.materials]
    P = np.stack([co[:, 0], co[:, 2], -co[:, 1]], 1)
    N = np.stack([nr[:, 0], nr[:, 2], -nr[:, 1]], 1)
    return P, N, tl.reshape(-1, 3), np.repeat(pm, l2), nm


SC = 1 / 6000.0
MV = 6.0


def rec(P, N, tl, dt, fill):
    r = np.zeros(len(P), dtype=dt)
    r['p'] = np.clip(np.round(P / SC), -32767, 32767)
    r['n'][:, :3] = np.round(np.clip(N, -1, 1) * 127)
    fill(r)
    b = r.view(np.uint8).reshape(len(P), -1)
    u, inv = np.unique(b.copy().view('V%d' % b.shape[1]).ravel(), return_inverse=True)
    idx = inv[tl].astype(np.uint32).reshape(-1, 3)
    a, b2, c = idx.T
    idx = idx[(a != b2) & (b2 != c) & (a != c)]
    used, first = np.unique(idx.ravel(), return_index=True)
    order = used[np.argsort(first)]
    rm = np.empty(len(u), np.uint32)
    rm[order] = np.arange(len(order), dtype=np.uint32)
    return u[order], rm[idx]


def store(k, u, idx):
    meta[k] = {'v': put(u.tobytes()), 'nv': len(u), 'st': u.dtype.itemsize, 'i': put(idx.astype(np.uint32).tobytes()), 'ni': int(idx.size)}
    stamp(k, len(u), 'points', len(idx), 'triangles')


P, N, tl, lmt, nm = geom(A)
gl = np.array([GLOSS.get(x, .05) for x in nm], np.float32)[lmt]
def fa(r):
    r['u'] = np.round(np.clip(uv, 0, 1) * 65535)
    r['g'] = np.round(gl * 255)
    r['p4'] = 0
store('A', *rec(P, N, tl, [('p', '<i2', 3), ('p4', '<i2'), ('n', 'i1', 3), ('g', 'u1'), ('u', '<u2', 2)], fa))
P, N, tl, lmt, nm = geom(VV)
rn = np.empty(len(VV.data.vertices), np.float32)
VV.data.attributes['rnd'].data.foreach_get('value', rn)
vi = np.empty(len(VV.data.loops), np.int32)
VV.data.loops.foreach_get('vertex_index', vi)
rn = rn[vi]
alb = np.array([ALB.get(x, (.5, .5, .5)) for x in nm], np.float32)[lmt]
isn = np.array([x == 'needle' for x in nm])[lmt]
alb[isn] *= (.55 + 1.5 * rn[isn])[:, None]
alb[isn] += np.array([.012, .02, .004]) * rn[isn][:, None]
gl = np.array([GLOSS.get(x, 0) for x in nm], np.float32)[lmt]
mt = np.array([METAL.get(x, 0) for x in nm], np.float32)[lmt]
def fv(r):
    r['c'][:, :3] = np.round(np.sqrt(np.clip(alb, 0, 1)) * 255)
    r['c'][:, 3] = np.round(gl * 255)
    r['a'][:, :3] = np.round(np.sqrt(np.clip(LV['lamp'] + LV['fairy'], 0, MV) / MV) * 255)
    r['a'][:, 3] = np.round(mt * 255)
    r['f'][:, :3] = np.round(np.sqrt(np.clip(LV['fire'], 0, MV) / MV) * 255)
store('V', *rec(P, N, tl, [('p', '<i2', 3), ('p4', '<i2'), ('n', 'i1', 4), ('c', 'u1', 4), ('a', 'u1', 4), ('f', 'u1', 4)], fv))
P, N, tl, lmt, nm = geom(EE)
em = np.array([np.array(srgb(EM[x.split('.')[0]][0])[:3]) * EM[x.split('.')[0]][1] if x.split('.')[0] in EM else (0, 0, 0) for x in nm], np.float32)[lmt]
kind = np.array([1 if x.startswith('ember') else 2 if x.startswith('flame') else 3 if x.startswith('night') else 0 for x in nm], np.float32)[lmt]
def fe(r):
    r['c'][:, :3] = np.round(np.sqrt(np.clip(em, 0, 30) / 30) * 255)
    r['c'][:, 3] = kind * 60
store('E', *rec(P, N, tl, [('p', '<i2', 3), ('p4', '<i2'), ('n', 'i1', 4), ('c', 'u1', 4)], fe))
r3 = lambda b: [round(float(v), 4) for v in b[:3]] + list(b[3:])
json.dump(dict(sc=SC, M=MX, mv=MV, ty=TY, bl=BL, bw=BW, gut=GUT, gd=GD, fr=FR, bulbs=[r3(b) for b in BULBS], flames=[r3(b) for b in FLAMES], glows=[r3(b) for b in GLOWS], g=meta), open(OUT + 'pub.json', 'w'), separators=(',', ':'))
open(OUT + 'pub.bin', 'wb').write(blob)
stamp('shapes', len(blob) // 1024, 'KB')

# ------------------------------------------------ what shiny things reflect: the whole room from the middle of the table
for o in s.objects:
    if o.type == 'LIGHT':
        o.hide_render = False
s.world.node_tree.nodes['Background'].inputs['Strength'].default_value = .030
EE.visible_diffuse = False
EE.visible_glossy = True
with cls('E'):
    for i, (x, y, z, k, q) in enumerate(BULBS):
        o = sp('fb', x, y, z, .010, mat('b%d' % k, '#111111', .4, emit=PAL[k], estr=14), 6)
        o.visible_diffuse = o.visible_shadow = False
bd.hide_render = True
look.cycles(s, 20 if FAST else 90)
s.render.resolution_x, s.render.resolution_y = 1024, 512
ec = bpy.data.cameras.new('env')
eo = bpy.data.objects.new('env', ec)
s.collection.objects.link(eo)
eo.location = p3(0, 1.0, -.6)
eo.rotation_euler = (math.pi / 2, 0, -math.pi / 2)               # the middle of the picture is the bar side, which is where the game expects it
ec.type = 'PANO'
try:
    ec.panorama_type = 'EQUIRECTANGULAR'
except Exception:
    ec.cycles.panorama_type = 'EQUIRECTANGULAR'
s.camera = eo
x = look.shot(s, WK + 'env')
MX['env'] = 12.0
cv2.imwrite(OUT + 'env.jpg', enc(x, 12.0), [1, 92])
stamp('reflections', os.path.getsize(OUT + 'env.jpg') // 1024, 'KB')
