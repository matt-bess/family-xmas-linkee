"""Three more for the TV (24 Dec): a drum roll with a crash on the end for the clue, and a different noise for each special round.
clue: 1.55 seconds of roll, then the hit. rmus: a record being scratched, then a little riff. rpic: a camera going off, then a twinkle."""
import numpy as np, wave, sys
sys.argv=['x']; import importlib.util as iu
sp=iu.spec_from_file_location('sfx','/home/claude/snd/sfx.py'); src=open('/home/claude/snd/sfx.py').read().split("\nmain()")[0] if "\nmain()" in open('/home/claude/snd/sfx.py').read() else open('/home/claude/snd/sfx.py').read().split("if __name__")[0]
ns={}; exec(compile(src,'sfx','exec'),ns); globals().update({k:v for k,v in ns.items() if not k.startswith('__')}); R=np.random.default_rng(77); ns['R']=R
buf=lambda d:np.zeros(int(d*SR))
def rd(n):
    w=wave.open(f'/home/claude/snd/{n}.wav'); x=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,w.getnchannels()).mean(1)/32768; return x
def piano(f,d,g=1): return (modes(d,f,[(1,1,.75),(2.001,.62,.5),(3.004,.34,.34),(4.01,.2,.24),(5.02,.12,.18),(6.05,.07,.12)])+pad(lp(click(7),2400)*.35,int(d*SR)))*g
def lev(x,db): return x*(10**(db/20)/np.sqrt((x[np.abs(x)>np.abs(x).max()*.02]**2).mean()))
def main():
    # the clue
    d=1.55; b=buf(d+1.7); t=0
    while t<d-.02: u=t/d; g=.10+.90*u**2.1; put(b,bp(R.standard_normal(int(.07*SR)),700,7800)*np.exp(-T(.07)/.016),t+R.uniform(0,.004),g*R.uniform(.7,1)*.8); put(b,sweep(.09,230,175,.03),t,g*.35); t+=1/28
    for k in range(int(d*13)): put(b,timp(N(38),.5),k/13,.04+.34*(k/13/d)**2)
    env=np.interp(np.arange(len(b))/SR,[0,d*.5,d,9],[.55,.75,1.5,1.5]); b=lev(b*env,-20); h=b; b=buf(d+1.7); put(b,timp(N(38),1.6),d,1.15); put(b,timp(N(45),1.4),d,.6); put(b,cym(1.7),d,1.25); [put(b,bell(N(s),1.3),d+.02+i*.055,.30) for i,s in enumerate((79,83,86,91,95))]; [put(b,brass(N(s),.42),d,.34) for s in (55,59,62,67)]
    b=h+lev(b,-19); save('clue',room(b,.22,1.0))
    # a music round: wicka-wicka, then a riff
    n=buf(.7); [put(n,brass(N(s),.7,1,.01),0,.5) for s in (57,60,64,69)]; put(n,bp(R.standard_normal(len(n)),500,5200),0,.30); tt=T(.62); pos=.30+.17*np.sin(2*np.pi*4.9*tt)*np.where(tt<.41,1,0)+np.where(tt>=.41,-.17*np.sin((tt-.41)/.21*np.pi*.95),0); sc=np.interp(np.clip(pos,0,.68)*SR,np.arange(len(n)),n); sp2=np.abs(np.gradient(pos)*SR); sc=bp(sc,350,6800)*np.clip(sp2/3.2,0,1.2)
    b=buf(3.0); put(b,lev(sc,-15),0,1.0); h=b; b=buf(3.0); q=.158; at=.66
    for k,(s,ln,g) in enumerate([(64,1,.8),(67,1,.8),(69,1.5,1),(72,.5,.7),(74,1,.85),(76,3.6,1)]): put(b,piano(N(s),max(.5,ln*q*1.5)),at,g*.8); put(b,piano(N(s-12),max(.5,ln*q*1.5)),at,g*.42); at+=ln*q
    for k in range(6): put(b,bp(click(18),1500,5200),.66+k*q*1.0+(q*.0),.55 if k%2 else .0)
    for k,s in enumerate((45,45,40,45)): put(b,sweep(.24,N(s)*1.25,N(s),.12,40),.66+k*q*1.5,.95)
    e=.66+5*q; [put(b,brass(N(s),.55),e,.34) for s in (57,61,64,69)]; put(b,timp(N(45),1.0),e,.7); put(b,cym(1.3),e,.6); b=h+lev(b,-19); save('rmus',room(b,.20,.9))
    # a picture round: snap, snap-snap, and a twinkle
    c=rd('camera'); b=buf(2.6); fast=np.interp(np.arange(0,len(c),1.16),np.arange(len(c)),c); put(b,c,0,1.0); put(b,fast,.34,.85); put(b,fast,.53,.95); h=lev(b,-20); b=buf(2.6)
    up=sweepnoise(.55,lambda u:1800+5200*u,lambda u:.35+0*u,lambda u:u**1.6*np.clip((1-u)*9,0,1)); up/=np.abs(up).max(); put(b,up,.42,.22)
    for i,s in enumerate((76,81,85,88,93,97,100)): put(b,modes(1.1,N(s),GLASS),.94+i*.062,.36); put(b,bell(N(s-12),1.2),.94+i*.062,.20)
    b=h+lev(b,-23); save('rpic',room(b,.24,1.1,7500))
main()
