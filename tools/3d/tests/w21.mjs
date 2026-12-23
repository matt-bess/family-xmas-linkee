// hasty question masters: right, wrong or binned while the buzz is still on screen, and two buzzes back to back
import{open}from'./wall.mjs';const g=await open({tvs:'1280x720',screens:'p1:390x844,p2:390x844,p3:390x844,qm:390x844',w:1700,h:1700});const W=ms=>g.pg.waitForTimeout(ms);
const until=async(f,ms=6000)=>{const e=Date.now()+ms;while(Date.now()<e){if(await g.pg.evaluate(f))return true;await W(40)}console.log('TIMEOUT',String(f));return false};
const hero=()=>g.tv.evaluate(()=>{const o=[];const W=SHOW.scene;let n=0;W.traverse(x=>{if(x.isGroup&&x.scale.x>90)n++});return{big:n,st:SHOW.stats().moment}});
await W(700);await g.act('start');await until(()=>Object.keys(__hub.data['game/state']?.teams||{}).length===3);await g.adv(3000);
for(const [k,how] of ['right','wrong','wrong2','dead','right'].entries()){await g.act('deal');await until(()=>__hub.data['game/state'].phase==='back');await W(60);await g.adv(2000);await g.act('flip');await g.act('next');await W(60);await g.adv(800);
 await g.pg.evaluate(two=>{__hub.buzz('ta',0);if(two)__hub.buzz('tb',50)},how==='wrong2');await until(()=>__hub.data['game/state'].buzzer==='ta');await W(120);await g.adv(700+k*150);const mid=await hero();
 await g.act(how.replace('2',''));await W(120);await g.adv(1400);await g.shot('tv','h'+k+'-'+how+'-a');await W(2400);await g.adv(2600);const aft=await hero();await g.shot('tv','h'+k+'-'+how+'-b');console.log(how,'during',JSON.stringify(mid),'after',JSON.stringify(aft));
 if(how==='wrong2'){await until(()=>__hub.data['game/state'].buzzer==='tb');await W(300);await g.adv(800);await g.act('right');await W(120);await g.adv(3500);console.log(' second team',JSON.stringify(await hero()))}else if(how==='wrong'){await g.act('dead');await W(120);await g.adv(2500)}}
console.log(g.errs.filter(e=>!/voices\/|allowfull/.test(e)).join('\n')||'no errors');await g.close();
