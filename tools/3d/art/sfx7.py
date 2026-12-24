"""The alarm that goes off when Marley pinches a letter (24 Dec): a whistle, then a two-note siren."""
import numpy as np, sys
sys.argv=['x']; src=open('/home/claude/snd/sfx.py').read(); src=src.split("\nmain()")[0] if "\nmain()" in src else src.split("if __name__")[0]
ns={}; exec(compile(src,'sfx','exec'),ns); globals().update({k:v for k,v in ns.items() if not k.startswith('__')}); R=np.random.default_rng(9)
def lev(x,db): return x*(10**(db/20)/np.sqrt((x[np.abs(x)>np.abs(x).max()*.02]**2).mean()))
def main():
    d=2.5; n=int(d*SR); t=np.arange(n)/SR
    # nee-naw, nee-naw: two saws a fifth of a tone apart, through a horn-shaped filter
    f=np.where((t/.40).astype(int)%2==0,932.3,698.5); k=int(.012*SR); f=np.convolve(np.pad(f,(k,k),'edge'),np.ones(2*k+1)/(2*k+1),'valid'); ph=np.cumsum(f)/SR
    saw=lambda p:2*(p%1)-1; h=saw(ph)+saw(ph*1.006+.3)+.5*saw(ph*.5); h=bp(h,520,3600); h=np.tanh(h*1.8)*np.clip(t/.02,0,1)*np.interp(t,[0,1.95,2.42,2.5],[1,1,0,0])
    # a pea whistle, twice
    w=np.zeros(n)
    for a,l in ((0,.16),(.20,.42)):
        i=int(a*SR); m=int(l*SR); u=np.arange(m)/SR; tr=.5+.5*np.sin(2*np.pi*34*u); g=np.sin(2*np.pi*(2850*u+18*np.sin(2*np.pi*34*u)/6.28))*(.45+.55*tr); g+=.35*bp(R.standard_normal(m),2300,3600); w[i:i+m]+=g*np.clip(u/.01,0,1)*np.clip((l-u)/.03,0,1)
    b=lev(h,-19)+lev(w,-21); save('alarm',room(b,.16,.7,7000))
main()
