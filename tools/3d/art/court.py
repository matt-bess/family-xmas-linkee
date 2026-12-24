"""The garden court: a floodlit pickleball court cleared out of the snow behind the house, on Christmas Eve.
Blender axes: x right, y away from the camera, z up. In the game (Three.js) that's x, -z, y.
Light groups: flood (floodlights, moon, sky) and fairy (festoons, trees, windows)."""
import sys
sys.path.insert(0, '/home/claude/set')
from bl import *
import bl

HW, HL, KL = 3.05, 6.705, 2.134          # half width, half length, kitchen line
BULBS = []                                # x, y, z, colour index: where the game puts its twinkles


def fairy(o):
    o.lightgroup = 'fairy'
    return o


def catenary(p, q, sag, n):
    p, q = Vector(p), Vector(q)
    return [p.lerp(q, i / n) - Vector((0, 0, sag * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)]


def blocks(name, c1, c2, mortar):
    """coursed stone: a brick pattern with rough faces"""
    m = mat(name, c1, .92)
    nt = m.node_tree
    n, l = nt.nodes, nt.links
    b = n['Principled BSDF']
    tc = n.new('ShaderNodeTexCoord')
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Rotation'].default_value = (math.pi / 2, 0, 0)
    l.new(tc.outputs['Object'], mp.inputs['Vector'])
    br = n.new('ShaderNodeTexBrick')
    br.inputs['Scale'].default_value = 1.0
    br.inputs['Brick Width'].default_value = .46
    br.inputs['Row Height'].default_value = .19
    br.inputs['Mortar Size'].default_value = .014
    br.inputs['Mortar Smooth'].default_value = .4
    br.inputs['Color1'].default_value = srgb(c1)
    br.inputs['Color2'].default_value = srgb(c2)
    br.inputs['Mortar'].default_value = srgb(mortar)
    l.new(mp.outputs['Vector'], br.inputs['Vector'])
    ns = n.new('ShaderNodeTexNoise')
    ns.inputs['Scale'].default_value = 7
    ns.inputs['Detail'].default_value = 7
    l.new(tc.outputs['Object'], ns.inputs['Vector'])
    mx = n.new('ShaderNodeMixRGB')
    mx.blend_type = 'OVERLAY'
    mx.inputs['Fac'].default_value = .45
    l.new(br.outputs['Color'], mx.inputs['Color1'])
    l.new(ns.outputs['Fac'], mx.inputs['Color2'])
    l.new(mx.outputs['Color'], b.inputs['Base Color'])
    ad = n.new('ShaderNodeMath')
    ad.operation = 'SUBTRACT'
    l.new(ns.outputs['Fac'], ad.inputs[0])
    l.new(br.outputs['Fac'], ad.inputs[1])
    bp = n.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = .7
    bp.inputs['Distance'].default_value = .03
    l.new(ad.outputs['Value'], bp.inputs['Height'])
    l.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


def snowy_edges(m, hx, hy):
    """powder blown in over the edges of the slab: more of it the nearer the edge"""
    nt = m.node_tree
    n, l = nt.nodes, nt.links
    out = next(x for x in n if x.type == 'OUTPUT_MATERIAL')
    b = n['Principled BSDF']
    g = n.new('ShaderNodeNewGeometry')
    sx = n.new('ShaderNodeSeparateXYZ')
    l.new(g.outputs['Position'], sx.inputs['Vector'])
    def op(o, a, c=None):
        q = n.new('ShaderNodeMath')
        q.operation = o
        for i, v in enumerate((a, c)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                q.inputs[i].default_value = v
            else:
                l.new(v, q.inputs[i])
        return q.outputs['Value']
    ex = op('SUBTRACT', hx, op('ABSOLUTE', sx.outputs['X']))
    ey = op('SUBTRACT', hy, op('ABSOLUTE', sx.outputs['Y']))
    d = op('MINIMUM', ex, ey)
    n1 = n.new('ShaderNodeTexNoise')
    n1.inputs['Scale'].default_value = 1.5
    n1.inputs['Detail'].default_value = 9
    n1.inputs['Roughness'].default_value = .66
    l.new(g.outputs['Position'], n1.inputs['Vector'])
    k = op('SUBTRACT', op('MULTIPLY', n1.outputs['Fac'], 2.3), op('ADD', op('MULTIPLY', d, 1.25), .82))
    mr = n.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = 0
    mr.inputs['From Max'].default_value = .16
    l.new(k, mr.inputs['Value'])
    sn = n.new('ShaderNodeBsdfPrincipled')
    sn.inputs['Base Color'].default_value = srgb('#eef4fb')
    sn.inputs['Roughness'].default_value = .8
    bp = n.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = .6
    bp.inputs['Distance'].default_value = .03
    l.new(k, bp.inputs['Height'])
    l.new(bp.outputs['Normal'], sn.inputs['Normal'])
    mx = n.new('ShaderNodeMixShader')
    l.new(mr.outputs['Result'], mx.inputs['Fac'])
    l.new(b.outputs['BSDF'], mx.inputs[1])
    l.new(sn.outputs['BSDF'], mx.inputs[2])
    l.new(mx.outputs['Shader'], out.inputs['Surface'])


def build():
    s = bl.reset()
    bl._m.clear()
    R.seed(11)
    # ------------------------------------------------ sky: deep blue, a little light left near the hills
    w = bpy.data.worlds.new('w')
    s.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes['Background']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sp = nt.nodes.new('ShaderNodeSeparateXYZ')
    cr = nt.nodes.new('ShaderNodeValToRGB')
    e = cr.color_ramp.elements
    e[0].position, e[0].color = .0, srgb('#3c62a6')
    e[1].position, e[1].color = .55, srgb('#071230')
    m = e.new(.16)
    m.color = srgb('#1d3a78')
    nt.links.new(tc.outputs['Generated'], sp.inputs['Vector'])
    nt.links.new(sp.outputs['Z'], cr.inputs['Fac'])
    nt.links.new(cr.outputs['Color'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = .55
    try:
        w.lightgroup = 'flood'
    except Exception as ex:
        print('world group', ex)

    snow = mat('snow', '#eef4fb', .75, bump=.35, bscale=26, bdist=.02, sss=.15, ssss=.3)
    snow2 = mat('snowtip', '#e4edf7', .8, sss=.1)
    court = mat('court', '#1d6fa3', .42, var=.08, vscale=1.2, bump=.12, bscale=420, bdist=.002)
    kitchen = mat('kitch', '#a3263a', .42, var=.08, vscale=1.2, bump=.12, bscale=420, bdist=.002)
    around = mat('around', '#1f5a46', .5, var=.10, vscale=1.0, bump=.14, bscale=420, bdist=.002)
    snowy_edges(around, 5.35, 9.9)
    white = mat('line', '#f4f4ee', .5)
    wood = mat('wood', '#6b4426', .7, wood=1, col2='#2a180c', scale=(1, 1, 6), vscale=3, bump=.4)
    fence = mat('fence', '#8a6440', .75, wood=1, col2='#4a3018', scale=(1, 1, 5), vscale=3, bump=.4)
    iron = mat('iron', '#1b1e22', .45, .8)
    red = mat('cred', '#c5202b', .3, coat=.6)
    cream = mat('ccream', '#f7f1e6', .3, coat=.6)
    needles = mat('needles', '#16361f', .75, var=.3, vscale=3)
    stone = blocks('stone', '#d2b98f', '#a98e64', '#7c6a50')
    roof = mat('roof', '#4b4038', .9, bump=.5, bscale=14)

    # ------------------------------------------------ ground: snow with the court cleared out of it
    def ground_h(x, y):
        ex, ey = abs(x) - 5.35, abs(y) - 9.9
        d = max(ex, ey)                         # outside the cleared slab
        n = noise.noise(Vector((x * .22, y * .22, 3)))
        far = max(0, y - 11) * .035 + max(0, abs(x) - 9) * .05
        if d <= 0:
            return -.06
        ridge = .34 * math.exp(-((d - .55) / .42) ** 2) * (1 + .7 * noise.noise(Vector((x * 1.3, y * 1.3, 8))))
        lift = min(1, d / .35)
        return -.06 + lift * (.10 + .16 * (n + .4) + ridge + far + .035 * noise.noise(Vector((x * 3.1, y * 3.1, 1))))
    gv, gf = [], []
    nx, ny = 260, 300
    X0, X1, Y0, Y1 = -26, 26, -15, 40
    for j in range(ny):
        for i in range(nx):
            x, y = X0 + (X1 - X0) * i / (nx - 1), Y0 + (Y1 - Y0) * j / (ny - 1)
            gv.append((x, y, ground_h(x, y)))
    for j in range(ny - 1):
        for i in range(nx - 1):
            a = j * nx + i
            gf.append((a, a + 1, a + nx + 1, a + nx))
    mesh_ob('ground', gv, gf, snow, True)

    # ------------------------------------------------ the court
    box('around', (10.7, 19.8, .10), (0, 0, -.052), around, .01)
    box('court', (HW * 2, HL * 2, .10), (0, 0, -.0505), court, 0)
    for sg in (-1, 1):
        box('kit', (HW * 2, KL, .10), (0, sg * KL / 2, -.050), kitchen, 0)
    L = .055
    def line(x0, y0, x1, y1):
        box('ln', (abs(x1 - x0) + L, abs(y1 - y0) + L, .10), ((x0 + x1) / 2, (y0 + y1) / 2, -.0492), white, 0)
    for sg in (-1, 1):
        line(sg * (HW - L / 2), -HL + L / 2, sg * (HW - L / 2), HL - L / 2)
        line(-HW + L / 2, sg * (HL - L / 2), HW - L / 2, sg * (HL - L / 2))
        line(-HW + L / 2, sg * KL, HW - L / 2, sg * KL)
        line(0, sg * KL, 0, sg * (HL - L / 2))
    # ------------------------------------------------ candy-cane posts and festoons down the sides and across the far end
    bulbs = [mat('b' + c, '#111111', .4, emit=c, estr=26) for c in ('#ffb55a', '#ffb55a', '#ff5a3c', '#ffd23f', '#4fc46a', '#4aa8ff', '#ff6fb0')]
    def bulb(p, k=0, r=.034):
        fairy(ball('fb', r, p, bulbs[k], 10))
        BULBS.append((round(p[0], 3), round(p[1], 3), round(p[2], 3), k))
    def candy(x, y, h=3.05):
        n = 17
        for i in range(n):
            z0, z1 = h * i / n, h * (i + 1) / n
            cyl('cc', .058, z1 - z0 + .001, (x, y, z0), red if i % 2 else cream, seg=20)
        ball('knob', .10, (x, y, h + .06), mat('gold', '#e0a93a', .2, 1), 20)
        ball('cap', .085, (x, y, h + .135), snow2, 16, scale=(1, 1, .5))
        bow = mat('bow', '#c5202b', .5, sheen=.5)
        for sg in (-1, 1):
            ball('bow', .10, (x + sg * .10, y - .06, h - .30), bow, 14, scale=(1.05, .45, .72), rot=(0, sg * .35, 0))
        ball('bk', .042, (x, y - .09, h - .30), bow, 10)
        cyl('foot', .17, .07, (x, y, -.01), snow2, seg=18)
    PY = [-6.2, -1.9, 2.4, 6.7, 10.35]
    PX = 5.05
    for y in PY:
        for sg in (-1, 1):
            candy(sg * PX, y)
    far = [-PX, -1.9, 1.9, PX]
    for x in far[1:-1]:
        candy(x, PY[-1])
    cable = mat('cable', '#12161a', .6)
    def festoon(p, q, sag=.34, n=22):
        c = catenary(p, q, sag, n)
        tube('wire', [tuple(v) for v in c], .008, cable, kind='POLY')
        for i, v in enumerate(c[1:-1]):
            bulb((v.x, v.y, v.z - .05), R.choice((0, 0, 0, 2, 3, 4, 5, 6)))
    for sg in (-1, 1):
        for a, b in zip(PY[:-1], PY[1:]):
            festoon((sg * PX, a, 3.05), (sg * PX, b, 3.05))
    for a, b in zip(far[:-1], far[1:]):
        festoon((a, PY[-1], 3.05), (b, PY[-1], 3.05), .30, 18)

    # ------------------------------------------------ low picket fence behind where people stand, with a garland
    def pickets(x0, y0, x1, y1, h=.78):
        d = math.hypot(x1 - x0, y1 - y0)
        n = int(d / .145)
        a = math.atan2(y1 - y0, x1 - x0)
        for i in range(n + 1):
            t = i / n
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            hh = h * R.uniform(.96, 1.04)
            box('pk', (.085, .022, hh), (x, y, hh / 2), fence, .008, (0, 0, a))
            if R.random() < .85:
                ball('pks', .05, (x, y, hh + .008), snow2, 10, scale=(1, .55, .5), rot=(0, 0, a))
        for z in (.26, .58):
            box('rail', (d, .03, .07), ((x0 + x1) / 2, (y0 + y1) / 2, z), fence, .005, (0, 0, a))
    for sg in (-1, 1):
        pickets(sg * 6.15, -4.8, sg * 6.15, 9.6)

    # ------------------------------------------------ floodlights
    lamp = mat('lamp', '#ffffff', .4, emit='#fff1da', estr=34)
    def flood(x, y, energy, seen=True):
        if not seen:
            area('fl', (x, y, 5.7), (-x * .10, y * .30, 0), .55, energy, (1, .915, .80), 'flood', .35, 150)
            return
        cyl('fp', .06, 5.7, (x, y, 0), iron, seg=16, r2=.045)
        d = (Vector((0, y * .25, 0)) - Vector((x, y, 5.8))).normalized()
        yaw = math.atan2(d.y, d.x) - math.pi / 2
        for k in (-1, 1):
            c = Vector((x, y, 5.72)) + Vector((-d.y, d.x, 0)).normalized() * k * .34
            h = box('head', (.52, .14, .36), tuple(c), iron, .02, (math.radians(-38), 0, yaw))
            f = box('face', (.46, .01, .30), tuple(c + d * .085), lamp, 0, (math.radians(-38), 0, yaw))
            f.lightgroup = 'flood'
            f.visible_diffuse = False
            f.visible_glossy = False
        box('headbar', (1.0, .05, .05), (x, y, 5.72), iron, .01, (0, 0, yaw))
        ball('fsn', .16, (x, y, 5.95), snow2, 14, scale=(1.9, .7, .35), rot=(0, 0, yaw))
        area('fl', (x, y, 5.7), (-x * .10, y * .30, 0), .55, energy, (1, .915, .80), 'flood', .35, 150)
    for x, y, en in ((-7.0, 4.6, 1250), (7.0, 4.6, 1050), (-7.0, -5.4, 1350), (7.0, -5.4, 1100)):
        flood(x, y, en, y > 0)

    # ------------------------------------------------ the house, with the front room's tree in the big window
    hx, hy = 1.0, 19.5
    W, H, D = 12.2, 4.7, 5.5
    box('house', (W, D, H), (hx, hy + D / 2, H / 2 - .1), stone, .02)
    ov = .55
    rz, rh = H - .12, 3.0
    v = [(-W / 2 - ov, -ov, 0), (W / 2 + ov, -ov, 0), (W / 2 + ov, D + ov, 0), (-W / 2 - ov, D + ov, 0), (-W / 2 - ov, D / 2, rh), (W / 2 + ov, D / 2, rh)]
    mesh_ob('roof', v, [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (0, 3, 2, 1)], roof, False, (hx, hy, rz))
    # a thick quilt of snow on it, with a soft edge
    n1, n2 = 90, 22
    sv, sf = [], []
    for j in range(n2 + 1):
        for i in range(n1 + 1):
            u, t = i / n1, j / n2
            x = -W / 2 - ov - .04 + (W + 2 * ov + .08) * u
            ed = min(1, 9 * u, 9 * (1 - u)) ** .5
            th = .20 * min(1, (t * 9 + .12)) ** .5 * (.35 + .65 * ed) * (1 + .35 * noise.noise(Vector((x * .7, t * 5, 2))))
            sv.append((x, -ov - .05 + (D / 2 + ov + .05) * t, rh * t + th - (.10 * math.exp(-t * 30) * (1 + noise.noise(Vector((x * 2.1, 4, 4)))))))
    for j in range(n2):
        for i in range(n1):
            a = j * (n1 + 1) + i
            sf.append((a, a + 1, a + n1 + 2, a + n1 + 1))
    q = mesh_ob('roofsnow', sv, sf, snow2, True, (hx, hy, rz))
    so = q.modifiers.new('so', 'SOLIDIFY')
    so.thickness = .10
    for dx in (-4.2, 4.4):
        box('chim', (.8, .8, 1.9), (hx + dx, hy + D / 2, rz + rh + .1), stone, .02)
        box('chimc', (.95, .95, .12), (hx + dx, hy + D / 2, rz + rh + 1.05), roof, .02)
        ball('chims', .5, (hx + dx, hy + D / 2, rz + rh + 1.12), snow2, 18, scale=(.95, .95, .22))
    frame = mat('frame', '#f1efe8', .5)
    glow = mat('glow', '#201008', .5, emit='#ffb054', estr=3.4)
    dim = mat('glow2', '#201008', .5, emit='#ffa040', estr=1.5)
    curt = mat('curt', '#8d1c24', .8, emit='#7a140e', estr=.35)
    def window(x, z, w, h, g=glow, cols=2, rows=2, curtains=True):
        y = hy - .02
        fairy(box('pane', (w, .03, h), (x, y, z), g, 0))
        for sg in (-1, 1):
            box('wf', (.09, .10, h + .18), (x + sg * (w / 2 + .03), y - .03, z), frame, .008)
            box('wf', (w + .18, .10, .09), (x, y - .03, z + sg * (h / 2 + .03)), frame, .008)
        for i in range(1, cols):
            box('wb', (.045, .06, h), (x - w / 2 + w * i / cols, y - .03, z), frame, .004)
        for i in range(1, rows):
            box('wb', (w, .06, .045), (x, y - .03, z - h / 2 + h * i / rows), frame, .004)
        box('sill', (w + .34, .22, .07), (x, y - .10, z - h / 2 - .11), stone, .01)
        ball('sills', .5, (x, y - .10, z - h / 2 - .065), snow2, 20, scale=(w + .25, .20, .11))
        if curtains:
            for sg in (-1, 1):
                fairy(box('cu', (w * .17, .02, h), (x + sg * w * .41, y - .018, z), curt, 0))
    window(hx - 3.2, 1.62, 2.7, 1.75, glow, 3, 2)
    window(hx + 3.7, 1.62, 1.7, 1.5, dim)
    for dx, g in ((-4.4, dim), (-1.7, glow), (1.5, dim), (4.3, glow)):
        window(hx + dx, 3.62, 1.1, 1.15, g)
    # the Christmas tree inside, against the light
    dark = mat('tshade', '#0d1c10', .9)
    for k in range(6):
        t = k / 5
        cyl('it', .52 * (1 - t) + .07, .34, (hx - 3.75, hy - .055, .88 + k * .23), dark, seg=20, r2=.30 * (1 - t) + .01).scale = (1, .05, 1)
    for k in range(34):
        t = R.random() ** .8
        a = R.uniform(-1, 1) * (.50 * (1 - t) + .02)
        fairy(ball('itb', .021, (hx - 3.75 + a, hy - .09, .92 + t * 1.32), bulbs[R.choice((0, 2, 3, 4, 5, 6))], 8))
    fairy(ball('its', .055, (hx - 3.75, hy - .09, 2.33), bulbs[3], 8))
    # the door, its porch and wreath
    door = mat('door', '#1c4f38', .4, coat=.5)
    dx = hx + 1.05
    box('door', (1.05, .10, 2.15), (dx, hy - .04, 1.0), door, .01)
    for z in (.55, 1.45):
        box('dpn', (.72, .03, .62), (dx, hy - .10, z), door, .03)
    fairy(box('fan', (1.05, .04, .30), (dx, hy - .04, 2.26), glow, 0))
    for sg in (-1, 1):
        box('por', (.12, .12, 2.6), (dx + sg * .85, hy - .95, 1.25), frame, .01)
    pv = [(-1.15, -1.15, 0), (1.15, -1.15, 0), (1.15, 0, 0), (-1.15, 0, 0), (0, -1.15, .62), (0, 0, .62)]
    mesh_ob('proof', pv, [(0, 1, 4), (1, 2, 5, 4), (3, 0, 4, 5), (0, 3, 2, 1)], frame, False, (dx, hy, 2.55))
    pv2 = [(-1.26, -1.22, .02), (-1.26, 0, .02), (0, -1.22, .76), (0, 0, .76), (1.26, -1.22, .02), (1.26, 0, .02)]
    ps = mesh_ob('psnow', pv2, [(0, 2, 3, 1), (2, 4, 5, 3)], snow2, True, (dx, hy, 2.58))
    so = ps.modifiers.new('so', 'SOLIDIFY')
    so.thickness = .15
    for k in range(70):
        a = 2 * math.pi * k / 70
        ball('wr', .07, (dx + .30 * math.cos(a), hy - .16, 1.55 + .30 * math.sin(a)), needles, 7, scale=(1, .8, R.uniform(.7, 1.4)), rot=(R.random() * 3, 0, a))
    for k in range(12):
        a = 2 * math.pi * k / 12
        fairy(ball('wrb', .022, (dx + .30 * math.cos(a), hy - .23, 1.55 + .30 * math.sin(a)), bulbs[2 if k % 2 else 3], 8))
    l = point('porch', (dx, hy - .7, 2.35), 55, (1, .70, .38), 'fairy', .06)
    fairy(ball('porchl', .07, (dx, hy - .7, 2.42), mat('pl', '#ffffff', .4, emit='#ffc27a', estr=22), 12))
    area('wspill', (hx - 3.2, hy - .25, 1.6), (hx - 3.2, hy - 5, 0), 1.6, 90, (1, .62, .28), 'fairy', 1.2, 160)
    # lights along the eaves, dripping like icicles
    n = 74
    for i in range(n + 1):
        x = hx - W / 2 - ov + (W + 2 * ov) * i / n
        dr = (.10, .30, .18, .40, .14, .26)[i % 6]
        for j in range(1 + int(dr / .10)):
            p = (x, hy - ov - .08, rz - .06 - j * .095)
            fairy(ball('ice', .019, p, mat('icew', '#111111', .4, emit='#dff0ff', estr=26), 7))
            BULBS.append((round(p[0], 3), round(p[1], 3), round(p[2], 3), 7))
    # the path to the door
    for k in range(9):
        ball('pstone', .42, (dx + .10 * math.sin(k * 1.7), hy - 1.6 - k * .88, ground_h(dx, hy - 1.6 - k * .88) + .02), stone, 18, scale=(1.05, .72, .10), rot=(0, 0, R.random()))
        if k % 2 == 0:
            for sg in (-1, 1):
                x, y = dx + sg * .95, hy - 1.6 - k * .88
                z = ground_h(x, y)
                cyl('ln1', .07, .20, (x, y, z), mat('lant', '#7a1a1a', .4, .5), seg=12)
                fairy(ball('ln2', .052, (x, y, z + .13), mat('lng', '#ffffff', .4, emit='#ffb45a', estr=40), 10))
                point('lnp', (x, y, z + .30), 5, (1, .66, .30), 'fairy', .05)

    # ------------------------------------------------ fir trees, heavy with snow
    def branch(name, ln, dens, nl, mm, droop, seed, snowy):
        rr = random.Random(seed)
        vs, fs, mi = [], [], []
        def needle(p, d, up, L, k):
            side = d.cross(up)
            if side.length < 1e-4:
                side = Vector((1, 0, 0))
            side.normalize()
            wd = .0040
            i0 = len(vs)
            vs.extend([p - side * wd, p + side * wd, p + d * L])
            fs.append((i0, i0 + 1, i0 + 2))
            mi.append(k)
        def stem(p0, dr, L, lv):
            for k in range(int(L * dens)):
                t = rr.random()
                p = p0 + dr * (L * t) + Vector((0, 0, -droop * (L * t) ** 2))
                a = rr.random() * 2 * math.pi
                u = dr.orthogonal().normalized()
                vv = dr.cross(u)
                rad = u * math.cos(a) + vv * math.sin(a)
                d = (dr * .75 + rad * .85).normalized()
                needle(p, d, rad.cross(dr), nl * (1 - .35 * t) * rr.uniform(.8, 1.15), 1 if rad.z > .25 and rr.random() < snowy else 0)
            if lv:
                m2 = int(L / .11)
                for k in range(m2):
                    t = .14 + .8 * (k + .5) / m2
                    sg = 1 if k % 2 else -1
                    p = p0 + dr * (L * t) + Vector((0, 0, -droop * (L * t) ** 2))
                    stem(p, (dr + Vector((0, sg * .95, rr.uniform(-.15, .2)))).normalized(), L * .42 * (1.1 - t), lv - 1)
        stem(Vector((0, 0, 0)), Vector((1, 0, 0)), ln, 1)
        ob = mesh_ob(name, vs, fs, mm)
        ob.data.materials.append(snow2)
        ob.data.polygons.foreach_set('material_index', mi)
        # pillows of snow lying along it
        ob.hide_render = True
        return ob
    br = [branch('br%d' % k, 1.0, 300, .085, needles, .22, k + 3, .75) for k in range(4)]
    pil = ball('pil', .16, (0, 0, -50), snow2, 14)
    def fir(x, y, h, lit=False):
        z0 = ground_h(x, y)
        lathe('trunk', [(0, 0), (.09 * h / 3, 0), (.02, h * .95), (0, h)], wood, 10, (x, y, z0))
        nl = int(10 + h * 3.6)
        rad = h * .30
        for k in range(nl):
            t = k / (nl - 1)
            z = z0 + .22 + t * (h - .45)
            ln = rad * (1 - t) ** .88 + .10
            nb = int(13 - 6 * t)
            for j in range(nb):
                a = 2 * math.pi * (j + .5 * (k % 2) + R.uniform(-.2, .2)) / nb + k * .7
                tilt = .02 + .55 * t + R.uniform(-.1, .1)
                sc = ln * R.uniform(.86, 1.1)
                inst(R.choice(br), (x, y, z), (R.uniform(-.3, .3), -tilt + .34 * (1 - t), a), (sc, max(.5, sc), max(.6, sc)))
                if R.random() < .55:
                    d = sc * R.uniform(.55, .92)
                    inst(pil, (x + math.cos(a) * d, y + math.sin(a) * d, z + d * (tilt - .34 * (1 - t)) - .10 * d * d + .035), (R.random(), R.random(), a), (R.uniform(.5, 1.0) * (.5 + ln), R.uniform(.5, .9) * (.5 + ln) * .8, .32 * (.5 + ln)))
        ball('top', .07, (x, y, z0 + h + .0), snow2, 10, scale=(1, 1, 1.4))
        if lit:
            nb = int(h * 42)
            for i in range(nb):
                t = (i + .5) / nb
                a = i * 2.399 if lit == 2 else t * h * 7.5
                r = rad * (1 - t) ** .88 + .10
                p = (x + math.cos(a) * r, y + math.sin(a) * r, z0 + .30 + t * (h - .45))
                bulb(p, R.choice((0, 2, 3, 4, 5, 6)) if lit == 2 else 0, .026)
            fairy(ball('star', .13, (x, y, z0 + h + .12), mat('starm', '#ffffff', .4, emit='#ffd76a', estr=30), 5))
            BULBS.append((round(x, 3), round(y, 3), round(z0 + h + .12, 3), 8))
    fir(-8.3, 9.6, 4.6, 2)
    fir(8.9, 10.6, 3.9, 1)
    for x, y, h in ((-10.6, 13.4, 5.4), (-8.6, 17.4, 5.0), (-12.8, 8.6, 5.8), (-11.6, 4.0, 4.6), (-13.9, 16.2, 6.4), (11.6, 14.6, 5.6), (13.8, 9.6, 5.2), (12.0, 5.2, 4.4), (10.4, 19.6, 6.0), (15.4, 15.4, 6.6), (-9.0, 23.5, 6.8), (13.0, 24.5, 7.0), (-16.5, 11.5, 6.0), (17.2, 8.4, 5.6), (-15.8, 21.0, 7.0)):
        fir(x, y, h)

    # ------------------------------------------------ hills and a few village lights a long way off
    hill = mat('hill', '#5c759f', .9)
    for k, (yy, hh, sd) in enumerate(((60, 7.5, 1), (84, 12, 5))):
        vs, fs = [], []
        n = 90
        for i in range(n + 1):
            x = -90 + 180 * i / n
            z = hh * (.55 + .5 * noise.noise(Vector((x * .03, sd, 0))) + .12 * noise.noise(Vector((x * .12, sd, 4))))
            vs += [(x, yy, -2), (x, yy, z)]
        for i in range(n):
            fs.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
        mesh_ob('hill', vs, fs, hill, True)
    for k in range(46):
        x = R.gauss(-26, 9) if k % 2 else R.gauss(30, 10)
        fairy(ball('vil', R.uniform(.05, .11), (x, 59, R.uniform(.3, 3.6)), mat('vl', '#111111', .4, emit='#ffc27a', estr=12), 6))
    # stars
    st = mat('stars', '#000000', 1, emit='#dfe9ff', estr=3.2)
    for k in range(420):
        a, el = R.uniform(-.75, .75), R.uniform(.10, .62)
        d = 150
        o = ball('st', R.uniform(.05, .15) * (1.6 if R.random() < .06 else 1), (d * math.sin(a), d * math.cos(a) * math.cos(el), d * math.sin(el)), st, 6)
        o.lightgroup = 'flood'
        o.visible_diffuse = o.visible_glossy = False
    o = ball('moon', 3.1, (-52, 130, 40), mat('moon', '#000000', 1, emit='#fff6dc', estr=3.0), 32)
    o.lightgroup = 'flood'
    o.visible_diffuse = o.visible_glossy = False
    sd = bpy.data.lights.new('moonsun', 'SUN')
    sd.energy = .30
    sd.color = (.52, .68, 1)
    sd.angle = .03
    so = bpy.data.objects.new('moonsun', sd)
    so.rotation_euler = (math.radians(50), 0, math.radians(-160))
    link(so)
    so.lightgroup = 'flood'

    # ------------------------------------------------ the umpire's high chair, by the net
    cx, cy = 4.15, 0.0
    paint = mat('chairw', '#f1efe8', .45)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box('leg', (.07, .07, 1.62), (cx + sx * .33, cy + sy * .30, .80), paint, .008, (sy * -.06, sx * .06, 0))
    for z in (.36, .72, 1.08):
        for sy in (-1, 1):
            box('rung', (.66, .05, .05), (cx, cy + sy * (.33 - z * .03), z), paint, .006)
        for sx in (-1, 1):
            box('rung', (.05, .62, .05), (cx + sx * (.36 - z * .03), cy, z), paint, .006)
    box('seat', (.80, .72, .06), (cx, cy, 1.60), paint, .015)
    box('seats', (.74, .10, .05), (cx, cy + .38, 1.95), paint, .01)
    box('seats', (.74, .08, .05), (cx, cy + .40, 2.25), paint, .01)
    for sx in (-1, 1):
        box('back', (.05, .06, .85), (cx + sx * .36, cy + .39, 2.00), paint, .008)

    # ------------------------------------------------ a blank wooden scoreboard at the far end (the game writes on it)
    bx, by = -3.45, 10.75
    for sg in (-1, 1):
        box('sbp', (.11, .11, 1.62), (bx + sg * 1.28, by + .06, .76), wood, .012)
    box('sbf', (2.72, .09, 1.10), (bx, by, .98), wood, .02)
    box('sbb', (2.52, .02, .92), (bx, by - .05, .98), mat('slate', '#14202a', .8, var=.15, vscale=4), .004)
    ball('sbs', .5, (bx, by, 1.53), snow2, 26, scale=(2.78, .22, .20))
    # two snowmen by the lit tree
    coal, carrot = mat('coal', '#101214', .6), mat('carrot', '#e8741c', .6)
    def snowman(x, y, h, turn, scarf, hat):
        z = ground_h(x, y)
        u = Vector((math.sin(turn), -math.cos(turn), 0))
        for r, c in ((.36, .30), (.27, .80), (.20, 1.20)):
            ball('sm', r * h, (x, y, z + c * h), snow2, 26, scale=(1, 1, .92))
        c = Vector((x, y, z + 1.20 * h))
        side = Vector((-u.y, u.x, 0))
        for sg in (-1, 1):
            ball('eye', .024 * h, tuple(c + u * .175 * h + side * sg * .07 * h + Vector((0, 0, .05 * h))), coal, 8)
        cyl('nose', .032 * h, .20 * h, tuple(c + u * .17 * h), carrot, (math.pi / 2, 0, turn), 10, r2=.004)
        for k in range(3):
            ball('btn', .022 * h, tuple(Vector((x, y, z + (.66 + k * .13) * h)) + u * (.262 - .012 * abs(k - 1)) * h), coal, 8)
        m2 = mat('sc' + scarf, scarf, .9, sheen=.6)
        lathe('scf', [(.14 * h, -.05 * h), (.20 * h, -.045 * h), (.215 * h, 0), (.20 * h, .045 * h), (.14 * h, .05 * h)], m2, 26, (x, y, z + 1.035 * h))
        box('sct', (.10 * h, .03, .34 * h), tuple(Vector((x, y, z + .88 * h)) + u * .275 * h + side * .09 * h), m2, .01, (0, .12, turn))
        if hat:
            cyl('brim', .23 * h, .03 * h, (x, y, z + 1.355 * h), coal, seg=26)
            cyl('hat', .15 * h, .25 * h, (x, y, z + 1.37 * h), coal, seg=26, bevel=.01)
            cyl('band', .153 * h, .05 * h, (x, y, z + 1.40 * h), m2, seg=26)
        else:
            ball('bob', .205 * h, (x, y, z + 1.27 * h), m2, 20, scale=(1, 1, .82))
            ball('bobb', .07 * h, (x, y, z + 1.47 * h), snow2, 12)
        for sg in (-1, 1):
            a = Vector((x, y, z + .92 * h)) + side * sg * .24 * h
            tube('arm', [tuple(a), tuple(a + side * sg * .22 * h + Vector((0, 0, .10 * h))), tuple(a + side * sg * .40 * h + Vector((0, 0, .26 * h)))], .013 * h, wood)
    snowman(-7.55, 7.35, 1.18, .35, '#c5202b', True)
    snowman(-6.95, 6.75, .74, .25, '#19b0e6', False)
    # logs and a sledge leaning on the fence, just for company
    for k, (x, y) in enumerate(((6.75, 1.6), (6.75, 1.95), (6.98, 1.78))):
        cyl('log', .15, .85, (x, y, .20 + (.24 if k == 2 else 0)), wood, rot=(0, math.pi / 2, 0), seg=16)
    return s


def camera(s, res, vfov=39.5, loc=(0, -16.5, 4.6), tgt=(0, 1.0, .6)):
    cd = bpy.data.cameras.new('cam')
    ob = bpy.data.objects.new('cam', cd)
    link(ob)
    ob.location = loc
    ob.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    cd.sensor_fit = 'VERTICAL'
    cd.angle_y = math.radians(vfov)
    cd.clip_end = 400
    s.camera = ob
    s.render.resolution_x, s.render.resolution_y = res
    s.render.resolution_percentage = 100
    return ob
