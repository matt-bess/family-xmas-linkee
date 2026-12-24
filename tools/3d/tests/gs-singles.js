await until(()=>ph(1,()=>__pad.S&&__pad.view==='lobby'),30000,'lobby 1');await until(()=>ph(2,()=>__pad.S&&__pad.view==='lobby'),30000,'lobby 2');await bot(1,{});await bot(2,{});
await tap(1,'[data-a=start]');await until(()=>ph(1,()=>__pad.view==='bat'),8000,'bat on phone 1');console.log(T(),'started');await wait(900);await snap('vs');
await tv(()=>{window.__ev=[];const M=__tv.M,o=M.ev;M.ev=e=>{__ev.push([+M.t.toFixed(2),e.k,e.p?e.p.name:'',e.why||'',e.n||'',e.q===undefined?'':+e.q.toFixed(2),e.e===undefined?'':+e.e.toFixed(2),e.kind||'']);o(e)}});
await until(()=>tv(()=>__tv.M.phase==='toserve'),15000,'serve');await wait(400);await snap('serve',['tv','p1','p2']);
await until(()=>tv(()=>__tv.M.rallyN>=2),30000,'a rally');await snap('rally',['tv','p1','p2']);
const end=await until(()=>tv(()=>__tv.S.screen==='over'),170000,'the end of the match');await wait(2600);await snap('over',['tv','p1','p2']);
console.log(T(),JSON.stringify(await tv(()=>[__tv.S.res,__tv.S.pl.map(p=>p.w.name)])));const ev=await tv(()=>__ev);console.log(ev.filter(e=>['point','game','early','hit','air'].includes(e[1])).map(e=>e.filter(x=>x!=='').join(' ')).join('\n'));console.log(JSON.stringify(await ph(1,()=>__log)));
