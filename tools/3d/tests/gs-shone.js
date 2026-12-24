// shuffleboard for one person against the computer.  phones=1
await until(()=>ph(1,()=>__pad.S&&__pad.view==='lobby'),40000,'lobby 1');await tap(1,'[data-f=game][data-v=shuffle]');await until(()=>tv(()=>__tv.E&&__tv.E.id==='shuffle'),90000,'the pub');await tv(()=>__tv.C.skip());await wait(1500);await tap(1,`[data-f=xlen][data-v=${process.env.LEN||'quick'}]`);await tap(1,`[data-f=lvl][data-v=${process.env.LVL||'easy'}]`);await wait(900);await snap('lobby',['tv','p1']);
await sbot(1,{sd:.10,slow:500});await tap(1,'[data-a=start]');await until(()=>ph(1,()=>__pad.view==='xplay'),9000,'playing');console.log(T(),'started');
await until(()=>tv(()=>{const g=__tv.E.g;return g.ph==='aim'&&g.cur&&g.cur.p.cpu}),40000,"the computer's go");await wait(1300);await snap('computer',['tv','p1']);
const t1=Date.now();let c=0;while(Date.now()-t1<(+process.env.SECS||240)*1000){const s=await tv(()=>__tv.E.g.ph).catch(()=>'');if(s==='count'&&!c){c=1;await wait(2300);await snap('count',['tv','p1'])}if(s==='over')break;await wait(100)}
await wait(2500);await snap('over',['tv','p1']);console.log(T(),JSON.stringify(await tv(()=>[__tv.S.screen,__tv.E.g.G.score,__tv.E.g.G.round,__tv.S.res])));
