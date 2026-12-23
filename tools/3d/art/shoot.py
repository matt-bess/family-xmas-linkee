"""Render the set to a multilayer EXR, split it into denoised light groups, save .npz.
usage: shoot.py out.npz width spp [pose] [border x0,y0,x1,y1 in 0..1 from the bottom-left]"""
import sys, time, math, numpy as np, os
sys.path.insert(0, '/home/claude/set')
import room, marley
from bl import *
import OpenEXR
GR = ['fire', 'tree', 'moon', 'room']
MPOS = dict(loc=(.60, -1.36, .024), yaw=math.radians(-152), scale=1.22)


def setup(pose=None, w=960, spp=32, border=None, dog=True):
    s = room.build(marley=(lambda: marley.make(pose=pose or {}, **MPOS)) if dog else None)
    room.camera(s, res=(w, w // 2))
    room.cycles(s, spp, denoise=False)
    vl = s.view_layers[0]
    vl.cycles.denoising_store_passes = True
    vl.use_pass_z = True
    if border:
        s.render.use_border = True
        s.render.use_crop_to_border = True
        s.render.border_min_x, s.render.border_min_y, s.render.border_max_x, s.render.border_max_y = border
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
    p = tmp if tmp.endswith('.exr') else tmp + '.exr'
    if s is not None:
        s.render.filepath = tmp
        bpy.ops.render.render(write_still=True)
    f = OpenEXR.File(p, separate_channels=True)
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
    alb = get('Denoising Albedo', 'RGB')
    nrm = get('Denoising Normal', 'XYZ')
    z = get('Depth', ['Z'])[..., 0]
    out = {'z': z}
    for g in GR:
        out[g] = denoise(get('Combined_' + g, 'RGB'), alb, nrm).astype(np.float16)
    return out


def look(d, w=(1, 1, 1, 1), exposure=1.0):
    import cv2
    x = sum(np.clip(d[g].astype(np.float32), 0, None) * k for g, k in zip(GR, w)) * exposure
    # simple filmic curve for looking at things
    a, b, c, dd, e = 2.51, .03, 2.43, .59, .14
    y = np.clip((x * (a * x + b)) / (x * (c * x + dd) + e), 0, 1)
    y = np.where(y <= .0031308, y * 12.92, 1.055 * np.power(np.maximum(y, 1e-6), 1 / 2.4) - .055)
    return (y[..., ::-1] * 255).astype(np.uint8)


if __name__ == '__main__':
    import cv2
    out, w, spp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    pose = eval(sys.argv[4]) if len(sys.argv) > 4 else {}
    border = tuple(float(v) for v in sys.argv[5].split(',')) if len(sys.argv) > 5 else None
    t = time.time()
    s = setup(pose, w, spp, border)
    print('build', time.time() - t)
    t = time.time()
    d = grab(s, out + '.exr')
    print('render+denoise', time.time() - t, {k: v.shape for k, v in d.items()})
    np.savez(out, **d)
    os.remove(out + '.exr')
    cv2.imwrite(out.replace('.npz', '.png'), look(d))
