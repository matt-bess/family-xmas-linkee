import json, glob, sys, random, re
cards=[]; seen={}
for f in sorted(glob.glob('/home/claude/quiz/pack*.txt')):
    cats={}; k=None
    for l in open(f, encoding='utf8'):
        l=l.strip()
        if not l: continue
        if l[0]=='@': k=l[1:]; cats[k]=[]; continue
        q,a=[x.strip() for x in l.split(' | ')]
        if q.lower() in seen: print('DUP',q)
        seen[q.lower()]=a
        cats[k].append([q,a])
    print(f,{k:len(v) for k,v in cats.items()})
    r=random.Random(f)
    cols=[cats[c] for c in ('GEO','ENT','HIS','ART','SCI','SPO')]
    for c in cols: r.shuffle(c)
    assert len({len(c) for c in cols})==1
    cards+= [{'l':'easy' if 'pack1' in f else 'tough' if ('pack4' in f or 'pack5' in f) else 'classic','q':list(x)} for x in zip(*cols)]
open('/home/claude/quiz/cards.json','w',encoding='utf8').write('[\n'+',\n'.join(json.dumps(c,ensure_ascii=False) for c in cards)+'\n]')
print(len(cards),'cards')
