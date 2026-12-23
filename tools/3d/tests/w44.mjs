// Marley during the game: along the news strip, the chair with the shelves up, the ball, and interruptions
import{open}from'./wall.mjs';
const o=await open({screens:'qm:390x844',tvs:process.argv[2]||'1280x720',w:1700,h:1700,fresh:0});const{tv,pg}=o;const tag=process.argv[3]||'g';let n=0;const files=[];
const st=()=>tv.evaluate(()=>{const d=SHOW.dg;return[d.name,d.d.name,d.where,d.x.toFixed(2),d.y.toFixed(2),d.z.toFixed(2),'s',d.s.toFixed(2),'ball',SHOW.ball.st,SHOW.ball.x.toFixed(2),SHOW.ball.y.toFixed(2),'mo',SHOW.busy()].join(' ')});
const s=async(ms,l='')=>{await o.adv(ms);const f=tag+String(n++).padStart(2,'0');await o.shot('tv',f);files.push('out/'+f+'.jpg');console.log(f,l,await st())};
await pg.evaluate(()=>{__hub.write('teams/tb',{name:'Mince Spies',col:2,voice:'santa',pl:['ging','robin'],at:Date.now()},false,'tb');__hub.write('teams/tc',{name:'Sleigh Queens',col:1,voice:'opera',pl:['deer'],at:Date.now()},false,'tc')});
await o.act('start');await tv.evaluate(()=>SHOW.skipIntro());await o.adv(9000);await s(100,'lobby');
await o.act('deal');for(const m of [700,500,400,1500])await s(m,'to the strip');await s(6000,'lying');
await tv.evaluate(()=>SHOW.marley.click());for(const m of [700,600,400,900,1500,1500,1200,900])await s(m,'chair');
await o.act('flip');await s(300,'interrupted by the card');await s(600,'');await s(900,'');await s(2500,'');
await o.act('next');await o.adv(1500);await o.buzz('tb');await s(1400,'buzz');await o.act('right');await s(1200,'right');await s(6000,'after');
await tv.evaluate(()=>{const b=SHOW.ball;SHOW.marley.toss({x:b.x+.1,y:b.y+.3},-1,.8)});for(const m of [250,350,500,700,900,900])await s(m,'fetch');
await o.close();console.log(o.errs.filter(e=>!/404|Allow attr/.test(e)).slice(0,8).join('\n')||'no errors');
import{execSync}from'child_process';execSync(`python3 sheet.py out/s_${tag}1.jpg 3 ${files.slice(0,15).join(' ')}`);execSync(`python3 sheet.py out/s_${tag}2.jpg 3 ${files.slice(15).join(' ')}`);
