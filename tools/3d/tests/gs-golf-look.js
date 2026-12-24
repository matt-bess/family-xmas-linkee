// crazy golf: a look at the waiting screen, then at every hole from the tee, with the aim drawn.  LKROOT=/home/claude/try3d node g.mjs gs-golf-look.js
await until(()=>ph(1,()=>__pad.S&&__pad.view==='lobby'),30000,'lobby 1');await tap(1,'[data-f=game][data-v=golf]');
if(!await until(()=>tv(()=>!!__tv.E&&__tv.E.id==='golf'),120000,'golf opens'))return;console.log(T(),'golf open');
await wait(1200);await snap('lobby',['tv','p1']);const only=(process.env.HOLE||'0,1,2,3,4,5,6,7,8').split(',').map(Number);
await tap(1,'[data-a=start]');await until(()=>tv(()=>__tv.E.g._.phase==='intro'),9000,'a round starts');
for(const i of only){await tv(i=>{const g=__tv.E.g._;g.L[0]=i;g.hi=0;g.teeUp()},i);if(process.env.INTRO){await wait(700);await snap('intro'+(i+1))}await until(()=>tv(()=>__tv.E.g._.phase==='aim'),30000,'aiming '+(i+1));await wait(1600);await snap('hole'+(i+1),i===only[0]?['tv','p1']:['tv'])}
return tv(()=>({q:__tv.C.q||0,info:__tv.C.renderer?__tv.C.renderer.info.render:0}))
