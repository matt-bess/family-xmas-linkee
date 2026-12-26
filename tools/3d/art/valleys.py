"""Two Welsh Valleys LINKEE shouts (26 Dec 2026): Kokoro TTS as in make_voices2.py, with the words spelt out in sounds and the up-and-down tune of the
Valleys put on afterwards: the stressed syllable's low, and the one after it goes up."""
import sys; sys.path.insert(0,'.')
import make_voices2 as mv, numpy as np, pyworld as pw, scipy.signal as sg
from make_voices2 import *
def lilt(x,wide=1.45,sw=3.2,rate=2.9,ph=0,st=1.08,form=1.0,end=3):
    fp=5.0; f0,t=pw.harvest(x,SR,f0_floor=70,f0_ceil=700,frame_period=fp); sp=pw.cheaptrick(x,f0,t,SR); ap=pw.d4c(x,f0,t,SR); n=len(f0); m=int(n*st); i=np.clip(np.linspace(0,n-1,m).round().astype(int),0,n-1); f=f0[i]; v=f>0; me=np.exp(np.log(f[v]).mean()); T=np.arange(m)*fp/1000; L=T[-1]
    g=np.where(v,me*np.exp(np.log(np.where(v,f,me)/me)*wide)*2**((sw*np.sin(2*np.pi*rate*T+ph)+end*np.clip((T-L+.45)/.45,0,1))/12),0); s1=sp[i]
    if form!=1: k=np.arange(s1.shape[1]); s1=np.stack([np.interp(k/form,k,r) for r in s1])
    y=pw.synthesize(g.astype(float),np.ascontiguousarray(s1),np.ascontiguousarray(ap[i]),SR,fp); return y/np.abs(y).max()
# he can't believe it
a=tts('ˈəʊ, ðɛəz lˈəːvliː! lˈɪːŋkˌiː, mˈən!','bm_george',.98,True); a=lilt(a); b=bus(); b=put(b,speak(a),.05,1,0); save('valleys',hall(b,.5,.14),3.4)
a=tts('lˈɪːŋkˌiː! tˈɪːdiː, ðˈat ɪz!','bf_emma',.95,True); a=lilt(a,1.4,3.4,2.7,.6,1.08,1.05); b=bus(); b=put(b,speak(a),.05,1,0); save('nan',hall(b,.5,.14),3.4)
