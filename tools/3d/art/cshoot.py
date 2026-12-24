"""Render the garden court. usage: cshoot.py out w h spp [vfov] -> out.npz (flood, fairy, z) and a jpg to look at.
env: cshoot.py --env out.npz"""
import sys, time, os, json
sys.path.insert(0, '/home/claude/set')
import court, numpy as np, cv2
from bl import *
import OpenEXR
GR = ['flood', 'fairy']


def setup(w, h, spp, vfov=39.5):
    s = court.build()
    vl = s.view_layers[0]
    for g in GR:
        if g not in [x.name for x in vl.lightgroups]:
            vl.lightgroups.add(name=g)
    try:
        s.world.lightgroup = 'flood'
    except Exception as e:
        print('world lightgroup:', e)
    court.camera(s, (w, h), vfov)
    import room
    room.cycles(s, spp, denoise=False)
    s.cycles.adaptive_threshold = .03
    vl.cycles.denoising_store_passes = True
    vl.use_pass_z = True
    im = s.render.image_settings
    try:
        im.media_type = 'MULTI_LAYER_IMAGE'
    except Exception:
        pass
    im.file_format = 'OPEN_EXR_MULTILAYER'
    im.color_depth = '32'
    im.exr_codec = 'ZIP'
    return s


def grab(s, tmp):
    from oidn import denoise
    if s is not None:
        s.render.filepath = tmp
        bpy.ops.render.render(write_still=True)
    f = OpenEXR.File(tmp, separate_channels=True)
    ch = {}
    for q in f.parts:
        ch.update(q.channels)
    names = list(ch.keys())
    def get(part, cs):
        out = []
        for c in cs:
            k = [n for n in names if n.endswith('.' + part + '.' + c)]
            if not k:
                raise KeyError(part + '.' + c + ' in ' + str(names))
            out.append(ch[k[0]].pixels)
        return np.stack(out, -1).astype(np.float32)
    alb, nrm = get('Denoising Albedo', 'RGB'), get('Denoising Normal', 'XYZ')
    out = {'z': get('Depth', ['Z'])[..., 0]}
    for g in GR:
        out[g] = denoise(get('Combined_' + g, 'RGB'), alb, nrm).astype(np.float16)
    return out


def look(d, w=(1, 1), exposure=1.0):
    x = sum(np.clip(d[g].astype(np.float32), 0, None) * k for g, k in zip(GR, w)) * exposure
    a, b, c, dd, e = 2.51, .03, 2.43, .59, .14
    y = np.clip((x * (a * x + b)) / (x * (c * x + dd) + e), 0, 1)
    y = np.where(y <= .0031308, y * 12.92, 1.055 * np.power(np.maximum(y, 1e-6), 1 / 2.4) - .055)
    return (y[..., ::-1] * 255).astype(np.uint8)


if __name__ == '__main__':
    out, w, h, spp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    vf = float(sys.argv[5]) if len(sys.argv) > 5 else 39.5
    t = time.time()
    s = setup(w, h, spp, vf)
    json.dump(court.BULBS, open('/home/claude/set/court_bulbs.json', 'w'))
    print('BUILD', round(time.time() - t), 's', len(bpy.data.objects), 'objects', flush=True)
    t = time.time()
    d = grab(s, out + '.exr')
    print('RENDER', round(time.time() - t), 's', flush=True)
    np.savez(out + '.npz', **d)
    os.remove(out + '.exr')
    ex = float(sys.argv[6]) if len(sys.argv) > 6 else 1.2
    cv2.imwrite(out + '.jpg', look(d, (1, 1), ex), [1, 92])
