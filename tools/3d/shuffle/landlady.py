"""The landlady of the Marley Arms: a word or two when something happens (3d/pubset/snd/v-*.mp3 and words.json). Speech: Kokoro TTS v1.0 (Apache 2.0).
  python3 landlady.py          any lines that haven't been made yet
  python3 landlady.py all      all of it again
  python3 landlady.py say      only show how each line will be pronounced"""
import sys, os, json, subprocess
import numpy as np, soundfile as sf, scipy.signal as sg, pyloudnorm as pyln
from kokoro_onnx import Kokoro
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.normpath(os.path.join(HERE,'..','..','..','3d','pubset','snd'))+'/'; W='/home/claude/build/snd/wav/'; os.makedirs(OUT,exist_ok=True); os.makedirs(W,exist_ok=True)
SR=44100; TS=24000; V='bf_emma'; R=np.random.default_rng(3); K=Kokoro('/home/claude/build/snd/kokoro-v1.0.onnx','/home/claude/build/snd/voices-v1.0.bin')
N=['no','one','two','three','four','five','six','seven','eight','nine','ten','eleven','twelve','thirteen','fourteen','fifteen','sixteen']
LINES=[(f'p{i}',f'{N[i].capitalize()} point{"" if i==1 else "s"}!',1.0) for i in range(1,17)]+[
 ('blue','Blue!',.98),('red','Red!',.98),('bluewin','And that\'s that. Blue wins!',.98),('redwin','And that\'s that. Red wins!',.98),
 ('hi','Evening all! Table\'s ready.',1.0),('hi2','Right then. Who\'s first?',1.0),('hi3','Stones up, you lot!',1.0),
 ('hang','Ooh! It\'s a hanger!',.98),('hang2','Would you look at that. A hanger!',1.0),('hang3','That\'s hanging on by its fingernails!',1.02),
 ('good','Ooh, lovely.',.95),('good2','That\'s a beauty.',.98),('good3','Nicely done, love.',1.0),
 ('off','Off the end!',1.0),('off2','Too much welly!',1.0),('off3','Straight in the gutter!',1.0),
 ('short','Bit more welly, love.',1.0),('short2','Didn\'t quite make it.',1.0),
 ('knock','Off you go!',1.0),('knock2','Ooh, that\'s not very festive!',1.02),('own','That was one of yours, love!',1.0),
 ('last','Last stone.',.98),('lastround','Last round!',.98),('orders','Last orders!',.95),('square','All square. One more round!',1.0),
 ('none','Nobody scores.',1.0),('wait','When you\'re ready, love.',1.0),('wait2','That stone won\'t slide itself.',1.0),
 ('change','Swap ends? Not here, love. Next two!',1.0),('stays','Winner stays on!',1.0),('close','Ooh, that was close.',.98),('marley','Marley! Off the table!',1.0),('big','Now that is a round!',.98),
 # nearest the star, three in a row, last one standing
 ('star1','Right on the star!',.98),('star2','Nearest the star!',1.0),('row3','Three in a row!',.98),('pinch','Ooh, pinched it!',1.0),('pinch2','I\'ll have that, thank you.',1.0),
 ('bauble','That\'s a bauble gone.',1.0),('bauble2','Mind your baubles!',1.0),('youreout','That\'s you out, love!',1.0),('two','And then there were two.',.96),('laststand','And that\'s that. Last one standing!',.98),('nobody','There\'s nobody left on it!',1.0)]
LINES=[l for l in LINES if l[0]!='change']
def tts(t,sp): a,_=K.create(t,voice=V,speed=sp,lang='en-gb'); return a.astype(np.float64)
def trim(a,th=.018,b=220,e=1100): i=np.where(np.abs(a)>th*np.abs(a).max())[0]; return a[max(0,i[0]-b):i[-1]+e]
def f(kind,fc,x,o=2,sr=TS): return sg.sosfiltfilt(sg.butter(o,fc,kind,fs=sr,output='sos'),x)
ir=None
def finish(name,a,lufs=-16.5):
    """called across a warm, busy room: clear and close, with a little of the pub behind it"""
    global ir
    a=np.concatenate([a,np.zeros(400)]); x=sg.resample_poly(f('high',120,a),147,80); x=x+.26*f('band',[2300,5000],x,2,SR)-.14*f('band',[220,400],x,2,SR); e=np.abs(x); env=sg.lfilter([.012],[1,-.988],e)+1e-4; x=x*np.minimum(1,.22/env)**.4
    if ir is None:
        n=int(.55*SR); t=np.arange(n)/SR; h=f('low',3000,R.standard_normal(n)*np.exp(-t/.11),2,SR); h[:int(.012*SR)]=0
        for _ in range(8): h[int(R.uniform(.012,.06)*SR)]+=R.uniform(-1,1)*4
        ir=h/np.sqrt((h**2).sum())
    w=sg.fftconvolve(x,ir)[:len(x)+int(.32*SR)]; y=np.concatenate([x,np.zeros(len(w)-len(x))])+.17*w; n=int(.08*SR); y[-n:]*=np.linspace(1,0,n)**1.5
    m=pyln.Meter(SR,block_size=min(.2,len(y)/SR*.9)); y=y*10**((lufs-m.integrated_loudness(y))/20); y=np.clip(np.tanh(y*1.02),-.95,.95)
    p=f'{W}v_{name}.wav'; sf.write(p,y,SR); subprocess.run(['ffmpeg','-y','-loglevel','error','-i',p,'-codec:a','libmp3lame','-b:a','56k',OUT+'v-'+name+'.mp3'],check=True); return len(y)/SR
def main():
    if 'all' in sys.argv:
        for g in os.listdir(OUT):
            if g.startswith('v-'): os.remove(OUT+g)
    out=[(k,finish(k,trim(tts(t,s)))) for k,t,s in LINES if not os.path.exists(OUT+'v-'+k+'.mp3')]; json.dump([k for k,_,_ in LINES],open(OUT+'words.json','w'))
    print(', '.join(f'{k} {d:.2f}' for k,d in out)); print(sum(os.path.getsize(OUT+g) for g in os.listdir(OUT))//1024,'KB altogether')
if __name__=='__main__':
    if 'say' in sys.argv:
        for k,t,s in LINES: print(k,'|',t,'|',K.tokenizer.phonemize(t,'en-gb'))
    else: main()
