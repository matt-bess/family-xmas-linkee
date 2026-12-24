await until(()=>ph(1,()=>__pad.S&&__pad.view==='lobby'),30000,'lobby 1');await until(()=>ph(2,()=>__pad.S&&__pad.view==='lobby'),30000,'lobby 2');await bot(1,{});await bot(2,{});await tap(1,'[data-a=set][data-v=double]');await wait(500);
await tap(1,'[data-a=start]');await until(()=>ph(1,()=>__pad.view==='bat'),8000,'bat on phone 1');
await tv(()=>{window.__d=[];let was='',t0=0;setInterval(()=>{const x=__tv.M;if(!x)return;const s=(x.holdBall?'hold ':'')+x.phase;if(s!==was){if(x.phase==='point'&&!was.includes('point'))t0=x.t;if(was.includes('hold')&&!x.holdBall)__d.push([+(x.t-t0).toFixed(1),x.phase,x.srv().name,__tv.C.MD.x.toFixed(1)+','+__tv.C.MD.z.toFixed(1),x.srv().tx.toFixed(1)+','+x.srv().tz.toFixed(1)]);was=s}},20)});
await wait(3500);await snap('serve',['tv','p1','p2']);
for(let n=0;n<2;n++){await until(()=>tv(()=>__tv.M&&__tv.M.holdBall),60000,'point');await until(()=>tv(()=>!__tv.M.holdBall),9000,'given');await wait(60);await snap('given'+n,['tv'])}
await until(()=>tv(()=>__tv.S.screen==='over'),200000,'the end');await wait(2600);await snap('over',['tv','p1']);console.log(JSON.stringify(await tv(()=>__d)));
await tap(1,'[data-a=home]');await wait(900);await tap(1,'[data-a=set][data-v=smash]');await wait(900);await tap(1,'[data-a=start]');await until(()=>ph(1,()=>__pad.view==='bat'),8000,'smash');await wait(9000);await snap('smash',['tv','p1','p2']);
