"""Marley's moving patch: the same corner of the room, one frame per pose, in the four light layers."""
import sys; sys.path.insert(0,'/home/claude/set')
import shoot,cv2,time,numpy as np,json,os,math
from bl import *
import marley,room
OUT='/home/claude/v3/set/'
up=dict(eyes=.74,lift=.085,pitch=.20,yaw=.50)
P=[{},dict(breath=.5),dict(breath=1),dict(eyes=.6,lift=.012,pitch=.05,yaw=.06),dict(eyes=1,lift=.038,pitch=.12,yaw=.24),dict(eyes=1,lift=.066,pitch=.20,yaw=.42),up,dict(up,yaw=.74,roll=.26,ear=(.16,.05)),dict(up,yaw=.12,pitch=.30),dict(up,tail=.55,tup=-.4),dict(up,tail=-.35,tup=-.4,pitch=.30),dict(ear=(.3,0),eyes=.35)]
R=(.455,.055,.735,.375); COLS,ROWS=4,3; W0=1720
if __name__=='__main__':
    only=[int(a) for a in sys.argv[1:]] or range(len(P)); fr={}
    for i in only:
        t=time.time(); s=shoot.setup(P[i],W0,96,R)
        for o in list(bpy.data.objects):
            if o.name.startswith('tennis'): o.location=(-.06,-1.60,.045); o.scale=(1.35,)*3
        d=shoot.grab(s,'mar.exr'); np.savez(f'mar_{i}.npz',**d); fr[i]=d; print('frame',i,d['z'].shape,round(time.time()-t),'s',flush=True)
        cv2.imwrite(f'mar_{i}.jpg',shoot.look(d,(1,1,1,1),1.5))
