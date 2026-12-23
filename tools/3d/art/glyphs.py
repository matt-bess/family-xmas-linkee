"""Letter shapes for the 3D signs and big words, from Oswald Bold (OFL). Units: cap height = 1."""
import json, math
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from shapely.geometry import Polygon, MultiPolygon, LineString
from shapely.ops import unary_union
f=TTFont('/home/claude/set/fonts/Oswald-Bold.ttf'); gs=f.getGlyphSet(); cm=f.getBestCmap(); C=810.0
def contours(ch,steps=7):
    p=DecomposingRecordingPen(gs); gs[cm[ord(ch)]].draw(p); out=[]; cur=[]
    for op,a in p.value:
        if op=='moveTo': cur=[a[0]]
        elif op=='lineTo': cur.append(a[0])
        elif op=='qCurveTo':
            pts=list(a); p0=cur[-1]; off=pts[:-1]; end=pts[-1]
            for i,c in enumerate(off):
                e=end if i==len(off)-1 else ((c[0]+off[i+1][0])/2,(c[1]+off[i+1][1])/2)
                for k in range(1,steps+1):
                    t=k/steps; cur.append(((1-t)**2*p0[0]+2*t*(1-t)*c[0]+t*t*e[0],(1-t)**2*p0[1]+2*t*(1-t)*c[1]+t*t*e[1]))
                p0=e
        elif op=='curveTo':
            p0=cur[-1]; c1,c2,e=a
            for k in range(1,steps+1):
                t=k/steps; cur.append(tuple((1-t)**3*p0[i]+3*t*(1-t)**2*c1[i]+3*t*t*(1-t)*c2[i]+t**3*e[i] for i in(0,1)))
        elif op in('closePath','endPath'):
            if len(cur)>2: out.append([(x/C,y/C) for x,y in cur])
            cur=[]
    return out
def shape(ch):
    # even-odd style union: outer rings and holes by winding/containment
    rings=[Polygon(c).buffer(0) for c in contours(ch)]
    rings=sorted([r for r in rings if r.area>1e-5],key=lambda r:-r.area); res=None
    for r in rings:
        if res is None: res=r
        elif res.contains(r.representative_point()): res=res.difference(r)
        else: res=res.union(r)
    return res
def polys(g):
    if g is None or g.is_empty: return []
    gs_=[g] if isinstance(g,Polygon) else [q for q in g.geoms if isinstance(q,Polygon)]
    r=lambda ring:[round(v,4) for p in list(ring.coords)[:-1] for v in p]
    return [[r(q.exterior)]+[r(i) for i in q.interiors] for q in gs_]
text={}
for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!?'&.,-+×…":
    if ord(ch) not in cm: print('missing',ch); continue
    s=shape(ch); 
    if s is not None: s=s.simplify(.0025)
    text[ch]={'w':round(gs[cm[ord(ch)]].width/C,4),'p':polys(s)}
lines={'L':[[(149.5,748),(149.5,61)],[(149.5,61),(366,61)]],
 'I':[[(150.5,748),(150.5,61)]],
 'N':[[(124,748),(136,61)],[(128,742),(434,68)],[(426,748),(439,61)]],
 'K':[[(149.5,748),(149.5,61)],[(318,452),(460,748)],[(326,392),(462,61)]],
 'E':[[(149.5,748),(149.5,61)],[(149.5,748),(366,748)],[(149.5,425),(322,425)],[(149.5,61),(368,61)]]}
letters={}
for ch,segs in lines.items():
    s=shape(ch); inner=s.buffer(-.034,join_style=2)
    b=[]
    for a,c in segs:
        d=math.dist(a,c); n=max(1,round(d/98))
        for k in range(n+1):
            t=k/n; q=((a[0]+(c[0]-a[0])*t)/C,(a[1]+(c[1]-a[1])*t)/C)
            if all(math.dist(q,e)>.078 for e in b): b.append(q)
    x0,_,x1,_=s.bounds
    letters[ch]={'x0':round(x0,4),'w':round(x1-x0,4),'o':polys(s),'i':polys(inner),'b':[[round(v,4) for v in q] for q in b]}
    print(ch,letters[ch]['w'],len(b))
json.dump({'letters':letters,'text':text},open('/home/claude/v3/set/glyphs.json','w'),separators=(',',':'))
