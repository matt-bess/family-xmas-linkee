"""Sounds for the crazy golf (24 Dec): the ball dropping in the cup, a skid on the ice, down the chimney, the toy train, a bouncy penguin,
bells, and the lights running up the big tree. Santa's ho ho ho is in golf/words.py."""
import numpy as np, sys, os
HERE=os.path.dirname(os.path.abspath(__file__)); sys.argv=['x']; src=open(HERE+'/sfx.py').read(); src=src.split("\nmain()")[0] if "\nmain()" in src else src.split("if __name__")[0]
ns={}; exec(compile(src,'sfx','exec'),ns); ns['OUT']=os.path.normpath(HERE+'/../../../3d/golfset')+'/'; globals().update({k:v for k,v in ns.items() if not k.startswith('__')}); R=np.random.default_rng(21)
def knock(f,d=.10,q=.02):
    """a hollow plastic knock"""
    t=T(d); return (np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*2.3*t)+.25*np.sin(2*np.pi*f*3.9*t))*np.exp(-t/q)+np.pad(click(4),(0,max(0,len(t)-len(click(4)))))[:len(t)]*.4
def hole():
    """one knock at a time, for a ball that really falls: the side of a deep plastic cup, and the bottom of it"""
    t=T(.34); b=np.sin(2*np.pi*(196+34*np.exp(-t/.012))*t)*np.exp(-t/.060)+.55*np.sin(2*np.pi*431*t)*np.exp(-t/.034)+.32*np.sin(2*np.pi*905*t)*np.exp(-t/.016)+.16*np.sin(2*np.pi*1730*t)*np.exp(-t/.008); c=click(5); b[:len(c)]+=c*.55
    save('plonk',room(b,.07,.34,4200))
    t=T(.16); b=np.sin(2*np.pi*705*t)*np.exp(-t/.015)+.5*np.sin(2*np.pi*1540*t)*np.exp(-t/.009)+.35*np.sin(2*np.pi*238*t)*np.exp(-t/.030); c=click(4); b[:len(c)]+=c*.45
    save('clack',room(b,.05,.22,5600))
def main():
    n=int(.62*SR); b=np.zeros(n)
    for a,f,g in ((0,760,1),(.075,600,.8),(.135,690,.62),(.185,640,.46),(.225,670,.34),(.26,650,.24),(.29,660,.16)): put(b,knock(f,.09,.016),a,g)
    put(b,lp(bp(R.standard_normal(int(.2*SR)),300,1600)*np.exp(-T(.2)/.05),1500),.0,.25); save('cup',room(b,.05,.25,5200))
    n=int(.9*SR); x=sweepnoise(.9,lambda u:3600-1700*u,lambda u:.5+0*u,lambda u:np.sin(np.pi*np.clip(u*1.02,0,1))**.7*(1-u*.4)); save('slide',room(x*.8,.05,.3,7000))
    n=int(1.55*SR); b=np.zeros(n); t=0
    while t<1.2: u=t/1.2; put(b,knock(300+260*u+R.uniform(-30,30),.10,.022),t,(1-.45*u)*R.uniform(.7,1)); t+=.05+.065*(1-u)*R.uniform(.7,1.3)
    put(b,sweepnoise(1.3,lambda u:900-420*u,lambda u:.6+0*u,lambda u:(1-u)**.6),0,.35); save('rattle',room(b,.16,.7,3600))
    n=int(.95*SR); t=T(.95); w=sum(np.sin(2*np.pi*f*t+.35*np.sin(2*np.pi*6.5*t))*g for f,g in ((988,.5),(1245,.45),(1480,.3)))*np.clip(t/.03,0,1)*(np.where(t<.24,1,np.where(t<.33,0,1)))*np.clip((.93-t)/.10,0,1); w+=bp(R.standard_normal(len(t)),1800,5200)*.10*(np.abs(w)>.02); save('toot',room(lp(w,5200),.10,.6,5200))
    t=T(.42); f=210*(1+1.5*np.exp(-t/.05))*(1+.10*np.sin(2*np.pi*17*t)*np.exp(-t/.18)); b=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/.13); b+=.35*np.sin(2*np.pi*np.cumsum(f*2.01)/SR)*np.exp(-t/.08); save('boing',room(b,.05,.25,5200))
    save('jingle',room(jingle(1.25,14),.08,.5,9000))
    # a ball rolling on carpet, two seconds that join up with themselves
    n=int(2.4*SR); x=bp(R.standard_normal(n),160,620)+.35*bp(R.standard_normal(n),620,2200); k=int(.4*SR); w=np.linspace(0,1,k); y=x[k:].copy(); y[-k:]=y[-k:]*np.sqrt(1-w)+x[:k]*np.sqrt(w); save('rolling',np.concatenate([y,y[:int(.4*SR)]]),trim=False,fade=.001)
    d=2.7; b=np.zeros(int((d+1)*SR)); S=[60,62,64,67,69,72,74,76,79,81,84,86,88,91,93,96]
    for i in range(46): u=i/45; m=S[min(len(S)-1,int(u*len(S)))]+(12 if i%3==2 else 0); put(b,bell(N(m),1.1),u**.92*d,.16+.12*u)
    put(b,sweepnoise(d,lambda u:900+6500*u**1.6,lambda u:.8+0*u,lambda u:u**2.2),0,.22); save('rise',room(b,.18,1.2,8000))
if os.environ.get('ONLY')!='hole': main()
hole()
