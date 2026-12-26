/* ---------- team phone ---------- */
const buzzHap=p=>{try{navigator.vibrate&&navigator.vibrate(p)}catch(e){}};
function setAccent(hex){const h=String(hex||"#19b0e6"),n=parseInt(h.slice(1),16),r=[n>>16&255,n>>8&255,n&255],dark=r[0]+r[1]+r[2]<150,s=(dark?[74,88,98]:r).join(),st=document.documentElement.style;if(st.getPropertyValue("--tcr")!==s){st.setProperty("--tcr",s);st.setProperty("--tc",h)}}
const rcr=t=>{const n=parseInt(tcol(t).slice(1),16),r=[n>>16&255,n>>8&255,n&255];return r[0]+r[1]+r[2]<150?"74,88,98":r.join()};
let iceGone=null,wasMine=false;
/* the LINKEE button wakes up a moment after question 1 does. Before that there's nothing to have got, and thumbs are still busy throwing sprouts
   from the "Have a play" screen that's just folded away underneath them (Matt, 26 Dec) */
const BZH={k:"",at:0,t:0,ms:900};
function bzHold(){if(!live())return false;const q=G.phase==="q"&&(G.shown|0)>0;if(!q)return true;if(BZH.k!==dk()){BZH.k=dk();BZH.at=(G.shown|0)>1?0:Date.now();clearTimeout(BZH.t);if(BZH.at)BZH.t=setTimeout(draw,BZH.ms+20)}return Date.now()-BZH.at<BZH.ms}
function updTeam(){
  TABS.forEach(([k])=>{const b=document.querySelector(`[data-tab="${k}"]`);b.classList.toggle("on",tab===k);b.setAttribute("aria-pressed",tab===k)});
  $("#tplay").hidden=tab!=="play";$("#tcards").hidden=tab!=="cards";$("#tboard").hidden=tab!=="board";$("#dock").hidden=tab!=="play";
  const fh=faces(me.id,tcol(me));if($("#tfaces").dataset.h!==fh){$("#tfaces").innerHTML=fh;$("#tfaces").dataset.h=fh}
  $("#status").textContent=statusText();
  const b=$("#buzz"),t=me&&G?.teams?.[me.id],w=$("#bzw");
  const out=!!(t&&G.out.includes(me.id)),mine=!!G&&G.buzzer===me?.id&&live(),qp=(G?.queue||[]).indexOf(me?.id),sent=!!G&&myBuzz===dk()&&!mine&&qp<0&&!out;
  const hold=bzHold();b.disabled=!(t&&canBuzz(me.id)&&myBuzz!==dk())||hold;
  const between=G?.phase==="won"||G?.phase==="dead",lv=live();
  const cap=between?`Next card incoming${dots}`:mine?"You're up!":lv&&qp>=0?`You're ${ord(qp+2)} in line`:lv&&sent?`Buzzing${dots}`:lv&&out?"Frozen out":!lv?(G?.phase==="over"?"Game over":"Waiting for a card"):hold?"Wait for question 1…":G?.buzzer?"Hit it to join the queue":"Hit it when you've got the link";
  if($("#bcap").dataset.h!==cap){$("#bcap").innerHTML=cap;$("#bcap").dataset.h=cap}
  const st=lv&&out?"ice":lv&&(mine||sent||qp>=0)?"held":b.disabled?"idle":"live";if(w.dataset.s!==st){w.dataset.s=st;w.classList.remove("ice","held","idle","live");w.classList.add(st)}
  const bl=mine?"You're up!":qp>=0&&lv?ord(qp+2)+" in line":"LINKEE!";if(b.textContent!==bl)b.textContent=bl;
  youUp(mine);hhPhone();stPhone();padTick();sgDraw();noteSub();showNew();iceTick(out&&lv&&tab==="play");
  const won=(t?.won||[]).slice().reverse(),wb=$("#wbadge");
  wb.hidden=!won.length;wb.textContent=won.length;
  const mh=teamOf(me.id)?rowHTML(me.id,{bare:true}):`<p class="mute">Your letters appear once the question master adds you to the game.</p>`;if($("#mine").dataset.h!==mh){$("#mine").innerHTML=mh;$("#mine").dataset.h=mh}
  $("#wcount").textContent=won.length?won.length+" so far":"";
  const wh=won.length?`<div class="wonlist">${won.map((x,i)=>`<div class="wcard" style="--i:${i%7}"><div class="wl" style="--c:${COL[x.l]||"#5a6"}"><span>${esc(String(x.l||"?")[0])}</span>${itemSVG(x.l,"witem")}</div><p><small>${x.hh?"Head to head":"Card "+(x.r|0)}</small>${esc(x.k)}</p></div>`).join("")}</div>`:`<p class="mute">Win a card and it lands here.</p>`;if($("#wonlist").dataset.h!==wh){$("#wonlist").innerHTML=wh;$("#wonlist").dataset.h=wh}
  const th=tradeHTML();if($("#trade").dataset.h!==th){$("#trade").innerHTML=th;$("#trade").dataset.h=th}
  if(teamsReady&&gReady&&me&&!teams[me.id]&&!G?.teams?.[me.id])$("#status").innerHTML=`You're not in the game any more. <button class="linkb" data-act="rejoin">Rejoin as ${esc(me.name)}</button>`;
}
function youUp(on){const y=$("#you");if(on!==wasMine){wasMine=on;if(on)buzzHap([90,50,90,50,220])}if(!on){y&&y.remove();return}if(y)return;
  const v=(tfSt?.v||[]).map(x=>String(x||"").trim()),l=v[4],qs=[0,1,2,3].filter(i=>v[i]),d=document.createElement("div");d.id="you";d.setAttribute("aria-live","assertive");
  d.innerHTML=`<div><h2>You're up!</h2><p class="say">${esc(youWho())}Say the link out loud</p></div><div class="who${l||qs.length||mateLinks()?" has":""}"${plOf(me.id).length>2?` style="--f:min(${Math.min(l||qs.length||mateLinks()?19:30,Math.floor(94/plOf(me.id).length))}vw,24vh)"`:""}>${faces(me.id,tcol(me))}${l||qs.length?`<div class="mine">${l?`<b>You wrote</b><div class="l">${esc(l)}</div>`:""}${qs.length?`<b>Your answers</b><ol>${[0,1,2,3].map(i=>`<li${v[i]?"":' style="opacity:.35"'}>${esc(v[i]||"–")}</li>`).join("")}</ol>`:""}</div>`:""}${mateLinks()}</div><p class="wait">The question master decides if you're right</p>`;document.body.appendChild(d);document.activeElement?.blur?.()}
/* frozen out: a sheet of ice over the card that you can rub off while everyone else plays on */
function iceTick(on){const st=document.querySelector("#tplay .stage"),k=dk();let c=$("#ice");if(!on||iceGone===k){c&&c.remove();$(".icet")?.remove();return}if(c||!st)return;const wait=frzUntil-Date.now();if(wait>0){setTimeout(draw,wait+30);return}
  const r=st.getBoundingClientRect(),d=Math.min(2,devicePixelRatio||1),W=r.width+8,H=r.height+8;c=document.createElement("canvas");c.id="ice";c.width=W*d;c.height=H*d;const x=c.getContext("2d");x.scale(d,d);const g=x.createLinearGradient(0,0,W,H);g.addColorStop(0,"#bfe6f8");g.addColorStop(.5,"#7fbfdc");g.addColorStop(1,"#d9f3ff");x.fillStyle=g;x.globalAlpha=.94;x.fillRect(0,0,W,H);x.globalAlpha=1;
  const im=new Image();im.onload=()=>{x.globalCompositeOperation="screen";x.globalAlpha=.8;for(let a=0;a<W;a+=300)for(let b=0;b<H;b+=300)x.drawImage(im,a,b,300,300);x.globalAlpha=1;x.globalCompositeOperation="destination-out"};im.src="set/frost.jpg";
  st.style.position="relative";st.appendChild(c);const t=document.createElement("div");t.className="icet";t.innerHTML="Frozen out!<small>Rub the ice off to watch</small>";st.appendChild(t);
  let last=null,n=0;const rub=e=>{if(!e.buttons&&e.pointerType==="mouse")return;const p=[e.clientX-c.getBoundingClientRect().left,e.clientY-c.getBoundingClientRect().top];x.globalCompositeOperation="destination-out";x.lineCap="round";x.lineWidth=54;x.shadowBlur=14;x.shadowColor="#000";x.beginPath();x.moveTo(...(last||p));x.lineTo(p[0]+.1,p[1]);x.stroke();if(last)n+=Math.hypot(p[0]-last[0],p[1]-last[1]);last=p;t.classList.add("off");if(n>W*7){iceGone=k;c.style.transition="opacity .6s";c.style.opacity=0;setTimeout(()=>c.remove(),650)}e.preventDefault()};
  c.addEventListener("pointerdown",e=>{last=null;c.setPointerCapture?.(e.pointerId);rub(e)});c.addEventListener("pointermove",rub);c.addEventListener("pointerup",()=>{last=null})}
function wonShow(e){const d=document.createElement("div");d.id="wonx";const c=G?.teams?.[me.id]?.c||{},left=6-filled(c);d.innerHTML=`${letImg(e.l)}<h2>You got it!</h2><p>${e.cr?"A cracker card: "+lname(e.l)+" twice!":left<=0?"That's LINKEE!":left===1?"Just one letter to go!":"You won "+lname(e.l)}</p>`;document.body.appendChild(d);buzzHap([60,40,60,40,60,40,260]);setTimeout(()=>d.remove(),3500)}

/* things to throw: tap one, or flick it up off the top of the phone and it lands on the TV. With no other team in the room it hits the quiz
   master, or the front of the TV */
let flying=null;
function rxTarget(){const others=teamIds().filter(x=>x!==me.id);let to=G?.buzzer&&G.buzzer!==me.id&&live()?G.buzzer:null;if(!to&&others.length)to=others.slice().sort((a,b)=>{const x=teamOf(a).c,y=teamOf(b).c;return filled(y)-filled(x)||spares(y)-spares(x)})[0];return to||(G?.qm?"qm":"tv")}
function sendRx(v){const wt=padIn();if(!wt&&(!me||!G)){toast("Wait for the game to start");return false}if(Date.now()-rxAt<(wt?3000:4000)){toast("Steady on! One every few seconds.");return false}const pt=PAD.to&&PAD.to!=="*"?PAD.to:"",to=wt?pt||"*":$("#pad")&&pt&&teamOf(pt)?pt:rxTarget();if(v!=="cheer"&&!to){toast("Nobody to throw it at yet!");return false}
  rxAt=Date.now();{const rx={k:v,to:v==="cheer"?null:to,at:Date.now()};if(wt){hbSay({rx});hbPeers()}else db.doc("teams/"+me.id).update({rx}).catch(()=>{})}fx(v==="cheer"?"pop":"whoosh");buzzHap(25);toast(v==="cheer"?"Cheer sent to the TV!":to==="tv"?"Splat! Right on the TV.":wt?"Look at the TV…":"Thrown at "+(to==="qm"?G.qm?.name||"the question master":teamOf(to)?.name||"them")+"!");const k=$("#dock");if(k){k.classList.remove("cool");void k.offsetWidth;k.classList.add("cool");setTimeout(()=>k.classList.remove("cool"),4000)}return true}
document.addEventListener("pointerdown",e=>{const b=e.target.closest?.(".side button[data-rx]");if(!b||flying)return;const r=b.getBoundingClientRect(),im=b.querySelector("img");e.preventDefault();b.setPointerCapture?.(e.pointerId);
  const f=im.cloneNode();f.className="fly3";document.body.appendChild(f);im.style.opacity=0;flying={v:b.dataset.rx,im,f,x0:r.left+r.width/2-29,y0:r.top+r.height/2-29,sx:e.clientX,sy:e.clientY,x:0,y:0,h:[[e.timeStamp,e.clientX,e.clientY]],id:e.pointerId};f.style.transform=`translate(${flying.x0}px,${flying.y0}px) scale(1.12)`},{passive:false});
document.addEventListener("pointermove",e=>{const a=flying;if(!a||e.pointerId!==a.id)return;a.x=e.clientX-a.sx;a.y=e.clientY-a.sy;a.h.push([e.timeStamp,e.clientX,e.clientY]);if(a.h.length>6)a.h.shift();a.f.style.transform=`translate(${a.x0+a.x}px,${a.y0+a.y}px) scale(1.35) rotate(${a.x*.4}deg)`});
const drop=e=>{const a=flying;if(!a||e.pointerId!==a.id)return;flying=null;const h=a.h,l=h[h.length-1],p=h[0],dt=Math.max(16,l[0]-p[0]),vy=(l[2]-p[2])/dt,vx=(l[1]-p[1])/dt,tap=Math.hypot(a.x,a.y)<12,go=e.type==="pointerup"&&(tap||vy<-.35||a.y<-110);const back=()=>{a.im.style.opacity="";a.f.remove()};
  if(!go){a.f.style.transition="transform .25s";a.f.style.transform=`translate(${a.x0}px,${a.y0}px)`;setTimeout(back,250);return}
  if(!sendRx(a.v)){back();return}
  const x1=a.x0+a.x,y1=a.y0+a.y,tx=tap?innerWidth/2-29+(Math.random()-.5)*80:x1+vx*260,an=a.f.animate([{transform:`translate(${x1}px,${y1}px) scale(1.35) rotate(0deg)`},{transform:`translate(${(x1+tx)/2}px,${y1*.35-60}px) scale(1.15) rotate(300deg)`,offset:.55},{transform:`translate(${tx}px,-140px) scale(.5) rotate(620deg)`}],{duration:tap?520:Math.max(240,Math.min(520,420/Math.max(.6,-vy))),easing:"cubic-bezier(.3,.3,.6,1)"});an.onfinish=()=>{a.f.remove();setTimeout(()=>{a.im.style.opacity=""},500)}};
document.addEventListener("pointerup",drop);document.addEventListener("pointercancel",drop);
document.addEventListener("keydown",e=>{const b=e.target.closest?.(".side button[data-rx]");if(b&&(e.key==="Enter"||e.key===" ")){e.preventDefault();sendRx(b.dataset.rx)}});
/* while typing an answer the dock shrinks; the buzzer still works */
document.addEventListener("focusin",e=>{if(built==="team"&&e.target.classList?.contains("pin"))document.body.classList.add("typing")});
document.addEventListener("focusout",e=>{if(e.target.classList?.contains("pin"))setTimeout(()=>{if(!document.activeElement?.classList?.contains("pin"))document.body.classList.remove("typing")},120)});
/* phone keyboards cover the bottom of the page, so lift the slim LINKEE bar to sit on top of the keyboard */
if(window.visualViewport){const lift=()=>{const v=visualViewport,k=document.body.classList.contains("typing")?Math.max(0,Math.round(innerHeight-v.height-v.offsetTop)):0,d=$("#dock");if(d)d.style.transform=k>60?`translateY(${-k}px)`:""};visualViewport.addEventListener("resize",lift);visualViewport.addEventListener("scroll",lift);document.addEventListener("focusin",()=>setTimeout(lift,350));document.addEventListener("focusout",()=>setTimeout(lift,200))}
/* the press itself: the buzzer goes down and a ring of light goes out */
document.addEventListener("pointerdown",e=>{const b=e.target.closest?.("#buzz");if(!b||b.disabled)return;const w=$("#bzw");w.classList.add("press");buzzHap(45);const r=document.createElement("div");r.className="wave";document.body.appendChild(r);setTimeout(()=>r.remove(),720);setTimeout(()=>w.classList.remove("press"),260)});
/* the card leans a little as an Android phone tilts (iPhones would need to ask first, so it stays still there) */
addEventListener("deviceorientation",e=>{if(built!=="team"||e.gamma==null||calm())return;const i=document.querySelector("#card .inner");if(!i||document.body.classList.contains("typing"))return;const c=(v,m)=>Math.max(-m,Math.min(m,v));i.style.setProperty("--ry",c(e.gamma*.22,7).toFixed(1)+"deg");i.style.setProperty("--rx",c((48-(e.beta||48))*.14,5).toFixed(1)+"deg")});

/* ---------- question master ---------- */
function updHost(){
  qsBank();ptTick();
  const nT=Object.keys(G?.teams||{}).length,nC=Object.keys(cards).length;
  const q=G?.phase==="q"?(G.cr?"Cracker card! ":"")+(!G.shown?"The card's flipped and blank. Reveal question 1 when you're ready.":G.clue?"The clue's out. Wait for a LINKEE, or bin the card.":G.shown===4?"All four are up. Reveal the clue if they're stuck.":G.kind==="music"?"Clip "+G.shown+" is playing on the TV.":G.kind==="picture"?"Picture "+G.shown+" is up.":"Question "+G.shown+" is up. Read it out."):"";
  const bz=G?.buzzer&&G.teams[G.buzzer]&&live()?G.teams[G.buzzer]:null,c=G?.cardId&&G.phase!=="lobby"?cards[G.cardId]:null;
  $("#hstat").textContent=!gReady?"Connecting…":!G?"No game running. Start one, then each team joins.":G.phase==="lobby"?`${nT} team${nT===1?"":"s"} in · ${nC} cards in the box`:G.phase==="back"?"Face down on the TV, playing for "+lname(G.letter)+". Flip it when you're ready."+(G.cr?" It's a cracker card: the winner gets the letter twice.":""):q||statusText();
  if(sgOn()&&!bz)$("#hstat").textContent=sgFree()?"Side games are on the TV. Deal to go back.":"Side games are on the TV. Carry on to go back.";
  $("#hstat").hidden=!!bz;const hq=bz?null:hhHost()||stHost();if(hq){$("#hstat").textContent=hq.hstat;if(!hhT)hhTick(200)}
  const K=(k)=>`<kbd>${k}</kbd>`;let b="";
  if(gReady&&!bz){if(!G)b=B("start","Start a new game");else switch(G.phase){
      case"lobby":b=B("deal","Deal the first card"+K("Space"),{dis:!nT||!cardsReady||!nC});break;
      case"back":b=B("flip","Flip the card"+K("Space"),{dis:!cards[G.cardId]});break;
      case"q":b=G.shown<4?B("next","Reveal question "+(G.shown+1)+K("Space"),{dis:!c}):!G.clue?B("clue","Reveal the clue"+K("Space"),{dis:!c}):B("dead","Nobody's got it"+K("Space"),{cls:"ghost"});break;
      case"won":case"dead":b=hq?hq.btn:B("deal","Deal the next card"+K("Space"),{dis:!nC})+(hhCan()&&!(G.duel&&!G.duel.given)?B("duel","Head to head",{cls:"ghost second"}):"")+(!hq&&G.nopad!==true&&G.play!==dk()&&Object.keys(G.teams||{}).length?B("letplay","Let everybody play",{cls:"ghost second"}):"");break;
      case"over":b=(G.party?B("start","New game",{cls:"ghost",arm:"Tap again: new game"}):B("party","Winners' party"+K("Space"))+B("start","New game",{cls:"ghost second",arm:"Tap again: new game"}));break}}
  const oh=bz||hq?"":oopsB()||oopwB();if($("#hoops").dataset.h!==oh){$("#hoops").innerHTML=oh;$("#hoops").dataset.h=oh}
  if($("#hbtns").dataset.h!==b){$("#hbtns").innerHTML=b;$("#hbtns").dataset.h=b}
  const jh=bz?`<section class="jdg" style="--rcr:${rcr(bz)}"><div class="hd" style="--f:${[64,64,64,54,46,42,38][Math.min(6,plOf(G.buzzer).length)]}px">${faces(G.buzzer)}<div><h2>${esc(bz.name)}!</h2><p>The link is <b>${esc(c?.link||"?")}</b>${(G.queue||[]).length?`<br>Next in line: ${(G.queue||[]).map(id=>esc(G.teams[id]?.name||"?")).join(", then ")}`:""}</p></div></div><div class="qgo">${B("right","Right"+K("Y"),{cls:"green"})}${B("wrong","Wrong"+K("N"),{cls:"no"})}</div>${oopwB()}</section>`:"";
  if($("#judge").dataset.h!==jh){$("#judge").innerHTML=jh;$("#judge").dataset.h=jh}document.body.classList.toggle("judging",!!bz);
  /* where we are */
  document.querySelector(".qm").classList.toggle("play",live());
  const ph=G?.phase,sh=G?.shown|0,done=!G||ph==="lobby"?0:ph==="back"?1:ph==="q"?2+sh+(G.clue?1:0):7,playing=!hq&&c&&(ph==="back"||ph==="q"||ph==="won"||ph==="dead");
  const qb=playing?`<span class="qtile">${letImg(G.letter)}</span><div class="qno">Card ${G.round}<small>for ${lname(G.letter)}${G.cr?" · cracker, worth double":""}${RND[kindOf(c)]?" · "+RND[kindOf(c)].n.toLowerCase():""}</small></div><div class="steps7" aria-hidden="true">${STEPS7.map(([l],i)=>`<i class="${i<done?"ok":i===done&&live()?"now":""}">${l}</i>`).join("")}</div>`:"";
  if($("#qbar").dataset.h!==qb){$("#qbar").innerHTML=qb;$("#qbar").dataset.h=qb}
  const kd=c?kindOf(c):"",qt=i=>kd==="music"?clipLabel(c.m?.[i]):(c.q?.[i]||"");
  const cue=hq?hq.cue:playing?`<div class="lnk"><small>${ph==="won"||ph==="dead"?"The link was":"The link"}</small><b>${esc(c.link)}</b></div><ol>${[0,1,2,3].map(i=>`<li class="${i<sh||ph==="won"||ph==="dead"?"":i===sh&&ph==="q"?"next":"todo"}" style="--q:${QCOL[i]}"><span class="n">${i+1}</span><div>${qt(i)?`<p>${esc(qt(i))}</p>`:""}${kd==="picture"?medHTML(mediaOf(c,i),i,"host"):""}<div class="a">${esc(c.a?.[i])}</div></div></li>`).join("")}</ol><div class="cl${G.clue?"":" todo"}"><b>Clue</b>${esc(c.clue||"none on this card")}</div>`
    :`<div class="empty">${!G?"Start a game, then hand out the phones.":ph==="over"?esc(G.teams[G.winner]?.name||"A team")+" "+vb(G.winner,"win")+"! Another game?":ph!=="lobby"&&!hq?"Getting the cards…":nT?"Everyone in? Deal the first card.":"Waiting for the first team. They can scan the code on the TV."}</div>${G&&(ph==="lobby")?qmPick():""}`;
  if($("#cue").dataset.h!==cue){$("#cue").innerHTML=cue;$("#cue").dataset.h=cue}
  /* a Quick Shot question fills his phone from top to bottom, whatever he'd scrolled to (Matt, 24 Dec: "doesn't pop up") */document.body.classList.toggle("qspop",!!hq?.pop);
  fitCue();
  const nPlayed=Object.keys(cards).filter(id=>(G?.deckUsed||G?.used||[]).includes(id)).length,nB=Object.values(cards).filter(k=>k.pack).length,pB=nB?Object.entries(cards).filter(([id,k])=>k.pack&&(G?.deckUsed||G?.used||[]).includes(id)).length:0;
  const backB=G&&nPlayed?` <button class="linkb" data-act="reshuffle" data-arm="Tap again: all ${nC} back in">Put them all back</button>`:"";
  const hc=`<p class="mute" style="margin:0">${cardsReady?(nC-nB)+" cards in the box: "+(nPlayed-pB)+" played, "+(nC-nB-nPlayed+pB)+" still to come."+(nB?G?.boost?` The booster pack's open: ${pB} of ${nB} played.`:` There's a booster pack of ${nB} for when they run out.${G?` <button class="linkb" data-act="boost" data-arm="Tap again to open it now">Open it now</button>`:""}`:"")+backB:"Loading cards…"}</p>`;
  if($("#hcard").dataset.h!==hc){$("#hcard").innerHTML=hc;$("#hcard").dataset.h=hc}
  const hm=$("#hmus"),isM=!!c&&kd==="music"&&ph!=="back"&&ph!=="lobby"&&ph!=="over";hm.hidden=!isM;
  if(isM){const n=sh,cp=G.play&&G.play.r===G.round&&G.media?.[G.play.i]?.k==="m"?G.play:null;let ca=cp?(cp.stop?"stop":cp.a||"play"):"";
    if(ca&&ca!=="stop"&&ca!=="pause"){const left=(cp.at||0)+31000-Date.now();if(left<=0)ca="done";else{clearTimeout(updHost._t);updHost._t=setTimeout(draw,left+200)}}
    const ctl=cp?`<div class="btns mctl"><span class="mlab">Clip ${cp.i+1}${ca==="pause"?" · paused":ca==="stop"?" · stopped":ca==="done"?" · finished":" · playing"}</span>${ca==="pause"?B("resume","▶ Resume",{cls:"small green"}):ca==="stop"||ca==="done"?"":B("pause","⏸ Pause",{cls:"small"})}${B("restart",ca==="stop"||ca==="done"?"⏮ Play again":"⏮ Restart",{cls:"small ghost"})}${ca==="stop"||ca==="done"?"":B("stop","■ Stop",{cls:"small ghost"})}</div>`:"";
    const hh=`${ctl}<div class="btns">${Array.from({length:n},(_,i)=>B("play","▶ Clip "+(i+1),{v:i,cls:"small ghost"})).join("")}</div>${hostPlay&&musMsg?`<p class="mute">${esc(musMsg)}</p>`:""}`;
    if(hm.dataset.h!==hh){hm.innerHTML=hh;hm.dataset.h=hh}}
  $("#herep").textContent=hostPlay?"Sound here: on":"Sound here: off";
  const vt=G?.vtv!==false,vh=G?`LINKEE voices play on <button class="chip ${vt?"on":""}" data-act="vtv" data-v="1">the TV</button> <button class="chip ${vt?"":"on"}" data-act="vtv" data-v="0">team phones</button>`:"";
  sgDraw();const hv=G?`${sgSwitch()}Surprises between cards <button class="chip ${G.hh!==false?"on":""}" data-act="hhset" data-v="1">now and then</button> <button class="chip ${G.hh===false?"on":""}" data-act="hhset" data-v="0">only when I say</button><br>Phones can play about between cards <button class="chip ${G.nopad!==true?"on":""}" data-act="padset" data-v="1">yes</button> <button class="chip ${G.nopad===true?"on":""}" data-act="padset" data-v="0">no</button><br>Play one now ${Object.entries(HHG).map(([k,g])=>`<button class="chip" data-act="duel" data-v="${k}" ${hhCan()&&!(G.duel&&!G.duel.given)&&!(G.steal&&!G.steal.given)?"":"disabled"}>${esc(g.n)}</button>`).join(" ")} <button class="chip" data-act="steal" ${stCan()?"":"disabled"}>Marley steals a letter</button>${hhWhy()}`:"";if($("#hhvtv").dataset.h!==hv){$("#hhvtv").innerHTML=hv;$("#hhvtv").dataset.h=hv}if($("#hvtv").dataset.h!==vh){$("#hvtv").innerHTML=vh;$("#hvtv").dataset.h=vh}
  $("#adjb").textContent=adjust?"Done fixing":"Fix letters";
  $("#tcount").textContent=nT?"("+nT+")":"";
  const thh=nT?Object.entries(G.teams).map(([id,t])=>`<div class="citem"><div style="display:flex;align-items:center;gap:10px;--f:36px">${faces(id)}${esc(t.name)}</div><button class="linkb" data-act="rm" data-v="${id}" data-arm="Tap again to remove">Remove</button></div>`).join(""):`<p class="mute">Nobody's joined yet.</p>`;if($("#hteams").dataset.h!==thh){$("#hteams").innerHTML=thh;$("#hteams").dataset.h=thh}
  const nOurs=Object.values(cards).filter(isOurs).length;
  $("#ccount").textContent=cardsReady?"("+nC+(nOurs?", "+nOurs+" ★ ours":"")+")":"";
  const used=G?.deckUsed||G?.used||[],canDeal=!!G&&(G.phase==="won"||G.phase==="dead"||(G.phase==="lobby"&&nT>0));
  const cl=Object.entries(cards).filter(([id,k])=>dkShow(id,k,used)).sort((a,b)=>(a[1].n|0)-(b[1].n|0)).map(([id,k])=>`<details class="cdet" data-id="${id}" ${openCards.has(id)?"open":""}><summary>${isOurs(k)?'<span class="ours" title="One of ours" aria-label="One of ours">★</span>':""}${esc(k.link)}<small>${isOurs(k)?"One of ours · ":""}${k.pack?"Booster pack · ":""}${kindOf(k)==="music"?"🎵 Music · ":kindOf(k)==="picture"?"🖼️ Picture · ":""}${k.level?"Level "+(k.level|0)+" · ":""}${id===nextUp?"dealt next · ":""}${G?.cardId===id&&G.phase!=="lobby"&&G.phase!=="over"?"in play now":used.includes(id)?"played":"not played yet"}</small></summary>
    <div class="cbody">${DKL.ed===id?dkForm(id,k)+"</div></details>":`${k.clue?`<p class="mute" style="margin:0">Clue: <b style="color:var(--ink)">${esc(k.clue)}</b></p>`:""}${k.fin?`<p class="mute" style="margin:8px 0 0">📸 Photo finish when it's won:</p><img class="hqimg" data-pic="${esc(k.fin)}" alt="Photo finish">`:""}<ol class="hq">${[0,1,2,3].map(i=>`<li>${listQ(k,i)}<b>${esc(k.a?.[i])}</b></li>`).join("")}</ol>
    <div class="btns" style="margin-top:12px;align-items:center">${B("deal","Deal this card next",{v:id,cls:"small",dis:!canDeal})}<button class="linkb" data-act="cedit" data-v="${id}">Edit</button><button class="linkb" data-act="cdel" data-v="${id}" data-arm="Tap again to delete">Delete card</button></div>${canDeal?"":`<p class="mute">${G?(G.phase==="lobby"?"Wait for a team to join first.":"Finish the card in play first."):"Start a game first."}</p>`}</div></details>`}`).join("")||`<p class="mute">${nC?"No cards like that.":"No cards in the box yet."}</p>`;
  if(cl!==lastCl&&!(DKL.ed&&$("#cedit")?.dataset.id===DKL.ed)){$("#clist").innerHTML=cl;lastCl=cl}
  const cdh=cardsReady?`<p class="mute" style="margin:0 0 10px">${nPlayed} of ${nC} played. Cards don't come round again until every card has been played.${G&&nPlayed?` <button class="linkb" data-act="reshuffle" data-arm="Tap again: all ${nC} back in">Put every card back in the box</button>`:""}</p>`:"";
  if($("#cdeck").dataset.h!==cdh){$("#cdeck").innerHTML=cdh;$("#cdeck").dataset.h=cdh}
  const fl=pplIds.filter(i=>PPL[i]).map(i=>`<div>${faceOf(PPL[i],"#2a5a70")}<span>${esc(PPL[i].name)}</span><button class="linkb" data-act="pprm" data-v="${esc(i)}" data-arm="Tap again">Remove</button></div>`).join("");if($("#facel").dataset.h!==fl){$("#facel").innerHTML=fl;$("#facel").dataset.h=fl}$("#facec").textContent=pplIds.length?"("+pplIds.length+")":"(none yet)";
  qvPanel();{const h=qmSayHTML(),e=$("#qmsw");if(e&&e.dataset.h!==h&&document.activeElement?.id!=="qmt"){e.innerHTML=h;e.dataset.h=h}const p=G?qmPick():"",f=$("#qmp2");if(f&&f.dataset.h!==p){f.innerHTML=p;f.dataset.h=p}}const cc=$("#codecur");if(cc)cc.textContent=joinCode?"("+joinCode+")":"(not set yet)";
  const gu=$("#gameurl");if(gu&&!gu.textContent)gu.textContent=location.origin+location.pathname;
  mkInit();
}
/* the autocue shrinks its writing until the whole card fits above the big button; if it still can't, the question being asked is kept in view */
let cueKey="",cueWas="";
function fitCue(){const c=$("#cue"),d=document.querySelector(".qdock");if(!c||!d)return;/* where it starts counts too: when the chooser above it shuts, there's suddenly room */const fixed=getComputedStyle(c).position==="fixed",top=fixed?0:c.getBoundingClientRect().top+scrollY;const key=[c.dataset.h,innerWidth,innerHeight,$("#judge").childElementCount,Math.round(top)].join("|");if(key===cueKey)return;const was=cueWas!==c.dataset.h;cueKey=key;cueWas=c.dataset.h;if($("#judge").childElementCount)return;
  if(fixed){c.style.setProperty("--dock",d.offsetHeight+"px");let k=1;c.style.setProperty("--cf","1");for(let i=0;i<14&&c.scrollHeight>c.clientHeight+1&&k>.55;i++){k*=.94;c.style.setProperty("--cf",k.toFixed(3))}return}
  /* (never less than nothing: the square root of that isn't a number, and the words would vanish) */const av=Math.max(0,innerHeight-top-d.offsetHeight-2);let k=1;c.style.setProperty("--cf","1");for(let i=0;i<12&&c.offsetHeight>av&&k>.68;i++){k=Math.max(.68,k*Math.max(.88,Math.min(.985,Math.sqrt(av/c.offsetHeight))));c.style.setProperty("--cf",k.toFixed(3))}
  c.querySelectorAll("img").forEach(i=>{if(!i.complete)i.onload=()=>{cueKey=cueWas="";fitCue()}});
  /* a Quick Shot question is always brought into view: he might have started it from further down the page */
  /* the start of any head to head as well */const hl=was&&c.querySelector(".hhl");if(hl&&c.getBoundingClientRect().top<-20){window.scrollTo({top:0,behavior:"smooth"});return}
  const sq=was&&c.querySelector(".qsq");if(sq){const r=sq.getBoundingClientRect();if(r.top<0||r.bottom>innerHeight-d.offsetHeight)window.scrollTo({top:0,behavior:"smooth"});return}
  if(was&&c.offsetHeight>av){const n=G?.phase==="q"?c.querySelectorAll("li")[Math.max(0,(G.shown|0)-1)]:null,b=(G?.clue?c.querySelector(".cl"):n)?.getBoundingClientRect();if(b){const lim=innerHeight-d.offsetHeight-6;if(b.bottom>lim)window.scrollBy({top:b.bottom-lim,behavior:"smooth"});else if(b.top<0)window.scrollBy({top:b.top-10,behavior:"smooth"})}else window.scrollTo({top:0,behavior:"smooth"})}}
/* (an iPhone's address bar coming and going counts as a resize too: that must never move the page) */
addEventListener("resize",()=>{if(built==="host"){cueKey="";fitCue()}});
/* on a phone, bring a new question out from behind the buzzer */
let seenQ="";
function showNew(){const k=dk()+":"+(G?.phase||"")+":"+(G?.shown|0)+(G?.clue?"c":"");if(k===seenQ||tab!=="play")return;const first=!seenQ,newDeal=seenQ.split(":")[0]!==k.split(":")[0];seenQ=k;if(first||document.activeElement?.classList?.contains("pin"))return;setTimeout(()=>{if(built!=="team")return;const dkk=$("#dock");if(newDeal||G?.phase!=="q"){window.scrollTo({top:0,behavior:"smooth"});return}const f=$("#cfront"),li=G.clue?f.querySelector(".clue")||f.querySelector(".tf-link"):f.querySelectorAll(".qs li")[(G.shown|0)-1];if(!li)return;const r=li.getBoundingClientRect(),lim=innerHeight-dkk.offsetHeight-4;if(r.bottom>lim)window.scrollBy({top:r.bottom-lim,behavior:"smooth"})},380)}
/* keep the TV, the question master's screen and phones in play from going to sleep */
let wake=null,wakeT=0;
async function keepAwake(){if(window.DEMO||!navigator.wakeLock||wake||document.visibilityState!=="visible"||Date.now()-wakeT<8000||!(role==="board"||role==="host"||role==="team"&&G&&G.phase!=="over"||rvPh()))return;wakeT=Date.now();try{wake=await navigator.wakeLock.request("screen");wake.addEventListener("release",()=>{wake=null;wakeT=0})}catch(e){wake=null}}
document.addEventListener("visibilitychange",()=>{if(document.visibilityState==="visible")keepAwake()});
/* laptop keys: Space or right arrow for the next step, Y or C for right, N or X for wrong, P to pause a clip */
document.addEventListener("keydown",e=>{if(built!=="host"||e.repeat||e.ctrlKey||e.metaKey||e.altKey||e.target.closest?.("input,textarea,select,summary,[contenteditable]"))return;const k=e.key.toLowerCase(),j=$("#judge .jdg"),hit=s=>{const b=document.querySelector(s);if(b&&!b.disabled){e.preventDefault();b.blur();b.click()}};
  if(j){if(k==="y"||k==="c")hit('#judge [data-act="right"]');else if(k==="n"||k==="x")hit('#judge [data-act="wrong"]');else if(k===" ")e.preventDefault();return}
  if(k===" "||k==="arrowright"||k==="pagedown")hit("#hbtns .btn");else if(k==="p")hit('#hmus [data-act="pause"],#hmus [data-act="resume"]')});

/* ---------- the TV: hand the game over to the 3D room (show.js) ---------- */
let glLost=0,SHOW=null,showSt="",FLAT=LS.get("lk_flat",false)||/[?&]flat/.test(location.search),showWhy="",joke=null;
const tv3=()=>role==="board"&&!FLAT&&!!SHOW,IMG={},FIGS={};
const okShape=()=>innerWidth/innerHeight>1.15&&innerWidth>=640;
async function startShow(){if(showSt==="loading"||SHOW)return;showSt="loading";
  try{const m=await import("./show.js?v="+BUILD);if(built!=="board3"){showSt="";return}
    const seenIntro=(()=>{try{return sessionStorage.getItem(NS+"lk_intro3")==="1"}catch(e){return false}})();
    $("#gl").addEventListener("webglcontextlost",e=>{e.preventDefault();showWhy="";if(++glLost>3){showWhy="The 3D picture kept dropping out, so here's the simple scoreboard.";goFlat(false);return}setTimeout(()=>{try{SHOW?.dispose()}catch(e){}SHOW=null;showSt="";built=null;draw()},900)});
    const[pm,dm]=await Promise.all(["people","dog"].map(n=>import("./"+n+".js?v="+BUILD).catch(()=>null)));SHOW=await m.createShow({people:pm&&pm.default,booth:pm&&pm.booth,dog:dm&&dm.default,canvas:$("#gl"),root:$("#tv3"),cardEl:$("#cfront"),art:{icons:ICONS,others},qr:QRM,esc,v:BUILD,calm:calm(),sfx:tvSfx,wag:()=>marley("wag"),intro:!seenIntro,introRows:true,splat:Object.fromEntries(Object.entries(RX).filter(([,v])=>v.sp).map(([k,v])=>[k,v.sp.replace("<svg ",'<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" ')])),onSnap:ptSnap,lines:QLINES,hasLine:qvReady,sayLine:qvSay,big:qBig,onSlow:f=>{showWhy="This screen only managed "+Math.round(f)+" pictures a second, so here's the simple scoreboard.";goFlat(true)},quality:LS.get("lk_q",null)||undefined});
    try{sessionStorage.setItem(NS+"lk_intro3","1")}catch(e){}showSt="on";window.SHOW=SHOW;$("#tv3l")?.remove();fitKey="";marley("sleep");hung().forEach((id,i)=>{getPic(id)});draw()}
  catch(e){showSt="failed";showWhy="This screen can't show the 3D room, so here's the simple scoreboard.";console.error(e);goFlat(false)}}
function goFlat(auto){try{SHOW?.dispose()}catch(e){}SHOW=null;showSt="";FLAT=true;if(!auto)LS.set("lk_flat",false);built=null;draw();if(showWhy)note(showWhy)}
/* pictures the 3D scene needs, decoded once */
function imgFor(k,src){const e=IMG[k];if(e&&e.src===src)return e.ok?e.img:null;const n=IMG[k]={src,ok:false,img:new Image()};n.img.onload=()=>{n.ok=true;draw()};n.img.src=src;return null}
function picsOf(id){const p=plOf(id);if(p.length){const l=p.map(x=>{const q=PPL[x];if(q.av)return{name:q.name,av:q.av,k:x+lookKey(q.av)};const im=imgFor("p:"+x,q.pic);if(!im)return null;if(!q.dep)return{name:q.name,img:im};if(!FIGS[x]||FIGS[x].src!==q.dep){try{const z=Float32Array.from(atob(q.dep),c=>c.charCodeAt(0)/255*.7);FIGS[x]={src:q.dep,geo:z.length>=q.g*q.g?SHOW.figure(z,q.g,q.g):null}}catch(e){FIGS[x]={src:q.dep,geo:null}}}return FIGS[x].geo?{name:q.name,img:im,fig:FIGS[x].geo}:{name:q.name,img:im}});return l.every(Boolean)?l:null}
  if(PICS[id]){const im=imgFor("t:"+id,PICS[id]);return im?[{img:im,own:1}]:null}return[]}
const picWas={},teamPh={};
function tvTags(id){const t=teamOf(id),c=t.c,miss=G?.phase!=="over"&&filled(c)===5?SLOTS.find(s=>!(c[s]>0)):null,a=[];if(miss)a.push({t:"needs "+lname(miss),k:"need"});if(t.pending)a.push({t:"just joined",k:"new"});else if(!teams[id]&&G?.phase!=="over")a.push({t:"gone home",k:"away"});if(live()&&G.buzzer===id)a.push({t:"LINKEE!",k:"bz"});const qi=(G?.queue||[]).indexOf(id);if(live()&&qi>=0)a.push({t:ord(qi+2)+" in line",k:"q"});if(live()&&(G.out||[]).includes(id))a.push({t:"frozen out",k:"out"});return a.slice(-2)}
function syncShow(){if(!SHOW||built!=="board3")return;const el=$("#card"),lv=G&&G.phase!=="lobby"&&G.cardId,ph=!G?"none":G.phase,fid=lv&&(ph==="won"||ph==="dead")&&/^[a-z0-9]{4,16}$/.test(String(G.reveal?.fin||""))?G.reveal.fin:"";
  const ids=teamIds();if(ph!=="q"&&ph!=="back"||!syncShow.o)ids.sort((a,b)=>{const x=teamOf(a).c,y=teamOf(b).c;return filled(y)-filled(x)||spares(y)-spares(x)||(+teams[a]?.at||0)-(+teams[b]?.at||0)});else ids.sort((a,b)=>(syncShow.o.indexOf(a)+1||99)-(syncShow.o.indexOf(b)+1||99));syncShow.o=ids;
  let turned=el._turned?(fid?"photo":"letter"):"";if(ph==="over"&&sawLive&&G.cardWinner){if(syncShow.ov!==dk()){syncShow.ov=dk();syncShow.ot=Date.now();setTimeout(draw,2850)}if(Date.now()-syncShow.ot>=2800)turned="letter"}if(turned&&G.cr&&syncShow.jk===dk()&&Date.now()<syncShow.jt){turned="";clearTimeout(syncShow.jw);syncShow.jw=setTimeout(draw,Math.max(60,syncShow.jt-Date.now()+30))}if(turned==="photo"&&!PIC[fid]){getPic(fid);if(!syncShow.w||syncShow.w.f!==fid)syncShow.w={f:fid,t:Date.now()};if(Date.now()-syncShow.w.t<3500){turned="";setTimeout(draw,400)}else turned=ph==="won"?"letter":""}
  const ts=ids.map(id=>{const t=teamOf(id),c=t.c;let p=teams[id]||!picWas[id]?picsOf(id):null;if(p)picWas[id]=p;else p=picWas[id]||[];return{id,name:t.name,col:tcol(t)==="#232323"?"#59656f":tcol(t),c:{...c},spares:spareList(c),hat:!!t.hat,pics:p,photo:PICS[id]?(teamPh[id]=imgFor("t:"+id,PICS[id])||teamPh[id]||null):null,tags:tvTags(id),need:filled(c)===5?SLOTS.find(s=>!(c[s]>0)):null}});
  const w=G?.teams?.[G.cardWinner];
  ts.push(...hbRows());SHOW.sync({phase:lv||ph==="none"||ph==="lobby"?ph:"lobby",key:lv?dk():null,letter:G?.letter,round:G?.round|0,cr:!!G?.cr,kind:G?.kind||"",flipped:el.classList.contains("flipped")||(ph==="won"||ph==="dead"||ph==="over")&&!turned,turned,photo:fid?PIC[fid]:null,link:String(G?.reveal?.link||"").replace(/\s*\((accept|not)\b[^)]*\)/gi,""),who:ph==="won"&&w?w.name+" found the link":"The link was",winner:ph==="won"||ph==="over"?G.cardWinner:null,buzzer:live()?G.buzzer:null,out:live()?G.out||[]:[],need:lv?ids.filter(id=>{const c=teamOf(id).c;return filled(c)===5&&!(c[G.letter]>0)}):[],steal:stView(),qm:qmView(),rest:G?.nopad!==true&&!!G?.play&&G.play===dk(),fly:!!el._fly&&!turned,teams:ts});qmTalk();
  SHOW.duel(hhView());SHOW.steal(stView());SHOW.party(ptView());if(turned==="photo")hangPhoto(fid);hangTick();
  const tk=$("#tick"),bz=live()&&G?.buzzer&&teamOf(G.buzzer);if(tk){tk.classList.toggle("ans",!!bz);if(bz){tk.style.setProperty("--rcr",rcr(bz));const s="Over to "+bz.name+"…";if($("#news").textContent!==s)$("#news").textContent=s}}
  $("#qrs")?.classList.toggle("off",ph==="none"||ph==="lobby"||!!bz||ph==="over"||["finale","hh"].includes(SHOW.busy()));$("#tv3").classList.toggle("sing",musOn>=0);
  document.querySelectorAll("#tv3 .mus").forEach(m=>m.classList.toggle("on",musOn>=0&&m.textContent.includes("Clip "+(musOn+1))));
  if(ph!=="over"&&syncShow.fin){syncShow.fin=null;SHOW.fire("finaleOff")}}
/* photo finishes get hung on the wall, five at a time */
const hung=()=>LS.get("lk_wall",[]);
function hangPhoto(id){const h=hung();if(h[h.length-1]===id||h.includes(id))return;h.push(id);LS.set("lk_wall",h.slice(-5));setTimeout(()=>{hangTick.k="";hangTick()},6000)}
function hangTick(){const h=hung(),k=h.map(i=>i+(PIC[i]?1:0)).join();if(hangTick.k===k||!SHOW)return;hangTick.k=k;const O=[0,3,1,4,2];h.forEach((id,i)=>{if(!PIC[id]){getPic(id);return}const im=imgFor("w:"+id,PIC[id]);if(im)SHOW.hang(O[i],im);else hangTick.k=""})}
/* the card's writing: the page's own HTML, sized to the 3D card */
const plain=a=>String(a||"").replace(/\s*\((accept|also accept|also|not|allow)\b[^)]*\)/gi,"");
function fit3(){const front=$("#cfront");if(!front||!SHOW)return;const h=parseFloat(front.style.height)||front.clientHeight,fk="3|"+h+"|"+innerWidth+"|"+lastFrontKey+"|"+front.querySelectorAll("img").length;if(fk===fitKey)return;fitKey=fk;$("#card").style.setProperty("--cardh",h+"px");
  const over=()=>front.scrollHeight>h+1;let k=1.17;front.style.setProperty("--k","1.17");
  const pg=front.querySelector(".qs.pgrid");if(pg)front.style.setProperty("--pmb","70px");else front.style.removeProperty("--pmb");
  for(let i=0;i<12&&over()&&k>.45;i++){k=Math.max(.45,k*Math.min(.97,Math.sqrt(h/front.scrollHeight)));front.style.setProperty("--k",k.toFixed(3))}
  /* the writing's settled; now each picture gets the height of its own square, less what's written under it */
  if(pg){const row=(pg.clientHeight-(parseFloat(getComputedStyle(pg).rowGap)||0))/2-6;pg.querySelectorAll(".pc").forEach(c=>{const p=c.querySelector(".pcb"),pe=p.classList.contains("pe");let room=row;[...c.children].forEach(x=>{if(x!==p)room-=x.offsetHeight+6});if(pe)room-=p.querySelector(".ans").offsetHeight+6;c.style.setProperty("--pmb2",Math.max(40,room/k/(pe?.68:1)).toFixed(0)+"px")})}
  const pbm=front.querySelector(".pbm");if(pbm)front.style.setProperty("--pbh",Math.max(60,pbm.clientHeight-8)+"px");
  front.querySelectorAll(".emo").forEach(e=>{e.style.fontSize="";const box=e.closest(".pbm,.pc,.pth");if(!box)return;const w=box.clientWidth-10;let fs=parseFloat(getComputedStyle(e).fontSize)||40;for(let i=0;i<24&&e.scrollWidth>w&&fs>12;i++){fs*=.9;e.style.fontSize=fs.toFixed(1)+"px"}})}
/* the dog sleeps along the ticker, looks up when someone buzzes and wags when someone wins */
const MCL={sleep:{f:[0,1,2,1],fps:1.1,loop:1},wake:{f:[0,3,4,5,6,6,6,6,7,7,6,6,8,8,6,5,4,3,0],fps:5,then:"sleep"},wag:{f:[3,4,5,6,9,10,9,10,9,10,9,10,9,10,9,10,9,10,6,5,4,3,0],fps:8,then:"sleep"}};let mar={c:"sleep",i:0,t:0};
function marley(k,id){if(SHOW?.dog){SHOW.marley.play(k,id);return}clearTimeout(mar.t);if(calm())k="sleep";mar={c:k,i:0,t:0};$("#mar")?.classList.toggle("zz",k==="sleep");marTick()}
function marTick(){const el=$("#mar");if(!el)return;const c=MCL[mar.c];if(mar.i>=c.f.length){if(c.loop)mar.i=0;else{marley("sleep");return}}const f=c.f[mar.i++];el.style.backgroundPosition=(f%4)/3*100+"% "+(f/4|0)/2*100+"%";mar.t=setTimeout(marTick,1000/c.fps)}
let mouseT=0;addEventListener("mousemove",()=>{const t=$("#tv3");if(!t)return;t.classList.add("mouse");clearTimeout(mouseT);mouseT=setTimeout(()=>t.classList.remove("mouse"),2600)});
const Q3=["auto",0,2,4,6],Q3N=["auto","best","good","light","lightest"];
