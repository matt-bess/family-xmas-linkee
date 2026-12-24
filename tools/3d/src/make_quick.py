"""quick.txt (one "question|answer" on each line) into quick.json. The game remembers which have been asked by their line number,
   so change a question where it stands and add new ones at the end."""
import json,os,re,sys
H=os.path.dirname(os.path.abspath(__file__)); out=sys.argv[1] if len(sys.argv)>1 else os.path.join(H,'..','quick.json')
L=[l.rstrip('\n') for l in open(os.path.join(H,'quick.txt'),encoding='utf-8') if l.strip()]; Q=[l.split('|') for l in L]
assert all(len(q)==2 and q[0].strip() and q[1].strip() for q in Q),[q for q in Q if len(q)!=2]
seen={}
for n,(q,a) in enumerate(Q,1):
    k=re.sub(r'[^a-z0-9]','',q.lower()); assert k not in seen,(n,seen[k],q); seen[k]=n
    if len(q)>62: print('long',n,len(q),q)
json.dump(Q,open(out,'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':')); print(len(Q),'questions')
