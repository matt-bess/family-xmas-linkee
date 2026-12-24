// messages from the TV that go missing on the way: the phone has to notice and catch up by itself
await until(()=>ph(1,()=>__pad.S&&__pad.view==='lobby'),30000,'lobby 1');await until(()=>ph(2,()=>__pad.S&&__pad.view==='lobby'),30000,'lobby 2');await wait(1500);
await tv(()=>{const p=[...__tv.net.peers.values()].find(p=>p.who?.name==='Gus'),o=p.dc.send.bind(p.dc);window.__lost=0;p.dc.send=x=>{if(x.includes('"st"')&&__lost<3){__lost++;return}o(x)}});
await tap(1,'[data-a=start]');await until(()=>ph(1,()=>__pad.view==='bat'),8000,'bat on phone 1');const a=Date.now();console.log(T(),'phone 1 is a bat, phone 2 is on',await ph(2,()=>__pad.view),'lost',await tv(()=>__lost));
await until(()=>ph(2,()=>__pad.view==='bat'),20000,'phone 2 to catch up');console.log(T(),'phone 2 is on',await ph(2,()=>__pad.view),'after',Date.now()-a,'ms; lost',await tv(()=>__lost));
