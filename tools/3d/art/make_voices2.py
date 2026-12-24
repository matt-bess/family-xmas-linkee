"""The 3D edition's LINKEE shouts (3d/voices/*.mp3), 23 Dec 2026. Speech: Kokoro TTS v1.0 (Apache 2.0) through kokoro-onnx, with
kokoro-v1.0.onnx and voices-v1.0.bin from github.com/thewh1teagle/kokoro-onnx releases (model-files-v1.0) in this folder.
Everything else (bells, brass, crowd, choir tuning, barks, rooms, mastering) is made here."""
import sys; sys.path.insert(0,'/home/claude/snd')
import numpy as np, soundfile as sf, subprocess, os, pyworld as pw, scipy.signal as sg, pyloudnorm as pyln
from kokoro_onnx import Kokoro
import sfx, sfx2
from sfx import bell, jingle, brass, timp, cym, modes, N, TUB, GLASS
SR=44100; TS=24000; R=np.random.default_rng(3); K=Kokoro("kokoro-v1.0.onnx","voices-v1.0.bin"); OUT='/home/claude/v3/voices/'; os.makedirs(OUT,exist_ok=True); os.makedirs('wav',exist_ok=True)
def tts(t,v,sp=1.0,ph=False,lang='en-gb'):
    a,_=K.create(t,voice=v,speed=sp,lang=lang,is_phonemes=ph); a=a.astype(np.float64); i=np.where(np.abs(a)>.02*np.abs(a).max())[0]; a=a[max(0,i[0]-240):i[-1]+700]; a=sg.resample_poly(a,147,80); return a/np.abs(a).max()
def f(kind,fc,x,o=3): return sg.sosfiltfilt(sg.butter(o,fc,kind,fs=SR,output='sos'),x)
def pitch(x,r):  # higher and faster, or lower and slower
    return sg.resample(x,int(len(x)/r))
def shift(x,semi,stretch=1.0,form=1.0,contour=None,vib=0):
    """change the note and the length separately (WORLD); form moves the size of the throat"""
    fp=5.0; y=sg.resample_poly(x,1,1); f0,t=pw.harvest(y,SR,f0_floor=70,f0_ceil=700,frame_period=fp); sp=pw.cheaptrick(y,f0,t,SR); ap=pw.d4c(y,f0,t,SR); n=len(f0); m=int(n*stretch); idx=np.clip(np.linspace(0,n-1,m).round().astype(int),0,n-1); f1=f0[idx]*2**(semi/12); s1=sp[idx]
    if form!=1.0:
        k=np.arange(s1.shape[1]); s1=np.stack([np.interp(k/form,k,row) for row in s1])
    if contour is not None: f1=np.where(f1>0,contour(np.arange(m)*fp/1000,f1),0)
    if vib: tt=np.arange(m)*fp/1000; f1=f1*2**(vib*np.sin(2*np.pi*5.5*tt)/12)
    return pw.synthesize(f1.astype(np.float64),np.ascontiguousarray(s1),np.ascontiguousarray(ap[idx]),SR,fp)
def air(x,g=.10): h=f('high',3200,x); d=np.tanh(h/np.abs(h).max()*4); return x+g*f('high',7500,d)*np.abs(x).max()
def comp(x,th=-22,ratio=4,att=.003,rel=.09,mk=True):
    e=np.abs(x); a,b=np.exp(-1/(att*SR)),np.exp(-1/(rel*SR)); env=sg.lfilter([1-b],[1,-b],np.maximum(e,sg.lfilter([1-a],[1,-a],e))); db=20*np.log10(env+1e-6); g=np.where(db>th,(th+(db-th)/ratio)-db,0); y=x*10**(g/20); return y/np.abs(y).max()
def speak(x): x=f('high',85,x); x=x-.30*f('band',[230,420],x,2)+.55*f('band',[2300,5200],x,2); return comp(air(x/np.abs(x).max()))
def put(b,x,at,g=1.0,pan=0.0):
    i=int(at*SR); n=i+len(x)
    if n>b.shape[1]: b=np.concatenate([b,np.zeros((2,n-b.shape[1]))],1)
    b[0,i:n]+=x*g*np.cos((pan+1)*np.pi/4)*1.414; b[1,i:n]+=x*g*np.sin((pan+1)*np.pi/4)*1.414; return b
def bus(d=.1): return np.zeros((2,int(d*SR)))
def hall(b,rt,wet,bright=5200,pre=.014):
    n=int(rt*SR); t=np.arange(n)/SR; o=[]
    for c in (0,1): h=f('low',bright,R.standard_normal(n)*np.exp(-6.9*t/rt)); h[:int(pre*SR)]=0; h/=np.sqrt((h**2).sum()); o.append(np.concatenate([b[c],np.zeros(n)])+wet*sg.fftconvolve(b[c],h)[:b.shape[1]+n] if b.shape[1]+n<=b.shape[1]+n-1 else np.concatenate([b[c],np.zeros(n)])+wet*np.concatenate([sg.fftconvolve(b[c],h),[0]])[:b.shape[1]+n])
    return np.stack(o)
def rms(x): return np.sqrt(np.mean(x**2)+1e-12)
def save(name,b,mx=2.9,fade=.18,lufs=-13.5):
    e=np.abs(b).max(0); k=np.where(e>e.max()*.004)[0]; b=b[:,max(0,k[0]-60):min(k[-1]+1,int(mx*SR)+k[0])]; n=int(fade*SR); b[:,-n:]*=np.linspace(1,0,n)**1.5; m=pyln.Meter(SR,block_size=.2); L=m.integrated_loudness(b.T); b=b*10**((lufs-L)/20)
    for _ in range(3): b=np.where(np.abs(b)>.80,np.sign(b)*(.80+.17*np.tanh((np.abs(b)-.80)/.17)),b)
    sf.write(f'wav/{name}.wav',b.T,SR); subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'wav/{name}.wav','-codec:a','libmp3lame','-b:a','112k',OUT+name+'.mp3'],check=True); print(f'{name:12s} {b.shape[1]/SR:4.2f}s {m.integrated_loudness(b.T):6.1f} LUFS peak {np.abs(b).max():.2f} {os.path.getsize(OUT+name+".mp3")//1024} KB')
F=['bf_emma','bf_alice','af_bella','af_heart','af_sarah','bf_lily','af_nova','bf_isabella']; M=['bm_george','bm_daniel','am_puck','am_michael','bm_fable','am_fenrir','am_eric','bm_lewis']
def crowd(txt,n,spread=.10,base=1.0,seed=1):
    r=np.random.default_rng(seed); b=bus(); 
    for i in range(n): v=(F+M)[(i*5+seed)%16]; x=pitch(tts(txt,v,r.uniform(.88,1.12)*base),r.uniform(.94,1.10)); b=put(b,speak(x),max(0,r.normal(.05,spread*.5)),r.uniform(.4,1)*.5,r.uniform(-.95,.95))
    return b
def cheer(d,seed=2):
    """people whooping: a dozen real voices over a roar"""
    r=np.random.default_rng(seed); b=bus(d)
    for i in range(16): x=pitch(tts(['Yeah!','Woo!','Yes!','Hooray!'][i%4],(M+F)[(i*7)%16],r.uniform(.6,.9)),r.uniform(.92,1.25)); b=put(b,speak(x),r.uniform(0,max(.05,d-1.0)),r.uniform(.12,.34),r.uniform(-1,1))
    w=r.standard_normal((2,b.shape[1])); w=np.stack([f('band',[350,2600],c,2) for c in w]); e=np.clip(np.arange(b.shape[1])/SR/.25,0,1)*np.clip((b.shape[1]/SR-np.arange(b.shape[1])/SR)/.6,0,1); return b+w/rms(w)*e*rms(b)*.75
def main():
    # Classic: three friends, bang together, on the game's chime
    b=bus(); [globals() for _ in ()]
    for i,s in enumerate((72,79,84)): b=put(b,bell(N(s),1.1),i*.075,.20,-.3+.3*i)
    b=put(b,speak(pitch(tts('Linkee!','bf_emma',.95),1.05)),.20,1.0,0); b=put(b,speak(pitch(tts('Linkee!','am_puck',.97),1.04)),.205,.52,.55); b=put(b,speak(pitch(tts('Linkee!','af_bella',.97),1.09)),.198,.52,-.55); save('classic',hall(b,.5,.16))
    # Santa: a proper belly laugh, sleigh bells either side, in a big room
    a=tts('Ho, ho, ho! Linkee!','am_santa',.86); a=pitch(a,.95); a=comp(a+.55*f('low',210,a)); b=bus(); j=jingle(len(a)/SR+.45,8.5,1); b=put(b,j,0,.16,-.5); b=put(b,jingle(len(a)/SR+.45,8.5,1),.02,.16,.5); b=put(b,air(a,.06),.16,1); save('santa',hall(b,.9,.22,4200),3.1)
    # Three elves, each higher than the last
    b=bus()
    for i,(v,r_,s,p) in enumerate((('bf_lily',1.42,84,-.6),('af_nicole' if False else 'af_sky',1.52,88,.6),('bf_lily',1.68,91,0))): x=speak(pitch(tts('Linkee!',v,1.12),r_)); b=put(b,x,.02+i*.40,.85+.12*i,p); b=put(b,bell(N(s+12),.7,GLASS),.02+i*.40,.20,p)
    x=speak(pitch(tts('Hee hee hee!','bf_lily',1.2),1.62)); b=put(b,x,1.28,.5,.2); b=put(b,jingle(1.6,13,.9),.02,.13,0); save('elf',hall(b,.35,.14),2.5)
    # Robot: a real vocoder. The words shape a buzzing chord
    a=tts('Linkee. Detected.','am_michael',.98); n=len(a); t=np.arange(n)/SR; car=sum(sg.sawtooth(2*np.pi*q*t+i) for i,q in enumerate((110,110.6,164.8,220.4)))+.22*R.standard_normal(n); ed=np.geomspace(110,9500,25); y=np.zeros(n)
    for lo,hi in zip(ed[:-1],ed[1:]): e=np.abs(f('band',[lo,hi],a,2)); e=sg.sosfilt(sg.butter(2,55,'low',fs=SR,output='sos'),e); y+=f('band',[lo,hi],car,2)*np.clip(e,0,None)*(hi/lo)**2
    y=comp(y/np.abs(y).max()+.10*f('high',2500,a),-20,3); b=bus(); beep=lambda q,d: sg.square(2*np.pi*q*np.arange(int(d*SR))/SR)*np.hanning(int(d*SR))**.4
    for i,q in enumerate((880,1320,990)): b=put(b,f('low',5000,beep(q,.07)),i*.085,.16,-.5+.5*i)
    b=put(b,y,.27,1,0); b=put(b,y*.5,.279,.5,.8); b=put(b,y*.5,.285,.5,-.8); b=put(b,f('low',5000,beep(1760,.12)),.33+n/SR,.14); save('robot',hall(b,.3,.10),2.6)
    # The butler: a small bell, a small cough, and the word itself
    a=comp(tts('Ahem. Linkee, I believe.','bm_george',.92),-20,2.5); b=bus(); b=put(b,modes(1.6,2489,[(1,1,.45),(2.01,.4,.3),(2.98,.15,.2)]),0,.30,.35); b=put(b,air(f('high',80,a),.05),.42,1); save('butler',hall(b,.6,.20,4500),3.1)
    # The pirate, and his parrot
    a=pitch(tts('Arrr! Linkee!','bm_lewis',.92),.86); a=np.tanh(2.0*comp(a))+.35*f('low',160,a); b=bus(); sb=lambda: modes(1.2,820,[(1,1,.35),(2.3,.55,.3),(3.02,.4,.2),(4.8,.2,.12)]); b=put(b,sb(),0,.22,-.4); b=put(b,sb(),.26,.22,-.4); b=put(b,comp(a),.42,1,-.1); end=.42+len(a)/SR
    p=pitch(tts('Linkee!','bf_lily',1.25),1.75); t=np.arange(len(p))/SR; p=p*(.55+.45*np.sin(2*np.pi*88*t)); b=put(b,speak(p),end-.10,.62,.75); save('pirate',hall(b,.5,.14),3.1)
    # Opera: a big sung Liiin-KEEEE with an orchestra behind it, and something expensive breaking
    x=tts('Linkee!','bf_isabella',.80); fp=5.0; f0,tm=pw.harvest(x,SR,f0_floor=80,f0_ceil=600,frame_period=fp); sp=pw.cheaptrick(x,f0,tm,SR); ap=pw.d4c(x,f0,tm,SR); vo=np.where(f0>0)[0]; g=np.where(np.diff(vo)>1)[0]
    if len(g): q=g[np.argmax(np.diff(vo)[g])]; s1,s2=(vo[0],vo[q]),(vo[q+1],vo[-1])
    else: mid=(vo[0]+vo[-1])//2; s1,s2=(vo[0],mid),(mid+1,vo[-1])
    n1=s1[1]-s1[0]+1; h=s2[0]+int((s2[1]-s2[0])*.38); idx=np.array(list(range(0,s1[0]+1))+list(np.linspace(s1[0],s1[1],int(n1*2.0)))+list(range(s1[1]+1,h))+list(np.linspace(h,s2[1]-4,int(1.35*1000/fp)))+list(range(s2[1]-3,min(len(f0),s2[1]+20)))); ii=np.clip(np.round(idx).astype(int),0,len(f0)-1); fo=np.zeros(len(ii)); b0=np.searchsorted(ii,s2[0]); v2=f0[ii]>0
    for k in range(len(ii)):
        if not v2[k]: continue
        if k<b0: fo[k]=440*2**(-1.0/12*max(0,1-(k-np.argmax(v2))/14))
        else: tt=(k-b0)*fp/1000; fo[k]=659.26*2**((.62*np.sin(2*np.pi*5.7*tt)*min(1,max(0,(tt-.2)/.3))-1.6*max(0,1-tt/.09))/12)
    y=pw.synthesize(fo,np.ascontiguousarray(sp[ii]),np.ascontiguousarray(ap[ii]),SR,fp); y=comp(air(y/np.abs(y).max(),.08),-18,2.5); y[-int(.12*SR):]*=np.linspace(1,0,int(.12*SR)); kee=b0*fp/1000; b=bus(); 
    for s in (45,52,57,61,64): b=put(b,brass(N(s),kee-.02,.5),.04,.26,(s-55)/14)
    for s in (45,57,61,64,69,73): b=put(b,brass(N(s),1.25,.5),.04+kee,.24,(s-60)/16)
    b=put(b,timp(N(45),1.4),.04+kee,.5); b=put(b,cym(1.6),.04+kee,.14); L=len(y); bk=b[:,int((.04+kee+.15)*SR):int((.04+kee+1.2)*SR)]; yk=y[int((kee+.15)*SR):int((kee+1.2)*SR)]; b*=rms(yk)/rms(bk)*10**(-7/20); b=put(b,y,.04,1.0,0);   # the singer sits 7 dB above the band 
    for _ in range(34): b=put(b,modes(.5,R.uniform(2200,8200),[(1,1,R.uniform(.02,.12)),(1.41,.5,.05)]),.04+len(y)/SR-.10+R.exponential(.07),R.uniform(.05,.22),R.uniform(-.8,.8))
    save('opera',hall(b,1.5,.26,5200),3.3)
    # Commentator, with the whole ground going up
    a=speak(tts('LINKEE! Oh, what a finish!','bm_daniel',1.12)); b=cheer(2.7)*.55; b=put(b,a,.10,1.0,0); save('commentator',hall(b,.8,.14),3.0)
    # NEW. The whole pub
    b=crowd('Linkee!',22); b=put(b,sfx.pad(sfx.lp(sfx.click(12),2600),int(.2*SR)),.12,.6); c=cheer(1.7,5)*.32; m=max(b.shape[1],c.shape[1]+int(.55*SR)); o=np.zeros((2,m)); o[:,:b.shape[1]]+=b; o[:,int(.55*SR):int(.55*SR)+c.shape[1]]+=c; save('crowd',hall(o,.7,.16),2.4)
    # NEW. Carol singers: the word sung in four parts, G to C, church bells behind
    b=bus(); parts=[(55,48,'bm_george',-.7),(59,52,'bm_fable',-.35),(62,55,'am_eric',.35),(67,60,'bf_alice',-.2),(71,64,'bf_emma',.2),(74,67,'af_heart',.55),(79,72,'bf_isabella',0)]
    for k,(n1,n2,v,p) in enumerate(parts):
        for rep in (0,1):
            x=tts('lˈɪɪnkˌiː',v,.62,True); L=len(x)/SR; cut=L*.47; co=lambda t,ff,n1=n1,n2=n2,cut=cut: N(1)*0+np.where(t<cut*1.55,N(n1),N(n2))*2**((.10*np.sin(2*np.pi*(5.1+rep*.4)*t+k))/12+R.uniform(-.05,.05)/12); y=shift(x,0,1.55,1.0,co); y=f('high',90,y/np.abs(y).max()); b=put(b,comp(y,-20,2),.05+R.uniform(0,.022),.36,p+rep*.15)
    for i,s in enumerate((84,79,76,72)): b=put(b,bell(N(s),2.0,TUB),.05+i*.17,.10,-.6+.4*i)
    save('choir',hall(b,1.8,.38,5200),3.2)
    # NEW. The panto dame
    a=tts('Ooh! LINKEE, boys and girls!','bm_fable',1.05); a=shift(a,5.0,1.0,1.10); b=bus(); b=put(b,speak(a/np.abs(a).max()),.05,1); [None for _ in ()]
    for i,s in enumerate((67,72,76,79)): b=put(b,modes(.35,N(s),[(1,1,.09),(2,.5,.05),(3,.3,.03)]),i*.06,.20,.4)
    save('dame',hall(b,.7,.18),2.9)
    # NEW. Marley: LIN-KEE in dog
    b=bus(); b=put(b,sfx2.bark(430,.20,.40),0,1.0,0); b=put(b,sfx2.bark(640,.26,.32,1.1),.27,1.0,0); w=sfx2.bark(520,.15,.35); b=put(b,w,.82,.55,0); b=put(b,jingle(.7,14,.9),.78,.35,0); save('marley',hall(b,.35,.12),1.9)
if __name__=='__main__':
    only=sys.argv[1:]
    if only: _s=save; save=lambda n,*a,**k: _s(n,*a,**k) if n in only else None
    main()
