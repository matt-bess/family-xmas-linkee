"""Small helper library for building the Christmas Eve set in Blender (bpy)."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, Euler, Quaternion, noise

R = random.Random(7)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    s.cycles.device = 'CPU'
    s.unit_settings.system = 'METRIC'
    return s


def srgb(h):
    """hex '#rrggbb' -> linear rgba"""
    h = h.lstrip('#')
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (*out, 1.0)


def link(ob, coll=None):
    (coll or bpy.context.scene.collection).objects.link(ob)
    return ob


# ---------------------------------------------------------------- materials
_m = {}


def mat(name, color='#808080', rough=0.5, metal=0.0, **k):
    """Principled material with optional procedural variation.
    k: bump (strength), bscale, var (value variation), vscale, coat, sheen, emit, estr, trans, ior, sss, grain('wood'|'brick'|...)"""
    if name in _m:
        try:
            _m[name].name
            return _m[name]
        except ReferenceError:
            pass
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    n = nt.nodes
    l = nt.links
    b = n.get('Principled BSDF')
    col = srgb(color) if isinstance(color, str) else color
    b.inputs['Base Color'].default_value = col
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if 'coat' in k:
        b.inputs['Coat Weight'].default_value = k['coat']
        b.inputs['Coat Roughness'].default_value = k.get('coatr', 0.08)
    if 'sheen' in k:
        b.inputs['Sheen Weight'].default_value = k['sheen']
        b.inputs['Sheen Roughness'].default_value = k.get('sheenr', 0.4)
        if 'sheent' in k:
            b.inputs['Sheen Tint'].default_value = srgb(k['sheent'])
    if 'trans' in k:
        b.inputs['Transmission Weight'].default_value = k['trans']
        b.inputs['IOR'].default_value = k.get('ior', 1.45)
    if 'sss' in k:
        b.inputs['Subsurface Weight'].default_value = k['sss']
        b.inputs['Subsurface Radius'].default_value = k.get('sssr', (0.02, 0.01, 0.006))
        b.inputs['Subsurface Scale'].default_value = k.get('ssss', 1.0)
    if 'emit' in k:
        b.inputs['Emission Color'].default_value = srgb(k['emit']) if isinstance(k['emit'], str) else k['emit']
        b.inputs['Emission Strength'].default_value = k.get('estr', 1.0)
    if 'spec' in k:
        b.inputs['Specular IOR Level'].default_value = k['spec']
    tc = None
    if k.get('var') or k.get('bump') or k.get('wood') or k.get('weave') or k.get('col2'):
        tc = n.new('ShaderNodeTexCoord')
        mp = n.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = k.get('scale', (1, 1, 1))
        l.new(tc.outputs[k.get('coords', 'Object')], mp.inputs['Vector'])
        vec = mp.outputs['Vector']
    if k.get('wood'):
        # long stretched noise + rings = plausible timber
        ns = n.new('ShaderNodeTexNoise')
        ns.inputs['Scale'].default_value = k.get('vscale', 4)
        ns.inputs['Detail'].default_value = 8
        ns.inputs['Roughness'].default_value = 0.62
        ns.inputs['Distortion'].default_value = 1.2
        l.new(vec, ns.inputs['Vector'])
        cr = n.new('ShaderNodeValToRGB')
        cr.color_ramp.elements[0].position = 0.32
        cr.color_ramp.elements[1].position = 0.72
        cr.color_ramp.elements[0].color = srgb(k.get('col2', '#2a160a'))
        cr.color_ramp.elements[1].color = col
        l.new(ns.outputs['Fac'], cr.inputs['Fac'])
        # each object a slightly different tone
        oi = n.new('ShaderNodeObjectInfo')
        hs = n.new('ShaderNodeHueSaturation')
        mr = n.new('ShaderNodeMapRange')
        mr.inputs['To Min'].default_value = 1 - k.get('ovar', .28)
        mr.inputs['To Max'].default_value = 1 + k.get('ovar', .28)
        l.new(oi.outputs['Random'], mr.inputs['Value'])
        l.new(mr.outputs['Result'], hs.inputs['Value'])
        l.new(cr.outputs['Color'], hs.inputs['Color'])
        l.new(hs.outputs['Color'], b.inputs['Base Color'])
        bp = n.new('ShaderNodeBump')
        bp.inputs['Strength'].default_value = k.get('bump', 0.25)
        bp.inputs['Distance'].default_value = 0.004
        l.new(ns.outputs['Fac'], bp.inputs['Height'])
        l.new(bp.outputs['Normal'], b.inputs['Normal'])
    elif k.get('var') or k.get('bump') or k.get('col2'):
        ns = n.new('ShaderNodeTexNoise')
        ns.inputs['Scale'].default_value = k.get('vscale', 8)
        ns.inputs['Detail'].default_value = 6
        l.new(vec, ns.inputs['Vector'])
        if k.get('var') or k.get('col2'):
            if k.get('col2'):
                cr = n.new('ShaderNodeValToRGB')
                cr.color_ramp.elements[0].position = k.get('p0', 0.35)
                cr.color_ramp.elements[1].position = k.get('p1', 0.65)
                cr.color_ramp.elements[0].color = srgb(k['col2'])
                cr.color_ramp.elements[1].color = col
                l.new(ns.outputs['Fac'], cr.inputs['Fac'])
                l.new(cr.outputs['Color'], b.inputs['Base Color'])
            else:
                hs = n.new('ShaderNodeHueSaturation')
                hs.inputs['Color'].default_value = col
                mr = n.new('ShaderNodeMapRange')
                mr.inputs['From Min'].default_value = .3
                mr.inputs['From Max'].default_value = .7
                mr.inputs['To Min'].default_value = 1 - k['var']
                mr.inputs['To Max'].default_value = 1 + k['var']
                l.new(ns.outputs['Fac'], mr.inputs['Value'])
                l.new(mr.outputs['Result'], hs.inputs['Value'])
                l.new(hs.outputs['Color'], b.inputs['Base Color'])
        if k.get('bump'):
            nb = n.new('ShaderNodeTexNoise')
            nb.inputs['Scale'].default_value = k.get('bscale', 60)
            nb.inputs['Detail'].default_value = 5
            l.new(vec, nb.inputs['Vector'])
            bp = n.new('ShaderNodeBump')
            bp.inputs['Strength'].default_value = k['bump']
            bp.inputs['Distance'].default_value = k.get('bdist', 0.003)
            l.new(nb.outputs['Fac'], bp.inputs['Height'])
            l.new(bp.outputs['Normal'], b.inputs['Normal'])
    if k.get('weave'):
        # knitted / woven cloth: two crossed wave textures as bump
        w1 = n.new('ShaderNodeTexWave')
        w1.inputs['Scale'].default_value = k['weave']
        w1.inputs['Distortion'].default_value = k.get('wdist', 1.5)
        w1.inputs['Detail Scale'].default_value = 2
        w1.bands_direction = 'X'
        w2 = n.new('ShaderNodeTexWave')
        w2.inputs['Scale'].default_value = k['weave'] * .8
        w2.inputs['Distortion'].default_value = k.get('wdist', 1.5)
        w2.bands_direction = 'Z'
        l.new(vec, w1.inputs['Vector'])
        l.new(vec, w2.inputs['Vector'])
        mx = n.new('ShaderNodeMath')
        mx.operation = 'MULTIPLY'
        l.new(w1.outputs['Fac'], mx.inputs[0])
        l.new(w2.outputs['Fac'], mx.inputs[1])
        bp = n.new('ShaderNodeBump')
        bp.inputs['Strength'].default_value = k.get('wbump', .7)
        bp.inputs['Distance'].default_value = k.get('bdist', .006)
        l.new(mx.outputs['Value'], bp.inputs['Height'])
        l.new(bp.outputs['Normal'], b.inputs['Normal'])
    _m[name] = m
    return m


def setmat(ob, m):
    ob.data.materials.clear()
    ob.data.materials.append(m)
    return ob


# ---------------------------------------------------------------- shapes
def mesh_ob(name, verts, faces, m=None, smooth=False, loc=(0, 0, 0), rot=(0, 0, 0), coll=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.validate()
    me.update()
    if smooth:
        me.shade_smooth()
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    ob.rotation_euler = rot
    link(ob, coll)
    if m:
        setmat(ob, m)
    return ob


def box(name, size, loc, m=None, bevel=0.006, rot=(0, 0, 0), seg=2, coll=None):
    x, y, z = [s / 2 for s in size]
    v = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    ob = mesh_ob(name, v, f, m, False, loc, rot, coll)
    if bevel:
        b = ob.modifiers.new('b', 'BEVEL')
        b.width = min(bevel, min(size) * .49)
        b.segments = seg
        b.harden_normals = False
        ob.data.shade_smooth()
        # weighted normals keep the flats flat
        wn = ob.modifiers.new('wn', 'WEIGHTED_NORMAL')
        wn.keep_sharp = True
    return ob


def lathe(name, prof, m=None, seg=48, loc=(0, 0, 0), rot=(0, 0, 0), coll=None, smooth=True, wob=0):
    """prof: list of (r, z)"""
    vs, fs = [], []
    n = len(prof)
    for i in range(seg):
        a = 2 * math.pi * i / seg
        for r, z in prof:
            rr = r * (1 + wob * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, z * 8))))
            vs.append((rr * math.cos(a), rr * math.sin(a), z))
    for i in range(seg):
        j = (i + 1) % seg
        for k in range(n - 1):
            fs.append((i * n + k, j * n + k, j * n + k + 1, i * n + k + 1))
    ob = mesh_ob(name, vs, fs, m, smooth, loc, rot, coll)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    if smooth:
        ob.data.shade_smooth()
    return ob


def cyl(name, r, h, loc, m=None, rot=(0, 0, 0), seg=32, bevel=0.0, coll=None, r2=None):
    r2 = r if r2 is None else r2
    b = min(bevel, r * .9, h * .4)
    prof = [(0, 0), (r - b, 0), (r, b), (r2, h - b), (r2 - b, h), (0, h)] if b else [(0, 0), (r, 0), (r2, h), (0, h)]
    ob = lathe(name, prof, m, seg, loc, rot, coll, smooth=False)
    ob.data.shade_smooth()
    es = ob.modifiers.new('es', 'EDGE_SPLIT')
    es.split_angle = math.radians(40)
    return ob


def ball(name, r, loc, m=None, seg=32, scale=(1, 1, 1), rot=(0, 0, 0), coll=None):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(6, seg // 2), radius=r)
    bm.to_mesh(me)
    bm.free()
    me.shade_smooth()
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    ob.scale = scale
    ob.rotation_euler = rot
    link(ob, coll)
    if m:
        setmat(ob, m)
    return ob


def tube(name, pts, r, m=None, cyclic=False, res=6, coll=None, taper=None, kind='BEZIER', loc=(0, 0, 0)):
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = r
    cu.bevel_resolution = 4
    cu.resolution_u = res
    cu.use_fill_caps = True
    if kind == 'BEZIER':
        sp = cu.splines.new('BEZIER')
        sp.bezier_points.add(len(pts) - 1)
        for i, p in enumerate(pts):
            bp = sp.bezier_points[i]
            bp.co = p
            bp.handle_left_type = bp.handle_right_type = 'AUTO'
            if taper:
                bp.radius = taper[i]
    else:
        sp = cu.splines.new('POLY')
        sp.points.add(len(pts) - 1)
        for i, p in enumerate(pts):
            sp.points[i].co = (*p, 1)
            if taper:
                sp.points[i].radius = taper[i]
    sp.use_cyclic_u = cyclic
    ob = bpy.data.objects.new(name, cu)
    ob.location = loc
    link(ob, coll)
    if m:
        cu.materials.append(m)
    return ob


def inst(src, loc, rot=(0, 0, 0), scale=1, coll=None, name=None):
    ob = bpy.data.objects.new(name or src.name + '_i', src.data)
    ob.location = loc
    ob.rotation_euler = rot
    ob.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
    link(ob, coll)
    return ob


def subsurf(ob, lv=2):
    s = ob.modifiers.new('ss', 'SUBSURF')
    s.levels = lv
    s.render_levels = lv
    ob.data.shade_smooth()
    return ob


def disp(ob, strength=.01, scale=.2, seed=0):
    t = bpy.data.textures.new('d' + ob.name, 'CLOUDS')
    t.noise_scale = scale
    d = ob.modifiers.new('d', 'DISPLACE')
    d.texture = t
    d.strength = strength
    d.mid_level = .5
    return ob


def lightgroup(ob, g):
    ob.lightgroup = g
    return ob


def area(name, loc, target, size, energy, color, group, sizey=None, spread=180):
    d = bpy.data.lights.new(name, 'AREA')
    d.energy = energy
    d.color = color
    d.size = size
    if sizey:
        d.shape = 'RECTANGLE'
        d.size_y = sizey
    d.spread = math.radians(spread)
    ob = bpy.data.objects.new(name, d)
    ob.location = loc
    v = Vector(target) - Vector(loc)
    ob.rotation_euler = v.to_track_quat('-Z', 'Y').to_euler()
    link(ob)
    ob.lightgroup = group
    ob.visible_camera = False
    return ob


def point(name, loc, energy, color, group, r=.02):
    d = bpy.data.lights.new(name, 'POINT')
    d.energy = energy
    d.color = color
    d.shadow_soft_size = r
    ob = bpy.data.objects.new(name, d)
    ob.location = loc
    link(ob)
    ob.lightgroup = group
    ob.visible_camera = False
    return ob


def text(name, s, size, loc, m, font=None, ext=.01, bev=.002, rot=(math.pi / 2, 0, 0), align='CENTER', coll=None):
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body = s
    cu.size = size
    cu.extrude = ext
    cu.bevel_depth = bev
    cu.bevel_resolution = 2
    cu.align_x = align
    cu.align_y = 'CENTER'
    if font:
        cu.font = bpy.data.fonts.load(font, check_existing=True)
    ob = bpy.data.objects.new(name, cu)
    ob.location = loc
    ob.rotation_euler = rot
    link(ob, coll)
    cu.materials.append(m)
    return ob
