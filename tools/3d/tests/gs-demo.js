// the demo playing by itself for a while: every game should come round
const seen={};const t0=Date.now();await tv(()=>document.querySelector('#tv').click());while(Date.now()-t0<400000){const s=await tv(()=>__tv.S.screen+':'+__tv.S.game).catch(()=>'?');if(!seen[s]){seen[s]=1;console.log(T(),s)}await wait(400)}console.log(Object.keys(seen).join(' | '));
