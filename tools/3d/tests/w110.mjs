// the question master's card panel: the link, the four questions, the answers and the clue are there to be read at every step, whatever was sitting above
// the panel a moment before (the chooser, the side games row, the big reveal).   node w110.mjs [sizes]
// Before: with the chooser above it there was "less than no room", the sums came to "not a number", and every word shrank to nothing until his next tap
import{open}from'./wall.mjs';
const sizes=(process.argv[2]||'390x664,390x844,320x568,360x640,820x1180,1280x800').split(','),out=[];let ok=0,bad=0;
for(const size of sizes){
  const g=await open({tvs:'480x270',screens:`p1:360x640,p2:360x640,qm:${size}`,lag:25,w:Math.max(1700,1300+ +size.split('x')[0]),h:1700}),W=ms=>g.pg.waitForTimeout(ms),qm=g.qm,X=c=>qm.evaluate(c=>__game.x(c),c);
  const say=(c,t,x='')=>{c?ok++:bad++;console.log(`${c?'  ok   ':'  NOT  '}${size}  ${t}${c?'':'   '+x}`)};
  const look=()=>qm.evaluate(()=>{const c=document.querySelector('#cue'),px=e=>e?parseFloat(getComputedStyle(e).fontSize):0,b=c.querySelector('.lnk b'),d=document.querySelector('.qdock'),r=c.getBoundingClientRect();return{cf:c.style.getPropertyValue('--cf')||'1',link:b?.textContent||'',lp:px(b),lh:b?b.getBoundingClientRect().height|0:0,q:[...c.querySelectorAll('li p')].map(px),a:[...c.querySelectorAll('li .a')].map(px),cl:px(c.querySelector('.cl')),h:c.offsetHeight,room:innerHeight-(r.top+scrollY)-d.offsetHeight|0,ch:!!document.querySelector('#hbh')?.childElementCount}});
  const read=async t=>{await W(700);const v=await look(),good=v.cf!=='NaN'&&v.lp>=20&&v.lh>=18&&v.q.length===4&&Math.min(...v.q)>=14&&v.a.length===4&&Math.min(...v.a)>=16&&v.cl>=13;say(good,t,JSON.stringify(v));return v};
  const pic=n=>g.shot('qm',`w110-${size}-${n}`);
  await g.pg.evaluate(()=>{__hub.nobots=true});await W(400);await g.act('start');await W(900);
  const l=await look();say(l.ch,'the chooser\'s up before the first card',JSON.stringify(l));
  await g.act('deal','d1');const v1=await read('first card, face down: the link, questions and answers are there');say(!v1.ch,'and the chooser\'s gone');await pic('1-dealt');
  await g.act('flip');await read('flipped');await g.act('next');const v2=await read('question 1');await pic('2-q1');
  await X('hbClick("hbopen")');const v3=await read('with the chooser opened half way through a card');say(v3.ch,'(it\'s open)');
  await X('hbClick("hbopen")');const v4=await read('and shut again');say(Math.abs(parseFloat(v4.cf)-parseFloat(v2.cf))<.02,'the writing\'s back to the size it was',v2.cf+' then '+v4.cf);
  for(let i=0;i<3;i++)await g.act('next');await read('all four up');await g.act('clue');await read('the clue');await g.act('dead');await read('nobody got it');
  await X('hbClick("hbopen")');await W(300);await g.act('deal','d2');const v5=await read('dealt with the chooser open: the next card');say(!v5.ch,'and the chooser\'s out of the way');await X('HB.open&&hbClick("hbopen")');await g.act('flip');await read('and flipped');await g.act('dead');
  await qm.evaluate(()=>document.querySelector('[data-act="sgtv"][data-v="games"]')?.click());await W(900);say(await X('sgOn()'),'the TV\'s on the side games');await g.act('deal','d3');await read('back to Linkee with a deal');await pic('3-from-side-games');await g.act('flip');await g.act('dead');await W(300);await qm.evaluate(()=>document.querySelector('[data-act="sgtv"][data-v="linkee"]')?.click());await W(700);await read('the TV\'s on Linkee again');
  await X('hbClick("hbopen")');await W(300);await g.act('duel','draw');await W(6200);const h=await qm.evaluate(()=>{const c=document.querySelector('#cue'),px=e=>e?parseFloat(getComputedStyle(e).fontSize):0;return{cf:c.style.getPropertyValue('--cf')||'1',rows:[...c.querySelectorAll('.hhl>div b')].map(px),how:px(c.querySelector('.hhr')),h:c.offsetHeight,ch:!!document.querySelector('#hbh')?.childElementCount}});say(h.cf!=='NaN'&&h.rows.length>1&&Math.min(...h.rows)>=13&&h.how>=13&&h.h>200,'a head to head started with the chooser open',JSON.stringify(h));await pic('4-duel');
  const e=g.errs.filter(e=>!/404|Allow attr|KHR_par|TextEncoder|is not a constructor/.test(e)).slice(0,5);if(e.length)console.log(e.join('\n'));await g.close()}
console.log(ok+' of '+(ok+bad)+' passed');
