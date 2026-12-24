// Quick Shot: what Marley does at the table. node w78.mjs [tag] [tv size]
import{open}from'./wall.mjs';const tag=process.argv[2]||'w78',tvs=process.argv[3]||'1280x720';const g=await open({tvs,screens:'p1:390x844,p2:390x844,qm:390x844',lag:15,w:2500,h:1700});const W=ms=>g.pg.waitForTimeout(ms),shot=async(n,w='tv')=>{await(await g.pg.$('#'+w)).screenshot({path:`out/${tag}-${n}.jpg`,type:'jpeg',quality:88})};
const run=async(ms)=>{for(let t=0;t<ms;t+=250){await g.tv.evaluate(s=>SHOW.advance(s,1000/60),250);await W(100)}await g.tv.evaluate(()=>SHOW.draw())};
await g.pg.evaluate(()=>{__hub.nobots=true});await W(500);await g.act('start');await W(400);await g.tv.evaluate(()=>SHOW.skipIntro());await run(1500);await g.act('deal','d1');await run(3000);await g.act('flip');await g.act('next');await g.act('dead');await run(2500);
await g.act('duel','shot');await run(7000);await g.act('hhgo');await run(4500);await shot('sit');const D=async()=>(await g.G()).duel;let d=await D();console.log(d?.g,d?.ph,JSON.stringify(d?.o));
if(d?.ph==='pick'){await g.act('hhgo');await run(3000);d=await D()}
for(let i=0;i<3;i++){const id=d.o[i===1?1:0];await g.act('qsgot',id);await run(700);await shot('win'+i+'a');await run(700);await shot('win'+i+'b');await run(900);await shot('win'+i+'c');await run(1500)}
await shot('after');console.log([...new Set(g.errs.filter(e=>!/404|Allow attr|KHR_par/.test(e)))].slice(0,8).join('\n').slice(0,2500)||'no errors');await g.close();
