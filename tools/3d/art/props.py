"""Path-traced artwork for the phones: the buzzer (8 team colours, up / glowing / pressed), light-up letters, colour baubles and things to throw."""
import sys, os, math, json, time
sys.path.insert(0, '/home/claude/set')
import numpy as np, cv2
from bl import *
import OpenEXR, treats
OUT = '/home/claude/v3/ui/'; os.makedirs(OUT, exist_ok=True)
GLY = json.load(open('/home/claude/v3/set/glyphs.json'))
TEAM = ["#19b0e6", "#b3238e", "#f04323", "#46ac4d", "#8dc740", "#232323", "#258ecd", "#f5a623"]
OSW = '/home/claude/set/fonts/Oswald-Bold.ttf'


def envfile():
    p = '/home/claude/set/env_all.exr'
    if not os.path.exists(p):
        e = np.load('/home/claude/set/env.npz'); x = sum(e[g].astype(np.float32) for g in ('fire', 'tree', 'moon', 'room'))
        cv2.setNumThreads(2); OpenEXR.File({'type': OpenEXR.scanlineimage}, {'RGB': x}).write(p)
    return p


def stage(groups, w, h, spp, cam, tgt, fov, world=1.0, rotz=math.pi):
    import bl; s = reset(); bl._m.clear()
    vl = s.view_layers[0]
    for g in groups: vl.lightgroups.add(name=g)
    wd = bpy.data.worlds.new('w'); s.world = wd; wd.use_nodes = True; nt = wd.node_tree; bg = nt.nodes['Background']; im = nt.nodes.new('ShaderNodeTexEnvironment'); im.image = bpy.data.images.load(envfile()); tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, rotz); nt.links.new(tc.outputs['Generated'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], im.inputs['Vector']); nt.links.new(im.outputs['Color'], bg.inputs['Color']); bg.inputs[1].default_value = world; wd.lightgroup = 'base'
    cd = bpy.data.cameras.new('c'); ob = bpy.data.objects.new('c', cd); link(ob); ob.location = cam; ob.rotation_euler = (Vector(tgt) - Vector(cam)).to_track_quat('-Z', 'Y').to_euler(); cd.angle = math.radians(fov); s.camera = ob
    s.render.resolution_x, s.render.resolution_y = w, h; s.render.film_transparent = True
    c = s.cycles; c.samples = spp; c.use_denoising = False; c.max_bounces = 7; c.diffuse_bounces = 4; c.glossy_bounces = 5; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 5; c.blur_glossy = .5; c.use_adaptive_sampling = True; c.adaptive_threshold = .02
    vl.cycles.denoising_store_passes = True; i = s.render.image_settings; i.media_type = 'MULTI_LAYER_IMAGE'; i.file_format = 'OPEN_EXR_MULTILAYER'; i.color_depth = '32'
    return s


def grab(s, groups):
    from oidn import denoise
    p = '/home/claude/set/prop.exr'; s.render.filepath = p; bpy.ops.render.render(write_still=True)
    ch = {}
    for q in OpenEXR.File(p, separate_channels=True).parts: ch.update(q.channels)
    g = lambda n, cs: np.stack([ch[[k for k in ch if k.endswith('.' + n + '.' + c)][0]].pixels for c in cs], -1).astype(np.float32)
    a, n = g('Denoising Albedo', 'RGB'), g('Denoising Normal', 'XYZ'); o = {k: denoise(g('Combined_' + k, 'RGB'), a, n) for k in groups}; o['a'] = np.clip(g('Combined', 'A')[..., 0], 0, 1); os.remove(p); return o


def tone(x, ex=1.0):
    x = np.clip(x, 0, None) * ex; y = np.clip((x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14), 0, 1)
    return np.where(y <= .0031308, y * 12.92, 1.055 * np.power(np.maximum(y, 1e-6), 1 / 2.4) - .055)


def save(name, rgb, a, q=88, ex=1.35, glow=None):
    """rgb is premultiplied linear light. glow: extra light that spreads past the edge."""
    al = np.maximum(a, 1e-3)[..., None]; c = tone(rgb / al, ex); out = np.dstack([c[..., ::-1], a]); cv2.imwrite(OUT + name + '.webp', (out * 255 + .5).clip(0, 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, q])


def lin(h): return np.array(srgb(h)[:3], np.float32)


def glyph_mesh(name, polys, depth, m, z0=0, bevel=.012, loc=(0, 0, 0)):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = depth / 2; cu.bevel_depth = bevel; cu.bevel_resolution = 3
    for p in polys:
        for ring in p:
            sp = cu.splines.new('POLY'); n = len(ring) // 2; sp.points.add(n - 1)
            for i in range(n): sp.points[i].co = (ring[2 * i], ring[2 * i + 1], 0, 1)
            sp.use_cyclic_u = True
    ob = bpy.data.objects.new(name, cu); link(ob); cu.materials.append(m); ob.location = (loc[0], loc[1], loc[2] + z0 + depth / 2); return ob


def buzzer():
    G = ['base', 'lit', 'bulb']; W, H = 840, 560; res = {}
    for pose, dz in (('up', 0), ('down', -.235)):
        for wk in ('W', 'K'):
            s = stage(G, W, H, 170, (0, -5.4, 5.15), (0, .06, .16), 33.5)
            wood = mat('wal', '#5a3218', .32, wood=True, col2='#22100a', scale=(3, 14, 14), vscale=1.6, bump=.2, coat=.5); brass = mat('br', '#e3ac4c', .16, 1.0); steel = mat('st', '#c9ccd2', .12, 1.0); blk = mat('blk', '#0a0a0c', .3)
            lathe('pl', [(0, 0), (1.62, 0), (1.68, .05), (1.68, .22), (1.63, .29), (1.52, .31), (0, .31)], wood, 120)
            lathe('rg', [(1.30, .31), (1.30, .40), (1.27, .44), (1.20, .45), (1.17, .41), (1.17, .2)], brass, 120); lathe('col', [(1.165, .2), (1.165, .46), (1.125, .47), (1.125, .15)], steel, 120); lathe('hole', [(0, .2), (1.13, .2)], blk, 60)
            lathe('rim2', [(1.60, .30), (1.62, .325), (1.60, .35), (1.57, .325), (1.60, .30)], brass, 120)
            bm = mat('bulb', '#ffe9c8', .12, coat=1, emit='#ffb35c', estr=9)
            for k in range(26):
                a = 2 * math.pi * (k + .5) / 26; o = ball('b', .052, (1.445 * math.cos(a), 1.445 * math.sin(a), .345), bm, 20); o.lightgroup = 'bulb'
            R, HH = 1.105, .60
            d = mat('dome', (1, 1, 1, 1) if wk == 'W' else (0, 0, 0, 1), .22, 0, coat=1, coatr=.03, sss=0, emit=(1, 1, 1, 1), estr=.55)
            z0 = .33 + dz; pr = [(R, z0 - .25)] + [(R * math.cos(t), z0 + HH * math.sin(t)) for t in np.linspace(0, math.pi / 2, 40)]; pr[-1] = (0, pr[-1][1])
            o = lathe('dome', pr, d, 160); o.lightgroup = 'lit'
            # the word, wrapped on to the dome
            f = lambda x, y: z0 + HH * math.sqrt(max(0, 1 - (x * x + y * y) / (R * R)))
            word = 'LINKEE!'; T = GLY['text']; tw = sum(T[c]['w'] for c in word) + .03 * 6; sc = 1.42 / tw; x = -tw / 2; wm = mat('wm', '#fffaf0', .25, coat=.6)
            for c in word:
                cu = glyph_mesh('g', T[c]['p'], .03, wm, bevel=.006); cu.location = (0, 0, 0); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(cu.evaluated_get(dg)); bpy.data.objects.remove(cu)
                b = bmesh.new(); b.from_mesh(me); bmesh.ops.triangulate(b, faces=b.faces)
                for _ in range(2): bmesh.ops.subdivide_edges(b, edges=[e for e in b.edges if e.calc_length() > .08], cuts=1); bmesh.ops.triangulate(b, faces=b.faces)
                for v in b.verts:
                    X, Y = (v.co.x + x) * sc, (v.co.y - .5) * sc * 1.32 - .25; v.co = (X, Y, f(X, Y) + v.co.z * sc * .9 + .004)
                b.to_mesh(me); b.free(); me.shade_smooth(); ob = bpy.data.objects.new('w', me); link(ob); setmat(ob, wm); es = ob.modifiers.new('e', 'EDGE_SPLIT'); es.split_angle = math.radians(38); x += T[c]['w'] + .03
            area('key', (-2.6, -2.4, 4.6), (0, 0, .3), 1.8, 210, (1, .9, .78), 'base'); area('rim', (3.2, 2.6, 2.2), (0, 0, .3), 1.2, 120, (1, .62, .3), 'base')
            res[pose + wk] = grab(s, G); print('buzzer', pose, wk, flush=True)
    np.savez_compressed('/home/claude/set/buzzer.npz', **{k + '_' + g: v.astype(np.float16) for k, d in res.items() for g, v in d.items()})
    for i, h in enumerate(TEAM):
        C = lin(h)
        for name, pose, lit, blb in (('up', 'up', .10, .35), ('on', 'up', .85, 1.0), ('down', 'down', 1.7, 1.25)):
            w, k = res[pose + 'W'], res[pose + 'K']; E = np.maximum(C, .02); x = k['base'] + np.clip(w['base'] - k['base'], 0, None) * C + lit * k['lit'] * E * (1.25 if i != 5 else 3) + blb * (k['bulb'] + np.clip(w['bulb'] - k['bulb'], 0, None) * C); save(f'buzz-{i}-{name}', x, w['a'], 86, 1.25)


def letters():
    for key, col in (('L', '#19b0e6'), ('I', '#b3238e'), ('N', '#8dc740'), ('K', '#2b2b30'), ('E1', '#f04323'), ('E2', '#46ac4d')):
        g = GLY['letters'][key[0]]; w = g['w']; W = int(round((w + .20) * 250)); H = 300
        for on in (0, 1):
            s = stage(['base', 'lit'], W, H, 150, (g['x0'] + w / 2 - .25, .62, 6.0), (g['x0'] + w / 2, .5, .1), 11.4, .9, 0)
            s.camera.data.sensor_fit = 'VERTICAL'; s.camera.data.angle_y = math.radians(11.6); s.camera.rotation_euler = (math.atan2(-.12, 5.9), math.atan2(-.25, 5.9), 0)
            c = lin(col); rimc = (*(np.array([.62, .66, .70]) if key == 'K' else c * .8 + .06), 1); dark = lambda q: (*(np.array(q[:3]) * .16 + .012), 1)
            rim = mat('rim', rimc if on else dark(rimc), .25, .55, coat=.4); face = mat('face', (*c, 1) if on else dark((*c, 1)), .5, coat=.2, emit=(*c, 1), estr=.55 if on else 0)
            glyph_mesh('rim', [p + [q[0] for q in g['i']] for p in g['o']], .24, rim); o = glyph_mesh('face', g['i'], .02, face, .07, 0); o.lightgroup = 'lit'
            bm = mat('b', '#ffe2b8' if on else '#6d6a66', .1, coat=1, emit='#ffb458', estr=13 if on else 0)
            for b in g['b']: o = ball('b', .037, (b[0], b[1], .155), bm, 18); o.lightgroup = 'lit'
            area('key', (-2.5, 3.2, 4.5), (.2, .5, 0), 1.6, 150 if on else 110, (1, .92, .82), 'base'); d = grab(s, ['base', 'lit']); save(f'let-{key}-{"on" if on else "off"}', d['base'] + d['lit'], d['a'], 88, 1.2)
    print('letters', flush=True)


def baubles():
    for i, h in enumerate(TEAM):
        s = stage(['base'], 200, 230, 200, (0, -6.4, .5), (0, 0, .17), 24, 1.1); s.camera.data.sensor_fit = 'VERTICAL'; s.camera.data.angle_y = math.radians(24.5)
        ball('b', 1, (0, 0, 0), mat('b', h, .10, .82, coat=1, coatr=.02), 96); br = mat('br', '#e6b455', .2, 1.0); lathe('cap', [(0, 1.16), (.2, 1.16), (.235, 1.12), (.235, .95), (0, .93)], br, 40); tube('lp', [(-.09, 0, 1.14), (-.12, 0, 1.30), (0, 0, 1.42), (.12, 0, 1.30), (.09, 0, 1.14)], .022, br); area('key', (-3, -4, 5), (0, 0, 0), 2.2, 420, (1, .95, .88), 'base'); d = grab(s, ['base']); save(f'bauble-{i}', d['base'], d['a'], 88, 1.2)
    print('baubles', flush=True)


def throwables():
    A = treats.build(); cam = {'sprout': (0, 0, 0), 'snow': (0, 0, 0), 'pie': (-.75, 0, .2), 'sats': (-.35, 0, .3), 'pud': (-.18, 0, .3)}
    for k, r in cam.items():
        v, f, c, ro, n = A[k]; s = stage(['base'], 240, 240, 200, (0, -7.4, 1.6), (0, 0, .06), 19.5, 1.0)
        me = bpy.data.meshes.new(k); me.from_pydata([tuple(p) for p in v], [], [tuple(int(q) for q in t) for t in f]); me.shade_smooth(); ca = me.color_attributes.new('c', 'FLOAT_COLOR', 'POINT'); l = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); ca.data.foreach_set('color', np.concatenate([l, np.ones((len(l), 1))], 1).astype(np.float32).ravel()); ob = bpy.data.objects.new(k, me); link(ob); ob.rotation_euler = (-r[0], 0, r[2])
        m = mat(k, '#ffffff', float(np.median(ro)), 0, coat=.35 if k in ('sats', 'pud') else .1, sss=.15 if k == 'snow' else 0, sssr=(.1, .1, .1)); at = m.node_tree.nodes.new('ShaderNodeVertexColor'); at.layer_name = 'c'; m.node_tree.links.new(at.outputs['Color'], m.node_tree.nodes['Principled BSDF'].inputs['Base Color']); setmat(ob, m); area('key', (-3, -4, 5), (0, 0, 0), 2.0, 430, (1, .94, .86), 'base'); area('rim', (3, 3, 2), (0, 0, 0), 1.4, 260, (1, .7, .4), 'base'); d = grab(s, ['base']); save('t-' + k, d['base'], d['a'], 88, 1.25)
    # a party popper for "Cheer"
    s = stage(['base'], 240, 240, 200, (0, -8, 1.2), (.02, 0, .05), 19.5, 1.0); cone = mat('cn', '#b3238e', .3, .25, coat=.8); gold = mat('gd', '#ffc64a', .2, 1.0); g = lathe('cone', [(0, -1.05), (.10, -1.05), (.52, .12), (.48, .12), (.06, -1.0)], cone, 60)
    for z in (-.75, -.42, -.08): r = .10 + (z + 1.05) / 1.17 * .42; lathe('bd', [(r + .002, z), (r + .052, z + .12), (r + .012, z + .125), (r - .03, z)], gold, 60).parent = g
    lathe('lip', [(.50, .06), (.56, .10), (.56, .17), (.50, .18), (.47, .12)], gold, 60).parent = g; g.rotation_euler = (0, math.radians(32), 0); g.location = (-.32, 0, -.18); R.seed(11); cs = ['#19b0e6', '#f04323', '#8dc740', '#ffd23f', '#46ac4d', '#ffffff', '#b3238e']
    for i in range(46):
        a = math.radians(32) + R.gauss(0, .42); r = R.uniform(.45, 1.55); box('cf', (.12, .008, .075), (-.32 + math.sin(a) * r, R.uniform(-.4, .4), -.18 + math.cos(a) * r), mat('cf%d' % (i % 7), cs[i % 7], .4, .1), 0, (R.uniform(0, 6), R.uniform(0, 6), R.uniform(0, 6)))
    for i in range(4):
        a = math.radians(32) + (i - 1.5) * .33; tube('st', [(-.32 + math.sin(a) * (.35 + q * .13) + .07 * math.sin(q * 1.9), .1 * math.cos(q * 1.9), -.18 + math.cos(a) * (.35 + q * .13) + .05 * math.cos(q * 1.9)) for q in range(9)], .016, mat('sr%d' % i, cs[i], .4))
    area('key', (-3, -4, 5), (0, 0, 0), 2.0, 430, (1, .94, .86), 'base'); area('rim', (3, 3, 2), (0, 0, 0), 1.4, 260, (1, .7, .4), 'base'); d = grab(s, ['base']); save('t-cheer', d['base'], d['a'], 88, 1.25); print('throwables', flush=True)


if __name__ == '__main__':
    for n in sys.argv[1:] or ['throwables', 'baubles', 'letters', 'buzzer']:
        t = time.time(); globals()[n](); print(n, round(time.time() - t), 's', flush=True)
