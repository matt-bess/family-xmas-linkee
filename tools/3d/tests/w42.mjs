// people on the TV: the waiting room, first card, shelves
import{open}from'./wall.mjs';
const o=await open({screens:'qm:390x844',tvs:process.argv[2]||'1280x720',w:1700,h:1700,fresh:1});const{tv,pg}=o;const tag=process.argv[3]||'a';
const T=[["ta","The Sprockers",0,["elf","snow"]],["tb","Mince Spies",2,["ging","robin"]],["tc","Sleigh Queens",1,["deer"]],["td","Brussels Shouts",3,["holly","noel","carol"]],["te","Tinsel Town",4,["nick"]],["tf","Gravy Train",5,["elf","carol","ging"]]];
const add=async i=>{const[id,name,col,pl]=T[i];await pg.evaluate(([id,name,col,pl])=>__hub.write('teams/'+id,{name,col,voice:'elf',pl,at:Date.now(),vat:Date.now(),cat:Date.now()},false,id),[id,name,col,pl]);await pg.waitForTimeout(250)};
await pg.evaluate(()=>{for(const k in __hub.data)if(k.startsWith('teams/'))delete __hub.data[k]});
await o.act('start');await tv.evaluate(()=>SHOW.skipIntro());await o.adv(3500);
await o.shot('tv',tag+'0');
await add(0);await o.adv(900);await o.shot('tv',tag+'1');await o.adv(1400);await o.shot('tv',tag+'2');await o.adv(3500);await o.shot('tv',tag+'3');
await add(1);await o.adv(1600);await o.shot('tv',tag+'4');await o.adv(4000);await add(2);await o.adv(5000);await o.shot('tv',tag+'5');
await add(3);await o.adv(6000);await o.shot('tv',tag+'6');await add(4);await add(5);await o.adv(8000);await o.shot('tv',tag+'7');
console.log(JSON.stringify(await tv.evaluate(()=>SHOW.stats())),JSON.stringify(await tv.evaluate(()=>SHOW.quality())));
await o.act('deal');await o.adv(500);await o.shot('tv',tag+'8');await o.adv(500);await o.shot('tv',tag+'9');await o.adv(3500);await o.shot('tv',tag+'10');
console.log(o.errs.slice(0,8).join('\n')||'no errors');await o.close();
