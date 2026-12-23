// Marley on the TV
import{open}from'./wall.mjs';
const o=await open({screens:'qm:390x844',tvs:process.argv[2]||'1280x720',w:1700,h:1700,fresh:1});const{tv,pg}=o;const tag=process.argv[3]||'m';
const T=[["ta","The Sprockers",0,["elf","snow"]],["tb","Mince Spies",2,["ging","robin"]],["tc","Sleigh Queens",1,["deer"]],["td","Brussels Shouts",3,["holly","noel","carol"]],["te","Tinsel Town",4,["nick"]],["tf","Gravy Train",5,["elf","carol","ging"]]];
const add=async i=>{const[id,name,col,pl]=T[i];await pg.evaluate(([id,name,col,pl])=>__hub.write('teams/'+id,{name,col,voice:'elf',pl,at:Date.now(),vat:Date.now(),cat:Date.now()},false,id),[id,name,col,pl]);await pg.waitForTimeout(250)};
await pg.evaluate(()=>{for(const k in __hub.data)if(k.startsWith('teams/'))delete __hub.data[k]});
await o.act('start');await tv.evaluate(()=>SHOW.skipIntro());await o.adv(3500);let n=0;const files=[];
const st=()=>tv.evaluate(()=>{const d=SHOW.dg;return[d.name,d.d.name,d.x.toFixed(2),d.y.toFixed(2),d.z.toFixed(2),d.yaw.toFixed(2),'ball',SHOW.ball.st,SHOW.ball.x.toFixed(2)].join(' ')});
const s=async(ms,l='')=>{await o.adv(ms);const f=tag+String(n++).padStart(2,'0');await o.shot('tv',f);files.push('out/'+f+'.jpg');console.log(f,l,await st())};
await s(100,'asleep');await add(0);await s(600,"woken");for(const m of [500,450,400,350,400,400,400,400,400,400,400,500,1000])await s(m,"greet");await s(7000,'home');
await tv.evaluate(()=>SHOW.marley.click());for(const m of [900,700,500,900,900,1600,1000,900,900,900,1300,900,900,1500])await s(m,'chair');
await o.close();console.log(o.errs.filter(e=>!/404|Allow attr/.test(e)).slice(0,8).join('\n')||'no errors');
import{execSync}from'child_process';execSync(`python3 sheet.py out/s_${tag}1.jpg 3 ${files.slice(0,14).join(' ')}`);execSync(`python3 sheet.py out/s_${tag}2.jpg 3 ${files.slice(14).join(' ')}`);
