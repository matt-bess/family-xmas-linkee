"""Marley's lick (24 Dec): three wet slurps, each one sliding up."""
import numpy as np
ns={}; exec(compile(open('/home/claude/snd/sfx.py').read().split("if __name__")[0],'sfx','exec'),ns); globals().update({k:v for k,v in ns.items() if not k.startswith('__')}); R=np.random.default_rng(5); ns['R']=R
b=np.zeros(int(1.5*SR))
for k,(t,d,g) in enumerate([(0,.19,1),(.27,.17,.85),(.52,.24,1)]):
    x=sweepnoise(d,lambda u:520+1900*u**1.4,lambda u:.38+0*u,lambda u:np.clip(u/.12,0,1)*np.clip((1-u)/.22,0,1)); x/=np.abs(x).max(); y=sweepnoise(d,lambda u:1500+3600*u,lambda u:.30+0*u,lambda u:np.clip(u/.2,0,1)*np.clip((1-u)/.2,0,1)); y/=np.abs(y).max()
    # little pops of spit
    for _ in range(9): put(b,sweep(.030,R.uniform(500,1100),R.uniform(1300,2400),.008,-14 if False else 60),t+R.uniform(0,d),R.uniform(.05,.16)*g)
    put(b,x,t,.8*g); put(b,y,t,.28*g); put(b,modes(.05,R.uniform(330,420),[(1,1,.012),(2.3,.4,.006)]),t+d*.94,.5*g)
save('lick',room(b,.12,.35,5200),.8)
