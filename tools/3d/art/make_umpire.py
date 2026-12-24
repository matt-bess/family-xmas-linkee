"""The snowman umpire's words (3d/gsfx/ump/*.mp3). Speech: Kokoro TTS v1.0 (Apache 2.0). Numbers are cut out of whole scores, so the first
sounds like there's more to come and the second sounds finished."""
import sys; sys.path.insert(0,'/home/claude/snd')
import numpy as np, soundfile as sf, subprocess, os, scipy.signal as sg, pyloudnorm as pyln
from kokoro_onnx import Kokoro
SR=44100; TS=24000; K=Kokoro("kokoro-v1.0.onnx","voices-v1.0.bin"); OUT='/home/claude/v3/gsfx/ump/'; os.makedirs(OUT,exist_ok=True); V='bm_george'; R=np.random.default_rng(5)
W=['zero','one','two','three','four','five','six','seven','eight','nine','ten','eleven','twelve','thirteen','fourteen','fifteen','sixteen','seventeen','eighteen','nineteen','twenty','twenty-one']
def tts(t,sp=1.0):
    a,_=K.create(t,voice=V,speed=sp,lang='en-gb'); return a.astype(np.float64)
def trim(a,th=.02,b=200,e=900): i=np.where(np.abs(a)>th*np.abs(a).max())[0]; return a[max(0,i[0]-b):i[-1]+e]
def f(kind,fc,x,o=2,sr=TS): return sg.sosfiltfilt(sg.butter(o,fc,kind,fs=sr,output='sos'),x)
ir=None
def finish(name,a,lufs=-16):
    """a small PA by the court: clear, a touch bright, a little outdoor echo"""
    global ir
    a=np.concatenate([a,np.zeros(400)]); x=sg.resample_poly(f('high',95,a),147,80); x=x+.30*f('band',[2400,5200],x,2,SR)-.18*f('band',[220,380],x,2,SR); e=np.abs(x); env=sg.lfilter([.012],[1,-.988],e)+1e-4; x=x*np.minimum(1,(.22/env))**.35
    if ir is None:
        n=int(.32*SR); t=np.arange(n)/SR; h=f('low',3600,R.standard_normal(n)*np.exp(-t/.055),2,SR); h[:int(.018*SR)]=0; ir=h/np.sqrt((h**2).sum())
    w=sg.fftconvolve(x,ir)[:len(x)+int(.16*SR)]; y=np.concatenate([x,np.zeros(len(w)-len(x))])+.13*w; n=int(.03*SR); y[-n:]*=np.linspace(1,0,n); m=pyln.Meter(SR,block_size=min(.2,len(y)/SR*.9)); y=y*10**((lufs-m.integrated_loudness(y))/20); y=np.clip(np.tanh(y*1.02),-.95,.95); p=f'wav/u_{name}.wav'; sf.write(p,y,SR); subprocess.run(['ffmpeg','-y','-loglevel','error','-i',p,'-codec:a','libmp3lame','-b:a','64k',OUT+name+'.mp3'],check=True); return len(y)/SR
def gap(a):
    """the quietest stretch near the middle: where one number stops and the next starts"""
    n=len(a); e=np.sqrt(sg.fftconvolve(a**2,np.ones(480)/480,mode='same').clip(0)); lo,hi=int(n*.22),int(n*.80); q=e[lo:hi]<e.max()*.035; best=(0,0); s=None
    for i,v in enumerate(np.append(q,False)):
        if v and s is None: s=i
        if not v and s is not None:
            if i-s>best[1]-best[0]: best=(s,i)
            s=None
    return lo+(best[0]+best[1])//2 if best[1]-best[0]>600 else None
def main():
    out=[]
    for i,w in enumerate(W):
        a=trim(tts(f'{w}, two.',.98)); g=gap(a)
        first=trim(a[:g]) if g else trim(tts(w+',',.98)); out.append((f'a{i}',finish(f'a{i}',first),bool(g)))
        a=trim(tts(f'Two, {w}.',.98)); g=gap(a)
        last=trim(a[g:]) if g else trim(tts(w+'.',.98)); out.append((f'n{i}',finish(f'n{i}',last),bool(g)))
    for k,t,s in [('play','Play!',.95),('out','Out!',.95),('innet','In the net.',1.0),('kitchen','In the kitchen!',1.0),('wrongbox','Wrong box.',1.0),('ace','Ace!',.92),('smashcall','What a smash!',1.0),('rally','What a rally!',.98),('shot','Lovely shot.',1.0),('toogood','Too good!',1.0),('sideout','Side out.',1.0),('gamepoint','Game point!',.98),('game','Game!',.90),('ten','Ten seconds left! Double points!',1.05),('time',"Time!",.92),('newbest','A new family record!',.98),('second','Second server.',1.0),('secondball','One more go.',1.0)]:
        out.append((k,finish(k,trim(tts(t,s))),True))
    print(', '.join(f'{n} {d:.2f}{"" if g else "*"}' for n,d,g in out))
if __name__=='__main__': main()
