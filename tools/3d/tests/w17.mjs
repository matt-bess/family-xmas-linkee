// a long evening: many cards, close buzzes, wrong answers, crackers, trades; watch for leaks and stuck states
import{open}from'./wall.mjs';const t0=Date.now(),T=()=>((Date.now()-t0)/1000).toFixed(0);const N=+(process.argv[2]||16);
const g=await open({tvs:'960x540',screens:'p1:390x844,p2:390x844,p3:390x844,qm:390x844',w:1300,h:1500,lag:15});const w=ms=>g.pg.waitForTimeout(ms);const G=()=>g.G();
const until=async(f,a,ms=5000)=>{const e=Date.now()+ms;while(Date.now()<e){if(await g.pg.evaluate(f,a))return true;await w(40)}console.log('TIMEOUT',String(f),JSON.stringify(await G()).slice(0,300));return false};
await w(600);await g.act('start');await until(()=>Object.keys(__hub.data['game/state']?.teams||{}).length===3);await g.adv(3000);let bad=0;
for(let k=0;k<N;k++){await g.act('deal');await until(()=>__hub.data['game/state'].phase==='back');await w(60);await g.adv(1800);await g.act('flip');await g.act('next');if(k%2)await g.act('next');await w(60);await g.adv(700);
 const a=['ta','tb','tc'][k%3],b=['ta','tb','tc'][(k+1)%3];await g.pg.evaluate(([a,b])=>{__hub.buzz(a,0);__hub.buzz(b,40)},[a,b]);await until(()=>!!__hub.data['game/state'].buzzer);await w(60);await g.adv(1500);
 const st=await G();if(st.buzzer!==a||(st.queue||[])[0]!==b){bad++;console.log('order?',st.buzzer,st.queue)}
 if(k%4===1)await g.pg.evaluate(a=>__hub.throwIt('tc','snow',a),a);await g.adv(1800);
 if(k%3===2){await g.act('wrong');await until(b=>__hub.data['game/state'].buzzer===b,b);await w(60);await g.adv(1200);const ice=await g.tv.evaluate(()=>SHOW.stats().moment);await g.adv(1500);await w(2300);await g.adv(1500)}
 await g.act(k%5===4?'dead':'right');await until(()=>['won','dead','over'].includes(__hub.data['game/state'].phase));await w(80);await g.adv(1500);await w(k%4===0?4400:300);await g.adv(3500);
 if(k%3===0||k===N-1)console.log(T()+'s card',k+1,(await G()).phase,JSON.stringify(await g.tv.evaluate(()=>SHOW.stats())),'heap',await g.pg.evaluate(()=>Math.round(performance.memory.usedJSHeapSize/1e6)));
 if((await G()).phase==='over'){await w(7200);await g.adv(4000);await g.act('start');await w(300);await g.adv(2500);console.log(T()+'s','new game',JSON.stringify(await g.tv.evaluate(()=>SHOW.stats())))}}
console.log('bad',bad,g.errs.filter(e=>!/voices\/|allowfull/.test(e)).join('\n')||'no errors');await g.close();
