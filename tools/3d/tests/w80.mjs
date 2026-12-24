// the side games from inside Linkee: a phone in the waiting room picks one, the TV switches over by itself, and dealing brings Linkee back
import{open}from'./wall.mjs';const g=await open({tvs:'1280x720',screens:'p1:390x844,p2:390x844,qm:390x844',lag:25,w:2100,h:1700});const W=ms=>g.pg.waitForTimeout(ms),t0=Date.now(),T=()=>((Date.now()-t0)/1000).toFixed(1)+'s';let ok=0,bad=0;const say=(c,t)=>{c?ok++:bad++;console.log((c?'  ok   ':'  NOT  ')+T()+' '+t)};
await g.pg.evaluate(()=>{__hub.nobots=true});await W(500);await g.act('start');await W(900);
const fr=n=>g.pg.frames().find(f=>f.name()==='demo:'+n);const until=async(f,ms=30000)=>{const t=Date.now();for(;;){try{const v=await f();if(v)return v}catch(e){}if(Date.now()-t>ms)return null;await W(80)}};
const shot=async(id,n)=>{const e=await g.pg.$('#'+id);await e.screenshot({path:`out/w80-${n}-${id}.jpg`,type:'jpeg',quality:88})};
const tap=(n,s)=>fr(n).evaluate(s=>{const e=[...document.querySelectorAll(s)].find(x=>x.getClientRects().length);if(!e)return'nothing '+s;e.scrollIntoView({block:'center'});const b=e.getBoundingClientRect(),top=document.elementFromPoint(b.x+b.width/2,b.y+b.height/2);if(top!==e&&!e.contains(top))return'covered by '+(top&&(top.id||top.className));top.click();return''},s);
for(const n of['p1','p2'])console.log(n,await fr(n).evaluate(()=>[document.body.dataset.v,!!document.querySelector('.sgr'),document.querySelector('#hap')?.hidden]));
await W(700);await shot('p1','lobby');await shot('qm','lobby');
say(await fr('p1').evaluate(()=>document.querySelectorAll('.sgr button').length===3),'three side games offered in the waiting room');say(await fr('qm').evaluate(()=>document.querySelectorAll('#hbh [data-act=hbgame]').length===4),'and on the question master\'s screen');
let r=await tap('p1','[data-act=sggo][data-v=single]');if(r)console.log('tap',r);await W(500);const who=await fr('p1').evaluate(()=>!!document.querySelector('#sgw')).catch(()=>false);if(who){await shot('p1','who');r=await tap('p1','#sgw [data-act=sgme]');if(r)console.log('tap2',r)}
await W(700);await shot('tv','curtain');
const up=await until(()=>fr('tvg')?.evaluate(()=>!!window.__tv),60000);say(up,'the TV opened the side games by itself');await until(()=>fr('tv').evaluate(()=>document.querySelector('#tvg')?.classList.contains('on')),20000);await fr('tvg').evaluate(()=>__tv.C.skip());
say(await until(()=>fr('p1').evaluate(()=>location.pathname.includes('games.html')&&!!window.__pad),20000),'the phone went across');console.log(await fr('p1').evaluate(()=>[__pad.view,__pad.me.name,__pad.me.id,__pad.me.ctl]));await shot('p1','how');
if(await fr('p1').evaluate(()=>__pad.view)==='how'){r=await tap('p1','[data-a=in]');if(r)console.log('in',r)}
say(await until(()=>fr('p1').evaluate(()=>__pad.view==='lobby'&&__pad.S.game),25000)==='single','connected, and it\'s pickleball');await W(900);await fr('tvg').evaluate(()=>__tv.C.draw());await shot('tv','court');await shot('p1','lobby2');await shot('p2','joinin');await shot('qm','games');
say(await fr('p2').evaluate(()=>/On the TV now/.test(document.querySelector('.sgr h3').textContent)),'the other phone says it\'s on the TV now');
r=await tap('p2','[data-act=sggo][data-v=carol]');await W(600);if(await fr('p2').evaluate(()=>!!document.querySelector('#sgw')).catch(()=>false))await tap('p2','#sgw [data-act=sgme]');
await until(()=>fr('p2').evaluate(()=>!!window.__pad&&__pad.view!=='wait'),25000);console.log('p2',await fr('p2').evaluate(()=>[__pad.view,__pad.S?.game,__pad.me.ctl]));if(await fr('p2').evaluate(()=>__pad.view)==='how')await tap('p2','[data-a=in]');await until(()=>fr('p2').evaluate(()=>__pad.view==='lobby'),15000);
say(await fr('tvg').evaluate(()=>__tv.S.game)==='single','somebody joining later doesn\'t change the game that\'s on');
await tap('p1','[data-a=start]');say(await until(()=>fr('p1').evaluate(()=>__pad.view==='bat'),9000),'a match starts');await W(1500);
say(await fr('tv').evaluate(()=>{const a=SHOW.stats();return true}),'Linkee\'s room is still there underneath');
await g.act('deal');const back=await until(()=>fr('tv').evaluate(()=>!document.querySelector('#tvg')),9000);say(back,'dealing a card brings Linkee back on the TV');
say(await until(()=>fr('p1').evaluate(()=>location.pathname.includes('index.html')&&document.body.dataset.v==='team'),15000),'the first phone went back to its team');say(await until(()=>fr('p2').evaluate(()=>location.pathname.includes('index.html')&&document.body.dataset.v==='team'),15000),'and so did the second');
await W(1200);await fr('tv').evaluate(()=>{SHOW.advance(2500,1000/60);SHOW.draw()});await shot('tv','back');await shot('p1','back');say(await fr('p1').evaluate(()=>!document.querySelector('.sgr')),'no side games offered during a card');
console.log(g.errs.filter(e=>!/Allow attribute|KHR_par/.test(e)).slice(0,8));console.log(ok+' of '+(ok+bad)+' passed');await g.close();
