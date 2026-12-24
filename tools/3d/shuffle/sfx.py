"""The pub's sounds (3d/pubset/snd/*.mp3), made from nothing with the helpers in ../art/sfx.py: polished steel on steel, a stone gliding over
sanded maple, the drop into the gutter, a little bell for each point, and the murmur of a full pub on Christmas Eve.
  python3 sfx.py            everything but the murmur
  python3 sfx.py pub        the murmur too (it needs the Kokoro voices, see landlady.py)"""
import sys, os
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..','art'))
import numpy as np, subprocess, wave, sfx
from sfx import SR,R,T,pad,put,modes,click,bp,lp,hp,sweep,sweepnoise,room,save,stereo
OUT=os.path.normpath(os.path.join(HERE,'..','..','..','3d','pubset','snd'))+'/'; os.makedirs(OUT,exist_ok=True); os.makedirs('/home/claude/snd',exist_ok=True); sfx.OUT=OUT

def steel(d,f,hard,ring):
    """a heavy steel disc struck on its edge: a tight cluster of high rings over a short solid body"""
    P=[(1,.55,.034),(1.58,.80,.030),(2.41,1.0,.026),(3.37,.72,.019),(4.62,.46*hard,.013),(6.1,.34*hard,.009),(7.9,.22*hard,.006)]
    x=modes(d,f,[(r*(1+R.uniform(-.006,.006)),a,dc*ring) for r,a,dc in P])
    return x+modes(d,f*1.012,[(r,a*.5,dc*ring*.8) for r,a,dc in P[:4]])
def clack(hard,body,ring,f=1450):
    b=np.zeros(int(.62*SR)); put(b,steel(.5,f,hard,ring),0,.42)
    put(b,hp(click(1.1),3200),0,.55*hard); put(b,bp(click(5),700,5200),0,.5)
    put(b,sweep(.2,300,196,.030,60),0,.95*body)                         # the weight behind it
    put(b,modes(.3,128,[(1,1,.045),(1.62,.5,.03),(2.9,.24,.018)]),.001,.60*body)  # and the board under it
    put(b,steel(.3,f*1.03,hard*.6,ring*.7),.0135,.10)                    # the tiniest second touch
    return b
def slide():
    """two seconds that join up: a fine hiss of sand under steel, with a low hum from the board"""
    n=2*SR; out=[]
    for ch in range(2):
        F=np.fft.rfft(R.standard_normal(n)); f=np.fft.rfftfreq(n,1/SR); f[0]=1
        shape=1.0*np.exp(-.5*(np.log2(f/2300)/.95)**2)+.42*np.exp(-.5*(np.log2(f/6400)/.6)**2)+1.25*np.exp(-.5*(np.log2(f/270)/.55)**2)+.8*np.exp(-.5*(np.log2(f/118)/.35)**2)
        out.append(np.fft.irfft(F*shape,n))
    x=np.stack(out); mid=x.mean(0); x=x*.55+mid*.6; t=np.arange(n)/n
    x*=1+.10*np.sin(2*np.pi*7*t+.4)+.07*np.sin(2*np.pi*17*t)+.05*np.sin(2*np.pi*31*t+1)  # not perfectly even: it's wood
    return x
def loop(name,x,peak=.8,br='96k'):
    """saved without the soft clip or the trim, so the ends still meet. The mp3's own few silent milliseconds are cut by the player."""
    x=x/np.abs(x).max()*peak; p='/home/claude/snd/'+name+'.wav'; w=wave.open(p,'wb'); w.setnchannels(x.shape[0]); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x,-1,1)*32767).astype('<i2').T.tobytes()); w.close()
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',p,'-codec:a','libmp3lame','-b:a',br,OUT+name+'.mp3'],check=True); print(name,x.shape[1]/SR,'s',os.path.getsize(OUT+name+'.mp3')//1024,'KB')
def main():
    b=np.zeros(int(.5*SR)); put(b,modes(.35,164,[(1,1,.05),(2.15,.6,.032),(3.6,.35,.022),(5.4,.2,.014)]),0,.9); put(b,lp(click(5),3600),0,.8); put(b,steel(.25,1450,.4,.6),.002,.09); put(b,modes(.2,150,[(1,1,.03),(2.4,.4,.02)]),.058,.28); save('set',room(b,.15,.5))
    y=sweepnoise(.34,lambda u:900*2**(1.5*np.sin(np.pi*u**.7)),lambda u:.8+0*u,lambda u:np.sin(np.pi*u**.55)**1.4); b=pad(y,int(.5*SR))*.8; put(b,sweep(.2,150,86,.05,30),.02,.45); save('push',room(b,.10,.4))
    save('clack1',room(clack(.55,.42,.75,1520),.13,.5),.80); save('clack2',room(clack(.85,.72,.95,1470),.15,.6)); save('clack3',room(clack(1.1,1.15,1.15,1420),.18,.8),.93)
    b=np.zeros(int(.8*SR)); put(b,sweep(.4,130,58,.085,34),0,1.15); put(b,lp(R.standard_normal(int(.12*SR)),700)*np.exp(-T(.12)/.028),0,.9); put(b,modes(.3,118,[(1,1,.05),(2.3,.5,.03),(3.7,.25,.02)]),.004,.7); put(b,steel(.25,1380,.3,.5),.003,.07)
    put(b,sweep(.2,104,60,.045,34),.125,.42); put(b,lp(click(9),900),.125,.35); put(b,sweep(.15,96,62,.03,34),.205,.16); save('thud',room(b,.12,.6))
    b=pad(modes(1.1,1174.7,[(1,1,.30),(2.0,.30,.20),(2.76,.42,.13),(5.4,.20,.06),(8.9,.08,.025)]),int(1.2*SR)); put(b,hp(click(1.2),3000),0,.3); save('coin',room(b,.22,.9),.8)
    loop('slide',slide(),.7)
def pub():
    """a full pub that's enjoying itself: two dozen voices at once, all talking about nothing, heard through a warm room"""
    from kokoro_onnx import Kokoro
    import scipy.signal as sg
    K=Kokoro('/home/claude/build/snd/kokoro-v1.0.onnx','/home/claude/build/snd/voices-v1.0.bin')
    V=['bm_george','bf_emma','bm_lewis','bf_isabella','bf_alice','bm_daniel','bf_lily','bm_fable']
    L=["Well I said to him, you can't put that on the tree, it'll never stand up, and he just laughed, he did.","And then she goes, that's not my coat, and we all looked round, and there it was, on the dog.","Go on then, one more, and then we really have got to go, the oven's on.","No, no, it was the year before that, because that was when the snow came down and the car wouldn't start.","Oh it was lovely, really lovely, we had the potatoes and the parsnips and everything.",
       "I tell you what, that was the best one yet. Did you see it? Right on the edge, it was.","Have you done all yours? I haven't even started mine. I'll do it tomorrow morning, I always do.","Is that yours or is that mine? Never mind, cheers anyway, happy Christmas.","He's been there since four o'clock, bless him, he's having a wonderful time.","So we turned left at the church, and of course it was the wrong church."]
    N=24*SR; mix=np.zeros((2,N)); k=0
    for i in range(20):
        a,_=K.create(L[i%len(L)] if i<10 else L[(i*3+1)%len(L)],voice=V[i%len(V)],speed=R.uniform(.92,1.12),lang='en-gb'); x=sg.resample_poly(a.astype(float),147,80); x=x/np.sqrt((x**2).mean()); far=R.uniform(.35,1); x=lp(x,900+1500*far); pan=R.uniform(.15,.85)
        for at in (R.integers(0,N),R.integers(0,N)):   # wrapped round, so the ends meet
            idx=(at+np.arange(len(x)))%N; mix[0][idx]+=x*far*np.cos(pan*np.pi/2); mix[1][idx]+=x*far*np.sin(pan*np.pi/2)
    # a glass or two
    for _ in range(9):
        g=modes(.5,R.uniform(1900,3300),[(1,1,R.uniform(.05,.12)),(2.7,.4,.05),(5.2,.16,.02)]); at=R.integers(0,N); idx=(at+np.arange(len(g)))%N; c=R.uniform(.2,.8); mix[0][idx]+=g*R.uniform(.25,.6)*c; mix[1][idx]+=g*R.uniform(.25,.6)*(1-c)
    n=int(1.6*SR); t=np.arange(n)/SR; out=[]
    for ch in range(2):
        h=lp(R.standard_normal(n)*np.exp(-t/.42),1900); h/=np.sqrt((h**2).sum()); m=mix[ch]; w=np.fft.irfft(np.fft.rfft(m)*np.fft.rfft(np.pad(h,(0,N-n))),N); out.append(.42*m+.85*w)
    x=np.stack(out); X=np.fft.rfft(x); f=np.fft.rfftfreq(N,1/SR); X*=1/(1+(120/np.maximum(f,1))**4); x=np.fft.irfft(X,N); loop('pub',np.tanh(x/np.abs(x).max()*1.6),.62,'64k')
if __name__=='__main__':
    if len(sys.argv)<2: main()
    if 'pub' in sys.argv: pub()
    if 'all' in sys.argv: main(); pub()
