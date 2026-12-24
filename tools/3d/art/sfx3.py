"""Quick Shot's sounds: a chocolate coin sliding off, the glass, and the shot going down."""
import sys; sys.path.insert(0,'/home/claude/snd')
from sfx2 import *
def main3():
    b=np.zeros(int(.75*SR)); n=int(.15*SR); put(b,bp(R.standard_normal(n),900,5200)*np.sin(np.pi*np.linspace(0,1,n))**1.6,0,.42)
    for at,f,g in ((.13,3150,1.0),(.205,3720,.72),(.262,3420,.42)): put(b,modes(.42,f,[(1,1,.13),(1.52,.62,.10),(2.31,.42,.07),(3.17,.25,.05)]),at,g); put(b,bp(click(5),2500,9000),at,.45)
    save('coin',room(b,.10,.35),peak=.75)
    b=np.zeros(int(1.0*SR))
    for k,s in enumerate((79,84,88,91)): put(b,bell(N(s),.7,GLASS),k*.055,.6)
    put(b,modes(.5,3300,[(1,1,.16),(1.52,.6,.12),(2.31,.4,.08)]),.02,.6); save('coins',room(b,.14,.6),peak=.8)
    b=np.zeros(int(.8*SR)); put(b,modes(.6,2350,[(1,1,.26),(2.76,.62,.17),(5.4,.34,.08),(8.9,.15,.04)]),0,1); put(b,bp(click(4),3000,11000),0,.5); save('clink',room(b,.12,.45),peak=.7)
    # glug, glug, glug… aaah
    b=np.zeros(int(2.0*SR))
    for k,(at,f0) in enumerate(((0,250),(.21,235),(.42,215))):
        m=int(.115*SR); u=np.linspace(0,1,m); f=f0*(1+.95*u**1.6); y=np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*u)**.8; y+=.25*np.sin(4*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*u); put(b,y,at,1); put(b,bp(R.standard_normal(m),300,1400)*np.sin(np.pi*u)**2,at,.16)
    n=int(.82*SR); u=np.linspace(0,1,n); f=205*(1.12-.42*u); y=voice(f,.010,0,.22,1.15); y=formant(y,[(780,1),(1230,.62),(2650,.22),(3500,.12)],[130,150,260,340])*np.clip(u/.10,0,1)*np.clip((1-u)/.55,0,1)**1.3; put(b,y/np.abs(y).max(),.80,.85); save('gulp',room(b,.12,.45),peak=.85)
if __name__=='__main__': main3()
