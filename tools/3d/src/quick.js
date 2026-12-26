/* ---------- quick shot: head to head number four ----------
   Two players from two teams, seven chocolate coins each and a shot in the middle. The question master reads a question out, everyone
   shouts, and the question master taps whoever was right first: one of their coins slides away. With no coins left you're playing for the
   shot, and your next right answer wins it. A dead heat goes to rock, paper, scissors on the two phones. The questions are in quick.json. */
HHG.shot={n:"Quick Shot",s:"Shout it first, slide a coin. Clear your coins, then win the shot",how:["Quickfire questions. Shout the answer out!","First one right slides one of their coins away","Coins all gone? Your next right answer wins the shot"]};
/* so many seconds to answer, then on to the next one (Jay, 26 Dec). It counts from when the question's all on the TV. 0: no hurry */
const QSSEC=[10,15,20,0],qsSecs=D=>QSSEC.includes(D.sx)?D.sx:15,qsLead=D=>900+(D.r>1||D.la?1500:500)+String(D.q||"").split(" ").length*165+(D.lw&&D.c?.[D.lw]===0?1900:0);
const QSNS=[3,5,7],QSRPS=[["✊","Rock"],["✋","Paper"],["✌️","Scissors"]];
const QSGLASS=`<svg viewBox="0 0 90 120" aria-hidden="true"><path d="M8 6h74l-13 104a6 6 0 0 1-6 5H27a6 6 0 0 1-6-5z" fill="#ffffff2e" stroke="#fff" stroke-width="4" stroke-linejoin="round"/><path d="M14.5 24h61l-3.4 27H17.9z" fill="#f3dcae"/><path d="M17.9 51h54.2l-5.6 45a4 4 0 0 1-4 3.5h-35a4 4 0 0 1-4-3.5z" fill="#2c1208"/><path d="M24 30l8 66" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity=".45"/></svg>`;
let QB=null,qbT=0;
function qsBank(){if(QB||qbT)return;qbT=1;fetch("quick.json?v="+BUILD).then(r=>{if(!r.ok)throw 0;return r.json()}).then(j=>{QB=j.filter(x=>Array.isArray(x)&&x[0]&&x[1])}).catch(()=>{setTimeout(()=>{qbT=0;qsBank()},4000)})}
/* a question that hasn't been asked before, tonight or in any game before it */
function qsNew(D){const u=new Set(G.qu||[]);let l=[];QB.forEach((_,i)=>{if(!u.has(i))l.push(i)});if(!l.length){G.qu=[];l=QB.map((_,i)=>i)}const i=l[Math.random()*l.length|0];(G.qu=G.qu||[]).push(i);D.q=QB[i][0];D.a=QB[i][1]}
/* who plays: the two teams who've had the fewest goes */
function qsTeams(ids){const c=G.qst=G.qst||{};const l=ids.map(id=>[c[id]|0,Math.random(),id]).sort((a,b)=>a[0]-b[0]||a[1]-b[1]).slice(0,2).map(x=>x[2]);l.forEach(id=>{c[id]=(c[id]|0)+1});return l}
const qsBack=D=>D.g==="shot"&&D.ph==="done"&&!D.given&&!!D.hs?.length&&Date.now()-D.at<7500;
const qsKeep=D=>{D.hs=(D.hs||[]).concat({r:D.r,c:{...D.c},q:D.q,a:D.a,lq:D.lq||"",la:D.la||"",lw:D.lw||""}).slice(-4)};
function qsStart(D){if(D.sx===undefined&&QSSEC.includes(G.qsx))D.sx=G.qsx;D.c={};D.o.forEach(id=>{D.c[id]=D.cn});D.lq=D.la=D.lw="";D.hs=[];qsNew(D)}
/* somebody got it (or nobody did): the coin goes, and up comes the next question */
function qsNext(id){const D=hhD();if(!D||D.g!=="shot"||D.ph!=="go"&&D.ph!=="rps"||id&&!(id in D.who))return;if(!QB){qsBank();setTimeout(()=>qsNext(id),500);return}qsKeep(D);D.by=HID;D.lq=D.q;D.la=D.a;D.lw=id||"";D.rk=null;D.rw=null;
  if(id&&(D.c[id]|0)<=0){D.res={};D.ln=D.r;hhDone(id);setTimeout(draw,7600);return}if(id)D.c[id]--;D.ph="go";D.r=(D.r|0)+1;D.at=Date.now();qsNew(D);save();hhTick(300)}
Object.assign(H,{
  /* nobody playing any more? After eight in a row it waits for him */qsgot(id){const D=hhD();if(D)D.nb=0;qsNext(id)},qsnone(){const D=hhD();if(D)D.nb=0;qsNext("")},
  qstie(){const D=hhD();if(D?.g!=="shot"||D.ph!=="go")return;D.by=HID;D.ph="rps";D.rr=(D.rr|0)+1;D.rk=null;D.rw=null;D.at=Date.now();save();hhTick(300)},
  /* in a dead heat it's the dead heat that's taken back, and it's the same question again. The last tap of all can be taken back too, for a few seconds */
  qsundo(){const D=hhD();if(D?.g!=="shot"||D.ph==="pick"||D.ph==="done"&&!qsBack(D))return;const s=D.ph==="rps"?{}:D.hs?.pop();if(!s)return;Object.assign(D,s,{ph:"go",rk:null,rw:null,win:null,l:null,res:{},at:Date.now(),by:HID});D.un=(D.un|0)+1;save();hhTick(300)},
  qscn(v){const D=hhD();if(D?.g!=="shot"||D.ph!=="pick")return;D.cn=G.qcn=QSNS.includes(+v)?+v:7;save()},
  qssx(v){const D=hhD();if(D?.g!=="shot"||D.ph!=="pick")return;D.sx=G.qsx=QSSEC.includes(+v)?+v:15;save()}});
/* rock, paper, scissors: when both phones have picked, show it, then carry on or go again */
function qsTick(D,now){if(D.ph!=="rps"){const sx=qsSecs(D);hhTick(sx?400:1500);if(D.ph==="go"&&sx&&now-D.at>qsLead(D)+sx*1000+700&&(D.nb|0)<8){D.nb=(D.nb|0)+1;qsNext("")};return}hhTick(250);
  if(D.rk){if(now-D.at>(D.rw?3500:2900)){if(D.rw)qsNext(D.rw);else{D.rr++;D.rk=null;D.at=now;save()}}return}
  const p=D.o.map(id=>{const x=hhDu(id,D);return x&&x.r===1000+D.rr&&x.v>=0&&x.v<3?x.v|0:-1});if(p.some(v=>v<0)){hhCheck();return}const d=(p[0]-p[1]+3)%3;D.rk=p;D.rw=d===0?null:D.o[d===1?0:1];D.at=now;save()}

/* the question master's screen: the question, the answer, and two big buttons */
const qsCoins=(n,cn)=>`<span class="qc">${Array.from({length:cn},(_,i)=>`<i class="${i<n?"":"off"}"></i>`).join("")}</span>`;
function qsHost(D){const K=k=>`<kbd>${k}</kbd>`,L=D.o.map(id=>D.c?.[id]|0),nm=D.o.map(id=>hhName(id,D)),sh=nm.filter((_,i)=>L[i]<=0),rps=D.ph==="rps";
  const who=D.o.map((id,i)=>{const t=G.teams[id]||{name:"?"},p=PPL[D.who[id]],x=hhDu(id,D),got=rps&&x&&x.r===1000+(D.rr|0);return`<div class="${L[i]<=0?"q-shot":""}">${p?faceOf(p,tcol(t)):faces(id)}<span><b>${esc(nm[i])}</b>${rps?`<em>${D.rk?QSRPS[D.rk[i]]?.[1]||"":got?"Picked":"Choosing…"}</em>`:L[i]<=0?"<em>For the shot!</em>":qsCoins(L[i],D.cn)}</span></div>`}).join("");
  const cue=`<div class="qsx"><div class="qsw">${who}</div>${rps?`<p class="qst">Dead heat!</p><p class="qsq">Rock, paper, scissors</p><p class="hhr">They pick on their phones and the TV shows it. Or do it for real and tap who won.</p>`:`<p class="qst${sh.length?" q-hot":""}">${sh.length?"Say it first: “"+esc(sh.join(" and "))+(sh.length>1?" are":" is")+" playing for the shot!”":"Question "+D.r}</p><p class="qsq">${esc(D.q)}</p><p class="qsa">${esc(D.a)}</p>`}<p class="qsl">${D.la?`Last one: ${esc(D.la)}. ${D.lw?esc(hhName(D.lw,D))+" got it.":"Nobody got it."}`:"Read it out. Tap whoever's right first."}</p></div><p class="hhr"><button class="linkb" data-act="hhskip" data-arm="Tap again to call it off">Call it off</button></p>`;
  const btn=`<div class="qsb">${D.o.map((id,i)=>`<button class="btn" data-act="qsgot" data-v="${esc(id)}" style="--b:${tcol(G.teams[id])==="#232323"?"#59656f":tcol(G.teams[id])}"><span>${esc(nm[i])}</span><small>${rps?"won it":L[i]<=0?"wins the shot":"got it"}</small></button>`).join("")}</div><div class="qsb2">${rps?"":B("qsnone","Nobody"+K("0"),{cls:"ghost"})+B("qstie","Same time"+K("="),{cls:"ghost"})}${rps||D.hs?.length?B("qsundo",(rps?"Not a tie":"Undo")+K("U"),{cls:"ghost"}):""}</div>`;
  return{cue,btn,pop:1,hstat:rps?"Waiting for them both to pick.":"First right answer gets it. You're always right!"}}
document.addEventListener("keydown",e=>{if(built!=="host"||e.repeat||e.ctrlKey||e.metaKey||e.altKey||!document.querySelector("#hbtns .qsb")||e.target.closest?.("input,textarea,select,summary,[contenteditable]"))return;const b=[...document.querySelectorAll("#hbtns .qsb .btn")],k=e.key.toLowerCase(),t=k==="1"||k==="arrowleft"?b[0]:k==="2"||k==="arrowright"?b[1]:k==="0"||k==="n"?document.querySelector('#hbtns [data-act="qsnone"]'):k==="="||k==="t"?document.querySelector('#hbtns [data-act="qstie"]'):k==="u"||k==="backspace"?document.querySelector('#hbtns [data-act="qsundo"]'):null;if(t||k===" "||k==="pagedown"||k==="p"){e.preventDefault();e.stopImmediatePropagation();t&&(t.blur(),t.click())}},true);

/* phones. The two players see their coins (and rock, paper, scissors when it's needed); everyone else can cheer.
   Returns true when it's looked after this phone, so the usual head to head screens stay out of the way */
const QP={k:"",ch:0,n:0,t:null,p:0};
function qsOff(){if(!QP.k)return;QP.k="";hhk="";hhStop();$("#hh")?.remove()}
function qsPhone(D){const inn=me.id in(D.who||{}),go=D.ph==="go"||D.ph==="rps",mine=inn&&!hhOther(D)&&!hhElse(D);if(!go){if(D.ph==="done"&&mine){if(QP.k){QP.k="";hhk=hhk||"q"}return false}if(!inn||D.ph==="done"){qsOff();return true}return false}
  if(hhl.shut===D.id){qsOff();return true}
  const rps=D.ph==="rps",k=[D.id,mine?"m":"w",rps?"r"+D.rr+(D.rk?"k":""):"q"].join(":");let b=$("#hh");const nm=D.o.map(id=>hhName(id,D));
  if(QP.k!==k||!b){QP.k=k;hhStop();hhk="q:"+k;if(!b){b=document.createElement("div");b.id="hh";document.body.appendChild(b);document.activeElement?.blur?.()}b.className="h-shot h-go"+(mine?"":" h-watch");const p=PPL[D.who[me.id]],face=p?faceOf(p,tcol(me)):faces(me.id,tcol(me));
    if(!mine)b.innerHTML=`<button type="button" class="padx" data-act="qsx" aria-label="Close">×</button><p class="hht">Quick Shot</p><h2>${rps?"Dead heat!":esc(nm[0])+" v "+esc(nm[1])}</h2><p class="hhn">${rps?"Rock, paper, scissors…":"Pick a side and tap to cheer them on"}</p><div class="qsv">${D.o.map((id,i)=>{const t=teamOf(id),q=PPL[D.who[id]];return`<button type="button" data-act="qsch" data-v="${i}" style="--rcr:${rcr(t)}">${q?faceOf(q,tcol(t)):faces(id,tcol(t))}<b>${esc(nm[i])}</b><span class="qcw" data-i="${i}"></span></button>`}).join("")}</div>`;
    else if(rps)b.innerHTML=D.rk?`<p class="hht">Dead heat</p><h2>Eyes on the TV…</h2>`:`<p class="hht">Dead heat!</p><h2>Rock, paper, scissors</h2><p class="hhn">Pick one. ${esc(nm[D.o.indexOf(me.id)?0:1])} can't see it.</p><div class="qsr">${QSRPS.map(([h,n],i)=>`<button type="button" data-act="qsrps" data-v="${i}"><i>${h}</i><b>${n}</b></button>`).join("")}</div>`;
    else b.innerHTML=`<p class="hht">Quick Shot</p><div class="hhf h-sm">${face}</div><h2 id="qsh"></h2><span class="qcw big" data-i="${D.o.indexOf(me.id)}"></span><p class="hhn" id="qsn"></p>`;
    if(mine&&rps&&!D.rk){buzzHap([70,40,70]);fx("chime")}}
  b.querySelectorAll(".qcw").forEach(e=>{const i=+e.dataset.i,n=D.c?.[D.o[i]]|0,h=n>0?qsCoins(n,D.cn):`<em>For the shot!</em>`+(e.classList.contains("big")?QSGLASS:"");if(e.dataset.h!==h){e.innerHTML=h;e.dataset.h=h}});
  if(mine&&!rps){const n=D.c[me.id]|0,sig=D.r+":"+(D.un|0),h=$("#qsh"),t=n>0?"Shout it out!":"For the shot!";if(h.textContent!==t)h.textContent=t;b.classList.toggle("q-shot",n<=0);const s=$("#qsn"),x=D.la?(D.lw===me.id?"Yes! ":D.lw?esc(hhName(D.lw,D))+" got that one. ":"")+"It was "+esc(D.la)+".":(D.cn|0)+" coins to clear";if(s.innerHTML!==x)s.innerHTML=x;
    if(QP.sig!==D.id+sig){const was=QP.sig;QP.sig=D.id+sig;if(was&&was.startsWith(D.id)&&D.lw===me.id){buzzHap([40,30,90]);fx("pop");b.classList.remove("q-yes");void b.offsetWidth;b.classList.add("q-yes")}}}
  return true}
/* taps are counted up and sent every couple of seconds, so a lot of cheering is still only a few messages */
function qsCheer(i){QP.p=i;QP.n++;buzzHap(12);const b=document.querySelectorAll(".qsv button")[i];if(b&&!calm())b.animate([{transform:"scale(.93)"},{transform:"scale(1.05)"},{transform:"scale(1)"}],{duration:260});if(QP.t)return;const w=Math.max(60,2400-(Date.now()-QP.ch));QP.t=setTimeout(()=>{QP.t=null;QP.ch=Date.now();const n=Math.min(20,QP.n);QP.n=0;if(me&&n)db.doc("teams/"+me.id).update({rx:{k:"ch",p:QP.p,n,to:null,at:Date.now()}}).catch(()=>{})},w)}
function qsClick(a,v){if(a==="qsch"){qsCheer(+v||0);return true}if(a==="qsx"){const D=hhD();if(D)hhl.shut=D.id;qsOff();return true}
  if(a==="qsrps"){const D=hhD(),i=+v||0;if(D?.ph!=="rps"||D.rk)return true;hhSend({r:1000+(D.rr|0),v:i});fx("pop");buzzHap(40);const b=$("#hh");b.querySelectorAll(".qsr button").forEach((x,j)=>{x.classList.toggle("on",j===i);x.classList.toggle("no",j!==i)});b.querySelector("h2").textContent=QSRPS[i][1]+"!";b.querySelector(".hhn").textContent="Eyes on the TV…";return true}return false}
