"""One sheet of the dog's 12 poses, cropped to what's used, for ui/dog.webp"""
import cv2,numpy as np
from PIL import Image
fr=[cv2.imread(f'/home/claude/set/spr_{i}.png',cv2.IMREAD_UNCHANGED) for i in range(12)]
A=np.max([f[...,3] for f in fr],0); ys,xs=np.where(A>10); print('used',xs.min(),xs.max(),ys.min(),ys.max(),fr[0].shape)
x0,y0,w,h=70,60,505,258
x0=max(0,min(xs.min()-4,x0)); y0=max(0,min(ys.min()-3,y0)); w=max(w,xs.max()+5-x0); h=max(h,ys.max()+4-y0); print('crop',x0,y0,w,h,'aspect',round(w/h,4))
S=np.zeros((3*h,4*w,4),np.uint8)
for i,f in enumerate(fr):
    r,c=divmod(i,4); t=np.zeros((h,w,4),np.uint8); q=f[y0:y0+h,x0:x0+w]; t[:q.shape[0],:q.shape[1]]=q; S[r*h:(r+1)*h,c*w:(c+1)*w]=t
im=Image.fromarray(cv2.cvtColor(S,cv2.COLOR_BGRA2RGBA)); im.save('/home/claude/v3/ui/dog.webp',quality=84,alpha_quality=90,method=5); print(im.size)
bg=Image.new('RGBA',im.size,(16,32,48,255)); bg.alpha_composite(im); bg.convert('RGB').resize((im.width*3//4,im.height*3//4)).save('/tmp/dog.jpg',quality=88)
