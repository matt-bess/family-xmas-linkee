"""Render the piano. usage: pshoot.py out w h spp"""
import sys, time, os
sys.path.insert(0, '/home/claude/set')
import piano, room, shoot, numpy as np, cv2
from bl import *
def setup(w, h, spp):
    s = piano.build(); piano.camera(s, (w, h)); room.cycles(s, spp, denoise=False); s.cycles.adaptive_threshold = .03; vl = s.view_layers[0]; vl.cycles.denoising_store_passes = True; vl.use_pass_z = True; im = s.render.image_settings
    try: im.media_type = 'MULTI_LAYER_IMAGE'
    except Exception: pass
    im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '32'; im.exr_codec = 'ZIP'; return s
if __name__ == '__main__':
    out, w, h, spp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); t = time.time(); s = setup(w, h, spp); print('BUILD', round(time.time() - t), len(bpy.data.objects), flush=True); t = time.time(); d = shoot.grab(s, out + '.exr'); print('RENDER', round(time.time() - t), flush=True); np.savez(out + '.npz', **d); os.remove(out + '.exr'); cv2.imwrite(out + '.jpg', shoot.look(d, (1, 1, 1, 1), float(sys.argv[5]) if len(sys.argv) > 5 else 1.5), [1, 92])
