// shuffleboard with a houseful: teams, N phones (N=8 by default), pictures of the lobby, the goes and the end.
// ./try.sh shuffle; LKROOT=/home/claude/try3d N=8 SECS=200 node g.mjs shteam "$(cat gs-shteam.js)" "auto=0&phones=8" 1700 2600
const N=+(process.env.N||8),LEN=process.env.LEN||'quick';
for(let k=3;k<=N;k++){await until(()=>ph(k,()=>window.__pad&&__pad.view==='pick'),150000,'phone '+k);await wait(300);await tap(k,'.who button',k-1);await wait(150);await tap(k,'[data-a=in]')}
for(let k=1;k<=N;k++)await until(()=>ph(k,()=>__pad.S&&__pad.view==='lobby'),30000,'lobby '+k);
await tap(1,'[data-f=game][data-v=shuffle]');await until(()=>tv(()=>__tv.E&&__tv.E.id==='shuffle'),90000,'the pub');await tv(()=>__tv.C.skip());await wait(1500);
if(process.env.KIND!=='solo')await tap(1,'[data-f=kind][data-v=team]');await wait(700);await tap(1,`[data-f=xlen][data-v=${LEN}]`);await wait(1500);await snap('lobby',['tv','p1','p'+N]);
console.log(T(),'sides',JSON.stringify(await tv(()=>__tv.E.g.T2.map(l=>l.map(p=>p.name)))));
for(let k=1;k<=N;k++)await sbot(k,{sd:.10,slow:500});await tap(1,'[data-a=start]');await until(()=>ph(1,()=>__pad.view==='xplay'),12000,'playing');console.log(T(),'started');await wait(1200);await snap('vs',['tv']);
await tv(()=>{const g=__tv.E.g;window.__seen=[];setInterval(()=>{const k=g.ph+(g.cur?g.cur.n:'');if(k!==__seen.last){__seen.last=k;__seen.push([Math.round(performance.now()),g.ph,g.cur?g.cur.p.name:'',g.G?g.G.score.join('-'):''])}},30)});
const want={aim:3,rest:2,count:1,over:1},got={},t1=Date.now();
while(Date.now()-t1<(+process.env.SECS||200)*1000){const s=await tv(()=>{const g=__tv.E.g;return{ph:g.ph,n:g.cur?g.cur.n:0}}).catch(()=>({}));if(want[s.ph]&&(got[s.ph]||0)<want[s.ph]&&!(s.ph==='aim'&&got.n===s.n)){got[s.ph]=(got[s.ph]||0)+1;got.n=s.n;await wait(s.ph==='aim'?900:s.ph==='count'?2300:s.ph==='over'?3000:300);await snap(s.ph+got[s.ph],['tv',...(s.ph==='aim'||s.ph==='over'?['p1','p'+N]:[])])}if(s.ph==='over')break;await wait(50)}
console.log(T(),JSON.stringify(await tv(()=>[__tv.S.screen,__tv.E.g.G&&__tv.E.g.G.score,__tv.E.g.G&&__tv.E.g.G.round,__tv.S.res])));console.log((await tv(()=>__seen)).map(e=>e.join(' ')).join(' | ').slice(0,2500));
