// team photos: over each team in the waiting room, on the shelf, in the wall frames, in a buzz
import{open}from'./wall.mjs';
const o=await open({screens:'qm:390x844',tvs:process.argv[2]||'1280x720',w:1700,h:1700,fresh:1});const{tv,pg}=o;const tag=process.argv[3]||'p';
const T=[["ta","The Sprockers",0,["elf","snow"]],["tb","Mince Spies",2,["ging","robin"]],["tc","Sleigh Queens",1,["deer"]],["td","Brussels Shouts",3,["holly","noel","carol"]],["te","Tinsel Town",4,["nick"]],["tf","Gravy Train",5,["elf","carol","ging"]]];
const pic=async(id,h)=>pg.evaluate(([id,h])=>{const c=document.createElement('canvas');c.width=c.height=560;const x=c.getContext('2d'),g=x.createLinearGradient(0,0,0,560);g.addColorStop(0,`hsl(${h} 45% 62%)`);g.addColorStop(1,`hsl(${h+40} 40% 30%)`);x.fillStyle=g;x.fillRect(0,0,560,560);[[150,320,95],[290,280,105],[420,330,90]].forEach(([a,b,r],i)=>{x.fillStyle=`hsl(${h+i*70} 60% 40%)`;x.beginPath();x.ellipse(a,b+r*2,r*1.5,r*1.4,0,0,7);x.fill();x.fillStyle=['#f0c9a4','#c98f63','#f6d7bd'][i];x.beginPath();x.arc(a,b,r,0,7);x.fill();x.fillStyle=['#5b3216','#222','#c9a24a'][i];x.beginPath();x.arc(a,b-r*.35,r*.95,Math.PI,0);x.fill();x.fillStyle='#222';x.beginPath();x.arc(a-30,b+5,9,0,7);x.arc(a+30,b+5,9,0,7);x.fill();x.strokeStyle='#a33';x.lineWidth=9;x.beginPath();x.arc(a,b+28,34,.2,2.9);x.stroke()});const u=c.toDataURL('image/jpeg',.8),at=Date.now();__hub.write('voices/p_'+id,{pic:u,at},false,id);__hub.write('teams/'+id,{picAt:at},true,id)},[id,h]);
const add=async i=>{const[id,name,col,pl]=T[i];await pg.evaluate(([id,name,col,pl])=>__hub.write('teams/'+id,{name,col,voice:'elf',pl,at:Date.now(),vat:Date.now(),cat:Date.now()},false,id),[id,name,col,pl]);await pic(id,i*55+10);await pg.waitForTimeout(300)};
await pg.evaluate(()=>{for(const k in __hub.data)if(k.startsWith('teams/'))delete __hub.data[k]});
await o.act('start');await tv.evaluate(()=>SHOW.skipIntro());await o.adv(3500);
await add(0);await o.adv(4300);await o.shot('tv',tag+'1');await o.adv(500);await o.shot('tv',tag+'2');await o.adv(3000);await o.shot('tv',tag+'3');
await add(1);await add(2);await o.adv(9000);await o.shot('tv',tag+'4');
await add(3);await add(4);await add(5);await o.adv(12000);await o.shot('tv',tag+'5');
console.log(JSON.stringify(await tv.evaluate(()=>SHOW.stats())));
await o.act('deal');await o.adv(700);await o.shot('tv',tag+'6');await o.adv(4500);await o.shot('tv',tag+'7');
await o.act('flip');await o.adv(1500);await o.buzz('tb');await o.adv(1500);await o.shot('tv',tag+'8');await o.adv(3500);await o.shot('tv',tag+'9');
console.log(JSON.stringify(await tv.evaluate(()=>SHOW.stats())),o.errs.slice(0,8).join('\n')||'no errors');await o.close();
