// between cards: the card and the shelves go away, everybody plays on the rug, then the next card's dealt. node w74.mjs [tag] [tv size]
import{open}from'./wall.mjs';const tag=process.argv[2]||'w74',tvs=process.argv[3]||'1280x720';const g=await open({tvs,screens:'p1:390x844,p2:390x844,qm:390x844',lag:25,w:2500,h:1700});const W=ms=>g.pg.waitForTimeout(ms),shot=async(n,w='tv')=>{await(await g.pg.$('#'+w)).screenshot({path:`out/${tag}-${n}.jpg`,type:'jpeg',quality:86})};
/* the show runs by hand, but the phones and the question master don't, so keep the two roughly together */
const run=async(ms,step=250)=>{for(let t=0;t<ms;t+=step){await g.tv.evaluate(s=>SHOW.advance(s,1000/60),step);await W(step*.7)}await g.tv.evaluate(()=>SHOW.draw())};
await g.pg.evaluate(()=>{__hub.nobots=true});await W(500);await g.act('start');await W(400);await g.tv.evaluate(()=>SHOW.skipIntro());await g.act('qmset','nick');await W(500);await run(3000);
const ids=Object.keys((await g.G()).teams);await g.act('deal','d1');await run(3500);await g.act('flip');await g.act('next');await run(1000);await g.buzz(ids[0]);await run(1500);await g.act('right');await run(5000);await shot('1-won');await run(6500);await shot('2-rest');await shot('2-phone','p1');await run(2500);await shot('3-rest');
await g.tv.evaluate(([a,b])=>{SHOW.fire('throw',{k:'snow',to:b,from:a});SHOW.fire('play',{id:b,k:'mv',m:'dance',p:0,n:0,t:''})},ids);await run(1100);await shot('4-throw');await run(1500);
await g.act('deal','d2');await run(900);await shot('5-deal-a');await run(700);await shot('6-deal-b');await run(2500);await shot('7-dealt');await shot('7-phone','p1');await g.act('flip');await g.act('next');await run(1200);await shot('8-q');
await g.act('dead');await run(5000);await shot('9-dead');await run(6500);await shot('a-rest2');
/* a swap, a head to head and a mistake put right, all from between cards */
await g.act('oops').catch(()=>{});await run(500);
console.log([...new Set(g.errs.filter(e=>!/404|Allow attr|KHR_par/.test(e)))].slice(0,8).join('\n').slice(0,2500)||'no errors');await g.close();
