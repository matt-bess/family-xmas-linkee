// small phones, reduced motion, slow signal, and a phone that joins late
import{serve,launch}from'./rig.mjs';import{open}from'./wall.mjs';
const g=await open({screens:'p1:375x667,p2:320x568,p4:390x844,qm:360x740',w:1500,h:1500,lag:350});const w=ms=>g.pg.waitForTimeout(ms);const S=async(n,l)=>{for(const x of l)await g.shot(x,'u-'+n+'-'+x)};
const until=async(f,ms=9000)=>{const e=Date.now()+ms;while(Date.now()<e){if(await g.pg.evaluate(f))return true;await w(60)}console.log('TIMEOUT',String(f));return false};
await w(2500);await g.act('start');await until(()=>Object.keys(__hub.data['game/state']?.teams||{}).length>=2);await g.adv(3000);await g.act('deal','d5');await until(()=>__hub.data['game/state'].phase==='back');await g.act('flip');for(let i=0;i<4;i++){await g.act('next')}await g.act('clue');await until(()=>__hub.data['game/state'].clue);await w(1600);await S('q',['p1','p2','p4','qm']);
console.log('pin font',await g.p1.evaluate(()=>[...document.querySelectorAll('.pin')].map(e=>getComputedStyle(e).fontSize).join()),'overflow-x',await g.p2.evaluate(()=>document.documentElement.scrollWidth+'/'+innerWidth),await g.p1.evaluate(()=>document.documentElement.scrollWidth+'/'+innerWidth));
await g.p1.locator('#buzz').click();await w(160);await S('sent',['p1']);console.log('cap after press:',await g.p1.evaluate(()=>document.querySelector('#bcap').textContent+' | '+document.querySelector('#bzw').className));await until(()=>__hub.data['game/state'].buzzer);await w(900);await S('up',['p1','p2']);
await g.p2.locator('#buzz').click();await w(1800);await S('queue',['p2','qm']);console.log('p2:',await g.p2.evaluate(()=>document.querySelector('#bcap').textContent));
await g.act('wrong');await w(1500);await g.act('right');await w(1500);await S('won',['p1','p2']);
console.log(g.errs.filter(e=>!/voices\/|allowfull/.test(e)).join('\n')||'no errors');await g.close();
