"""More of the TV's sounds: Marley, the fire, people arriving, the ball, Santa going past, the party. Made from nothing, like the rest."""
import sys; sys.path.insert(0,'/home/claude/snd')
from sfx import *
from scipy.signal import lfilter
R=np.random.default_rng(77)
def ring(f,d,dc=1.0):
    t=T(d); return modes(d,f,[(r,a,q*dc) for r,a,q in TUB])*np.clip((d-t)/(d*.45),0,1)**1.5
def formant(x,fs,bw):
    """a throat: resonances in parallel"""
    y=np.zeros_like(x)
    for (f,g),b in zip(fs,bw):
        r=np.exp(-np.pi*b/SR); a=[1,-2*r*np.cos(2*np.pi*f/SR),r*r]; y+=g*lfilter([1-r],a,x)
    return y
def voice(f,jit=.012,sub=0,noise=.1,tilt=1.0):
    """buzz at a changing pitch, slightly rough"""
    n=len(f); w=lp(R.standard_normal(n),60)*1; w/=np.abs(w).max()+1e-9; ph=2*np.pi*np.cumsum(f*(1+jit*w))/SR; y=np.zeros(n)
    for h in range(1,34):
        k=np.where(f*h<14000,1,0); y+=k*np.sin(ph*h+h*h*.13)/h**tilt
        if sub: y+=k*sub*np.sin(ph*(h-.5)+h)/h**tilt
    return y+noise*R.standard_normal(n)*np.abs(y).max()
def env(n,a,d,p=1.0): t=np.arange(n)/SR; return np.clip(t/a,0,1)**.7*np.exp(-np.clip(t-a,0,None)/d)**p
def bark(f0,d=.20,rough=.35,open_=1.0):
    n=int(d*SR); u=np.linspace(0,1,n); f=f0*(.78+.42*np.sin(np.pi*np.clip(u*1.35+.10,0,1))**1.2-.16*u); y=voice(f,.03,rough,.16,.75); y=formant(y,[(820*open_,1.0),(1450*open_,.8),(2700,.42),(3900,.2)],[190,230,380,500]); e=env(n,.010,d*.30); br=bp(R.standard_normal(n),900,5200)*e*.05; b=pad(y/np.abs(y).max()*e+br,int((d+.12)*SR)); put(b,sweep(.09,210,110,.03),0,.35); return b
def main2():
    # Marley
    b=np.zeros(int(.6*SR)); put(b,bark(470,.21,.40),0,1); save('bark',room(b,.11,.35))
    b=np.zeros(int(.6*SR)); put(b,bark(590,.16,.30,1.12),0,1); save('bark2',room(b,.11,.35))
    b=np.zeros(int(.7*SR)); put(b,bark(350,.26,.55,.90),0,1); save('woof',room(b,.11,.35))
    n=int(.85*SR); u=np.linspace(0,1,n); f=880*(1+.20*np.sin(np.pi*u)**1.5-.12*u)*(1+.012*np.sin(2*np.pi*7*u*.85)); y=voice(f,.006,0,.03,1.5); y=formant(y,[(1000,1),(2300,.35)],[260,400])*np.sin(np.pi*u)**.8*(1-.3*np.sin(2*np.pi*3*u)**2); b=pad(y/np.abs(y).max(),int(1.0*SR)); save('whine',room(b,.22,.6),peak=.7)
    b=np.zeros(int(2.1*SR)); at=.0
    for k in range(8): x=bp(R.standard_normal(int(.13*SR)),900 if k%2 else 1500,3600 if k%2 else 5200); x*=np.sin(np.pi*np.linspace(0,1,len(x)))**1.3; put(b,x,at,.9 if k%2 else .55); at+=.125
    save('pant',room(b,.08,.3),peak=.5)
    b=np.zeros(int(.7*SR))
    for at,g in ((0,.8),(.13,1),(.30,.7),(.40,.9)): x=bp(R.standard_normal(int(.075*SR)),1600,7000)*np.sin(np.pi*np.linspace(0,1,int(.075*SR)))**2; put(b,x,at,g)
    save('sniff',room(b,.08,.3),peak=.6)
    n=int(1.15*SR); u=np.linspace(0,1,n); fl=np.clip(np.sin(2*np.pi*12.5*u*1.15),0,1)**3*np.sin(np.pi*u)**.6; y=lp(R.standard_normal(n),1500)*fl*1.4+bp(R.standard_normal(n),700,3000)*fl*.4; b=pad(y/np.abs(y).max(),int(1.5*SR)); put(b,jingle(1.05,12,1.1)[:n]*np.sin(np.pi*u)**.6,0,.9); save('shake',room(b,.14,.5))
    for nm,f,g in (('paw',150,1),('paw2',175,1)):
        b=np.zeros(int(.2*SR)); put(b,sweep(.06,f*1.5,f*.7,.012),0,.7); put(b,bp(click(5),1800,6500),.002,.42); save(nm,room(b,.12,.25),peak=.45)
    n=int(1.5*SR); u=np.linspace(0,1,n); y=bp(R.standard_normal(n),160,900)*np.sin(np.pi*u)**2*(.45+.55*np.clip(np.sin(2*np.pi*33*u*1.5),0,1)); b=pad(y/np.abs(y).max(),int(3.0*SR)); m=int(1.1*SR); v=np.linspace(0,1,m); put(b,lp(R.standard_normal(m),700)*np.sin(np.pi*v)**2*1.2,1.65,.55); save('snore',room(b,.10,.4),peak=.5)
    b=np.zeros(int(.4*SR)); y=sweepnoise(.24,lambda u:420*2**(1.6*u),lambda u:.6+0*u,lambda u:np.sin(np.pi*u)**1.4); put(b,y,0,1); save('leap',room(b,.12,.3),peak=.6)
    b=np.zeros(int(.5*SR)); put(b,sweep(.2,150,58,.05),0,1.2); put(b,lp(R.standard_normal(int(.08*SR)),900)*np.exp(-T(.08)/.018),0,.8); save('land',room(b,.14,.35),peak=.75)
    b=np.zeros(int(.4*SR)); put(b,lp(click(9),2600),0,1); put(b,sweep(.09,420,190,.02),.01,.8); put(b,lp(click(7),2000),.09,.6); save('chomp',room(b,.12,.3),peak=.7)
    # the ball
    b=pad(modes(.25,310,[(1,1,.028),(1.9,.55,.018),(3.4,.25,.010)]),int(.35*SR)); put(b,lp(click(7),3200),0,.9); put(b,sweep(.08,190,110,.02),0,.6); save('bounce',room(b,.14,.35),peak=.8)
    # people
    b=np.zeros(int(3.0*SR)); put(b,ring(N(76),2.4,.7),0,.8); put(b,ring(N(72),2.4,.7),.52,.9); put(b,jingle(.5,11,.7),.55,.7); save('doorbell',room(b,.26,1.2)); b=np.zeros(int(2.8*SR)); put(b,ring(N(88),2.0,.8),0,.6); put(b,ring(N(84),2.3,.8),.30,.7); save('chime',room(b,.24,1.2))
    for nm,f in (('step',118),('step2',104)):
        b=np.zeros(int(.3*SR)); put(b,sweep(.11,f*1.5,f*.62,.026),0,1); put(b,lp(R.standard_normal(int(.05*SR)),1300)*np.exp(-T(.05)/.010),0,.55); save(nm,room(b,.14,.3),peak=.5)
    # a crowd: boo and aww, eight throats each
    def crowd(fs,bw,d,f0s,shape,h=0):
        n=int(d*SR); out=np.zeros(int((d+.35)*SR)); 
        for f0 in f0s:
            u=np.linspace(0,1,n); f=f0*shape(u)*(1+.010*np.sin(2*np.pi*R.uniform(4.5,6.2)*u*d+R.uniform(0,6))); y=formant(voice(f,.012,0,.05,1.15),[(a*R.uniform(.95,1.06),g) for a,g in fs],bw); e=np.clip(u/R.uniform(.05,.12),0,1)*np.clip((1-u)/R.uniform(.18,.4),0,1); put(out,y/np.abs(y).max()*e,R.uniform(0,.16),R.uniform(.5,1))
        return out
    save('boo',room(crowd([(320,1),(820,.4),(2300,.06)],[70,100,180],1.25,(98,112,131,147,175,208,233,262),lambda u:1.06-.10*u),.30,1.0),peak=.8)
    save('aww',room(crowd([(620,1),(980,.75),(2500,.12)],[90,110,200],1.35,(110,131,147,175,220,247,294,330),lambda u:1.0+.14*np.sin(np.pi*u**.6)-.20*u),.30,1.0),peak=.8)
    save('ooh',room(crowd([(360,1),(780,.5),(2350,.08)],[70,100,180],1.1,(117,139,156,185,233,262,311,349),lambda u:.94+.18*u),.30,1.0),peak=.8)
    # Santa going past: bells coming and going, and a far-off ho ho ho
    d=5.4; n=int(d*SR); b=jingle(d,9.5,1)[:n]; u=np.linspace(0,1,n); g=np.exp(-((u-.52)/.24)**2)+.04; mono=b*g; ho=np.zeros(n)
    for i,at in enumerate((1.75,2.22,2.69)):
        m=int(.40*SR); v=np.linspace(0,1,m); f=(150-9*i)*(1.10-.30*v); y=voice(f,.012,.12,.05,1.0); y=formant(y,[(470,1),(830,.75),(2450,.12)],[80,100,200])*np.clip(v/.10,0,1)*np.clip((1-v)/.45,0,1); y=y/np.abs(y).max(); hh=bp(R.standard_normal(m),500,2600)*np.exp(-v*14)*.5; put(ho,y+hh,at,.55)
    ho=lp(ho,1900); L_=mono*np.cos(u*np.pi/2)**.8+ho*.75; R_=mono*np.sin(u*np.pi/2)**.8+ho*.75; ro=room(mono*.6+ho,.5,1.6,4200); x=np.stack([pad(L_,ro.shape[1]),pad(R_,ro.shape[1])])*.8+ro*.5; save('sleigh',x)
    # photo
    b=np.zeros(int(.9*SR)); put(b,bp(click(6),1200,8000),0,1); put(b,modes(.06,2600,[(1,1,.006),(1.7,.6,.004)]),.004,.5); put(b,bp(click(8),900,6000),.075,.9); t=T(.6); put(b,np.sin(2*np.pi*np.cumsum(2400+3800*(t/.6)**.5)/SR)*np.exp(-t/.22)*np.clip(t/.05,0,1),.10,.10); save('camera',room(b,.16,.4))
    # up to no good
    b=np.zeros(int(2.4*SR)); at=0
    for s in (57,60,63,62,57,60,63,68): put(b,modes(.4,N(s),[(1,1,.10),(2,.5,.06),(3,.3,.035),(4,.15,.02)]),at,.9); put(b,lp(click(3),3000),at,.35); at+=.21
    save('sneak',room(b,.18,.6),peak=.8)
    # the fire: made in a circle so the end meets the start
    d=11.0; n=int(d*SR); f,t2=np.fft.rfftfreq(n,1/SR),np.arange(n)/SR; out=[]
    ev=[(R.uniform(0,d),R.uniform(1100,6500),R.exponential(.16)+.02,R.uniform(.0008,.004),R.uniform(-1,1)) for _ in range(150)]+[(R.uniform(0,d),R.uniform(500,1500),R.uniform(.5,1.1),R.uniform(.006,.016),R.uniform(-.6,.6)) for _ in range(9)]
    for _ in range(14):
        c=R.uniform(0,d)
        ev+=[((c+R.exponential(.07)),R.uniform(1500,7000),R.exponential(.2)+.05,R.uniform(.0008,.003),R.uniform(-1,1)) for _ in range(R.integers(4,11))]
    for ch in (0,1):
        sp=np.fft.rfft(R.standard_normal(n)); shape=1/np.maximum(f,45)**.95*(f>38)*np.exp(-f/1700); y=np.fft.irfft(sp*shape,n); y/=y.std(); fl=1+.45*sum(np.sin(2*np.pi*k*t2/d+R.uniform(0,6.28))/k**.5 for k in (5,9,14,23,37,58))/3; hs=np.fft.irfft(np.fft.rfft(R.standard_normal(n))*np.exp(-((f-3800)/2600)**2)*(f>900),n); hs/=hs.std(); y=y*fl*.050+hs*.0055*np.clip(fl,0,3)
        for at,fc,g,dc,pn in ev:
            m=int(max(.02,dc*9)*SR); x=bp(R.standard_normal(m),fc*.6,fc*1.7)*np.exp(-np.arange(m)/SR/dc); x/=np.abs(x).max(); gg=g*.34*np.sqrt((1+pn*(1 if ch else -1))/2+.12); idx=(int(at*SR)+np.arange(m))%n; y[idx]+=x*gg
        out.append(y)
    save('fire',np.stack(out),peak=.8,trim=False,br='80k')
    # Jingle Bells (1857), for the winners to dance to
    q=.255; E,G_,C,D,F=76,79,72,74,77; mel=[(E,1),(E,1),(E,2),(E,1),(E,1),(E,2),(E,1),(G_,1),(C,1.5),(D,.5),(E,4),(F,1),(F,1),(F,1.5),(F,.5),(F,1),(E,1),(E,1),(E,.5),(E,.5),(E,1),(D,1),(D,1),(E,1),(D,2),(G_,2),(E,1),(E,1),(E,2),(E,1),(E,1),(E,2),(E,1),(G_,1),(C,1.5),(D,.5),(E,4),(F,1),(F,1),(F,1.5),(F,.5),(F,1),(E,1),(E,1),(E,.5),(E,.5),(G_,1),(G_,1),(F,1),(D,1),(C,4)]; tot=sum(x[1] for x in mel); b=np.zeros(int((tot*q+1.4)*SR)); at=0
    for s,dd in mel: put(b,brass(N(s),dd*q*.88,1,.02),at,.50); put(b,bell(N(s+12),1.0),at,.30); put(b,brass(N(s-(4 if s in(E,G_) else 3)),dd*q*.88,1,.02),at,.22); at+=dd*q
    bars=[(48,(60,64,67))]*4+[(53,(60,65,69)),(48,(60,64,67)),(50,(60,62,66)),(43,(59,62,67))]+[(48,(60,64,67))]*4+[(53,(60,65,69)),(48,(60,64,67)),(43,(59,62,65)),(48,(60,64,67))]
    for i,(ba,ch) in enumerate(bars):
        for k in range(4):
            a=(i*4+k)*q
            if k%2==0: put(b,brass(N(ba if k==0 else ba-5),q*.8,1,.015),a,.46); put(b,sweep(.2,120,50,.06),a,.7)
            else:
                for s in ch: put(b,brass(N(s),q*.42,.5,.012),a,.34)
                put(b,bp(R.standard_normal(int(.09*SR)),1500,8000)*np.exp(-T(.09)/.022),a,.42)
    put(b,jingle(tot*q,2/q,.8),0,.9); save('party',room(b,.20,1.0),br='112k')
if __name__=='__main__': main2()
