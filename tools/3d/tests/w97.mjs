// the whole of the present, on the TV itself: one phone swipes it open, Marley has his dance, and everybody ends up in the room
import{open}from'./wall.mjs';const g=await open({tvs:'640x360',screens:'p1:390x844,p2:360x640,qm:390x844',lag:40,w:1900,h:1500});const W=ms=>g.pg.waitForTimeout(ms),t0=Date.now(),T=()=>((Date.now()-t0)/1000).toFixed(1)+'s';let ok=0,bad=0;const say=(c,t)=>{c?ok++:bad++;console.log((c?'  ok   ':'  NOT  ')+T()+' '+t)};
await g.pg.evaluate(()=>{__hub.nobots=true});const fr=n=>g.pg.frames().find(f=>f.name()==='demo:'+n),X=(n,c)=>fr(n).evaluate(c=>__game.x(c),c);const until=async(f,ms=30000)=>{const t=Date.now();for(;;){try{const v=await f();if(v)return v}catch(e){}if(Date.now()-t>ms)return null;await W(60)}};
await g.pg.mouse.click(200,120);await W(300);await X('tv','unlockSound()').catch(()=>{});await W(500);console.log('    sound on the TV:',await X('tv','ac&&ac.state'));
await g.act('start');await W(500);await X('qm','rvClick("rvall")');await until(()=>X('tv','RV.gl===1'),60000);await X('qm','rvClick("rvgift")');say(await until(()=>X('tv',"RV.g.ph==='shake'"),60000),'the present has landed');
await fr('p2').evaluate(()=>{const e=document.querySelector('#rvp');window.__s=setInterval(()=>{let y=520;const P=(t,y)=>e.dispatchEvent(new PointerEvent(t,{bubbles:true,clientX:180,clientY:y,pointerId:1}));P('pointerdown',y);for(let i=0;i<5;i++){y-=60;P('pointermove',y)}P('pointerup',y)},260)});
say(await until(()=>X('tv',"rvPh()==='open'"),60000),'it bursts open');const t1=Date.now();
say(await until(()=>fr('p1').evaluate(()=>document.querySelector('#rvp')?.dataset.ph==='open'),6000),'the phones say so');
/* (this machine draws a frame a second, so the present's clock is wound on by hand from here) */await X('tv','RV.g.manual(true),1');for(let i=0;i<9;i++)await X('tv','RV.g.step(200),1');say(await X('tv','!!ptySrc'),'music starts when he lands');
for(let i=0;i<5;i++){await X('tv','RV.g?.step(1500),1');await X('tv','RV.g?.draw(),1');const e=await g.pg.$('#tv');await e.screenshot({path:`out/w97-${i}.jpg`,type:'jpeg',quality:84}).catch(()=>{})}await X('tv','RV.g?.step(2500),1');
say(await until(()=>X('tv',"rvPh()==='done'||!rvPh()"),24000),'then the room, '+((Date.now()-t1)/1000).toFixed(1)+'s after it opened');
say(await until(()=>X('tv',"!document.querySelector('#rv')&&built==='board3'"),45000),'the present has gone from the TV');
say(await until(()=>fr('p1').evaluate(()=>!document.querySelector('#rvp')&&document.body.dataset.v==='join'),9000),'the phones are choosing who they are');
say(await until(()=>X('tv',"!ptySrc"),9000),'and the music stops');
console.log(g.errs.filter(e=>!/Allow attribute|KHR_par|TextEncoder/.test(e)).slice(0,6));console.log(ok+' of '+(ok+bad)+' passed');await g.close();
