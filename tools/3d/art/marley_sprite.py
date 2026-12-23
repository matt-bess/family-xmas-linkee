"""Marley on his own with a clear background, lying on a ledge: 12 poses for the strip above the TV's ticker."""
import sys; sys.path.insert(0,'/home/claude/set')
import bpy,math,time,numpy as np,cv2,os
from bl import *
import marley,bl
from mathutils import Vector
from oidn import denoise
from marley_clip import P
W,H=(int(os.environ.get('MW',600)),int(os.environ.get('MH',340))); SPP=int(os.environ.get('SPP',110))
def setup(pose):
    s=reset(); bl._m.clear(); marley.make((0,0,0),math.radians(-128),1.0,pose)
    wd=bpy.data.worlds.new('w'); s.world=wd; wd.use_nodes=True; wd.node_tree.nodes['Background'].inputs[0].default_value=(.10,.13,.20,1); wd.node_tree.nodes['Background'].inputs[1].default_value=.55
    cd=bpy.data.cameras.new('c'); ob=bpy.data.objects.new('c',cd); link(ob); ob.location=(-.50,-3.4,.62); t=Vector((-.035,0,.165)); ob.rotation_euler=(t-ob.location).to_track_quat('-Z','Y').to_euler(); cd.angle=math.radians(17.2); s.camera=ob
    area('key',(-2.0,-2.0,1.7),(0,0,.15),1.0,62,(1,.80,.58),''); area('fire',(-1.9,.9,.5),(0,0,.15),.7,34,(1,.48,.16),''); area('win',(2.0,.8,1.5),(0,0,.15),.8,38,(.55,.74,1),''); area('front',(.3,-3.0,1.1),(0,0,.15),1.4,16,(1,.93,.85),'')
    s.render.resolution_x,s.render.resolution_y=W,H; s.render.film_transparent=True; s.render.engine='CYCLES'
    c=s.cycles; c.samples=SPP; c.use_denoising=False; c.max_bounces=5; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.sample_clamp_indirect=4
    vl=s.view_layers[0]; vl.cycles.denoising_store_passes=True; i=s.render.image_settings; i.media_type='MULTI_LAYER_IMAGE'; i.file_format='OPEN_EXR_MULTILAYER'; i.color_depth='32'; return s
def shot(s):
    import OpenEXR; p='/home/claude/set/spr.exr'; s.render.filepath=p; bpy.ops.render.render(write_still=True); f=OpenEXR.File(p); ch={}
    for q in f.parts:
        for k,v in q.channels.items(): ch[k]=v.pixels
    get=lambda n:next(v for k,v in ch.items() if n in k); rgba=None
    for k,v in ch.items():
        if 'Combined' in k: rgba=np.asarray(v)
    al=get('Denoising Albedo'); no=get('Denoising Normal'); rgb=denoise(np.ascontiguousarray(rgba[...,:3].astype(np.float32)),np.ascontiguousarray(np.asarray(al)[...,:3].astype(np.float32)),np.ascontiguousarray(np.asarray(no)[...,:3].astype(np.float32))); return rgb,rgba[...,3]
def tone(x,ex=1.5): x=np.clip(x*ex,0,None); a,b,c,d,e=2.51,.03,2.43,.59,.14; y=np.clip((x*(a*x+b))/(x*(c*x+d)+e),0,1); return np.where(y<=.0031308,y*12.92,1.055*np.power(np.maximum(y,1e-6),1/2.4)-.055)
if __name__=='__main__':
    for i in [int(a) for a in sys.argv[1:]] or range(12):
        t=time.time(); rgb,a=shot(setup(P[i])); np.savez_compressed(f'spr_{i}.npz',rgb=rgb.astype(np.float16),a=a.astype(np.float16)); y=tone(rgb/np.maximum(a,1e-3)[...,None]); im=np.dstack([y[...,::-1],np.clip(a,0,1)]); cv2.imwrite(f'spr_{i}.png',(im*255+.5).astype(np.uint8)); print('sprite',i,round(time.time()-t),'s',flush=True)
