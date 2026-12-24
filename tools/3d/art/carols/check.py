import sys, json, numpy as np, soundfile as sf, scipy.signal as sg, subprocess, os
sys.path.insert(0,'/home/claude/pno'); import make_songs as K; from songs import S, ORDER
NM='C C# D Eb E F F# G Ab A Bb B'.split()
for k in (sys.argv[1:] or ORDER):
    s=S[k]; mels=s['mel'] if isinstance(s['mel'],list) else [s['mel']]; chs=s['ch'] if isinstance(s['ch'],list) else [s['ch']]; bad=[]
    for p,(m,c) in enumerate(zip(mels,chs)):
        M=[(K.pitch(x.split(':')[0]),float(x.split(':')[1])) for x in m.split() if x!='|']; C=[]; b=0
        for x in c.split():
            if x=='|': continue
            n,d=x.split(':'); C.append((b,b+float(d),n)); b+=float(d)
        b=-(s['pick'] if p==0 else 0)
        for n,d in M:
            if b>=0:
                ch=next((z for z in C if z[0]-1e-6<=b<z[1]-1e-6),None)
                if ch:
                    r,iv=K.chord(ch[2]); 
                    if (n-r)%12 not in iv and d>=1 and abs(b-round(b))<.01: bad.append(f"{p}:bar{int(b//s['beats'])+1}.{b%s['beats']+1:.0f} {NM[n%12]} over {ch[2]}")
            b+=d
    # does the recording follow the chords?
    f=K.TMP+k+'.wav'; r=''
    if os.path.exists(f):
        y,sr=sf.read(f); y=y.mean(1); A=json.load(open(K.OUT+k+'.json')); B=A['B']; hop=2048; F,T,Z=sg.stft(y,sr,nperseg=8192,noverlap=8192-hop); P=np.abs(Z)**1; mid=69+12*np.log2(np.maximum(F,20)/440); use=(mid>40)&(mid<84); pc=np.round(mid).astype(int)%12; chroma=np.stack([P[use&(pc==q)].sum(0) for q in range(12)]); cs=[]; at=A['start']
        for w,tr,lv in s['secs']:
            c=chs[(s.get('parts') or [0]*9)[w]]
            for x in c.split():
                if x=='|': continue
                n,d=x.split(':'); d=float(d)*B; i=(T>=at+.05)&(T<at+d-.02); at+=d
                if i.sum()<1: continue
                v=chroma[:,i].mean(1); r0,iv=K.chord(n); t=np.zeros(12); t[[(r0+tr+j)%12 for j in iv]]=1; cs.append((v[t>0].sum()/v.sum()))
        e=np.abs(y); on=sg.lfilter([.02],[1,-.98],e); r=f"chord share of the sound {np.mean(cs)*100:.0f}% (lowest {min(cs)*100:.0f}%), peak {np.abs(y).max():.2f}, last sound {np.where(e>.003)[0][-1]/sr:.1f}s of {A['end']:.1f}"
    print(k,r,'|',', '.join(bad[:14]))
