"""world.py: light the course, look at it, and bake it for the game.  python3 world.py look [n] | bake"""
import sys, time
MODE = sys.argv[1] if len(sys.argv) > 1 else 'look'
from yard import *
t0 = time.time()
# ------------------------------------------------------------------------------------------------ light
w = bpy.data.worlds.new('w')
s.world = w
w.use_nodes = True
nt = w.node_tree
bg = nt.nodes['Background']
tc = nt.nodes.new('ShaderNodeTexCoord')
spx = nt.nodes.new('ShaderNodeSeparateXYZ')
cr = nt.nodes.new('ShaderNodeValToRGB')
e = cr.color_ramp.elements
e[0].position, e[0].color = .0, srgb('#4a70b4')
e[1].position, e[1].color = .55, srgb('#0a1738')
k = e.new(.16)
k.color = srgb('#22408a')
nt.links.new(tc.outputs['Generated'], spx.inputs['Vector'])
nt.links.new(spx.outputs['Z'], cr.inputs['Fac'])
nt.links.new(cr.outputs['Color'], bg.inputs['Color'])
bg.inputs['Strength'].default_value = .30
at((0, 0, 0), 'light')
sd = bpy.data.lights.new('moon', 'SUN')
sd.energy, sd.color, sd.angle = .30, (.50, .66, 1), .03
so = bpy.data.objects.new('moon', sd)
so.rotation_euler = (math.radians(-46), math.radians(18), 0)          # from the back left, so things have a cool edge
link(so)
for i, h in enumerate(C):
    X, Z = h['at'][:2]
    xs = [p[0] for p in h['out']]
    cx = (min(xs) + max(xs)) / 2 + X
    a = area('fl%d' % i, p3(cx - 2.2, 6.4, Z - 2.6), p3(cx, 0, Z - 5.2), 2.6, 150, (1, .88, .72), 'a', 7.0, 100)
    a.visible_glossy = False
for S1 in STRIPS:
    n = max(1, round(math.dist(S1[0], S1[-1]) / 1.1))
    for q in range(n):
        p = S1[round((q + .5) / n * (len(S1) - 1))]
        c = [(1, .68, .36), (1, .62, .30), (1, .45, .28), (.55, .85, .6), (.5, .7, 1), (1, .55, .8)][R.choice((0, 0, 0, 1, 1, 2, 3, 4, 5))]
        point('fb', p3(*p), 7, c, 'a', .10).visible_glossy = False
# trees stand in as cones here: the game draws its own
NEED = mat('needles', '#17361f', .9)
at((0, 0, 0), 'proxy')
for x, y, z, h, lit in TREES:
    r = h * (.30 if lit != 9 else .29)
    la('tp', x, y, z, [(r * .9, h * .07), (r * .55, h * .42), (r * .2, h * .8), (0, h)], NEED, 14)
    if lit:
        point('tl', p3(x, y + h * .35, z + r + .5), 24 if lit == 1 else 160, (1, .72, .42), 'a', .4).visible_glossy = False
# hills a long way off, for the sky to sit on
at((0, 0, 0), 'far')
print('ready', round(time.time() - t0), 's', flush=True)


def cycles(spp, den=True):
    s.cycles.samples = spp
    s.cycles.use_adaptive_sampling = True
    s.cycles.adaptive_threshold = .03
    s.cycles.use_denoising = den
    s.cycles.max_bounces = 4
    s.cycles.diffuse_bounces = 3
    s.cycles.glossy_bounces = 2
    s.cycles.sample_clamp_indirect = 4
    s.cycles.caustics_reflective = s.cycles.caustics_refractive = False
    s.cycles.use_light_tree = True
    s.render.threads_mode = 'AUTO'


def camera(eye, tgt, fov=42):
    cd = bpy.data.cameras.new('cam')
    ob = bpy.data.objects.new('cam', cd)
    bl._link(ob) if hasattr(bl, '_link') else bpy.context.scene.collection.objects.link(ob)
    ob.location = p3(*eye)
    ob.rotation_euler = (Vector(p3(*tgt)) - Vector(p3(*eye))).to_track_quat('-Z', 'Y').to_euler()
    cd.sensor_fit = 'VERTICAL'
    cd.angle_y = math.radians(fov)
    cd.clip_end = 300
    s.camera = ob
    return ob


def show(on):
    """the moving things only need to be there for a picture"""
    for o in s.objects:
        if str(o.get('g', '')).startswith('d:'):
            o.hide_render = not on


if MODE == 'look':
    import cv2
    for i, (x, y, z, k, g) in enumerate(BULBS):
        c = ['#ffb55a', '#ffb55a', '#ff5a3c', '#ffd23f', '#4fc46a', '#4aa8ff', '#ff6fb0', '#dff0ff', '#ffd76a'][k]
        o = ball('fb', .042 if k < 7 else .024, p3(x, y, z), mat('b%d' % k, '#111111', .4, emit=c, estr=14), 6)
        o.visible_diffuse = o.visible_shadow = o.visible_glossy = False
    show(False)
    cycles(10)
    s.render.resolution_x, s.render.resolution_y = 768, 432
    s.view_settings.view_transform = 'Standard'
    s.view_settings.exposure = .55
    s.render.image_settings.file_format = 'PNG'
    V = [int(q) for q in sys.argv[2].split(',')] if len(sys.argv) > 2 else range(10)
    for n in V:
        if n < 9:
            X, Z = C[n]['at'][:2]
            camera((X, 2.3, Z + 3.9), (X, .1, Z - 4.4))
        elif n == 9:
            camera((0, 13, 36), (0, 0, 3), 46)
        elif n == 10:
            camera((-6, 24, 24), (0, 0, 0), 60)
        s.render.filepath = HERE + '/out/look%d.png' % n
        t = time.time()
        bpy.ops.render.render(write_still=True)
        print('LOOK', n, round(time.time() - t), 's', flush=True)
