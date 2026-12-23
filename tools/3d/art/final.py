import sys; sys.path.insert(0,'/home/claude/set')
import shoot,cv2,time,numpy as np,json,math,os
from bl import *
import room
t=time.time()
# 1. what shiny things at the front of the room reflect
s=shoot.setup({},2816,72,None,dog=False)
json.dump(dict(bulbs=[[round(v,4) for v in b] for b in room.BULBS],flames=[[round(v,4) for v in b] for b in room.FLAMES],panes=[[round(v,4) for v in b] for b in room.PANES]),open('points.json','w'))
extra=[]
wl=mat('backw','#3a3026',.8)
extra.append(box('bk',(7.6,.1,3),(0,-7.05,1.5),wl,0))
warm=mat('sbw','#ffd7a0',.5,emit='#ffcf96',estr=5.5); cool=mat('sbc','#bcd4ff',.5,emit='#a8c8ff',estr=3.2); wb=mat('sbb','#ffb35c',.5,emit='#ffb35c',estr=60)
for n,sz,l,m in (('s1',(1.1,.04,1.5),(-1.9,-6.9,1.9),warm),('s2',(.9,.04,1.5),(2.1,-6.9,1.8),cool)):
    o=box(n,sz,l,m,0); o.lightgroup='room'; extra.append(o)
for i in range(60):
    o=ball('eb',.02,(-3.5+7*i/59,-6.85,2.55-.18*abs(math.sin(i*.42))),wb,8); o.lightgroup='tree'; extra.append(o)
cam=s.camera; cd=cam.data
ec=bpy.data.cameras.new('env'); eo=bpy.data.objects.new('env',ec); link(eo); eo.location=(.3,-3.0,1.75); eo.rotation_euler=(math.pi/2,0,0)
ec.type='PANO'
try: ec.panorama_type='EQUIRECTANGULAR'
except Exception: ec.cycles.panorama_type='EQUIRECTANGULAR'
s.camera=eo; s.render.resolution_x,s.render.resolution_y=1024,512
d=shoot.grab(s,'env.exr'); np.savez('env.npz',**d); cv2.imwrite('env.png',shoot.look(d,(1,1,1,1),1.5)); print('env',time.time()-t,flush=True)
# 2. the plate, without Marley (he is added as moving patches)
t=time.time()
for o in extra: bpy.data.objects.remove(o)
s.camera=cam; s.render.resolution_x,s.render.resolution_y=2816,1408; s.cycles.samples=112
d=shoot.grab(s,'plate.exr'); np.savez('plate.npz',**d); cv2.imwrite('plate.jpg',shoot.look(d,(1,1,1,1),1.5)); print('plate',time.time()-t,flush=True)
