"""Marley joining in: a long howl. (3d/gsfx/howl.mp3)"""
import sys; sys.path.insert(0,'/home/claude/snd')
import numpy as np, sfx, sfx2; from sfx import *; sfx.OUT='/home/claude/v3/gsfx/'
import inspect
def main():
    d=2.35; n=int(d*SR); t=np.arange(n)/SR; u=t/d
    f=np.interp(u,[0,.10,.24,.55,.80,1],[300,430,560,545,470,330])*(1+.012*np.sin(2*np.pi*5.1*t)*np.clip(u*3,0,1)); ph=2*np.pi*np.cumsum(f*(1+.004*np.random.default_rng(3).standard_normal(n).cumsum()*0))/SR
    x=sum(np.sin(ph*h+h*.7)*np.exp(-(h-1)*.42) for h in range(1,15)); br=bp(np.random.default_rng(4).standard_normal(n),700,3800)*.35
    y=x*.8+br*np.abs(np.sin(ph/2)); y=.55*y+1.1*bp(y,420,980)+.6*bp(y,1300,2300)+.2*bp(y,2800,4200); e=np.clip(u/.09,0,1)**1.4*np.clip((1-u)/.28,0,1)**1.2; y*=e
    save('howl',room(y,.30,.9,4800),.7,fade=.1)
main()
