// phone 3 arrives without having picked anybody
await until(()=>ph(3,()=>window.__pad&&__pad.view==='pick'),30000,'phone 3 picking');await wait(1500);await snap('pick',['p3']);
await tap(3,'.who button',2);await wait(200);await snap('how',['p3']);await tap(3,'[data-a=hand][data-v="-1"]');await tap(3,'[data-a=help][data-v=medium]');await wait(150);await tap(3,'[data-a=in]');
await until(()=>ph(3,()=>__pad.view==='lobby'),15000,'phone 3 in');await tap(2,'[data-f=game][data-v=double]');await wait(1600);await snap('lobby',['tv','p1','p3']);
for(const k of [1,2,3])await bot(k,{wob:75});await tap(3,'[data-a=start]');await wait(1700);await snap('vs',['tv']);
await tv(()=>{window.__ev=[];const M=__tv.M,o=M.ev;M.ev=e=>{__ev.push([+M.t.toFixed(2),e.k,e.p?e.p.name:'',e.why||'',e.n||'',e.e===undefined?'':+e.e.toFixed(2),e.kind||'']);o(e)}});
await until(()=>tv(()=>__tv.M.rallyN>=5),40000,'a rally');await snap('rally',['tv','p1','p2','p3']);
await until(()=>tv(()=>__tv.M.phase==='point'),60000,'a point');await wait(500);await snap('point',['tv','p1','p3']);
await until(()=>tv(()=>__tv.S.screen==='over'),200000,'the end of the match');await wait(3500);await snap('over',['tv','p1','p3']);
console.log(T(),JSON.stringify(await tv(()=>__tv.S.res)));const ev=await tv(()=>__ev);console.log(ev.filter(e=>['point','game','early'].includes(e[1])).map(e=>e.filter(x=>x!=='').join(' ')).join(' | '));
