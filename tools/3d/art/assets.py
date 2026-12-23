"""Turn the renders into the files the page loads: four light layers, a depth grid, reflections, lists of bulbs and panes."""
import numpy as np,cv2,json,sys,os
OUT='/home/claude/v3/set/'
src=sys.argv[1] if len(sys.argv)>1 else 'plate.npz'
d=np.load(src); pts=json.load(open('points.json')); M={}
def enc(x,m): return (np.sqrt(np.clip(x,0,m)/m)*255+.5).astype(np.uint8)[...,::-1]
for g in('fire','tree','moon','room'):
    x=d[g].astype(np.float32); m={'fire':5.0,'tree':9.0,'moon':2.2,'room':3.2}[g]; M[g]=m; cv2.imwrite(OUT+g+'.jpg',enc(x,m),[cv2.IMWRITE_JPEG_QUALITY,90,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444,cv2.IMWRITE_JPEG_PROGRESSIVE,1]); print(g,x.shape,float(np.percentile(x,99.95)),os.path.getsize(OUT+g+'.jpg')//1024,'KB')
z=d['z'].astype(np.float32); NX,NY=352,176; h,w=z.shape; dz=.0006
zz=cv2.erode(z,np.ones((3,3)))
ys=np.clip(np.round((1-np.arange(NY+1)/NY)*h-.5).astype(int),0,h-1); xs=np.clip(np.round(np.arange(NX+1)/NX*w-.5).astype(int),0,w-1); g=np.clip(zz[ys][:,xs],0,30); (g/dz).clip(0,65535).astype('<u2').tofile(OUT+'depth.bin')
e=np.load('env.npz'); env=e['fire']*1.0+e['tree']*1.0+e['moon']*1.0+e['room']*1.0; M['env']=12.0; cv2.imwrite(OUT+'env.jpg',enc(env.astype(np.float32),12.0),[cv2.IMWRITE_JPEG_QUALITY,90])
mp=OUT+'meta.json'; old=json.load(open(mp)) if os.path.exists(mp) else {}
meta=dict(M=M,fov=44,nx=NX,ny=NY,dz=dz,bulbs=pts['bulbs'],flames=pts['flames'],panes=pts['panes']); 
if 'marley' in old: meta['marley']=old['marley']
json.dump(meta,open(mp,'w'),separators=(',',':')); print(len(pts['bulbs']),'bulbs',len(pts['panes']),'panes')
