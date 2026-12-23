"""Things to throw (and a Santa hat): built as coloured meshes, shared by the TV (treats.bin) and the phones' path-traced icons."""
import bpy, numpy as np, json, math
rng=np.random.default_rng(3)
def n3(p,s=1,seed=0):
    from mathutils import noise,Vector
    return np.array([noise.noise(Vector((*(q*s),))+Vector((seed*3.7,seed*1.3,seed*7.1))) for q in p])
def hexc(h): h=h.lstrip('#'); return np.array([int(h[i:i+2],16)/255 for i in(0,2,4)])
def grid(nu,nv,wrapu=False):
    f=[]
    W=nu+1
    for j in range(nv):
        for i in range(nu):
            a=j*W+i; f+=[(a,a+1,a+W+1),(a,a+W+1,a+W)]
    return np.array(f)
def smoothn(v,f,weld=True):
    n=np.zeros_like(v); a,b,c=v[f[:,0]],v[f[:,1]],v[f[:,2]]; fn=np.cross(b-a,c-a)
    for k in range(3): np.add.at(n,f[:,k],fn)
    if weld:
        key=np.round(v,4); _,inv=np.unique(key,axis=0,return_inverse=True); m=np.zeros((inv.max()+1,3)); np.add.at(m,inv.ravel(),n); n=m[inv.ravel()]
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
def join(parts):
    V,F,C,R=[],[],[],[]; o=0
    for v,f,c,r in parts:
        V.append(v);F.append(f+o);C.append(np.broadcast_to(c,(len(v),3)));R.append(np.full(len(v),r)); o+=len(v)
    V=np.concatenate(V);F=np.concatenate(F);C=np.concatenate(C);R=np.concatenate(R); return V,F,C,R
def sphere(nu=48,nv=28):
    u=np.linspace(0,2*np.pi,nu+1);t=np.linspace(-np.pi/2,np.pi/2,nv+1);T,U=np.meshgrid(t,u,indexing='ij')
    return np.stack([np.cos(T)*np.cos(U),np.cos(T)*np.sin(U),np.sin(T)],-1).reshape(-1,3),grid(nu,nv),U.ravel(),T.ravel()
def rot(ax,a):
    ax=np.array(ax,float);ax/=np.linalg.norm(ax);K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]);return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K
def leafy(nm,base,vein,cx,sp,r0,seed):
    n=20;g=np.linspace(-1,1,n+1);V,U=np.meshgrid(g,g,indexing='ij');u,v=U.ravel(),V.ravel()
    w=np.sqrt(np.clip(1-((v-.12)/1.12)**2,0,1))*.98+.02; a=u*w*.98; b=v*1.12
    r=r0+.05*np.abs(u)**4+.05*np.clip(v,0,1)**4+.012*np.sin(v*9+np.abs(u)*6)
    p=np.stack([np.sin(a)*np.cos(b),np.cos(a)*np.cos(b),np.sin(b)],-1)*r[:,None]
    rib=np.exp(-(u*w/.045)**2); side=np.exp(-(np.sin((v*4.2-np.abs(u)*2.2)*np.pi)/.22)**2)*(1-np.abs(u))**.4*.6
    k=np.clip(rib+side,0,1)[:,None]; c=base*(1-k)+vein*k; c=c*(1-.28*np.abs(u)**3)[:,None]*(1-.12*(v<-.6))[:,None]
    return p@(rot((0,0,1),cx)@rot((1,0,0),sp)).T,grid(n,n),np.clip(c,0,1),.42
def sprout():
    P=[]; s,f,_,_=sphere(36,20); P.append((s*.9,f,hexc('#5d8f2b'),.5))
    for k in range(9): P.append(leafy('',hexc(['#6ea333','#7db23d','#639a2e'][k%3]),hexc('#cfe89a'),k*2.4,.18-.05*(k%4),.93+.012*(8-k),k))
    v,f,_,_=sphere(20,10); P.append((v*np.array([.26,.26,.12])+np.array([0,0,-.93]),f,hexc('#e6e6c0'),.6)); return join(P)
def pie():
    P=[];N=96;pr=[(0,-.42),(.70,-.42),(.74,-.38),(.98,.16),(1.02,.2),(1.0,.26),(.93,.27)]
    a=np.linspace(0,2*np.pi,N+1);V=[]
    for r,z in pr: fl=1+.032*np.cos(a*24)*(r>.72); V.append(np.stack([r*fl*np.cos(a),r*fl*np.sin(a),np.full_like(a,z)],-1))
    V=np.concatenate(V);P.append((V,grid(N,len(pr)-1),hexc('#c98f45')*(1+.08*rng.standard_normal((len(V),1))),.62))
    rr=np.linspace(0,.95,14);V=np.concatenate([np.stack([r*np.cos(a),r*np.sin(a),np.full_like(a,.25+.09*(1-(r/.95)**2)+.02*np.cos(a*24)*(r>.88))],-1) for r in rr]); d=n3(V,5,2); c=hexc('#e2ad62')*(1+.12*n3(V,3,1))[:,None]; s=np.clip((d-.02)*4,0,1)[:,None]*.85; P.append((V,grid(N,13)[:,::1],c*(1-s)+s*np.array([1,.99,.97]),.7))
    st=[];K=10
    for z in(.35,.44):
        for k in range(K): R=.5 if k%2==0 else .23; q=np.pi/2+k*np.pi/5; st.append((R*np.cos(q),R*np.sin(q),z))
    st=np.array(st+[(0,0,.46)]);f=[]
    for k in range(K): j=(k+1)%K; f+=[(k,j,K+j),(k,K+j,K+k),(K+k,K+j,2*K)]
    f=np.array(f);sv=st[f].reshape(-1,3);P.append((sv,np.arange(len(sv)).reshape(-1,3),hexc('#d2974c'),.55)); return join(P)
def holly(z):
    P=[]
    for sgn in(-1,1):
        n=14;t=np.linspace(0,1,n+1);S=np.array([-1,0,1]);T,U=np.meshgrid(t,S,indexing='ij');w=.17*np.sin(np.pi*np.clip(T,.02,.98))**.8*(1+.42*np.cos(T*np.pi*6)); x=sgn*(.06+T*.62);y=U*w;zz=z+.10*np.sin(T*2.6)-.12*T*T+.05*np.abs(U)
        v=np.stack([x,y,zz],-1).reshape(-1,3);f=grid(2,n); P.append((v,f if sgn>0 else f[:,::-1],hexc('#1f7a34'),.3)); P.append((v-np.array([0,0,.012]),f[:,::-1] if sgn>0 else f,hexc('#145224'),.4))
    for q in range(3): s,f,_,_=sphere(18,10); P.append((s*.105+np.array([.12*math.cos(q*2.1),.12*math.sin(q*2.1),z+.1]),f,hexc('#d3141f'),.16))
    return P
def pud():
    P=[];s,f,u,t=sphere(60,34); d=n3(s,2.4,3); v=s*(1+.035*n3(s,7,5))[:,None]; c=hexc('#4a2413')*(1+.35*d)[:,None]; k=(n3(s,9,9)>.38)[:,None]; c=np.where(k,hexc('#1c0c06'),c); P.append((v*np.array([1,1,.94]),f,np.clip(c,0,1),.38))
    N=90;a=np.linspace(0,2*np.pi,N+1);J=16;V=[]
    low=.62+.34*np.maximum(0,np.sin(a*3.5+.6))**2+.26*np.maximum(0,np.sin(a*5+2.2))**3+.06*np.sin(a*2); low[-1]=low[0]
    for j in range(J+1): th=low*(j/J); rr=1.035+.028*math.sin(min(1,j/J*1.0)*np.pi*.5)-(.05 if j==J else 0); V.append(np.stack([rr*np.sin(th)*np.cos(a),rr*np.sin(th)*np.sin(a),rr*.95*np.cos(th)],-1))
    P.append((np.concatenate(V),grid(N,J)[:,::-1],hexc('#fff8ec'),.28)); P+=holly(1.0); return join(P)
def sats():
    P=[];s,f,u,t=sphere(64,38);d=n3(s,16,4); v=s*(1+.012*d)[:,None]*np.array([1,1,.84]); v[:,2]-=.13*np.exp(-((s[:,2]-1)/.05)**2); c=hexc('#f58a16')*(1+.10*n3(s,2,2)+.05*d)[:,None]; P.append((v,f,np.clip(c,0,1),.34))
    n=16;tt=np.linspace(0,1,n+1);S=np.linspace(-1,1,5);T,U=np.meshgrid(tt,S,indexing='ij');w=.2*np.sin(np.pi*np.clip(T,.01,.99))**.9;v=np.stack([.04+T*.78,U*w,.76+.22*np.sin(T*2.3)-.05*T+.05*np.abs(U)],-1).reshape(-1,3);fg=grid(4,n);k=np.exp(-(U.ravel()/.12)**2)[:,None]; c=hexc('#3f8f35')*(1-k)+hexc('#9ccf6a')*k; P+=[(v,fg,c,.35),(v-np.array([0,0,.01]),fg[:,::-1],hexc('#2c6a28'),.5)]
    s,f,_,_=sphere(12,8);P.append((s*np.array([.06,.06,.09])+np.array([0,0,.74]),f,hexc('#5a6b2a'),.7)); return join(P)
def snow():
    s,f,_,_=sphere(48,30);d=n3(s,2.2,1)*.10+n3(s,6,2)*.05+n3(s,14,3)*.02; c=np.clip(.93+.5*d,0,1)[:,None]*np.array([.95,.98,1.0]); return join([(s*(1+d)[:,None],f,c,.9)])
def hat():
    P=[];n=26;m=36;V=[];cx=lambda t:np.array([.95*t**1.7*1.05,0,1.15*math.sin(min(t*2.05,np.pi*.93))*1.0]);a=np.linspace(0,2*np.pi,m+1)
    pts=[cx(k/n) for k in range(n+1)]
    for k in range(n+1):
        t=k/n; p=pts[k]; d=pts[min(n,k+1)]-pts[max(0,k-1)]; d/=np.linalg.norm(d); e1=np.array([0,1,0.]); e2=np.cross(d,e1); r=.74*(1-t)**.72+.055; r*=1+.0
        V.append(p+r*(np.cos(a)[:,None]*e2*(-1)+np.sin(a)[:,None]*e1))
    V=np.concatenate(V); c=hexc('#c41226')*(1+.15*n3(V,3,2))[:,None]; P.append((V,grid(m,n),np.clip(c,0,1),.75))
    k=48;j=14;A,B=np.meshgrid(np.linspace(0,2*np.pi,k+1),np.linspace(0,2*np.pi,j+1));q=np.stack([(.78+.155*np.cos(B))*np.cos(A),(.78+.155*np.cos(B))*np.sin(A),.17*np.sin(B)],-1).reshape(-1,3);nn=q/np.linalg.norm(q,axis=1,keepdims=True);q=q*(1+.05*n3(q,7,1))[:,None]; P.append((q,grid(k,j),hexc('#fbf7f0'),.95))
    s,f,_,_=sphere(26,16); P.append((s*.2*(1+.12*n3(s,5,1))[:,None]+pts[-1]+np.array([.05,0,-.08]),f,hexc('#fbf7f0'),.95)); return join(P)
ITEMS=dict(sprout=sprout,snow=snow,pie=pie,sats=sats,pud=pud,hat=hat)
def build():
    out={}
    for k,fn in ITEMS.items():
        v,f,c,r=fn(); out[k]=(v,f,np.clip(c,0,1),r,smoothn(v,f))
    return out
if __name__=='__main__':
    A=build(); blob=b''; J={}
    for k,(v,f,c,r,n) in A.items():
        lin=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
        J[k]={'o':len(blob),'n':len(v),'i':len(f)*3}
        blob+=v[:,[0,2,1]].astype('<f4').__mul__(np.array([1,1,-1],'<f4')).astype('<f4').tobytes()
        nn=n[:,[0,2,1]]*np.array([1,1,-1]); q=np.zeros((len(v),4),'i1'); q[:,:3]=np.round(nn*127); blob+=q.tobytes()
        q=np.zeros((len(v),4),'u1'); q[:,:3]=np.round(lin**.5*255); q[:,3]=np.round(r*255); blob+=q.tobytes(); blob+=f.astype('<u2').tobytes()
        if len(blob)%4: blob+=b'\0'*(4-len(blob)%4)
        print(k,len(v),len(f))
    open('/home/claude/v3/set/treats.bin','wb').write(blob); json.dump(J,open('/home/claude/v3/set/treats.json','w')); print(len(blob))
