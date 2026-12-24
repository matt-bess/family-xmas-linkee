// the quiz master: clear of the presents while people join, and in front of the words when he pops up. node w71.mjs [tag] [tv size]
import{open}from'./wall.mjs';const tag=process.argv[2]||'w71',tvs=process.argv[3]||'1920x1080';const g=await open({tvs,screens:'p1:390x844,p2:390x844,qm:390x844',lag:15,w:3200,h:2200});const W=ms=>g.pg.waitForTimeout(ms),shot=async(n,w='tv')=>{await(await g.pg.$('#'+w)).screenshot({path:`out/${tag}-${n}.jpg`,type:'jpeg',quality:90})};
await g.pg.evaluate(()=>{__hub.nobots=true});await W(500);await g.act('start');await W(400);await g.tv.evaluate(()=>SHOW.skipIntro());await g.act('qmset',process.argv[4]||'nick');await W(600);await g.adv(6000);await shot('lobby');await shot('phone','p1');
console.log('front stage:',await g.tv.evaluate(()=>{const e=document.querySelector('.qpop'),c=e&&e.querySelector('canvas');return e?[e.className,c.width,c.height]:'none'}));
const ids=Object.keys((await g.G()).teams);const pop=async(n,ms=1500)=>{for(let i=0;i<ms/250;i++){await g.adv(250);await W(60)}await W(450);await shot(n)};
await g.act('deal','d1');await g.adv(3000);await g.act('flip');await g.act('next');await g.act('next');await g.adv(1500);await g.buzz(ids[0]);await g.adv(1800);await g.act('wrong');await pop('wrong',2500);await g.adv(4000);await g.buzz(ids[1]);await g.adv(1800);await g.act('right');await pop('right',1700);await pop('right2',900);await g.adv(3000);await shot('gone');
await g.act('deal','d2');await g.adv(3000);await g.act('flip');await g.act('next');await g.act('clue');await g.adv(900);await g.act('dead');await pop('dead',1900);
await g.act('qmsay','Turn the telly up');await pop('says',1200);
console.log([...new Set(g.errs.filter(e=>!/404|Allow attr|KHR_par/.test(e)))].slice(0,8).join('\n').slice(0,2500)||'no errors');await g.close();
