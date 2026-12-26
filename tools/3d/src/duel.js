/* ---------- head to head: between cards, one player picked at random from every team, one quick game, one letter ----------
   The question master's screen runs it (G.duel). Each phone times its own player and reports in teams/<id>.du, so a slow
   signal can't cost anyone. The letter can never be the one that finishes LINKEE: that has to be won on a card. */
const HHG={
  clock:{n:"Stop the clock",s:"Stop your clock on exactly 10 seconds",how:["A clock starts counting on your phone","After 3 seconds it goes dark","Tap Stop when you think it says 10.00. Closest wins"]},
  lights:{n:"Copy the lights",s:"Copy the pattern from the TV. Best of three",how:["Watch the letters light up on the TV","Tap the same letters, in the same order, on your phone","Quickest to get it right wins the round. Best of three"]},
  draw:{n:"Quick draw",s:"Wait for NOW, then throw. Best of five",how:["Put a finger on whatever's on your phone","Wait… and flick it the moment it says NOW","Too early and you miss the round. First to win three"]}};
/* best of three, but quick draw's quick, so it's best of five, with something different to throw each time (Matt, 24 Dec) */
const HHTHROW={snow:["snowball","snowballs"],sprout:["sprout","sprouts"],sats:["satsuma","satsumas"],pie:["mince pie","mince pies"],pud:["pudding","puddings"]};
/* still level at the end (one each and one nobody got, say)? Sudden death, between whoever's level: the first to win a round takes it. Up to
   three of those, and then it's whoever's been quicker (Matt, 24 Dec) */
const HHSD=3,hhOf=D=>D.g==="draw"?5:3,hhNeed=D=>D.g==="draw"?3:2,hhSD=D=>D.g!=="shot"&&D.g!=="clock"&&(D.r|0)>hhOf(D),hhNext=D=>hhSD(D)||(D.r|0)>=hhOf(D)&&D.g!=="clock"&&D.g!=="shot",hhRnd=D=>hhSD(D)?"Sudden death":"Round "+D.r+" of "+hhOf(D),
  hhSeq=D=>{const x=hhSD(D)&&D.xs?.[D.r-hhOf(D)-1];return x?[...x].map(Number):D.seq||[]},hhItem=D=>{const l=D.it||[],k=l[((D.r|0)-1)%(l.length||1)];return HHTHROW[k]?k:"snow"};
/* everybody's clock, compared with the database's, so a round starts on every phone and on the TV at the same moment. Each device leaves
   itself a note stamped with the database's time, and sees how far out its own clock was */
const CK={off:0,ok:!!window.DEMO,at:0,busy:false};
async function ckSync(){if(window.DEMO||!db||CK.busy||document.hidden||CK.ok&&Date.now()-CK.at<9*60000)return;CK.busy=true;const F=FVAL();let best=null;
  try{const ref=db.doc("voices/k_"+PID);for(let i=0;i<4;i++){const a=Date.now(),p=performance.now();await ref.set({t:F.serverTimestamp(),at:a});const rt=performance.now()-p,t=(await ref.get()).data()?.t;const ms=t?.toMillis?t.toMillis():0;if(ms&&(!best||rt<best.rt))best={rt,off:ms-(a+rt/2)}}if(best&&best.rt<2500){CK.off=best.off;CK.ok=true;CK.at=Date.now()}}catch(e){}finally{CK.busy=false}}
const srvNow=()=>Date.now()+CK.off,HHLEAD=1100;
/* how long until this round starts. A device that hasn't managed to compare clocks guesses at how long the news took to get here */
const hhWait=D=>!D.T0?0:CK.ok?Math.max(0,Math.min(2600,D.T0-srvNow())):HHLEAD-350;
/* tellies show things a little late. If the side games have measured how late this one is, the TV starts that much early. What they measure has
   people's own fingers in it too, so not by all of it: a TV that's ahead of the phones has quick people going "too soon" (Matt 2, 24 Dec) */
const tvLate=()=>{const r=LS.get("pk_room",null),v=r&&(r.b??r.c);return typeof v==="number"&&Date.now()-(r.at||0)<864e5?Math.max(0,Math.min(110,v*1000-60)):45};
setTimeout(()=>{ckSync();setInterval(ckSync,60000)},7000);
/* copy the lights: four letters, then five, then six. The first round leaves time to read what to do */
const hhLen=r=>r>3?5:r+3,hhStepMs=r=>Math.max(440,690-r*60),hhLead=r=>r>3?3400:r>1?1700:3000,hhShowMs=r=>hhLead(r)+hhLen(r)*hhStepMs(r)+350,hhLimit=r=>4000+hhLen(r)*1000,HHROUNDS=3;
const hhD=()=>G?.duel&&G.duel.id&&HHG[G.duel.g]&&(G.phase==="won"||G.phase==="dead")?G.duel:null;
const hhName=(id,D=G?.duel)=>PPL[D?.who?.[id]]?.name||teamOf(id)?.name||"?";
const hhDu=(id,D)=>{const x=teams[id]?.du;return x&&x.id===D.id?x:null},hhRdy=(id,D)=>{const x=hhDu(id,D);return!!(x&&x.rdy&&x.rdy===(D.who[id]||1))};
/* how long the TV takes to get to the winner, and then to the letter */
const hhWinMs=D=>D.g==="shot"?4700:D.g==="clock"?1100+Object.keys(D.who).length*1000:3000,hhLetterMs=D=>hhWinMs(D)+2200+2900,hhGiveMs=D=>hhLetterMs(D)+1500;

/* the question master's side. If two question master screens are open, only the one that started the round runs it;
   another steps in if that one goes quiet */
const HID=(()=>{try{let h=sessionStorage.getItem(NS+"lk_hid");if(!h){h=Math.random().toString(36).slice(2,9);sessionStorage.setItem(NS+"lk_hid",h)}return h}catch(e){return Math.random().toString(36).slice(2,9)}})();
/* how long the TV takes to choose: there's no starting before it lands on somebody */
const HHLAND=4900,hhSpin=D=>D.ph==="pick"&&D.by===HID&&Date.now()-D.at<HHLAND;
let hhT=null;const hhTick=ms=>{clearTimeout(hhT);hhT=setTimeout(duelTick,ms)};
const hhAlive=D=>Object.keys(D.who).filter(id=>G.teams[id]&&!(D.out||[]).includes(id));
function hhChoose(id,not){const p=plOf(id).filter(x=>x!==not);if(!p.length)return"";const c=G.hhn=G.hhn||{},m=Math.min(...p.map(x=>c[x]|0)),l=p.filter(x=>(c[x]|0)===m),x=l[Math.random()*l.length|0];c[x]=(c[x]|0)+1;return x}
/* only teams with a phone here: one that's gone home keeps its letters but can't be asked to play */
const hhHere=()=>Object.keys(G.teams).filter(id=>teams[id]);
/* why the buttons are greyed out, in words */
const hhWhy=()=>{const t=!G||G.phase==="lobby"||G.phase==="over"?"These light up once a game's going, in the gap after a card.":hhHere().length<2?"These need two teams, each with a phone in.":!hhCan()?"These light up when the card in play is finished.":!stCan()&&!stAll().length&&!(G.duel&&!G.duel.given)?"Marley needs somebody to have a spare letter to pinch.":"";return t?`<small class="hhwhy">${t}</small>`:""};
const hhCan=()=>!!G&&(G.phase==="won"||G.phase==="dead")&&hhHere().length>=2;
/* about one card in five, from the third card on, never close together; the first one always turns up by card five */
function hhDue(){if(!hhCan()||G.hh===false||G.duel)return false;const r=G.round|0,since=r-(G.hhAt|0);return r>=3&&since>=3&&(Math.random()<.34||!G.hhAt&&r>=5)}
function hhBegin(v){if(v==="shot"&&!QB){qsBank();note("The questions are still loading. Try again in a moment.");return}let bag=(G.hhb||[]).filter(k=>HHG[k]&&(k!=="shot"||QB));if(!bag.length){bag=Object.keys(HHG).filter(k=>k!=="shot"||QB);for(let i=bag.length-1;i>0;i--){const j=Math.random()*(i+1)|0;[bag[i],bag[j]]=[bag[j],bag[i]]}if(bag[bag.length-1]===G.hhl)bag.unshift(bag.pop())}
  const g=HHG[v]?v:bag.pop();G.hhb=bag;G.hhl=g;G.hhAt=G.round|0;const all=hhHere(),ids=g==="shot"?qsTeams(all):all,who={};ids.forEach(id=>{who[id]=hhChoose(id)});const seq=[];while(seq.length<HHROUNDS+3){const x=Math.random()*6|0;if(x!==seq[seq.length-1])seq.push(x)}
  G.duel={id:Date.now().toString(36)+Math.random().toString(36).slice(2,5),g,who,ph:"pick",at:Date.now(),r:0,seq,dl:Array.from({length:5+HHSD},()=>1700+Math.random()*3300|0),...(g==="lights"?{xs:Array.from({length:HHSD},()=>{let t="";while(t.length<5){const x=String(Math.random()*6|0);if(!t.endsWith(x))t+=x}return t})}:{}),...(g==="draw"?{it:Object.keys(HHTHROW).sort(()=>Math.random()-.5)}:{}),out:[],res:{},in:{},by:HID,...(g==="shot"?{o:ids,cn:G.qcn||7,c:{}}:{})};
  musHush();news("Head to head! "+HHG[g].n+"…");save();hhTick(300);setTimeout(draw,HHLAND+60)}
function musHush(){if(G?.play&&!G.play.stop)G.play={...playMsg(G.play.i|0),a:"stop",stop:true}}
/* like the buzzes (checkBuzzes): while phones are reporting in, the question master also asks the database directly every few
   seconds, in case its live connection has stalled. If that's how a report was found, and it still hasn't come the usual way
   3 seconds later, the connection is restarted. */
let hhChkAt=0,hhChking=false;
async function hhCheck(){if(hhChking||document.hidden||!auth?.currentUser||Date.now()-hhChkAt<3500)return;hhChking=true;hhChkAt=Date.now();
  try{const j=await rest("teams"),D=hhD();if(!j||!D)return;let got=0;(j.documents||[]).forEach(x=>{const id=x.name.split("/").pop(),a=fsm(x.fields).du,t=teams[id],b=t?.du;if(t&&a&&a.id===D.id&&!(b&&b.id===D.id&&b.at>=a.at)){teams[id]={...t,du:{...a,_w:1}};got++}});
    if(got){onData();setTimeout(()=>{if(Object.values(teams).some(t=>t?.du?._w))reconnect()},3000)}}catch(e){}finally{hhChking=false}}
function hhGo(r){const D=G.duel;if(D.g==="shot"&&!QB){qsBank();clearTimeout(hhGo.t);hhGo.t=setTimeout(()=>{if(hhD()===D&&D.ph==="pick")hhGo(r)},400);return}D.by=HID;D.ph="go";D.r=r;if(D.g==="shot")qsStart(D);D.in={};D.rw=null;D.at=Date.now();D.T0=srvNow()+HHLEAD;save();hhTick(300)}
const hhMax=D=>D.g==="shot"?9e9:HHLEAD+(D.g==="clock"?3000+20000+4000:D.g==="lights"?hhShowMs(D.r)+hhLimit(D.r)+3500:700+D.dl[D.r-1]+2500+3500);
/* a phone stops working out the score when it's locked, or showing something else. If the question master's has, the TV carries on for it (it's
   signed in as him on the laptop), and gives it back as soon as he taps anything */
const hhRuns=()=>role==="host"||role==="board"&&canHost;let hhW={k:""};
function hhStand(){if(role!=="board"||!canHost)return;if(hhD()&&!G.duel.given&&!hhT)hhTick(900);if(stD()&&!G.steal.given&&!stT)stTickIn(900)}
function duelTick(){hhT=null;const D=hhRuns()?hhD():null;if(!D)return;const now=Date.now(),t=now-D.at;
  if(D.by&&D.by!==HID){/* (timed from when this screen first saw it, so it doesn't matter if the two clocks disagree) */const tv=role==="board",kk=[D.id,D.ph,D.r].join(),a=hhAlive(D),all=D.ph==="pick"&&D.g!=="shot"&&a.length>0&&a.every(id=>hhRdy(id,D));if(hhW.k!==kk)hhW={k:kk,at:now,rd:0};if(!all)hhW.rd=0;else if(!hhW.rd)hhW.rd=now;/* everybody's finished, and still no score? */if(!(D.ph==="go"&&a.length&&a.every(id=>{const x=hhDu(id,D);return x&&x.r===D.r&&"v" in x})))hhW.in=0;else if(!hhW.in)hhW.in=now;
    if(D.ph==="pick"?!(tv&&hhW.rd&&now-hhW.rd>3500):!(tv&&hhW.in&&now-hhW.in>2500)&&now-hhW.at<(D.ph==="go"?hhMax(D):D.ph==="done"?hhGiveMs(D):D.ph==="rps"?25000:4700)+(tv?1500:7000)){hhTick(700);return}D.by=HID}
  if(D.ph==="done"){if(D.given)return;if(t>=hhGiveMs(D)){hhGive();save()}else hhTick(Math.max(80,hhGiveMs(D)-t));return}
  hhTick(300);if(D.g==="shot"&&D.ph!=="pick"){qsTick(D,now);return}
  if(D.ph==="pick"){const a=hhAlive(D);if(t>7200&&a.length&&a.every(id=>hhRdy(id,D)))hhGo(1);else hhCheck();return}
  if(D.ph==="show"){if(t>(D.g==="draw"?2700:3300)+(D.r===hhOf(D)?1300:0))hhGo(D.r+1);return}
  hhCheck();D.in=D.in||{};const a=hhAlive(D);a.forEach(id=>{const x=hhDu(id,D);if(x&&x.r===D.r&&!D.in[id]&&"v" in x)D.in[id]={v:x.v,ms:x.ms|0}});
  if(!a.length||a.every(id=>D.in[id])||t>hhMax(D))hhScore()}
function hhScore(){const D=G.duel,a=hhAlive(D),I=D.in||{},res=D.res=D.res||{};
  if(D.g==="clock"){a.forEach(id=>{const v=I[id]?.v;res[id]={v:typeof v==="number"?v:null}});const off=id=>Math.abs(res[id].v-1e4);hhDone(a.filter(id=>res[id].v!==null).sort((x,y)=>off(x)-off(y))[0]||null);return}
  const next=w=>{if(w)res[w].p++;D.rw=w;if(w&&(hhSD(D)||res[w].p>=hhNeed(D))){hhDone(w);return}if(D.r<hhOf(D)){hhShow();return}
    const top=a.slice().sort((x,y)=>res[y].p-res[x].p||res[x].ms-res[y].ms)[0],best=top?res[top].p:0,lev=a.filter(id=>res[id].p===best);
    if(best>0&&lev.length>1&&D.r<hhOf(D)+HHSD){D.out=Object.keys(D.who).filter(id=>!lev.includes(id));hhShow();return}hhDone(best>0?top:null)};
  /* the pattern right and quickest wins the round. If nobody got it all, whoever got furthest does */
  if(D.g==="lights"){const n=hhLen(D.r);let w=null;a.forEach(id=>{const x=I[id]||{},s=Math.max(0,Math.min(n,x.v|0)),p=res[id]||{p:0,ms:0},t=x.ms|0||99999;res[id]={v:s,ok:s>=n,t,p:p.p|0,ms:(p.ms|0)+Math.min(t,20000)};if(s>0&&(!w||s>res[w].v||s===res[w].v&&t<res[w].t))w=id});next(w);return}
  let w=null;a.forEach(id=>{const v=I[id]?.v,p=res[id]||{p:0,ms:0},good=typeof v==="number";res[id]={v:good?v:v==="early"?"early":null,p:p.p|0,ms:(p.ms|0)+(good?v:2000)};if(good&&(w===null||v<res[w].v))w=id});next(w)}
function hhShow(){const D=G.duel;D.ph="show";D.at=Date.now();save();hhTick(300)}
/* a team's been taken out: with only one side left there's nothing to play for */
function hhLeft(id){const D=G?.duel;if(!D||D.given||!(id in(D.who||{})))return;if(D.g==="shot"||hhAlive(D).length<2){G.duel=null;news("Head to head called off.")}}
function hhDone(win){if(win&&!G.teams[win])win=null;const D=G.duel;D.ph="done";D.win=win;D.l=null;D.at=Date.now();if(win){const c=G.teams[win].c,miss=SLOTS.filter(s=>!(c[s]>0)),pool=SLOTS.filter(s=>!(miss.length===1&&s===miss[0]));D.l=pool[Math.random()*pool.length|0];news("Head to head: all eyes on the TV…")}else{D.given=1;news("Nobody won that one, so no letter. On with the game!")}save();hhTick(300)}
/* the letter goes in once the TV has made a fuss of it, or straight away if the next card is dealt first */
function hhGive(){const D=G?.duel;if(!D||D.ph!=="done"||D.given||!D.win||!D.l)return;D.given=1;const t=G.teams[D.win];if(!t)return;const had=t.c[D.l]>0;t.c[D.l]=(t.c[D.l]|0)+1;t.won=(t.won||[]).concat({r:G.round,l:D.l,k:HHG[D.g].n,hh:1});const st=stOf(t);st.hh=(st.hh|0)+1;const nm=hhName(D.win,D);
  news(nm+" won "+HHG[D.g].n+(nm===t.name?"":" for "+t.name)+": "+(had?"a spare "+lname(D.l).replace("the ",""):lname(D.l))+"!")}
Object.assign(H,{
  duel(v){if(!hhCan()){note("A head to head needs two teams and a finished card.");return}hhGive();G.duel=null;hhBegin(v)},
  hhgo(){const D=hhD();if(D?.ph==="pick")hhGo(1)},
  hhcall(){const D=hhD();if(D?.ph==="go"){D.by=HID;hhAlive(D).forEach(id=>{const x=hhDu(id,D);if(x&&x.r===D.r&&!D.in?.[id]&&"v" in x)(D.in=D.in||{})[id]={v:x.v,ms:x.ms|0}});hhScore()}},
  hhswap(id){const D=hhD();if(D?.ph!=="pick"||!(id in D.who))return;const was=D.who[id],now=hhChoose(id,was);if(!now){note("There's nobody else on that team to swap in.");return}if(was&&G.hhn?.[was])G.hhn[was]--;D.who[id]=now;news("Head to head: "+PPL[now].name+" steps in.");save()},
  hhskip(){hhGive();G.duel=null;news("Head to head called off.");save()},
  hhset(v){if(!G)return;G.hh=v==="1";save()}});

/* what the question master sees while it's on. Returns null when there's no head to head */
function hhHost(){const D=hhD();if(!D||D.ph==="done"&&D.given)return null;if(D.g==="shot"&&(D.ph==="go"||D.ph==="rps"))return qsHost(D);const g=HHG[D.g],ids=Object.keys(D.who).filter(id=>G.teams[id]),wait=ids.filter(id=>!hhRdy(id,D)).map(id=>hhName(id)),K=k=>`<kbd>${k}</kbd>`;
  const st=id=>{const x=hhDu(id,D),r=D.res?.[id]||{},got=x&&x.r===D.r&&"v" in x;if((D.out||[]).includes(id))return["Out","h-no"];if(D.ph==="pick")return hhRdy(id,D)?["Ready","h-ok"]:["Not ready",""];if(D.g==="shot")return D.win===id?["Wins the shot","h-ok"]:["So close",""];
    if(D.g==="clock"){const v=D.ph==="done"?r.v:got?x.v:undefined;return v===undefined?["Counting…",""]:v===null?["Missed it","h-no"]:[(v/1000).toFixed(2)+"s",D.ph==="done"&&D.win===id?"h-ok":""]}
    if(D.g==="lights"){const p=(r.p|0)?" · "+(r.p|0)+(r.p===1?" win":" wins"):"";return D.ph!=="go"?[(r.ok?(r.t/1000).toFixed(1)+"s":"Got "+(r.v|0)+" of "+hhLen(D.r))+p,D.rw===id?"h-ok":r.ok?"":"h-no"]:got?x.v>=hhLen(D.r)?["Got it"+p,"h-ok"]:["Slipped"+p,"h-no"]:["Playing…"+p,""]}
    const v=got?x.v:undefined,p=(r.p|0)?" · "+(r.p|0)+(r.p===1?" win":" wins"):"";return v===undefined?["Waiting…"+p,""]:v==="early"?["Too soon"+p,"h-no"]:v===null?["Too slow"+p,"h-no"]:[(v/1000).toFixed(2)+"s"+p,D.rw===id?"h-ok":""]};
  const cue=`<div class="lnk"><small>Head to head</small><b>${esc(g.n)}</b></div><p class="hhr">${esc(D.ph==="pick"?([].concat(g.how).join(". ")+".").replace(/([!?])\./g,"$1"):D.g==="lights"?hhRnd(D)+": "+hhLen(D.r)+" letters, "+(hhSD(D)?"and whoever wins it wins":"first to win two"):D.g==="draw"?hhRnd(D)+": "+HHTHROW[hhItem(D)][1]+". "+(hhSD(D)?"Whoever wins it wins":"First to win three"):D.g==="shot"?"First to clear their coins and win the shot":"Closest to 10.00 wins")}</p><div class="hhl">${ids.map(id=>{const t=G.teams[id],p=PPL[D.who[id]],[a,k]=st(id);return`<div class="${D.ph==="done"&&D.win===id?"h-win":""}">${p?faceOf(p,tcol(t)):`<span class="fc sq" style="--c:${tcol(t)}"><b>${esc((t.name[0]||"?").toUpperCase())}</b></span>`}<span><b>${esc(p?p.name:"Their pick")}</b><small>${esc(t.name)}</small></span>${D.ph==="pick"&&plOf(id).length>1?`<button class="linkb" data-act="hhswap" data-v="${id}">Swap</button>`:""}<em class="${k}">${esc(a)}</em></div>`}).join("")}</div>${D.ph==="done"&&D.win?`<p class="hhr">${esc(hhName(D.win))} wins ${esc(lname(D.l))}${hhName(D.win)===G.teams[D.win]?.name?"":" for "+esc(G.teams[D.win]?.name)}.</p>`:""}${D.g==="shot"&&D.ph==="pick"?`<p class="hhr">Coins each ${QSNS.map(n=>`<button class="chip ${D.cn===n?"on":""}" data-act="qscn" data-v="${n}">${n}</button>`).join(" ")}</p><p class="hhr">Seconds to answer ${QSSEC.map(n=>`<button class="chip ${qsSecs({sx:D.sx??G.qsx})===n?"on":""}" data-act="qssx" data-v="${n}">${n||"No limit"}</button>`).join(" ")}</p>`:""}${D.ph==="done"?"":`<p class="hhr"><button class="linkb" data-act="hhskip" data-arm="Tap again to call it off">Call it off</button></p>`}`;
  return{cue,hstat:hhSpin(D)?"Watch the TV. It's choosing who plays.":D.ph==="pick"?D.g==="shot"?"Tap when you're ready to read the first question out.":wait.length?"Hand over the phones. Waiting for "+wait.join(", ")+".":"Everyone's ready!":D.ph==="go"?D.g==="clock"?"Clocks are running. No counting out loud!":D.g==="lights"?"The pattern's on the TV. Then they copy it on their phones.":"Shh… wait for it.":D.ph==="show"?hhNext(D)?"It's a draw, so it's sudden death next.":"Next round coming up.":"Watch the TV.",
    btn:hhSpin(D)?B("hhgo","Choosing who plays…",{cls:"ghost",dis:1}):D.ph==="pick"?B("hhgo",(D.g==="shot"?"First question":"Start")+K("Space"),{cls:wait.length&&D.g!=="shot"?"ghost":"green"}):D.ph==="done"?B("deal","Deal the next card"+K("Space"),{cls:"ghost"})+(qsBack(D)?`<div class="qsb2">${B("qsundo","Undo that",{cls:"ghost"})}</div>`:""):B("hhcall","Call time",{cls:"ghost"})}}

/* the phone's side */
let hhk="",hhl={t:[],raf:0};const HHSPIN=4700;
const hhAt=(ms,f)=>hhl.t.push(setTimeout(f,ms));
function hhStop(){hhl.t.forEach(clearTimeout);hhl.t=[];cancelAnimationFrame(hhl.raf)}
/* a report goes two ways, like a buzz: through Firebase, and as one plain web request in case that connection has stalled */
async function hhRest(du,fld="du"){if(window.DEMO)throw 0;const tok=await auth.currentUser.getIdToken(),ctl=new AbortController(),t=setTimeout(()=>ctl.abort(),8000),f={};for(const k in du)f[k]=fsenc(du[k]);
  try{const r=await fetch(FSB+"teams/"+encodeURIComponent(me.id)+"?updateMask.fieldPaths="+fld+"&currentDocument.exists=true",{method:"PATCH",headers:{Authorization:"Bearer "+tok,"Content-Type":"application/json"},body:JSON.stringify({fields:{[fld]:{mapValue:{fields:f}}}}),cache:"no-store",signal:ctl.signal});if(!r.ok)throw new Error("rest "+r.status);return true}finally{clearTimeout(t)}}
/* which phone is playing for the team: the one that tapped Ready. A second phone on the same team watches */
const PID=(()=>{let p=LS.get("lk_pid","");if(!p){p=Math.random().toString(36).slice(2,10);LS.set("lk_pid",p)}return p})();
function hhPut(o){const D=hhD();if(!D||!me)return Promise.reject();const du={id:D.id,r:D.r|0,at:Date.now(),p:PID,...o};return anyOk([db.doc("teams/"+me.id).update({du}),hhRest(du)])}
const hhSend=o=>hhPut(o).catch(()=>{});
/* the player who's been picked has their own phone on this team, so it's theirs to play (unless this one's asked to take over) */
const hhElse=D=>{if(hhl.take===D.id)return false;const w=String(D.who?.[me.id]||""),d=dvOf(me.id);return!!w&&!dvP(d[DK]).includes(w)&&Object.entries(d).some(([k,x])=>k!==DK&&dvP(x).includes(w))};
const hhOther=D=>{const x=hhDu(me.id,D);return!!(x&&x.p&&x.p!==PID&&(D.ph!=="pick"||hhRdy(me.id,D)))};
const hhBeep=(f,d=.09,v=.22)=>{try{if(ac&&ac.state==="running")tone(f,ac.currentTime,d,"sine",v)}catch(e){}};
const HHTONE=[523,587,659,784,880,1047];
/* how to play, in three short steps: the same ones the TV shows */
const hhSteps=g=>Array.isArray(g.how)?`<ol class="hhst">${g.how.map(s=>`<li>${esc(s)}</li>`).join("")}</ol>`:`<p class="hhn">${esc(g.how)}</p>`;
function hhPhone(){const D=hhD();if(D&&me&&D.g==="shot"&&qsPhone(D))return;if(QP.k&&(!D||D.g!=="shot"))qsOff();if(!D||!me||!(me.id in(D.who||{}))||hhl.shut===D.id){if(hhk){hhStop();hhk="";$("#hh")?.remove()}return}
  if(hhl.seen!==D.id){hhl.seen=D.id;hhl.at=Date.now();ckSync()}const out=(D.out||[]).includes(me.id),rdy=hhl.rdy===D.id+D.who[me.id],oth=(hhOther(D)||hhElse(D))&&D.ph!=="done",hold=D.ph==="pick"?HHSPIN-(Date.now()-hhl.at):0,key=[D.id,D.ph,D.r,D.ph==="pick"?hold>0?"w":D.who[me.id]+(rdy?"r":""):"",out?"o":"",oth?"x":""].join(":");if(key===hhk)return;const fresh=!hhk;hhk=key;hhStop();
  let b=$("#hh");if(!b){b=document.createElement("div");b.id="hh";document.body.appendChild(b);document.activeElement?.blur?.()}b.className="h-"+D.g+" h-"+D.ph;
  const g=HHG[D.g],p=PPL[D.who[me.id]],face=p?faceOf(p,tcol(me)):faces(me.id,tcol(me)),nm=p?p.name:"";
  /* the TV spins to choose, so the phone keeps quiet until it lands */
  if(hold>0){b.innerHTML=`<p class="hht">Head to head</p><div class="hhf hhspin">${faces(me.id,tcol(me))}</div><h2>Who's it going to be?</h2><p class="hhn">Eyes on the TV…</p>`;fx("roll");buzzHap([40,60,40,60,40]);const fs=[...b.querySelectorAll(".hhspin .fc")];if(fs.length>1)[...Array(26)].reduce((t,_,i)=>{if(t<hold-60)hhAt(t,()=>fs.forEach((f,j)=>f.classList.toggle("h-lit",j===i%fs.length)));return t+80*Math.pow(1.13,i)},0);hhAt(hold+20,hhPhone);return}
  if(oth){b.innerHTML=`<p class="hht">${esc(g.n)}</p><div class="hhf">${face}</div><h2>${p?esc(nm)+"'s up!":"Your player's up!"}</h2><p class="hhn">They're playing on ${hhElse(D)?"their own phone":"your team's other phone"}. Cheer them on!</p>${hhElse(D)&&D.ph==="pick"?`<button class="linkb" data-act="hhtake">Play it on this phone instead</button>`:""}`;return}
  if(D.ph==="pick"){b.innerHTML=`<p class="hht">Head to head</p><div class="hhf">${face}</div><h2>${p?esc(nm)+", you're up!":"Pick your player!"}</h2><p class="hhg">${esc(g.n)}</p>${hhSteps(g)}${rdy?`<p class="hhw">Waiting for the others…</p>`:`<button class="btn" data-act="hhrdy">${p?"I'm "+esc(nm)+". Ready!":"We're ready!"}</button>`}`;if(!rdy){buzzHap([80,60,80]);fx("chime")}return}
  if(D.ph==="go"&&fresh){b.innerHTML=`<p class="hht">${esc(g.n)}</p><div class="hhf">${face}</div><h2>Already started</h2><p class="hhn">Watch the TV for this one.</p>`;return}
  if(out&&D.ph!=="done"){b.classList.add("h-iced");b.innerHTML=`<p class="hht">${esc(g.n)}</p><div class="hhf">${face}</div><h2>${hhSD(D)||D.ph==="show"?"Sudden death!":"You're out!"}</h2><p class="hhn">${hhSD(D)||D.ph==="show"?esc(hhAlive(D).map(id=>hhName(id,D)).join(" and "))+" are level, so it's between them. Watch the TV.":"Watch the TV to see who wins."}</p>`;return}
  if(D.ph==="go"){(D.g==="clock"?hhClock:D.g==="lights"?hhLights:hhDraw)(b,D,face);return}
  if(D.ph==="show"){const r=D.res?.[me.id]||{};b.innerHTML=`<p class="hht">${esc(g.n)}</p><div class="hhf">${face}</div><h2>${D.rw===me.id?D.g==="lights"&&!r.ok?"You got furthest!":"Quickest!":r.v==="early"?"Too soon!":D.rw?esc(hhName(D.rw))+" got that one":"Nobody got that one"}</h2><p class="hhn">${D.g==="lights"?(r.ok?"You took "+(r.t/1000).toFixed(1)+" seconds. ":"You got "+(r.v|0)+" of "+hhLen(D.r)+". ")+((r.p|0)?"You've won "+(r.p|0)+". ":"")+(hhNext(D)?"It's a draw, so it's sudden death!":"The next one's a letter longer."):(typeof r.v==="number"?"You took "+(r.v/1000).toFixed(2)+" seconds. ":"")+((r.p|0)?"You've won "+(r.p|0)+". ":"")+(hhNext(D)?"It's a draw, so it's sudden death!":"First to win three.")}</p>`;return}
  /* done: wait for the TV to say who won, then show our own result */
  const r=D.res?.[me.id]||{},won=D.win===me.id;b.innerHTML=`<p class="hht">${esc(g.n)}</p><div class="hhf">${face}</div><h2>Eyes on the TV…</h2><p class="hhn"></p>`;
  hhAt(hhWinMs(D)+250,()=>{const mine=D.g==="clock"?typeof r.v==="number"?"You stopped at "+(r.v/1000).toFixed(2)+".":"You didn't stop in time.":D.g==="draw"&&typeof r.v==="number"?"Your last throw took "+(r.v/1000).toFixed(2)+" seconds.":D.g==="lights"?"You won "+(r.p|0)+(r.p===1?" round.":" rounds."):"";b.querySelector("h2").textContent=!D.win?"No winner!":won?"You won!":hhName(D.win,D)+" wins!";b.querySelector(".hhn").textContent=mine;b.classList.add(won?"h-won":"h-lost");if(won){buzzHap([60,40,60,40,260]);fx("fanfare");confetti(140,.5,.4,[tcol(me),...LCOL])}});
  if(won)hhAt(hhLetterMs(D)-250,()=>{b.querySelector(".hhf").innerHTML=`<img class="hhlet" src="ui/let-${D.l}-on.webp" alt="">`;b.querySelector("h2").textContent="You won "+lname(D.l)+"!";b.querySelector(".hhn").textContent="It's on its way to your shelf."});
  hhAt(D.win?won?hhLetterMs(D)+3200:hhWinMs(D)+4200:3000,()=>{hhl.shut=D.id;hhPhone()})}
/* 1. stop the clock */
function hhClock(b,D,face){b.innerHTML=`<p class="hht">Stop the clock</p><div class="hhf h-sm">${face}</div><div class="hhc">3</div><p class="hhn">Get ready…</p><button class="hhstop" disabled>Stop</button>`;const c=b.querySelector(".hhc"),s=b.querySelector(".hhstop"),n=b.querySelector(".hhn");let t0=0,done=false;
  const pop=x=>{c.textContent=x;c.style.animation="none";void c.offsetWidth;c.style.animation=""};const w0=hhWait(D);["3","2","1"].forEach((x,i)=>hhAt(w0+i*1000,()=>{pop(x);hhBeep(440);buzzHap(20)}));
  const fin=v=>{if(done)return;done=true;s.disabled=true;s.classList.add("h-down");hhSend({v});b.classList.remove("h-dark");c.classList.remove("h-gone");c.classList.add("h-w");c.textContent=v===null?"Time's up":"Stopped";n.textContent=v===null?"":"Eyes on the TV…";buzzHap(60);hhBeep(300,.14)};
  hhAt(w0+3000,()=>{t0=performance.now();s.disabled=false;n.textContent="Tap when you think it says 10.00";hhBeep(880,.2);const f=()=>{if(done)return;const t=(performance.now()-t0)/1000;if(t<3)c.textContent=t.toFixed(1);else if(!c.classList.contains("h-gone")){c.textContent="?";c.classList.add("h-gone");b.classList.add("h-dark")}if(t>20){fin(null);return}hhl.raf=requestAnimationFrame(f)};f()});
  const hit=e=>{if(!t0||done)return;e.preventDefault();fin(Math.round(performance.now()-t0))};s.addEventListener("pointerdown",hit);s.addEventListener("click",hit)}
/* 2. copy the lights: the pattern only shows on the TV; the phone is where you copy it */
function hhLights(b,D){const w0=hhWait(D),n=hhLen(D.r),sq=hhSeq(D).slice(0,n);b.innerHTML=`<p class="hht">Copy the lights · ${hhRnd(D).toLowerCase()}</p><h2>Watch the TV!</h2><p class="hhn">${n} letters are going to light up. Remember the order.</p><div class="hhpad">${SLOTS.map((s,i)=>`<button data-i="${i}" aria-label="${lname(s).replace("the ","")}"><img src="ui/let-${s}-off.webp" alt=""><img class="h-on" src="ui/let-${s}-on.webp" alt=""></button>`).join("")}</div><div class="hhdots">${sq.map(()=>"<i></i>").join("")}</div>`;b.classList.add("h-eyes");
  const P=[...b.querySelectorAll(".hhpad button")],dots=[...b.querySelectorAll(".hhdots i")],h=b.querySelector("h2"),nt=b.querySelector(".hhn");let k=0,open=false,t0=0;const lit=(i,on)=>P[i].classList.toggle("h-lit",on);
  hhAt(w0+hhShowMs(D.r),()=>{open=true;t0=performance.now();b.classList.remove("h-eyes");b.classList.add("h-open");h.textContent="Now copy it!";nt.textContent="Same letters, same order. Quick!";buzzHap(40);hhBeep(880,.14)});
  const fin=(ok,t,s)=>{open=false;b.classList.remove("h-open");b.classList.add(ok?"h-good":"h-iced");h.textContent=t;nt.textContent=s;hhSend({v:k,ms:Math.round(performance.now()-t0)})};
  P.forEach((q,i)=>{const press=e=>{if(!open)return;e.preventDefault();q.classList.remove("h-lit");void q.offsetWidth;q.classList.add("h-lit");setTimeout(()=>q.classList.remove("h-lit"),190);if(i===sq[k]){dots[k].className="h-on";k++;hhBeep(HHTONE[i]);buzzHap(18);if(k===n)fin(true,"Got it!","Eyes on the TV…")}else{dots[k].className="h-no";buzzHap([180,50,180]);hhBeep(140,.35,.3);lit(sq[k],true);setTimeout(()=>lit(sq[Math.min(k,n-1)],false),900);fin(false,"Not that one!","You got "+k+" of "+n+".")}};q.addEventListener("pointerdown",press);q.addEventListener("keydown",e=>{if((e.key==="Enter"||e.key===" ")&&!e.repeat)press(e)})});
  hhAt(w0+hhShowMs(D.r)+hhLimit(D.r),()=>{if(open)fin(false,"Too slow!","You got "+k+" of "+n+".")})}
/* 3. quick draw */
function hhDraw(b,D){const w0=hhWait(D),it=hhItem(D),nm=HHTHROW[it][0];b.innerHTML=`<p class="hht">Quick draw · ${hhRnd(D).toLowerCase()}</p><h2>Wait for it…</h2><div class="hhball" tabindex="0" role="button" aria-label="Throw the ${nm}"><img src="ui/t-${it}.webp" alt=""></div><p class="hhn">Finger on the ${nm}. Flick it when it says NOW.</p>`;const h=b.querySelector("h2"),ball=b.querySelector(".hhball"),n=b.querySelector(".hhn");let t0=0,done=false,dn=null;
  const fin=(v,t,s)=>{if(done)return;done=true;hhSend({v});h.textContent=t;n.textContent=s;b.classList.remove("h-now");if(v==="early"){b.classList.add("h-iced");buzzHap([200,60,200]);hhBeep(140,.35,.3)}};
  /* too soon? Only if it was before NOW could have been seen on ANY screen. The TV can be a touch ahead of this phone, and a busy phone can be late
     with its own NOW, so somebody quick who was watching the TV gets their round, with a very quick time */
  const due=performance.now()+w0+700+D.dl[D.r-1],slack=CK.ok?170:650;
  const go=at=>{if(done)return;const e=at-due,ms=t0&&at-t0>=80?Math.round(at-t0):e<-slack?-1:Math.round(e>=80?e:60+20*(e+slack)/(slack+80)),early=ms<0;if(!calm())ball.animate([{transform:"translateY(0) scale(1)"},{transform:"translateY(-130vh) scale(.35) rotate(500deg)"}],{duration:430,easing:"cubic-bezier(.3,.2,.7,1)",fill:"forwards"});if(early)fin("early","Too soon!","You miss this round.");else{fin(ms,(ms/1000).toFixed(2)+"s","Eyes on the TV…");hhBeep(990,.12);buzzHap(50)}};
  hhAt(w0+700+D.dl[D.r-1],()=>{if(done)return;b.classList.add("h-now");h.textContent="NOW!";n.textContent="Throw!";requestAnimationFrame(()=>{t0=performance.now();hhBeep(1320,.18,.35);buzzHap(70)})});
  hhAt(w0+700+D.dl[D.r-1]+2500,()=>fin(null,"Too slow!","Quicker next time."));
  b.onpointerdown=e=>{if(done||e.target.closest("[data-act]"))return;e.preventDefault();dn={y:e.clientY,t:performance.now(),now:!!t0};ball.classList.add("h-held")};
  b.onpointermove=e=>{if(!dn||done)return;const y=dn.y-e.clientY;ball.style.translate="0 "+Math.min(40,-y)+"px";if(y>34){const t=performance.now();dn=null;ball.style.translate="";go(t)}};
  b.onpointerup=b.onpointercancel=e=>{ball.classList.remove("h-held");ball.style.translate="";if(dn&&!done&&e.type==="pointerup"&&performance.now()-dn.t<320)go(dn.now?dn.t:performance.now());dn=null};
  ball.onkeydown=e=>{if((e.key===" "||e.key==="Enter")&&!e.repeat){e.preventDefault();go(performance.now())}}}
document.addEventListener("click",e=>{const b=e.target.closest?.('[data-act="hhrdy"]');if(!b)return;const D=hhD();if(!D||!me)return;hhl.rdy=D.id+D.who[me.id];hhPut({r:0,rdy:D.who[me.id]||1}).catch(()=>{hhl.rdy=null;toast("That didn't send. Try again.");draw()});fx("pop");buzzHap(30);hhPhone()});

/* what the TV needs to know */
function hhView(){const D=hhD();if(!D)return null;const g=HHG[D.g],ids=(D.o||Object.keys(D.who)).filter(id=>teamOf(id));
  return{id:D.id,g:D.g,ph:D.ph,r:D.r|0,age:0,n:g.n,s:g.s,of:hhOf(D),need:hhNeed(D),it:hhItem(D),its:HHTHROW[hhItem(D)][1],wait:Math.max(0,hhWait(D)-tvLate()),seq:hhSeq(D),sd:hhSD(D),nsd:D.ph==="show"&&hhNext(D),lim:hhLimit(D.r|0),dl:D.dl||[],len:hhLen(D.r|0),step:hhStepMs(D.r|0),showMs:hhShowMs(D.r|0),lead:hhLead(D.r|0),how:Array.isArray(g.how)?g.how:[g.how],out:D.out||[],res:D.res||{},rw:D.rw||null,win:D.win||null,l:D.l||null,lname:D.l?lname(D.l):"",winMs:hhWinMs(D),letterMs:hhLetterMs(D),nofaces:ids.filter(id=>!PPL[D.who[id]]),...(D.g==="shot"?{o:D.o||[],cn:D.cn|0,c:D.c||{},q:D.q||"",la:D.la||"",lw:D.lw||"",sx:qsSecs(D),ld:qsLead(D),rr:D.rr|0,rk:D.rk||null,un:D.un|0}:{rr:0,un:0}),
    ps:ids.map(id=>{const x=hhDu(id,D),t=teamOf(id);return{id,gi:Math.max(0,plOf(id).indexOf(D.who[id])),name:hhName(id,D),team:t.name,col:tcol(t)==="#232323"?"#59656f":tcol(t),rdy:hhRdy(id,D),rp:!!(D.ph==="rps"&&x&&x.r===1000+(D.rr|0)),in:D.ph==="go"&&x&&x.r===D.r&&"v" in x?(x.v===null?-1:x.v):D.in?.[id]&&D.ph==="go"?D.in[id].v:undefined}})}}
