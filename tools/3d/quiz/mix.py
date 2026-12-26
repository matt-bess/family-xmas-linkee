import json,random,collections
C=['GEO','ENT','HIS','ART','SCI','SPO']
# share of players likely to know it: 1 nearly all, 2 most, 3 about half, 4 a few
R={1:{'GEO':'1233121313 1322222332 1121232111 2113222422 1232311432','ENT':'3343322122 4112132121 3121121211 1222123121 2311331213','HIS':'2112111113 2212121212 1113232122 3313211113 2222211113','ART':'4111112241 3131211212 1232212222 1221222333 2221231312','SCI':'3211211121 2331121212 1112211112 2121211212 3322113122','SPO':'2222431212 1111121111 2121112211 1121211111 1222111312'},
2:{'GEO':'4444333433 3433333223 3433213422 2442433442 2334424444','ENT':'3343232332 1223233212 3132122442 3232144123 2132322124','HIS':'4323233232 3324323223 3443332444 2334333332 4323232344','ART':'4432342343 2423233342 3333243234 1333332244 3243422444','SCI':'4324232322 2413232341 3342213422 3434334343 3433234333','SPO':'4432223422 3324323222 3243414312 1231223331 2434232412'},
3:{'GEO':'3433224114 2242331221 1332322242 2232431222 3312333222','ENT':'2111323134 2232113211 1122232131 1211211121 2311141111','HIS':'1333211121 1233321331 3133222333 1212221321 3322222421','ART':'3134233333 3214121234 1332321322 1443443222 3233424434','SCI':'1234221323 1321313321 2244311121 3332121313 1234242342','SPO':'1112241113 4221114221 2111111212 1111314113 1223334211'},
4:{'GEO':'3424423434 2333133423 23344','ENT':'2332233433 2222331231 22313','HIS':'3433331434 2441341232 42323','ART':'4331442423 2441334331 43244','SCI':'2432332444 4323314424 24414','SPO':'2232313121 1331443233 31343'},
5:{'GEO':'2332341344 4333142332 34142','ENT':'1242213121 2232232213 11121','HIS':'2221432224 4414341234 13332','ART':'3133333223 3134421224 33422','SCI':'3324113224 4332132341 13131','SPO':'1122123122 1312121323 22233'}}
P={c:[] for c in C}
def load(f):
    d={};k=None
    for l in open(f,encoding='utf8'):
        l=l.strip()
        if not l:continue
        if l[0]=='@':k=l[1:];d[k]=[]
        else:d[k].append([x.strip() for x in l.split(' | ')])
    return d
for p in R:
    d=load(f'pack{p}.txt')
    for c in C:
        r=R[p][c].replace(' ','');assert len(r)==len(d[c]),(p,c,len(r),len(d[c]))
        P[c]+=[(q,a,int(x)) for (q,a),x in zip(d[c],r)]
for f in('new.txt','hard.txt'):
  for c,v in load(f).items():P[c]+=[(q,a,int(x)) for q,a,x in v]
rnd=random.Random(2026);T={}
print('all',{c:dict(sorted(collections.Counter(x[2] for x in P[c]).items())) for c in C})
N=100;Q={4:55,3:29,2:16};pick={}
for c in C:
    out=[];ans=set()
    for k in (4,3,2):
        v=[x for x in P[c] if x[2]==k];rnd.shuffle(v);m=0
        for x in v:
            a=x[1].split('(')[0].strip().lower()
            if m<Q[k] and a not in ans:out.append(x);ans.add(a);m+=1
        if m<Q[k]:print(c,k,'short',Q[k]-m)
    assert len(out)==N,(c,len(out));rnd.shuffle(out);pick[c]=out
cards=[[pick[c][i] for c in C] for i in range(N)]
import re
W=lambda s:set(re.findall(r'[a-z]{5,}',s.lower()))
def cost(k):
    s=sum(x[2] for x in k);l=[x[2] for x in k];z=(s-MEAN)**2+3*(l.count(4)>4)+3*(l.count(4)<3)+3*(2 not in l)
    for i in range(6):
        for j in range(6):
            if i!=j and W(k[i][1].split('(')[0])&W(k[j][0]+k[j][1]):z+=5
    return z
MEAN=sum(x[2] for k in cards for x in k)/N
co=[cost(k) for k in cards]
for _ in range(60000):
    a,b=rnd.sample(range(N),2);i=rnd.randrange(6)
    A,B=cards[a][:],cards[b][:];A[i],B[i]=B[i],A[i];x,y=cost(A),cost(B)
    if x+y<=co[a]+co[b]:cards[a],cards[b]=A,B;co[a],co[b]=x,y
n=collections.Counter(x[2] for k in cards for x in k);print('used',{k:f'{100*v/N/6:.0f}%' for k,v in sorted(n.items())},'mean',round(MEAN,2))
print('card totals',dict(sorted(collections.Counter(sum(x[2] for x in k) for k in cards).items())),'hard per card',dict(collections.Counter([x[2] for x in k].count(4) for k in cards)),'clashes',sum(c>=5 for c in co))
json_cards=[{'l':'mix','q':[[x[0],x[1]] for x in k]} for k in cards]
open('/home/claude/quiz/cards.json','w',encoding='utf8').write('[\n'+',\n'.join(json.dumps(c,ensure_ascii=False) for c in json_cards)+'\n]')
for k in cards[:2]:print([(x[0],x[1],x[2]) for x in k])
