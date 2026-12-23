import numpy as np,cv2,math,random
rng=np.random.default_rng(2)
def tn(w,h,fx,fy):
    g=rng.random((fy,fx)).astype(np.float32); g=np.concatenate([g,g[:, :1]],1); g=np.concatenate([g,g[:1]],0)
    X=np.linspace(0,fx,w,endpoint=False);Y=np.linspace(0,fy,h,endpoint=False);xi=X.astype(int);yi=Y.astype(int);xf=X-xi;yf=(Y-yi)[:,None];s=lambda t:t*t*(3-2*t);xf=s(xf);yf=s(yf)
    return (g[yi][:,xi]*(1-xf)+g[yi][:,xi+1]*xf)*(1-yf)+(g[yi+1][:,xi]*(1-xf)+g[yi+1][:,xi+1]*xf)*yf
W,H=1024,256
warp=tn(W,H,4,3)*10+tn(W,H,9,6)*3
y=np.arange(H)[:,None]/H*26+warp
gr=.5+.5*np.sin(y*2*np.pi*.55); fine=tn(W,H,14,128)*.5+tn(W,H,30,200)*.5; big=tn(W,H,3,5)
v=np.clip(.30+.38*gr*.6+.42*fine*.6+.25*big-.1,0,1)
a=np.array([0x4a,0x29,0x12],np.float32);b=np.array([0xc4,0x8e,0x55],np.float32);im=a+(b-a)*v[...,None]
pores=(tn(W,H,60,220)>.86)[...,None]; im=np.where(pores,im*.62,im)
cv2.imwrite('/home/claude/v3/set/wood.jpg',im[...,::-1].clip(0,255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,88])
N=1024;ac=np.zeros((N,N),np.float32);random.seed(4)
def arm(L,x,y,a,l,d):
    if l<5: return
    n=max(2,int(l/7)); px,py=x,y
    for k in range(n):
        a2=a+random.uniform(-.05,.05); qx,qy=px+math.cos(a2)*l/n,py+math.sin(a2)*l/n; w=(1-k/n)*(1.0 if d==0 else .7)
        L.append((px,py,qx,qy,w,d)); px,py=qx,qy
        if d<2 and k>0:
            for s in(-1,1): arm(L,px,py,a2+s*1.02,l*(.42 if d==0 else .34)*(1-k/n)*random.uniform(.7,1.1),d+1)
S=[]
for i in range(74):
    x,y=random.random()*N,random.random()*N; k=random.choice((3,4,6)); a0=random.random()*6.28; l=random.uniform(70,190)
    for j in range(k): arm(S,x,y,a0+j*6.283/k,l*random.uniform(.7,1.1),0)
for x0,y0,x1,y1,w,d in S:
    for dx in(-N,0,N):
        for dy in(-N,0,N):
            p,q=(x0+dx,y0+dy),(x1+dx,y1+dy)
            if max(p[0],q[0])<-8 or min(p[0],q[0])>N+8 or max(p[1],q[1])<-8 or min(p[1],q[1])>N+8: continue
            cv2.line(ac,(int(p[0]*8),int(p[1]*8)),(int(q[0]*8),int(q[1]*8)),float(.45+.5*w),2 if d==0 else 1,cv2.LINE_8,3)
wr=lambda im,s:cv2.GaussianBlur(np.tile(im,(3,3)),(0,0),s)[N:2*N,N:2*N]
g=wr(ac,.8)*.72+wr(ac,3)*.8+wr(ac,14)*.75+.14*tn(N,N,40,40)+.10*tn(N,N,120,120)
g=np.clip(g/np.percentile(g,99.3),0,1)
cv2.imwrite('/home/claude/v3/set/frost.jpg',(g*255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,84])
cv2.imwrite('/home/claude/set/tx.png',np.hstack([cv2.resize((g*255).astype(np.uint8),(512,512)),cv2.resize(cv2.cvtColor(cv2.imread('/home/claude/v3/set/wood.jpg'),cv2.COLOR_BGR2GRAY),(512,128)).repeat(4,0)]))
