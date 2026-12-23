"""Pack Marley's frames into one sheet per light layer, matched to the room plate's own scale, with soft edges so the patch can't be seen."""
import numpy as np,cv2,json,sys
G=('fire','tree','moon','room'); R=[.455,.055,.735,.375]; COLS,ROWS=4,3; OUT='/home/claude/v3/set/'
import os
fr=[np.load(f'mar_{i}.npz') if os.path.exists(f'mar_{i}.npz') else None for i in range(12)]; ok=[f for f in fr if f is not None]
h,w=ok[0]['z'].shape; print(len(ok),'frames',h,w)
P=np.load('plate.npz'); ph,pw=P['fire'].shape[:2]
x0,x1=int(round(R[0]*pw)),int(round(R[2]*pw)); y0,y1=int(round((1-R[3])*ph)),int(round((1-R[1])*ph)); meta=json.load(open(OUT+'meta.json')); M=[]
W2,H2=480,274
for g in G:
    base=cv2.resize(P[g][y0:y1,x0:x1].astype(np.float32),(W2,H2),interpolation=cv2.INTER_AREA); sheet=np.zeros((ROWS*H2,COLS*W2,3),np.float32); last=None
    for i,f in enumerate(fr):
        if f is None: a=last
        else:
            a=cv2.resize(np.clip(f[g].astype(np.float32),0,None),(W2,H2),interpolation=cv2.INTER_AREA)
            # match the clip's brightness to the plate along the border, where nothing moves
            m=np.zeros((H2,W2),bool); m[:14]=m[-14:]=True; m[:,:14]=m[:,-14:]=True; k=np.clip((base[m].mean(0)+1e-4)/(a[m].mean(0)+1e-4),.7,1.4); a=a*k
            yy,xx=np.mgrid[0:H2,0:W2]; e=np.minimum.reduce([xx,yy,W2-1-xx,H2-1-yy])/26.; e=np.clip(e,0,1); e=(e*e*(3-2*e))[...,None]; a=a*e+base*(1-e)
        last=a; r,c=divmod(i,COLS); sheet[r*H2:(r+1)*H2,c*W2:(c+1)*W2]=a
    mx=float(np.percentile(sheet,99.97)); M.append(mx); q=(np.sqrt(np.clip(sheet/mx,0,1))*255+.5).astype(np.uint8); cv2.imwrite(OUT+f'marley-{g}.jpg',q[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,86])
meta['marley']={'rect':R,'cols':COLS,'rows':ROWS,'M':M,'clips':{'sleep':{'f':[0,1,2,1],'fps':1.1,'loop':1},'wake':{'f':[0,3,4,5,6,6,6,7,7,6,6,8,8,6,5,4,3,0],'fps':4,'then':'sleep'},'wag':{'f':[3,4,5,6,9,10,9,10,9,10,9,10,9,10,6,5,4,3,0],'fps':7,'then':'sleep'}}}
json.dump(meta,open(OUT+'meta.json','w'),separators=(',',':')); print('M',M)
sh=sum(cv2.resize(np.clip(fr[i][g].astype(np.float32),0,None),(482,275)) for g in G for i in [0]) if fr[0] is not None else None
