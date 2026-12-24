// where the TV starts: with nobody in and no reveal yet today it goes to the plain code by itself. Otherwise it's left alone. node w94.mjs
import{open}from'./wall.mjs';const g=await open({tvs:'640x360',screens:'p1:390x844,qm:390x844',lag:40,w:1900,h:1500});const W=ms=>g.pg.waitForTimeout(ms),t0=Date.now(),T=()=>((Date.now()-t0)/1000).toFixed(1)+'s';let ok=0,bad=0;const say=(c,t)=>{c?ok++:bad++;console.log((c?'  ok   ':'  NOT  ')+T()+' '+t)};
await g.pg.evaluate(()=>{__hub.nobots=true;window.__rvauto=true});const fr=n=>g.pg.frames().find(f=>f.name()==='demo:'+n);const until=async(f,ms=30000)=>{const t=Date.now();for(;;){try{const v=await f();if(v)return v}catch(e){}if(Date.now()-t>ms)return null;await W(60)}};
const put=(k,v)=>g.pg.evaluate(([k,v])=>__hub.write(k,v,false,'x'),[k,v]),D=k=>g.pg.evaluate(k=>JSON.parse(JSON.stringify(__hub.data[k]||null)),k);
const clear=()=>g.pg.evaluate(()=>{for(const k of Object.keys(__hub.data))if(/^teams\/|^voices\/i_/.test(k))__hub.write(k,null,false,'x')});
/* p1 is put away, so nothing it says gets in the way */
await g.pg.evaluate(()=>{document.getElementById('p1').src='about:blank'});await clear();await g.act('start');await W(500);
await g.pg.evaluate(()=>{if(!__hub.data['members/demo:tv'])__hub.write('members/demo:tv',{code:'DEMO',at:1},false,'x')});
/* (each step's in an order that never leaves the room empty for a moment by accident, because the TV that's already open would act on it) */
const H=36e5,run=async(name,rv,people,want)=>{await put('voices/i_x1',{k:'in',p:['elf'],at:Date.now()});await W(150);await put('voices/z_rv',rv);await W(150);await g.pg.evaluate(()=>{for(const k of Object.keys(__hub.data))if(/^teams\//.test(k))__hub.write(k,null,false,'x')});if(!people)await put('voices/i_x1',null);await g.act('start');await W(300);const before=JSON.stringify(await D('voices/z_rv'));await fr('tv').evaluate(()=>location.reload());await W(500);
  const seen=[];const got=await until(async()=>{const s=await fr('tv').evaluate(()=>[document.querySelector('#rv')?.dataset.ph||'',!!document.querySelector('#rvt0'),!!window.SHOW]);const k=s.join();if(seen[seen.length-1]!==k)seen.push(k);return s[0]==='scan'||!want&&s[2]},45000);await W(1500);const on=await fr('tv').evaluate(()=>document.querySelector('#rv')?.dataset.ph==='scan');say(on===want,name+(on?': the plain code':': the living room')+'   '+seen.join(' > '));if(want)say((await D('voices/z_rv')).c==='DEMO'||!!JSON.parse(before)?.c,'  with the family code in it')};
await run('nobody in, never done',null,false,true);
await run('somebody in',null,true,false);
await run('done two hours ago',{id:'a',ph:'done',at:Date.now()-2*H,c:'DEMO'},false,false);
await run('stopped an hour ago',{id:'a',ph:'off',once:true,at:Date.now()-H,c:'DEMO'},false,false);
await run('done yesterday',{id:'a',ph:'done',at:Date.now()-16*H,c:'DEMO'},false,true);
await run('reset last night',{id:'b',ph:'scan',at:Date.now()-15*H,c:'DEMO'},false,true);
console.log(g.errs.filter(e=>!/Allow attribute|KHR_par|about:blank/.test(e)).slice(0,8));console.log(ok+' of '+(ok+bad)+' passed');await g.close();
