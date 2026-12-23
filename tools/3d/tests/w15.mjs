// resizing, full screen and quality steps must never break the TV
import{open}from'./wall.mjs';const g=await open({screens:'p1:390x844,qm:390x844',w:2000,h:2000});const w=ms=>g.pg.waitForTimeout(ms);
await w(600);await g.act('start');await w(500);await g.adv(3000);
const size=async(a,b)=>{await g.pg.evaluate(([a,b])=>{const d=document.getElementById('tv');d.style.width=a+'px';d.style.height=b+'px'},[a,b]);await w(500);await g.adv(400)};
await size(1024,600);await g.shot('tv','rs1');await g.act('deal','d3');await w(300);await g.adv(2600);await size(1600,900);await g.shot('tv','rs2');await g.act('flip');await g.act('next');await g.act('next');await w(300);await g.adv(1500);await size(1280,720);await w(400);await g.shot('tv','rs3');
for(const q of[0,1,2,3,4,5,6]){await g.tv.evaluate(q=>{SHOW.quality(q);SHOW.advance(50);SHOW.draw()},q);if(q===3||q===6)await g.shot('tv','rs-q'+q)}await g.tv.evaluate(()=>SHOW.quality(1));
await g.p1.locator('#buzz').click();await w(400);await g.adv(1300);await size(1500,844);await g.shot('tv','rs4');await g.adv(4000);await g.act('right');await w(300);await g.adv(800);await size(1280,720);await w(4000);await g.adv(3000);await g.shot('tv','rs5');
console.log(g.errs.filter(e=>!/voices\/|allowfull|dog.webp/.test(e)).join('\n')||'no errors');await g.close();
