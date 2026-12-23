// a full round on real-size screens: what everyone sees at each moment
import{open}from'./wall.mjs';const t0=Date.now(),T=()=>((Date.now()-t0)/1000).toFixed(1);
const g=await open({screens:'p1:390x844,p2:360x640,qm:390x844,qm2:1536x730',w:2760,h:1700});const all=async(n,l=['tv','p1','qm'])=>{for(const x of l)await g.shot(x,'s-'+n+'-'+x)};const w=ms=>g.pg.waitForTimeout(ms);
await w(1200);await all('start',['qm','qm2']);await g.act('start');await w(800);await g.pg.evaluate(async()=>{const b=__hub.bots[1];await __hub.write('teams/'+b.id,{name:b.name,col:b.col,voice:b.voice,pl:b.pl,at:Date.now(),vat:Date.now(),cat:Date.now()},false,b.id)});await w(1000);
await g.adv(6500);await all('lobby',['tv','p1','qm','qm2']);console.log(T(),'lobby',(await g.G()).phase);
await g.act('deal');await w(250);await g.adv(2600);await all('back',['tv','p1','qm']);
await g.act('flip');for(let i=0;i<4;i++)await g.act('next');await g.act('clue');await w(300);await g.adv(1800);await all('q4',['tv','p1','p2','qm','qm2']);console.log(T(),'q4');
const p1=g.p1;await p1.locator('#buzz').click();await w(500);await g.adv(1250);await all('buzz',['tv','p1','p2','qm','qm2']);console.log(T(),'buzz',(await g.G()).buzzer);
await g.adv(3200);await g.shot('tv','s-ans-tv');
await g.act('wrong');await w(400);await g.adv(1100);await all('wrong',['tv','p1','qm']);await g.adv(2600);await g.shot('tv','s-iced-tv');console.log(T(),'wrong');await w(2300);await g.shot('p1','s-iced-p1');
await g.buzz('tb');await w(400);await g.adv(4200);await g.act('right');await w(400);await g.adv(900);await all('right',['tv','p2','qm']);await w(4600);await g.adv(1500);await g.shot('tv','s-fly-tv');await g.adv(2500);await all('won',['tv','p1','p2','qm']);console.log(T(),'won',JSON.stringify((await g.G()).teams.tb.c));
console.log(g.errs.slice(0,20).join('\n')||'no errors');await g.close();
