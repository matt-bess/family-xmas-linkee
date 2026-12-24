"""bake.py: turn the course into something a browser can draw quickly, with the path-traced light baked in"""
import sys
sys.argv = ['world.py', 'bake'] + sys.argv[1:]
from world import *

import cv2, struct
OUT = REPO + '/3d/golfset/'
import os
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


GROUPS = ['h%d' % i for i in range(9)] + ['sc']
flats = [o for g in G for o in G[g] if o.name.split('.')[0] in ('felt', 'snow')]
for g in GROUPS:
    G[g] = [o for o in G[g] if o not in flats]
show(False)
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


for g in GROUPS:
    L = bake(J[g], 32 if FAST else 160, 'DIFFUSE')
    v, i = pack(J[g], L)
    meta['groups'][g] = {'v': put(v.tobytes()), 'nv': len(v), 'i': put(i.tobytes()), 'ni': int(i.size)}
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
    L = np.clip(L, 0, 1)
    v, i = pack(J[g], L, False, scale=1 / 8000.0)
    meta['dyn'][g[2:]] = {'v': put(v.tobytes()), 'nv': len(v), 'i': put(i.tobytes()), 'ni': int(i.size)}
    J[g].hide_render = True
stamp('moving things done')
meta['bulbs'] = [list(b) for b in BULBS]
meta['trees'] = [list(t) for t in TREES]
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
    for nm, t in parts:
        used = np.unique(t)
        rm = np.full(len(P), -1, np.int64)
        rm[used] = np.arange(len(used))
        p = P[used]
        fl[nm] = {'v': put(p.astype('<f4').tobytes()), 'nv': len(p), 'n': put(np.pad(np.round(N[used] * 127), ((0, 0), (0, 1))).astype(np.int8).tobytes()), 'i': put(rm[t].astype(np.uint32).tobytes()), 'ni': int(t.size)}
meta['flat'] = fl
open(OUT + 'world.bin', 'wb').write(blob)
json.dump(meta, open(OUT + 'world.json', 'w'), separators=(',', ':'))
stamp('written', len(blob) // 1024, 'KB')
