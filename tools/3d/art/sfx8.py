"""Sounds for the big reveal (24 Dec): paper ripping, something moving in the box, a breath in, and the bang when it opens."""
import numpy as np, sys
sys.argv=['x']; src=open('/home/claude/snd/sfx.py').read(); src=src.split("\nmain()")[0] if "\nmain()" in src else src.split("if __name__")[0]
ns={}; exec(compile(src,'sfx','exec'),ns); globals().update({k:v for k,v in ns.items() if not k.startswith('__')}); R=np.random.default_rng(12)
def rip(d,f0,f1,rough):
    """paper tearing: hundreds of tiny snaps, closer and higher as it speeds up, over a hiss"""
    n=int(d*SR); b=np.zeros(n+int(.1*SR)); t=0
    while t<d-.01:
        u=t/d; g=np.sin(np.pi*min(1,u*1.05+.05))**.6; f=f0+(f1-f0)*u; m=int(R.uniform(.0012,.006)*SR); s=R.standard_normal(m)*np.exp(-np.arange(m)/(m*.28)); put(b,bp(np.pad(s,(0,300)),max(300,f*.5),min(15000,f*2.2)),t,R.uniform(.25,1)*g); t+=R.exponential(1/(rough*(.7+1.1*u)))
    h=sweepnoise(d,lambda u:f0+(f1-f0)*u,lambda u:.75+0*u,lambda u:np.sin(np.pi*np.clip(u*1.05,0,1))**.8); fl=.55+.45*np.abs(lp(R.standard_normal(n),42))/.02; b[:n]+=h[:n]*.55*np.clip(fl,0,2); return b
def main():
    save('rip1',room(rip(.52,2300,5200,420),.07,.4,8000)); save('rip2',room(rip(.40,3000,6600,520),.07,.4,8000)); save('rip3',room(rip(.70,1900,4600,360),.07,.4,8000))
    # inside: two knocks on cardboard and a muffled woof
    n=int(1.25*SR); b=np.zeros(n); kn=lambda f:lp(sweep(.16,f*1.6,f,.04)+bp(click(9),200,900,2 ) if False else np.pad(sweep(.16,f*1.6,f,.045),(0,0)),900)
    for a,g,f in ((0,1,120),(.13,.8,104),(.74,.6,112)): put(b,kn(f),a,g); put(b,lp(bp(R.standard_normal(int(.05*SR)),180,1100)*np.linspace(1,0,int(.05*SR))**2,1000),a,.5*g)
    import soundfile as sf; w,sr=sf.read('/home/claude/snd/woof.wav'); w=w.mean(1) if w.ndim>1 else w; w=lp(lp(w,620),760); put(b,w/np.abs(w).max(),.36,.95); save('inside',room(b,.10,.5,2200))
    # hush: everything's sucked in
    d=.55; u=T(d)/d; x=sweepnoise(d,lambda u:500+5200*u**2,lambda u:.9+0*u,lambda u:u**2.6)*1.0; x[:len(u)]+=np.sin(2*np.pi*np.cumsum(180+900*u**2)/SR)*u**3*.35; x[-int(.012*SR):]*=np.linspace(1,0,int(.012*SR)); save('hush',room(x,.05,.3),trim=False)
    # burst: a deep boom, cardboard flying, a shower of bells, and a big bright chord
    d=3.4; n=int(d*SR); b=np.zeros(n); put(b,sweep(1.4,150,38,.42,16),0,1.25); put(b,timp(55,1.6),0,.9); put(b,bp(R.standard_normal(int(.35*SR)),160,5200)*np.exp(-T(.35)/.07),0,1.0); put(b,cym(2.8),0,.75)
    for i,f in enumerate((1,1.26,1.5,2,2.52,3,4)): put(b,bell(523.25*f,2.2),.02+i*.045,.24)
    for _ in range(70): put(b,modes(.5,R.uniform(2200,8200),[(1,1,R.uniform(.06,.22)),(2.76,.3,.05)]),R.uniform(.05,2.3)**1.0,R.uniform(.02,.09))
    for m in (60,64,67,72,76): put(b,brass(N(m),1.15,.9,.02),.05,.20)
    put(b,jingle(1.6,15),.1,.55); save('burst',room(b,.22,1.5,7000),br='128k')
main()
