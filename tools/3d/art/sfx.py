"""All of the TV's sound effects, made from nothing: ringing modes, shaped noise and a small room's echo."""
import numpy as np, subprocess, os, sys
from scipy.signal import fftconvolve, stft, istft, butter, sosfilt
SR=44100; R=np.random.default_rng(12); OUT='/home/claude/v3/sfx/'
T=lambda d:np.arange(int(d*SR))/SR
def pad(x,n): return np.pad(x,(0,max(0,n-len(x))))[:n]
def put(buf,x,at,g=1.0):
    i=int(at*SR); e=min(len(buf),i+len(x)); 
    if e>i: buf[i:e]+=x[:e-i]*g
def modes(d,f,partials):
    t=T(d); return sum(a*np.sin(2*np.pi*f*r*t+R.uniform(0,.4))*np.exp(-t/dc) for r,a,dc in partials)
def click(ms=2,g=1): n=int(ms*SR/1000); return R.standard_normal(n)*np.linspace(1,0,n)**2*g
def bp(x,lo,hi,o=2):
    return sosfilt(butter(o,[lo,min(hi,SR*.49)],'band',fs=SR,output='sos'),x)
def lp(x,f,o=2): return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x)
def hp(x,f,o=2): return sosfilt(butter(o,f,'high',fs=SR,output='sos'),x)
def sweepnoise(d,centre,width,amp):
    """noise whose centre frequency, width (octaves) and loudness follow the given curves (functions of 0..1)"""
    x=R.standard_normal(int(d*SR)); f,t,Z=stft(x,SR,nperseg=1024,noverlap=768); u=np.clip(t/d,0,1); c=centre(u)[None]; w=width(u)[None]; ff=np.maximum(f,20)[:,None]
    Z*=np.exp(-.5*(np.log2(ff/c)/w)**2)*amp(u)[None]; _,y=istft(Z,SR,nperseg=1024,noverlap=768); return pad(y,int(d*SR))
def sweep(d,f0,f1,dc,k=30): t=T(d); f=f1+(f0-f1)*np.exp(-t*k); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/dc)
def room(x,wet=.18,d=1.0,bright=5200,pre=.012):
    """a warm sitting room: stereo echo made of decaying noise"""
    n=int(d*SR); t=np.arange(n)/SR; out=[]
    for ch in (0,1):
        h=lp(R.standard_normal(n)*np.exp(-t/(d*.17)),bright)*.5; h[:int(pre*SR)]=0
        for _ in range(7): h[int(R.uniform(.008,.05)*SR)]+=R.uniform(-.8,.8)
        h/=np.sqrt((h**2).sum()); y=np.concatenate([x,np.zeros(n)]); out.append(y+wet*fftconvolve(x,h)[:len(y)] if len(x)+n-1>=len(y) else y+wet*pad(fftconvolve(x,h),len(y)))
    return np.stack(out)
def stereo(a,b): n=max(len(a),len(b)); return np.stack([pad(a,n),pad(b,n)])
def save(name,x,peak=.89,br='96k',fade=.03,trim=True):
    x=np.atleast_2d(x); x=x-x.mean(1,keepdims=True)
    if trim:
        e=np.abs(x).max(0); k=np.where(e>e.max()*.0018)[0]; x=x[:,:min(x.shape[1],k[-1]+400)]
    x=np.tanh(x/np.abs(x).max()*1.15); x=x/np.abs(x).max()*peak; n=int(fade*SR)
    if trim: x[:,-n:]*=np.linspace(1,0,n)
    p='/home/claude/snd/'+name+'.wav'; y=(np.clip(x,-1,1)*32767).astype('<i2').T.tobytes()
    import wave; w=wave.open(p,'wb'); w.setnchannels(x.shape[0]); w.setsampwidth(2); w.setframerate(SR); w.writeframes(y); w.close()
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',p,'-codec:a','libmp3lame','-b:a',br,OUT+name+'.mp3'],check=True); rms=20*np.log10(np.sqrt((x**2).mean())+1e-9); print(f'{name:9s} {x.shape[1]/SR:5.2f}s rms {rms:6.1f} dB {os.path.getsize(OUT+name+".mp3")//1024} KB')
BELL=[(1,1,.55),(2.0,.42,.34),(3.01,.28,.22),(4.2,.14,.12),(6.3,.07,.06)]; GLASS=[(1,1,.34),(2.76,.5,.16),(5.4,.24,.07),(8.9,.10,.03)]; TUB=[(.5,.35,1.1),(1,1,1.0),(1.19,.25,.7),(2.0,.6,.6),(2.74,.3,.35),(3.76,.18,.2)]
def bell(f,d=1.4,p=BELL,g=1): return modes(d,f,p)*g
def jingle(d,rate=11,g=1):
    """sleigh bells: bunches of tiny high rings"""
    b=np.zeros(int((d+.5)*SR)); 
    for k in range(int(d*rate)):
        for _ in range(9): put(b,modes(.22,R.uniform(4200,9500),[(1,1,R.uniform(.03,.10)),(1.43,.5,.03)]),k/rate+R.uniform(0,.018),R.uniform(.05,.16)*(1 if k%2==0 else .62)*g)
    return b
def brass(f,d,g=1,att=.035):
    t=T(d); v=1+.0035*np.sin(2*np.pi*5.4*t)*np.clip((t-.18)*4,0,1); y=0; e=np.clip(t/att,0,1)*np.where(t>d-.09,np.clip((d-t)/.09,0,1),1); br=.35+.65*np.clip(t/.09,0,1)*np.exp(-t*.5)
    for det in (-.0025,0,.0028):
        ph=2*np.pi*np.cumsum(f*(1+det)*v)/SR
        for h in range(1,17):
            if f*h>11000: break
            y=y+np.sin(ph*h+h*.3)*np.exp(-(h-1)*(.20+.55*(1-br)))/3
    return y*e*g*.5
def timp(f,d=1.2,g=1): return (modes(d,f,[(1,1,.42),(1.5,.5,.26),(1.99,.35,.2),(2.44,.2,.13)])+pad(lp(click(14),900)*.7,int(d*SR)))*g
def cym(d=1.6,g=1): t=T(d); return hp(R.standard_normal(len(t)),5200)*np.exp(-t/(d*.28))*g*.35
N=lambda s:440*2**((s-69)/12)
def main():
    J={}
    save('whoosh',(lambda y:stereo(y*np.linspace(1,.55,len(y)),y*np.linspace(.55,1,len(y))))(sweepnoise(.46,lambda u:380*2**(2.7*np.sin(np.pi*u**.8)),lambda u:.55+0*u,lambda u:np.sin(np.pi*u)**1.6)))
    b=np.zeros(int(.6*SR)); put(b,sweep(.3,240,62,.06),0,1.1); put(b,lp(R.standard_normal(int(.12*SR)),1500)*np.exp(-T(.12)/.022),0,.9)
    for _ in range(16): put(b,sweep(.07,R.uniform(700,2100),R.uniform(240,560),.014,60),R.uniform(.01,.24),R.uniform(.05,.22))
    save('splat',room(b,.14,.5))
    b=pad(modes(.4,186,[(1,1,.07),(2.2,.75,.05),(3.5,.4,.035),(5.3,.28,.022),(8.1,.14,.012)]),int(.45*SR)); put(b,lp(click(6),4200),0,.9); save('thunk',room(b,.16,.5))
    b=pad(bell(1046.5,.9,[(1,1,.32),(3.0,.32,.12),(6.2,.12,.05),(2.0,.12,.2)]),int(1.0*SR)); put(b,hp(click(1.4),2500),0,.35); save('bulb',room(b,.22,.8))
    b=np.zeros(int(1.7*SR)); put(b,modes(.5,142,[(1,1,.10),(2.7,.6,.08),(4.1,.5,.06),(6.8,.3,.05)]),0,1.1); put(b,lp(click(10),5000),0,.9)
    for i,s in enumerate((84,88,91,96)): put(b,bell(N(s),1.3),.05+i*.052,.42)
    put(b,jingle(.3,12,.8),.05,.7); save('dock',room(b,.26,1.1))
    y=sweepnoise(.42,lambda u:900*2**(1.9*u),lambda u:.7+0*u,lambda u:np.sin(np.pi*u)**.8); t=T(.42); y*=.45+.55*(np.sin(2*np.pi*np.cumsum(38+70*t/.42)/SR)>0); save('peel',room(y,.10,.35))
    y=sweepnoise(.5,lambda u:520*2**(1.8*np.sin(np.pi*u**.7)),lambda u:.6+0*u,lambda u:np.sin(np.pi*u)**1.3); t=T(.5); y*=.7+.3*np.sin(2*np.pi*31*t); save('deal',stereo(y*np.linspace(.4,1,len(y)),y*np.linspace(1,.7,len(y))))
    b=np.zeros(int(.4*SR)); put(b,bp(R.standard_normal(int(.09*SR)),500,5200)*np.exp(-T(.09)/.012),0,1); put(b,sweep(.18,170,82,.05),0,.9); save('slap',room(b,.16,.45))
    y=sweepnoise(.4,lambda u:700*2**(1.4*np.sin(np.pi*u)),lambda u:.65+0*u,lambda u:np.sin(np.pi*u)**1.2); t=T(.4); y*=.55+.45*np.sin(2*np.pi*(24+30*t)*t); b=pad(y,int(.55*SR)); put(b,bp(R.standard_normal(int(.05*SR)),900,6000)*np.exp(-T(.05)/.008),.36,.5); save('flip',room(b,.10,.35))
    b=np.zeros(int(2.4*SR)); w=sweepnoise(1.9,lambda u:1500*2**(-1.2*u+.25*np.sin(9*u)),lambda u:.28+0*u,lambda u:np.sin(np.pi*np.clip(u*1.05,0,1))**.8); put(b,w,0,.55)
    for _ in range(80): u=R.beta(1.6,2.6); put(b,modes(.3,R.uniform(2300,8200),[(1,1,R.uniform(.012,.07)),(1.51,.6,.02)]),u*1.6,R.uniform(.04,.22))
    for i in range(7): put(b,bp(R.standard_normal(int(.03*SR)),1800,9000)*np.exp(-T(.03)/.004),R.uniform(.02,.9),R.uniform(.3,.7))
    for i,s in enumerate((98,95,91,88,83,79)): put(b,bell(N(s),1.0,GLASS),.03+i*.085,.20)
    save('freeze',room(b,.34,1.4,8000))
    b=np.zeros(int(.5*SR)); put(b,bp(R.standard_normal(int(.05*SR)),1500,9500)*np.exp(-T(.05)/.006),0,.9); [put(b,modes(.3,f,[(1,1,d)]),.004*i,.5) for i,(f,d) in enumerate(((2140,.05),(3420,.07),(5230,.04),(7010,.03)))]; save('ice',room(b,.24,.6,8000))
    b=np.zeros(int(1.9*SR)); put(b,jingle(.55,11,1),0,1); [put(b,bell(N(s),1.4),.06+i*.13,.55) for i,s in enumerate((79,84,88))]; save('join',room(b,.24,1.0))
    b=np.zeros(int(1.6*SR)); [put(b,bell(N(s),.8,GLASS),i*.052+R.uniform(0,.012),.3+.02*i) for i,s in enumerate((84,86,88,91,93,96,98,100,103,105,108))]; save('sparkle',room(b,.32,1.1,9000))
    b=np.zeros(int(1.9*SR)); put(b,sweep(.5,130,48,.11),0,1.3); put(b,hp(R.standard_normal(int(.35*SR)),900)*np.exp(-T(.35)/.05),0,.7)
    for _ in range(70): put(b,modes(.5,R.uniform(900,7600),[(1,1,R.uniform(.02,.16)),(1.37,.5,.05)]),R.exponential(.16),R.uniform(.05,.26))
    save('crash',room(b,.24,1.0,8000))
    b=np.zeros(int(1.2*SR)); put(b,R.standard_normal(int(.25*SR))*np.exp(-T(.25)/.022),0,1.2); put(b,sweep(.4,220,46,.09),0,1.2); put(b,click(2),0,1.6); put(b,jingle(.25,14,.5),.06,.6); save('bang',room(b,.42,1.0,7000))
    b=np.zeros(int(1.9*SR)); y=sweepnoise(1.5,lambda u:170*2**(1.6*np.sin(np.pi*u**.6)),lambda u:.8+0*u,lambda u:np.minimum(1,u*14)*np.exp(-u*3.2)); put(b,y,0,1.7)
    for _ in range(60): put(b,bp(R.standard_normal(int(.012*SR)),1200,8500)*np.exp(-T(.012)/.0022),R.beta(1.3,2.6)*1.6,R.uniform(.08,.5))
    save('burn',room(b,.14,.6))
    b=np.zeros(int(1.9*SR)); put(b,sweep(.6,120,40,.16),0,1.4); put(b,lp(R.standard_normal(int(.5*SR)),2600)*np.exp(-T(.5)/.07),0,.8)
    for _ in range(110): put(b,bp(R.standard_normal(int(.014*SR)),2500,9500)*np.exp(-T(.014)/.0024),.18+R.beta(1.4,2.4)*1.1,R.uniform(.05,.32))
    save('firework',room(b,.40,1.4,6000))
    b=np.zeros(int(3.1*SR)); 
    for at,d,ch in ((0,.15,(60,64,67)),(.17,.15,(60,64,67)),(.34,.15,(62,67,71)),(.52,1.55,(60,67,72,76,79))):
        for s in ch: put(b,brass(N(s),d,1/len(ch)**.6),at,.8)
    put(b,timp(N(36),1.2),0,.6); put(b,timp(N(43),1.0),.34,.5); put(b,timp(N(36),1.6),.52,1.0); put(b,cym(1.9),.52,.9); put(b,jingle(1.5,11,.9),.52,.8); [put(b,bell(N(s),1.4),.56+i*.07,.24) for i,s in enumerate((84,88,91,96,100))]; save('fanfare',room(b,.28,1.3),br='112k')
    # Deck the Halls (old Welsh tune, long out of copyright), brass and bells, last eight bars' worth
    q=.27; mel=[(79,1.5),(77,.5),(76,1),(74,1),(72,1),(74,1),(76,1),(72,1),(74,.5),(76,.5),(77,.5),(74,.5),(76,1.5),(74,.5),(72,1),(71,1),(72,2.6)]; ch=[(0,4,(60,64,67)),(4,4,(60,64,67)),(8,2,(59,62,67)),(10,2,(60,64,67)),(12,1,(60,64,67)),(13,1,(59,62,67)),(14,3,(60,64,67))]; tot=sum(d for _,d in mel)*q+2.2; b=np.zeros(int(tot*SR)); at=0
    for s,d in mel: put(b,brass(N(s),d*q*.93),at,.62); put(b,brass(N(s-12),d*q*.93),at,.30); put(b,bell(N(s+12),1.2),at,.30); at+=d*q
    for st,ln,c in ch:
        for s in c: put(b,brass(N(s-(0 if s<65 else 0)),ln*q*.95,.5,.05),st*q,.34)
    for k in range(16): put(b,timp(N(36 if k%2==0 else 43),.8),k*q,.42 if k%2==0 else .24)
    put(b,jingle(16*q,1/q*2,.9),0,.75); put(b,timp(N(36),1.8),16*q-2*q,.9); put(b,cym(2.4),14*q,.9); [put(b,bell(N(s),1.6),14.3*q+i*.06,.22) for i,s in enumerate((84,88,91,96,100,103))]; save('finale',room(b,.28,1.5),br='112k')
    d=2.9; b=np.zeros(int((d+.6)*SR)); t=0
    while t<d: u=t/d; g=.16+.84*u**1.7; put(b,bp(R.standard_normal(int(.07*SR)),700,7800)*np.exp(-T(.07)/.016),t+R.uniform(0,.004),g*R.uniform(.7,1)*.8); put(b,sweep(.09,230,175,.03),t,g*.35); t+=1/27
    for k in range(int(d*13)): put(b,timp(N(38),.5),k/13,.05+.30*(k/13/d)**2)
    save('roll',room(b,.20,.8))
    b=np.zeros(int(2.3*SR))
    for p in range(16):
        r0=R.uniform(4.2,6.4); f=R.uniform(850,2100); at=R.uniform(0,.22)
        while at<1.55: put(b,bp(R.standard_normal(int(.04*SR)),f*.7,f*1.9)*np.exp(-T(.04)/.006),at,R.uniform(.35,.8)*(1-.5*at/1.6)); at+=1/r0*R.uniform(.92,1.08)
    for st,f0 in ((.05,392),(.62,466)):
        t=T(.42); f=f0*(1+.10*np.clip(t/.08,0,1)-.05*t/.42+.006*np.sin(2*np.pi*27*t)); ph=2*np.pi*np.cumsum(f)/SR; y=sum(np.sin(ph*h)/h**.7 for h in range(1,15)); put(b,bp(y,500,4200)*np.clip(t/.02,0,1)*np.clip((.42-t)/.05,0,1),st,.16)
    save('cheer',room(b,.34,1.0))
    b=pad(modes(.12,1450,[(1,1,.012),(2.3,.6,.007)]),int(.14*SR)); put(b,hp(click(1),2000),0,.5); save('tick',room(b,.10,.2))
    t=T(.12); y=np.sin(2*np.pi*np.cumsum(360+900*(t/.12)**.6)/SR)*np.exp(-t/.028); b=pad(y,int(.35*SR)); put(b,lp(click(5),3500),0,.7); save('pop',room(b,.18,.5))
    b=np.zeros(int(2.6*SR)); put(b,bell(N(88),2,TUB),0,.6); put(b,bell(N(84),2.2,TUB),.30,.7); save('chime',room(b,.24,1.2))
    n=int(2*SR); b=np.zeros(n)
    for k,(at,g) in enumerate(((0.02,1),(.27,.62),(1.02,1),(1.27,.62))): put(b,sweep(.3,92,44,.075,40),at,g)
    for k in range(4): put(b,modes(.09,1250 if k%2 else 1480,[(1,1,.010),(2.4,.5,.006)]),.02+k*.5,.20)
    save('tense',np.stack([b,b]),trim=False,br='64k')
if __name__=='__main__': main()
