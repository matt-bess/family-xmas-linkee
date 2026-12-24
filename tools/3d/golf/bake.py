"""bake.py: turn the course into something a browser can draw quickly, with the path-traced light baked in.
python3 bake.py          everything, about 27 minutes
python3 bake.py fast     a rough draft, about 3
python3 bake.py geo      stop after the models, and keep the last light map
python3 bake.py flats    only make the snow and the carpets again, from what's already in the folder (half a minute)"""
import sys
sys.argv = ['world.py', 'bake'] + sys.argv[1:]
from world import *

import cv2, struct
import os
OUT = os.environ.get('GOLFOUT', REPO + '/3d/golfset') + '/'
os.makedirs(OUT, exist_ok=True)
FAST = 'fast' in sys.argv
LX0, LX1, LZ0, LZ1 = -18.0, 18.0, -28.5, 27.5           # what the lightmap covers
from collections import defaultdict
G = defaultdict(list)
for o in list(s.objects):
    if o.type in ('MESH', 'CURVE', 'FONT') and not o.hide_render:
        G[o.get('g', '?')].append(o)


def stamp(*a):
    print(*a, round(time.time() - t0), 's', flush=True)


def only(L):
    bpy.ops.object.select_all(action='DESELECT')
    for o in L:
        o.select_set(True)
    bpy.context.view_layer.objects.active = L[0]


def merged(g):
    """everything in a group as one mesh"""
    L = G[g]
    for o in L:                                           # shared meshes need to be their own before they can be joined
        if o.data.users > 1:
            o.data = o.data.copy()
    only(L)
    bpy.ops.object.convert(target='MESH')
    only([o for o in bpy.context.selected_objects])
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    if len(L) > 1:
        bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.name = 'M_' + g
    return o




def thin_snow():
    """the snow as the game has it: every point beside the holes, where it meets the rails, and only one in three each way where it's just
    snow. Its shading comes from the light map, so nobody can tell. Where thick meets thin, both use the same points, so there are no cracks"""
    n = 3
    near = (LD < .95) | ((np.abs(GX - hx) < 3.5) & (GZ - hz < -3.7) & (GZ - hz > -7.0))
    lo = H < -.2
    bz, bx_ = (NZ - 1) // n, (NX - 1) // n
    fine = np.zeros((bz + 2, bx_ + 2), bool)
    for j in range(bz):
        for i in range(bx_):
            q = np.s_[j * n:j * n + n + 1, i * n:i * n + n + 1]
            fine[j + 1, i + 1] = near[q].any() or lo[q].any()
    F = []
    vid = lambda j, i: j * NX + i

    def cell(j, i):
        a = (vid(j, i), vid(j + 1, i), vid(j + 1, i + 1), vid(j, i + 1))
        if max(H.flat[k] for k in a) >= -.2:
            F.extend([(a[0], a[1], a[2]), (a[0], a[2], a[3])])
    for j in range(NZ - 1):
        for i in range(NX - 1):
            J_, I_ = j // n, i // n
            if J_ >= bz or I_ >= bx_ or fine[J_ + 1, I_ + 1]:
                cell(j, i)
    for J_ in range(bz):
        for I_ in range(bx_):
            if fine[J_ + 1, I_ + 1]:
                continue
            j, i = J_ * n, I_ * n
            # round the edge, with the points in between only where the neighbour has them
            side = lambda f: range(1, n) if f else ()
            E = [vid(j, i)] + [vid(j + k, i) for k in side(fine[J_ + 1, I_] or I_ == 0 and False)] + [vid(j + n, i)] + [vid(j + n, i + k) for k in side(fine[J_ + 2, I_ + 1] or J_ == bz - 1 and (NZ - 1) % n)] + [vid(j + n, i + n)] + [vid(j + n - k, i + n) for k in side(fine[J_ + 1, I_ + 2] or I_ == bx_ - 1 and (NX - 1) % n)] + [vid(j, i + n)] + [vid(j, i + n - k) for k in side(fine[J_, I_ + 1])]
            if len(E) == 4:
                F.extend([(E[0], E[1], E[2]), (E[0], E[2], E[3])])
            else:
                c = vid(j + 1, i + 1)                      # a point inside, to fan out from
                F.extend((c, E[k], E[(k + 1) % len(E)]) for k in range(len(E)))
    F = np.array(F, np.int64)
    dz, dx = np.gradient(H.astype(np.float64), DX)
    N = np.stack([-dx, np.ones_like(dx), -dz], -1).reshape(-1, 3)
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    P = np.stack([GX, H, GZ], -1).reshape(-1, 3).astype(np.float32)
    # all facing up
    a, b, c = P[F[:, 0]], P[F[:, 1]], P[F[:, 2]]
    up = np.cross(b - a, c - a)[:, 1]
    F[up < 0] = F[up < 0][:, ::-1]
    return P, N.astype(np.float32), F.astype(np.uint32)


ONLY = 'flats' in sys.argv
GROUPS = ['h%d' % i for i in range(9)] + ['sc']
flats = [o for g in G for o in G[g] if o.name.split('.')[0] in ('felt', 'snow')]
for g in GROUPS:
    G[g] = [o for o in G[g] if o not in flats]
show(False)
if ONLY:
    GROUPS = []
    G = defaultdict(list)
J = {g: merged(g) for g in GROUPS + [g for g in G if g.startswith('d:')]}
stamp('joined')
cycles(24 if FAST else 128)
s.cycles.use_adaptive_sampling = False


def bake(o, spp, kinds):
    me = o.data
    a = me.color_attributes.new('light', 'FLOAT_COLOR', 'CORNER')
    me.color_attributes.active_color = a
    only([o])
    s.cycles.samples = spp
    s.render.bake.target = 'VERTEX_COLORS'
    s.render.bake.use_clear = True
    s.render.bake.margin = 0
    bpy.ops.object.bake(type=kinds, pass_filter={'DIRECT', 'INDIRECT'} if kinds == 'DIFFUSE' else set(), target='VERTEX_COLORS')
    n = len(me.loops)
    c = np.empty(n * 4, np.float32)
    me.color_attributes['light'].data.foreach_get('color', c)
    return c.reshape(n, 4)[:, :3]


ALB = {}
for m in bpy.data.materials:
    b = m.node_tree and m.node_tree.nodes.get('Principled BSDF')
    if b:
        ALB[m.name] = np.array(b.inputs['Base Color'].default_value[:3], np.float32)
EMC = {n: np.array(srgb(c)[:3], np.float32) * k for n, (c, k) in EM.items()}
MAXC = 8.0


def pack(o, light, lit=True, org=(0, 0, 0), scale=None):
    """one record for each different corner: place, how shiny, which way it faces, and its colour"""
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
    lt = np.empty(len(me.polygons), np.int32)
    me.polygons.foreach_get('loop_total', lt)
    lm = np.repeat(pm, lt)
    names = [x.name.split('.')[0] if x else '?' for x in me.materials]
    col = np.zeros((n, 3), np.float32)
    gl = np.zeros(n, np.float32)
    for i, nm in enumerate(names):
        k = lm == i
        if not k.any():
            continue
        if nm in EMC:
            col[k] = EMC[nm]
            gl[k] = -1
        else:
            col[k] = ALB[nm] * (light[k] if lit else np.maximum(light[k], .0) ** .8)
            gl[k] = GLOSS.get(nm, 0)
    x, y, z = co[:, 0], co[:, 2], -co[:, 1]
    P = np.stack([x, y, z], 1)
    N = np.stack([nr[:, 0], nr[:, 2], -nr[:, 1]], 1)
    sc = scale or 1 / 900.0
    r = np.zeros(n, dtype=[('p', '<i2', 3), ('g', '<i2'), ('n', 'i1', 4), ('c', 'u1', 4)])
    r['p'] = np.clip(np.round(P / sc), -32767, 32767)
    r['g'] = np.round(gl * 100)
    r['n'][:, :3] = np.round(np.clip(N, -1, 1) * 127)
    r['c'][:, :3] = np.round(np.sqrt(np.clip(col, 0, MAXC) / MAXC) * 255)
    r['c'][:, 3] = 255
    u, inv = np.unique(r.view(np.uint8).reshape(n, 16).copy().view('V16').ravel(), return_inverse=True)
    idx = inv[tl].astype(np.uint32).reshape(-1, 3)
    # leave out anything that's come to nothing
    a, b, c = idx.T
    idx = idx[(a != b) & (b != c) & (a != c)]
    # in the order they're first needed, which is kinder to the graphics chip
    used, first = np.unique(idx.ravel(), return_index=True)
    order = used[np.argsort(first)]
    remap = np.empty(len(u), np.uint32)
    remap[order] = np.arange(len(order), dtype=np.uint32)
    return u[order], remap[idx]


blob, meta = bytearray(), {'groups': {}, 'dyn': {}, 'max': MAXC, 'sc': 1 / 900.0, 'dsc': 1 / 8000.0}


def put(b):
    while len(blob) % 4:
        blob.append(0)
    o = len(blob)
    blob.extend(b)
    return o


def zz(a, bits):
    """differences from one to the next, small ones as small numbers, a plane of bytes at a time: it squeezes much better that way"""
    t, u = (np.int16, np.uint16) if bits == 16 else (np.int32, np.uint32)
    a = np.asarray(a).astype(np.int64)
    d = np.diff(a, prepend=0).astype(t).astype(np.int64)
    z = ((d << 1) ^ (d >> 63)).astype(u)
    return b''.join(((z >> (8 * k)) & 255).astype(np.uint8).tobytes() for k in range(bits // 8))


def put_mesh(v, i):
    r = v.view(np.uint8).reshape(-1, 16)
    q = r[:, :8].copy().view('<i2').reshape(-1, 4)
    b = b''.join(zz(q[:, k], 16) for k in range(4))
    for k in (8, 9, 10, 12, 13, 14):
        b += np.diff(r[:, k].astype(np.int16), prepend=0).astype(np.uint8).tobytes()
    return {'v': put(b), 'nv': len(v), 'i': put(zz(i.ravel(), 32)), 'ni': int(i.size)}


if ONLY:                                                    # keep the models that are there already
    import gzip
    old = json.load(open(OUT + 'world.json'))
    raw = gzip.decompress(open(OUT + 'world.bin', 'rb').read())
    for k in ('groups', 'dyn'):
        for g, r in old[k].items():
            meta[k][g] = {'v': put(raw[r['v']:r['v'] + r['nv'] * 14]), 'nv': r['nv'], 'i': put(raw[r['i']:r['i'] + r['ni'] * 4]), 'ni': r['ni']}
for g in GROUPS:
    L = bake(J[g], 32 if FAST else 160, 'DIFFUSE')
    v, i = pack(J[g], L)
    meta['groups'][g] = put_mesh(v, i)
    stamp('baked', g, len(v), 'points', len(i), 'triangles')

# things that move: only their own shading (how open each bit is to the sky), because the game lights them live
for o in s.objects:
    if o.type in ('MESH', 'LIGHT'):
        o.hide_render = True
bg.inputs['Strength'].default_value = 1.0
for l in list(nt.links):
    if l.to_node == bg:
        nt.links.remove(l)
bg.inputs['Color'].default_value = (1, 1, 1, 1)
for g in sorted(G):
    if not g.startswith('d:'):
        continue
    J[g].hide_render = False
    L = bake(J[g], 48, 'DIFFUSE')
    L = .34 + .66 * np.clip(L, 0, 1)                      # never quite black, or what's just inside a brim darkens the face below it
    v, i = pack(J[g], L, False, scale=1 / 8000.0)
    meta['dyn'][g[2:]] = put_mesh(v, i)
    J[g].hide_render = True
stamp('moving things done')
meta['bulbs'] = [list(b) for b in BULBS]
meta['trees'] = [list(t) for t in TREES]
meta['posts'] = [list(p) for p in POSTS]
meta['lm'] = [LX0, LX1, LZ0, LZ1]

# the flat parts, lit from the lightmap: each hole's carpet, then the snow
for o in flats:
    o.hide_render = False
fl = {}
for o in flats:
    g = o.get('g')
    only([o])
    bpy.ops.object.convert(target='MESH')
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    me = o.data
    me.calc_loop_triangles()
    P = np.array([(v.co.x, v.co.z, -v.co.y) for v in me.vertices], np.float32)
    N = np.array([(v.normal.x, v.normal.z, -v.normal.y) for v in me.vertices], np.float32)
    T = np.array([t.vertices[:] for t in me.loop_triangles], np.uint32)
    mi = np.array([t.material_index for t in me.loop_triangles])
    if len(me.materials) > 1:                              # the ice is a separate piece
        k = np.zeros(len(P), bool)
        parts = [(g, T[mi == 0]), (g + 'i', T[mi == 1])]
    else:
        parts = [(g, T)]
    if g == 'snow':
        P, N, T = thin_snow()
        parts = [(g, T)]
        stamp('snow', len(T), 'triangles')
    for nm, t in parts:
        used = np.unique(t)
        rm = np.full(len(P), -1, np.int64)
        rm[used] = np.arange(len(used))
        p = P[used]
        fl[nm] = {'v': put(p.astype('<f4').tobytes()), 'nv': len(p), 'n': put(np.pad(np.round(N[used] * 127), ((0, 0), (0, 1))).astype(np.int8).tobytes()), 'i': put(rm[t].astype(np.uint32).tobytes()), 'ni': int(t.size)}
meta['flat'] = fl
if os.path.exists(OUT + 'world.json'):                       # keep the last light map's brightness, in case it isn't being made again
    meta['lmax'] = json.load(open(OUT + 'world.json')).get('lmax', 1.09)
import gzip
squeezed = gzip.compress(bytes(blob), 9, mtime=0)
open(OUT + 'world.bin', 'wb').write(squeezed)
json.dump(meta, open(OUT + 'world.json', 'w'), separators=(',', ':'))
stamp('written', len(blob) // 1024, 'KB, squeezed to', len(squeezed) // 1024, 'KB')

if 'geo' in sys.argv or ONLY:
    sys.exit()
# ------------------------------------------------------------------------------------------------ the light on the ground, seen from straight above
for o in s.objects:
    if o.type == 'LIGHT':
        o.hide_render = False
    elif str(o.get('g', '')).startswith('d:'):
        o.hide_render = True
    elif o.type == 'MESH':
        o.hide_render = False
        o.visible_camera = o in flats
bg.inputs['Strength'].default_value = .30
nt.links.new(cr.outputs['Color'], bg.inputs['Color'])
# to the camera the ground's plain white, so what it sees is the light. To everything else it's its own colour
for m in {x for o in flats for x in o.data.materials}:
    n, l = m.node_tree.nodes, m.node_tree.links
    out = next(q for q in n if q.type == 'OUTPUT_MATERIAL')
    b = n['Principled BSDF']
    lp = n.new('ShaderNodeLightPath')
    df = n.new('ShaderNodeBsdfDiffuse')
    df.inputs['Color'].default_value = (1, 1, 1, 1)
    mx = n.new('ShaderNodeMixShader')
    l.new(lp.outputs['Is Camera Ray'], mx.inputs['Fac'])
    l.new(b.outputs['BSDF'], mx.inputs[1])
    l.new(df.outputs['BSDF'], mx.inputs[2])
    l.new(mx.outputs['Shader'], out.inputs['Surface'])
cd = bpy.data.cameras.new('top')
co = bpy.data.objects.new('top', cd)
s.collection.objects.link(co)
cd.type = 'ORTHO'
cd.sensor_fit = 'HORIZONTAL'
cd.ortho_scale = LX1 - LX0
co.location = ((LX0 + LX1) / 2, -(LZ0 + LZ1) / 2, 30)
s.camera = co
W = 768 if FAST else 1536
s.render.resolution_x, s.render.resolution_y = W, round(W * (LZ1 - LZ0) / (LX1 - LX0))
s.render.resolution_percentage = 100
s.render.film_transparent = False
cycles(24 if FAST else 56)
s.cycles.use_adaptive_sampling = True
s.render.image_settings.file_format = 'OPEN_EXR'
s.render.image_settings.color_depth = '32'
s.render.filepath = '/tmp/golf_lm.exr'
s.view_settings.view_transform = 'Raw' if 'Raw' in [x.identifier for x in s.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Standard'
bpy.ops.render.render(write_still=True)
os.environ['OPENCV_IO_ENABLE_OPENEXR'] = '1'


def exr(p):
    im = bpy.data.images.load(p, check_existing=False)
    w, h = im.size
    a = np.empty(w * h * im.channels, np.float32)
    im.pixels.foreach_get(a)
    return a.reshape(h, w, im.channels)[::-1, :, :3]                 # first row at the top


a = exr('/tmp/golf_lm.exr')
np.save('/tmp/golf_lm.npy', a)
mx = float(np.percentile(a, 99.93))
meta['lmax'] = round(mx, 4)
cv2.imwrite(OUT + 'light.jpg', (np.sqrt(np.clip(a / mx, 0, 1)) * 255).round().astype(np.uint8)[:, :, ::-1], [cv2.IMWRITE_JPEG_QUALITY, 90])
json.dump(meta, open(OUT + 'world.json', 'w'), separators=(',', ':'))
stamp('light map', a.shape, 'max', mx, 'middle', float(np.median(a)))

# ------------------------------------------------------------------------------------------------ all round, for reflections
for o in s.objects:
    if o.type == 'MESH' and not str(o.get('g', '')).startswith('d:'):
        o.visible_camera = True
for i, (x, y, z, k, g) in enumerate(BULBS):
    c = ['#ffb55a', '#ffb55a', '#ff5a3c', '#ffd23f', '#4fc46a', '#4aa8ff', '#ff6fb0', '#dff0ff', '#ffd76a'][k]
    if i % 2 == 0:
        o = ball('fb', .06, (x, -z, y), mat('b%d' % k, '#111111', .4, emit=c, estr=14), 6)
        o.visible_diffuse = o.visible_shadow = False
ec = bpy.data.cameras.new('env')
eo = bpy.data.objects.new('env', ec)
s.collection.objects.link(eo)
eo.location = p3(5.0, 1.5, 9.2)
eo.rotation_euler = (math.pi / 2, 0, 0)
ec.type = 'PANO'
ec.clip_end = 300
try:
    ec.panorama_type = 'EQUIRECTANGULAR'
except Exception:
    ec.cycles.panorama_type = 'EQUIRECTANGULAR'
s.camera = eo
s.render.resolution_x, s.render.resolution_y = 1024, 512
cycles(12 if FAST else 48)
s.render.filepath = '/tmp/golf_env.exr'
bpy.ops.render.render(write_still=True)
a = exr('/tmp/golf_env.exr')
mx = 6.0
cv2.imwrite(OUT + 'env.jpg', (np.sqrt(np.clip(a / mx, 0, 1)) * 255).round().astype(np.uint8)[:, :, ::-1], [cv2.IMWRITE_JPEG_QUALITY, 88])
stamp('panorama')
