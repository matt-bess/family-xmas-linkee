"""Sounds for the side games (3d/gsfx/*.mp3), made from nothing like the rest: bat on ball, ball on court, a bauble going, a hat going off."""
import sys; sys.path.insert(0,'/home/claude/snd')
import numpy as np, sfx
from sfx import *
sfx.OUT='/home/claude/v3/gsfx/'; R=np.random.default_rng(24); sfx.R=R
def buf(d): return np.zeros(int(d*SR))
def knock(f,d=.16,body=.8,crack=.5,dc=.020):
    """a pickleball bat: a stiff board with a hollow middle, so a short, high, woody pock"""
    x=buf(d); put(x,modes(d,f,[(1,1,dc),(1.52,.55,dc*.75),(2.31,.34,dc*.5),(3.4,.18,dc*.35),(.27,body,dc*1.7),(.52,.35,dc*1.2)]),0); put(x,bp(click(5),1800,8000),0,crack*2.2); put(x,lp(click(9),700),0,1.4*body); return x
def main():
    save('pock',room(knock(1180),.16,.35,6500,.004),.9); save('dink',room(knock(930,.14,.55,.22,.017),.14,.3,4500,.004),.7)
    x=knock(1330,.30,1.15,1.1,.022); put(x,sweep(.22,240,75,.07,26),0,1.2); put(x,bp(click(30),1400,9000),.001,.7); save('smash',room(x,.24,.6,7000,.005),.95)
    # a hollow plastic ball on a hard court, softened by a dusting of snow
    x=buf(.13); put(x,modes(.13,640,[(1,1,.014),(1.7,.5,.010),(2.6,.25,.007),(.35,.7,.02)]),0); put(x,lp(click(6),2600),0,1.1); save('tok',room(x,.12,.25,3800,.004),.75)
    # the net: cord, canvas, and the tinsel along the top
    d=.75; x=sweepnoise(d,lambda u:900-420*u,lambda u:.9+0*u,lambda u:np.clip(u/.012,0,1)*np.exp(-u*9)); x/=np.abs(x).max(); y=buf(d); put(y,x,0,.8); put(y,modes(.3,150,[(1,1,.05),(1.6,.5,.04)]),0,.9)
    for k in range(26): put(y,modes(.16,R.uniform(5200,10500),[(1,1,R.uniform(.015,.05))]),abs(R.normal(.03,.12)),R.uniform(.03,.10))
    save('net',room(y,.16,.4),.8)
    # a few people clapping, some in gloves
    d=2.1; L,Q=buf(d),buf(d)
    for p in range(11):
        r=R.uniform(3.6,5.2); f=R.uniform(850,1700); g=R.uniform(.35,1); pan=R.uniform(.1,.9); mit=R.random()<.4; t=R.uniform(0,.25); end=R.uniform(1.2,1.85)
        while t<end:
            n=click(R.uniform(9,16)); c=lp(n,650)*1.6 if mit else bp(n,f*.7,f*2.3)*1.5+lp(n,500)*.35; a=g*R.uniform(.7,1)*np.clip((end+.25-t)/.6,0,1); put(L,c,t,a*np.cos(pan*np.pi/2)); put(Q,c,t,a*np.sin(pan*np.pi/2)); t+=1/r*R.uniform(.92,1.08)
    e=room(L+Q,.35,.7,4200)*.22; n=e.shape[1]; save('clap',np.stack([pad(L,n),pad(Q,n)])+e,.85)
    # a glass bauble: a crack, then the bits
    d=1.0; x=buf(d); put(x,hp(click(14),2600),0,1.5); put(x,modes(.35,2350,[(1,1,.045),(1.37,.8,.035),(1.93,.7,.03),(2.71,.6,.022),(3.6,.4,.015)]),0,.8)
    for k in range(46): t=.015+R.exponential(.13); put(x,modes(.30,R.uniform(3200,9800),[(1,1,R.uniform(.012,.055)),(1.47,.5,.012)]),t,R.uniform(.08,.34)*np.exp(-t*2.2))
    save('glass',room(x,.18,.6,9000),.85)
    # out of the hat: a cork, a puff
    x=buf(.55); put(x,sweep(.45,430,95,.085,30),0,1.3); put(x,sweepnoise(.4,lambda u:700-380*u,lambda u:.8+0*u,lambda u:np.clip(u/.02,0,1)*np.exp(-u*8))*6,.004,.35); put(x,lp(click(10),1500),0,1.2); save('toomp',room(x,.18,.5,3500),.9)
    # a referee's whistle, with a pea in it
    d=.62; t=T(d); tr=.5+.5*np.sign(np.sin(2*np.pi*31*t)); f=2280+140*(tr-.5)+30*np.sin(2*np.pi*4*t); ph=2*np.pi*np.cumsum(f)/SR; y=(np.sin(ph)+.35*np.sin(2*ph)+.12*np.sin(3*ph)+.55*np.sin(ph*1.19))*(.62+.38*lp(tr,120)); y+=bp(R.standard_normal(len(t)),1800,6500)*.18; y*=np.clip(t/.012,0,1)*np.clip((d-t)/.05,0,1); save('whistle',room(y,.25,.7,6000),.6)
main()
