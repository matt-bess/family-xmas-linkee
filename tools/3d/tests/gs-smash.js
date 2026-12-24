await until(()=>ph(1,()=>__pad.S&&__pad.view==='lobby'),30000,'lobby 1');await bot(1,{wob:55,lob:.1,wide:1.5,soft:.25});
await tap(1,'[data-f=game][data-v=smash]');await wait(500);await snap('pick',['tv','p1']);await tap(1,'[data-a=start]');await until(()=>ph(1,()=>__pad.view==='bat'),8000,'bat on phone 1');console.log(T(),'started');await wait(1200);await snap('count',['tv','p1']);
await tv(()=>{window.__ev=[];const B=__tv.B,o=B.ev;B.ev=e=>{__ev.push([+B.t.toFixed(2),e.k,e.pts||'',e.why||'',e.e===undefined?'':+e.e.toFixed(2)]);o(e)}});
await until(()=>tv(()=>__tv.B.ball),15000,'a ball');await wait(300);await snap('ball',['tv']);await until(()=>tv(()=>__tv.B.streak>=3),40000,'a run of three');await snap('run',['tv','p1']);
await until(()=>tv(()=>__tv.B.out&&__tv.B.out.done),20000);await snap('smash',['tv']);await until(()=>tv(()=>__tv.B&&__tv.B.left<9),70000,'last ten seconds');await snap('last',['tv','p1']);
await until(()=>tv(()=>__tv.S.screen==='smashover'),30000,'the end');await wait(2300);await snap('over',['tv','p1','p2']);
console.log(T(),JSON.stringify(await tv(()=>[__tv.S.res,__tv.hi])));const ev=await tv(()=>__ev);console.log(ev.filter(e=>['hit','miss','smash','early','air'].includes(e[1])).map(e=>e.filter(x=>x!=='').join(' ')).join(' | '));
