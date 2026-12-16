"""How the eight preset LINKEE voices (voices/*.mp3) were made, 16 Dec 2026.
Speech: Kokoro TTS v1.0 (Apache 2.0) via the kokoro-onnx package, with kokoro-v1.0.onnx and voices-v1.0.bin
from github.com/thewh1teagle/kokoro-onnx releases (model-files-v1.0) in the working folder.
Effects (bells, chime, crowd, echo, the opera singer's sung pitch) are made here with numpy, scipy and pyworld.
Writes out/<voice>.wav and out/<voice>.mp3; copy the mp3s into voices/ and bump VOICEV in index.html.
"""
import numpy as np, soundfile as sf, subprocess, os
import scipy.signal as sg, pyworld as pw
from kokoro_onnx import Kokoro
SR=24000; rng=np.random.default_rng(5)
K=Kokoro("kokoro-v1.0.onnx","voices-v1.0.bin")
def tts(t,v,sp):
    a,_=K.create(t,voice=v,speed=sp,lang="en-gb");a=a.astype(np.float64)
    i=np.where(np.abs(a)>.02*np.abs(a).max())[0];return a[max(0,i[0]-240):i[-1]+600]
def resample(a,f):  # f>1 higher and faster (cartoon), f<1 lower and slower
    return sg.resample(a,int(len(a)/f))
def hp(a,fc,o=4): return sg.sosfilt(sg.butter(o,fc,'hp',fs=SR,output='sos'),a)
def lp(a,fc,o=4): return sg.sosfilt(sg.butter(o,fc,'lp',fs=SR,output='sos'),a)
def bp(a,lo,hi,o=3): return sg.sosfilt(sg.butter(o,[lo,hi],'bp',fs=SR,output='sos'),a)
def at(n): return np.arange(n)/SR
def place(base,clip,t,gain=1.0):
    s=int(t*SR);end=s+len(clip)
    if end>len(base):base=np.concatenate([base,np.zeros(end-len(base))])
    base[s:end]+=gain*clip;return base
def reverb(a,rt,wet,bright=5000):
    n=int(rt*SR);t=at(n);ir=rng.standard_normal(n)*np.exp(-6.9*t/rt);ir=lp(ir,bright);ir/=np.sqrt((ir**2).sum())
    w=np.concatenate([sg.fftconvolve(a,ir),[0.0]])[:len(a)+n];d=np.concatenate([a,np.zeros(n)]);return (1-wet)*d+wet*w*np.abs(a).max()/max(1e-9,np.abs(w).max())
def tone(f,d,kind='tri',dec=None):
    t=at(int(d*SR));ph=2*np.pi*f*t
    y=np.sin(ph) if kind=='sin' else sg.sawtooth(ph,.5) if kind=='tri' else sg.sawtooth(ph) if kind=='saw' else sg.square(ph)
    env=np.exp(-t/dec) if dec else np.ones_like(t);att=np.minimum(1,t/.004);return y*env*att
def bell(partials,d,dec):
    t=at(int(d*SR));return sum(a*np.sin(2*np.pi*f*t+rng.random()*6)*np.exp(-t/(dec*(1.2-i*.15))) for i,(f,a) in enumerate(partials))*np.minimum(1,t/.002)
def sleigh(dur,rate=.13):
    out=np.zeros(int((dur+.3)*SR));t=0;k=0
    while t<dur:
        g=(1 if k%2==0 else .6)*rng.uniform(.7,1)
        for j in range(3):
            parts=[(f*rng.uniform(.97,1.03),a) for f,a in [(3050,1),(4120,.7),(5280,.5),(6870,.35)]]
            h=bell(parts,.16,.03)+hp(rng.standard_normal(int(.16*SR)),5000)*np.exp(-at(int(.16*SR))/.008)*.25
            out=place(out,h,t+j*.012+rng.uniform(0,.006),g*.5)
        t+=rate*rng.uniform(.85,1.15);k+=1
    return out
def rms(a): return np.sqrt(np.mean(a**2))
def under(fx,v,db): return fx/max(1e-9,rms(fx))*rms(v)*10**(db/20)
def norm(a,peak=.89):
    a=a-np.mean(a);a=a/np.abs(a).max()*peak;f=int(.006*SR);a[:f]*=np.linspace(0,1,f);a[-int(.08*SR):]*=np.linspace(1,0,int(.08*SR));return a
OUT={}
# Classic: a bright, friendly "Linkee!" with the game's three-note chime
v=tts("Linkee!","bf_emma",1.0)
ch=np.zeros(1)
for i,f in enumerate([523.25,783.99,1046.5]): ch=place(ch,tone(f,.45,'tri',.12),i*.09)
OUT['classic']=place(place(np.zeros(1),under(ch,v,-10),0),v,.22)
# Santa: Kokoro's own Santa voice, warm and slow, over sleigh bells
v=tts("Ho, ho, ho! Linkee!","am_santa",.85);v=v+.25*sg.sosfilt(sg.butter(2,250,'lp',fs=SR,output='sos'),v)
OUT['santa']=place(under(sleigh(len(v)/SR+.6),v,-17),v,.35)
# Overexcited elf: quick and squeaky (sped up like a cartoon), with a little jingle
v=resample(tts("Linkee! Linkee! Linkee!","bf_lily",1.15),1.33)
OUT['elf']=place(under(sleigh(len(v)/SR,.09),v,-21),v,.05)
# Robot: ring-modulated, a touch crunchy, with beeps either side
v=tts("Link. Ee. Answer detected.","am_michael",.9);t=at(len(v))
r=.35*v+.65*v*np.sin(2*np.pi*55*t);r=np.round(r/np.abs(r).max()*24)/24;r=r+.4*np.concatenate([np.zeros(int(.009*SR)),r[:-int(.009*SR)]])
bp_=np.zeros(1)
for i,f in enumerate([880,660,990,660]): bp_=place(bp_,tone(f,.1,'sq')*np.hanning(int(.1*SR)),i*.12)
r=lp(r,6000);OUT['robot']=place(place(np.zeros(1),under(bp_,r,-6),0),r,.55)
# Posh butler: unhurried, in a panelled room, after a ring of the service bell
v=tts("I do believe, that is a Linkee.","bm_fable",.88)
desk=bell([(2489,1),(5010,.4),(7400,.15)],1.6,.45)
OUT['butler']=reverb(place(place(np.zeros(1),under(desk,v,-9),0),v,.45),.7,.16)
# Pirate: gruff and low, a little gravel, after two rings of the ship's bell
v=resample(tts("Arrr! Linkee, me hearties!","bm_lewis",.95),.89);v=np.tanh(2.2*v/np.abs(v).max())
sb=bell([(820,1),(1890,.55),(2480,.4),(3950,.2)],1.3,.35)
sb=under(sb,v,-9);OUT['pirate']=place(place(place(np.zeros(1),sb,0),sb,.32),v,.75)
# Commentator: fast and excited, the crowd erupting on LINKEE
v=tts("And it's... LINKEE! What a finish!","bm_daniel",1.15);d=len(v)/SR+1.2
w=rng.standard_normal(int(d*SR));pink=sg.lfilter([0.049922035,-0.095993537,0.050612699,-0.004408786],[1,-2.494956002,2.017265875,-0.522189400],w)
crowd=bp(pink,250,3000);tt=at(len(crowd));ve=len(v)/SR+.1;swell=np.where(tt<ve,.18+.22*np.clip((tt-.5)/.5,0,1),.4+.6*np.clip((tt-ve)/.35,0,1))*np.clip((d-tt)/.5,0,1);crowd=crowd/rms(crowd)*swell
for _ in range(140):
    c=hp(rng.standard_normal(int(.03*SR)),1200)*np.exp(-at(int(.03*SR))/.005);s=rng.uniform(.5,d-.1);crowd=place(crowd,c*1.2*min(1,max(0,(s-.4)/.4)),s)
OUT['commentator']=reverb(place(under(crowd,v,-9),v,.1),.9,.12)
# Opera singer: the voice re-pitched so it actually sings "Liiin-keeeee", the last note held with vibrato, in a big hall
x=tts("Linkee!","bf_isabella",.8);fp=5.0
f0,tm=pw.harvest(x,SR,f0_floor=80,f0_ceil=600,frame_period=fp);sp=pw.cheaptrick(x,f0,tm,SR);ap=pw.d4c(x,f0,tm,SR)
vo=np.where(f0>0)[0];gaps=np.where(np.diff(vo)>1)[0]
if len(gaps):g=gaps[np.argmax(np.diff(vo)[gaps])];s1=(vo[0],vo[g]);s2=(vo[g+1],vo[-1])
else:mid=(vo[0]+vo[-1])//2;s1=(vo[0],mid);s2=(mid+1,vo[-1])
n1=s1[1]-s1[0]+1;hold_from=s2[0]+int((s2[1]-s2[0])*.35)
idx=list(np.linspace(0,s1[0],s1[0]+1))+list(np.linspace(s1[0],s1[1],int(n1*2.2)))+list(np.arange(s1[1]+1,hold_from))+list(np.linspace(hold_from,s2[1],int(1.9*1000/fp)))+list(np.arange(s2[1]+1,len(f0)))
idx=np.array(idx);ii=np.clip(np.round(idx).astype(int),0,len(f0)-1)
sp2=sp[ii];ap2=ap[ii];vo2=f0[ii]>0;nf=len(ii);tf=np.arange(nf)*fp/1000
f02=np.zeros(nf);A4,E5=440.0,659.26
b=np.searchsorted(ii,s2[0])
for j in range(nf):
    if not vo2[j]:continue
    if j<b:f02[j]=A4*2**(-.6/12*max(0,1-(j-np.argmax(vo2))/12))
    else:
        tt_=tf[j]-tf[b];vib=.55*np.sin(2*np.pi*5.6*tt_)*min(1,max(0,(tt_-.25)/.3))
        f02[j]=E5*2**((vib-1.2*max(0,1-tt_/.08))/12)
y=pw.synthesize(f02,np.ascontiguousarray(sp2),np.ascontiguousarray(ap2),SR,fp)
env=np.ones(len(y));tail=int(.25*SR);env[-tail:]=np.linspace(1,0,tail)
OUT['opera']=reverb(y*env,1.6,.3,4500)
os.makedirs('out',exist_ok=True)
for n,a in OUT.items():
    a=norm(a);sf.write(f'out/{n}.wav',a,SR)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'out/{n}.wav','-af','loudnorm=I=-15:TP=-1.5:LRA=11','-ar','24000','-ac','1','-b:a','64k',f'out/{n}.mp3'],check=True)
    print(n,round(len(a)/SR,2),'s')
