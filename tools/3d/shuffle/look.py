"""look.py: quick path-traced pictures of the pub, to see how it's coming on. usage: look.py out "x,y,z>x,y,z@fov;..." [w h spp]"""
import sys, time, os
t0 = time.time()
from pub import *
import cv2
sys.path.insert(0, HERE + '/../art')


def cycles(s, spp, den=True):
    c = s.cycles
    c.samples = spp
    c.use_adaptive_sampling = True
    c.adaptive_threshold = .04
    c.use_denoising = den
    c.max_bounces = 5
    c.diffuse_bounces = 4
    c.glossy_bounces = 3
    c.transmission_bounces = 3
    c.sample_clamp_indirect = 4
    c.caustics_reflective = c.caustics_refractive = False
    c.use_light_tree = True
    s.render.use_persistent_data = True


def camera(s, eye, tgt, fov=38):
    cd = bpy.data.cameras.new('cam')
    ob = bpy.data.objects.new('cam', cd)
    s.collection.objects.link(ob)
    ob.location = p3(*eye)
    ob.rotation_euler = (Vector(p3(*tgt)) - Vector(p3(*eye))).to_track_quat('-Z', 'Y').to_euler()
    cd.sensor_fit = 'VERTICAL'
    cd.angle_y = math.radians(fov)
    s.camera = ob
    return ob


def tone(x, ex=1.5):
    x = np.clip(x, 0, None) * ex
    y = np.clip((x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14), 0, 1)
    return np.where(y <= .0031308, y * 12.92, 1.055 * np.power(np.maximum(y, 1e-6), 1 / 2.4) - .055)


def shot(s, path, ex=1.5):
    import OpenEXR
    s.render.image_settings.file_format = 'OPEN_EXR'
    s.render.filepath = path + '.exr'
    bpy.ops.render.render(write_still=True)
    ch = OpenEXR.File(path + '.exr', separate_channels=True).parts[0].channels
    k = {n[-1]: v.pixels for n, v in ch.items()}
    x = np.stack([k[c] for c in 'RGB'], -1).astype(np.float32)
    os.remove(path + '.exr')
    cv2.imwrite(path + '.jpg', (tone(x, ex)[..., ::-1] * 255 + .5).clip(0, 255).astype(np.uint8), [1, 90])
    return x


VIEWS = {'aim': ((0, 1.75, 4.4), (0, .42, -1.0), 34), 'end': ((0, 1.45, -1.05), (0, .52, -2.45), 40), 'wide': ((-1.7, 1.75, 4.2), (.35, .75, -2.4), 46), 'back': ((.35, 1.25, -3.3), (0, .75, 3), 50), 'left': ((1.2, 1.5, 1.2), (-2.6, .9, -1.4), 46), 'right': ((-1.2, 1.5, 1.4), (2.6, 1.1, -1.4), 46), 'low': ((.0, .74, 3.0), (0, .60, -2.6), 34)}
if __name__ == '__main__':
    a = sys.argv
    names = a[1].split(',') if len(a) > 1 else list(VIEWS)
    w, h, spp = (int(a[2]), int(a[3]), int(a[4])) if len(a) > 4 else (768, 432, 24)
    os.makedirs(HERE + '/out', exist_ok=True)
    s = build()
    board_stand_in()
    n = sum(len(o.data.polygons) for o in s.objects if o.type == 'MESH')
    print('built', round(time.time() - t0), 's', len(s.objects), 'pieces', n, 'faces', len(BULBS), 'bulbs', flush=True)
    # the fairy lights, so that they show in a picture
    with cls('E'):
        for i, (x, y, z, k, q) in enumerate(BULBS):
            o = sp('fb', x, y, z, .007 * q + .002, mat('b%d' % k, '#111111', .4, emit=PAL[k], estr=26), 6)
            o.visible_diffuse = o.visible_shadow = False
    cycles(s, spp)
    s.render.resolution_x, s.render.resolution_y = w, h
    for v in names:
        t = time.time()
        camera(s, *VIEWS[v])
        shot(s, HERE + '/out/look-' + v)
        print(v, round(time.time() - t), 's', flush=True)
