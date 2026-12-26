# Wood and paper textures, made from noise
import numpy as np, cv2
r=np.random.default_rng(5)
def n(h,w,sy,sx,o=4):
    a=np.zeros((h,w),np.float32);k=1
    for i in range(o):
        g=r.random((max(2,int(h/sy*2**i))+2,max(2,int(w/sx*2**i))+2)).astype(np.float32)
        a+=k*(cv2.resize(g,(w,h),interpolation=cv2.INTER_CUBIC)-.5);k*=.5
    return a
W,H,P=1280,2048,4
col=np.zeros((H,W,3),np.float32);hgt=np.zeros((H,W),np.float32)
pw=W//P
for p in range(P):
    yy,xx=np.mgrid[0:H,0:pw].astype(np.float32)
    warp=n(H,pw,900,160,3)
    cx=pw*r.uniform(-.2,1.2)
    d=np.abs(xx-cx)/pw*15+warp*9+((yy-H*r.random())/H)**2*3
    ring=(d%1);ring=np.where(ring<.8,ring/.8,(1-ring)/.2)
    fib=n(H,pw,260,2.2,2);fine=n(H,pw,60,1.3,1)
    pore=np.clip((n(H,pw,70,1.6,1)-.27)*6,0,1)
    v=np.clip(.45+.28*(ring-.5)+.5*fib+.22*fine+.25*n(H,pw,700,200,2)-.55*pore+r.uniform(-.09,.09),0,1)[...,None]
    dark=np.array([.045,.018,.008]);mid=np.array([.20,.085,.034]);lit=np.array([.40,.20,.09])
    c=np.where(v<.5,dark+(mid-dark)*v*2,mid+(lit-mid)*(v-.5)*2)
    e=np.minimum(xx,pw-1-xx);gap=np.clip(e/4,0,1)
    col[:,p*pw:(p+1)*pw]=c*(.15+.85*gap[...,None]);hgt[:,p*pw:(p+1)*pw]=.55+.12*ring+.18*fib-.4*pore-.9*(1-np.clip(e/6,0,1))
srgb=np.where(col<.0031308,col*12.92,1.055*np.clip(col,1e-6,None)**(1/2.4)-.055)
cv2.imwrite('wood.png',(np.clip(srgb,0,1)[...,::-1]*255).astype(np.uint8))
cv2.imwrite('woodh.png',(np.clip(hgt,0,1)*65535).astype(np.uint16))
# paper: fine fibre with light from the top left
S=512
a=np.fft.rfft2(r.standard_normal((S,S)));fy=np.fft.fftfreq(S)[:,None];fx=np.fft.rfftfreq(S)[None];f=np.hypot(fy,fx)
def band(l,h):return np.fft.irfft2(a*np.exp(-(f*h)**2)*(1-np.exp(-(f*l)**2)),s=(S,S))
z=band(60,3);z/=z.std();z2=band(300,14);z2/=z2.std()
sh=(z-np.roll(z,(1,1),(0,1)));sh/=sh.std()
v=247+2.6*sh+1.6*z2
for _ in range(260):
    x,y=r.integers(0,S,2);t=r.uniform(0,6.3);q=r.integers(5,16);c=r.uniform(-7,3)
    for i in range(q):
        v[int(y+i*np.sin(t+i*.05))%S,int(x+i*np.cos(t+i*.05))%S]+=c
im=np.clip(np.stack([v*.925,v*.972,v*1.0],-1),0,255).astype(np.uint8)
cv2.imwrite('paper.webp',im,[cv2.IMWRITE_WEBP_QUALITY,82])
