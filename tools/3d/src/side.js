/* ---------- the side games, from inside Linkee ----------
   Pickleball, Bauble Smash and the carols have a page of their own (games.html). A phone can go there from the waiting room, or once a game's
   been won. The TV opens the same page on top of the living room by itself, and comes back when everybody's finished or a card's dealt.
   voices/z_tv {show: "games" or "linkee", g, at, tv, by} says what the TV's showing (tv: 1, and by which screen), or what somebody's asked
   it to show. */
/* the newer games, from games/extra.json (build_page.py puts them in) */
const XG=/*XG*/[];
const SGL=[["single","Pickleball","Your phone's the bat","bat"],["smash","Bauble Smash","A minute on your own","smash"],["carol","Singalong","Carols and old favourites","carol"],...XG.map(e=>[e.id,e.n,e.s,e.pic])];
const SG={d:null,first:true,ask:null,el:null,key:"",seen:0,t:0,hb:0,sub:false,g:"single"};
const sgFree=()=>!G||G.phase==="lobby"||G.phase==="over",sgOn=()=>SG.d?.show==="games"&&Math.abs(Date.now()-SG.d.at)<200000;
/* anything the question master does to a game that's under way brings Linkee back */
const sgKey=()=>sgFree()?"free":[G.deal,G.phase,G.shown|0,G.clue?1:0,G.buzzer||"",G.duel?.id||"",G.steal?.id||""].join();
/* this screen, if it's a TV. The same one after a refresh */
const TVID=(()=>{let v="";try{v=sessionStorage.getItem(NS+"lk_tvid")||"";if(!v)sessionStorage.setItem(NS+"lk_tvid",v=Math.random().toString(36).slice(2,9))}catch(e){}return v||Math.random().toString(36).slice(2,9)})();
const sgPut=o=>db.doc("voices/z_tv").set({...o,...(o.tv?{by:TVID}:{}),at:SG.seen=Date.now()}).catch(()=>{});
function sgSub(){if(SG.sub||!db)return;SG.sub=true;listen(db.doc("voices/z_tv"),s=>{const d=s.exists?s.data():null,first=SG.first;SG.first=false;SG.d=d;if(role==="board"&&d&&d.at!==SG.seen)SG.ask={d,first};draw()})}

/* ----- the TV ----- */
function sgTick(){verTick();if(role!=="board"){if(SG.el)sgShut(false);return}
  /* (what another screen says it's doing is its own business: this one only does what the phones ask) */
  if(SG.ask&&(gReady||window.DEMO)){const{d,first}=SG.ask,oth=!!d.tv&&d.by!==TVID;SG.ask=null;SG.seen=d.at;if(d.show!=="games"){if(oth)SG.oat=0;else{SG.nx=0;sgShut(true)}}else if(oth&&!first){SG.nx=0;SG.oat=Date.now()}else if(!SG.el&&!(Date.now()-(SG.oat||0)<20000)&&!(first&&Math.abs(Date.now()-d.at)>150000)&&(d.force||sgFree()&&!rvPh()))sgWant(d);else if(SG.el&&d.sw&&!oth&&d.g&&d.g!==SG.g){SG.g=d.g;try{SG.el.contentWindow?.postMessage({lk:"game",g:d.g,by:String(d.who||"").slice(0,30)},location.origin)}catch(e){}sgPut({show:"games",g:d.g,tv:1})}}
  if(SG.el&&SG.key!==sgKey())sgShut(true)}
/* the game can be open as the TV in more than one place (a forgotten tab, say), and only one of them can have the side games. The one that
   fills its screen goes straight in. One in a window waits a moment to see if another screen has them, and a tab nobody's looking at waits longer */
const sgBig=()=>!!document.fullscreenElement||innerHeight>=screen.height-8;
function sgWant(d){const k=SG.nx=d.at,ms=window.DEMO&&!parent.__two?0:document.hidden?7000:sgBig()?0:700+Math.random()*1300,go=()=>{if(SG.nx!==k||SG.el||role!=="board")return;SG.nx=0;/* the question master wants the games, so the reveal's over */if(rvPh())rvPut({ph:"off",once:true});sgOpen(d.g)};ms?setTimeout(go,ms):go()}
const sgCurtain=t=>{let o=$("#sgc");if(!o){o=document.createElement("div");o.id="sgc";document.body.appendChild(o);void o.offsetWidth}o.innerHTML=`<div>${SGL.map(x=>`<img src="ui/g-${x[3]}.webp" alt="">`).join("")}<h1>${t}</h1></div>`;o.className="on";return o};
/* asked for a game this page has never heard of: it's an old copy that's been left open, so it fetches a new one, once, and then opens it */
const sgFresh=g=>{if(window.DEMO)return false;try{const k=g+BUILD;if(sessionStorage.getItem("lk_sgup")===k)return false;sessionStorage.setItem("lk_sgup",k);sgCurtain("Side games");setTimeout(()=>location.replace(location.pathname+"?v="+Date.now().toString(36)+location.hash),350);return true}catch(e){return false}};
function sgOpen(g){if(!SGL.some(x=>x[0]===g)&&g!=="double"){if(g&&sgFresh(g))return;g="single"}SG.g=g;SG.key=sgKey();sgCurtain("Side games");
  const f=document.createElement("iframe");f.id="tvg";f.allow="autoplay; fullscreen; screen-wake-lock";f.title="Side games";if(window.DEMO){window.__hub=parent.__hub;f.name=window.name+"g"}SG.el=f;document.body.classList.add("sgon");
  /* the living room stops being drawn once it's covered up, and its music and fire stop too */
  setTimeout(()=>{if(SG.el!==f)return;f.src="games.html?in=1&g="+g+"&b="+BUILD+"#tv";document.body.appendChild(f);try{SHOW?.pause?.(true);partyMus(false);beat(false)}catch(e){}},420);
  clearTimeout(SG.t);SG.t=setTimeout(()=>{if(SG.el===f&&!f.classList.contains("on")){sgShut(true);toast("The side games wouldn't open. Refresh this page and try again.",1)}},45000);
  clearInterval(SG.hb);SG.hb=setInterval(()=>sgPut({show:"games",g:SG.g,tv:1}),60000);sgPut({show:"games",g,tv:1})}
function sgShut(say){const f=SG.el;if(!f)return;SG.el=null;clearInterval(SG.hb);clearTimeout(SG.t);sgCurtain("Back to Linkee");try{f.contentWindow?.postMessage({lk:"close"},location.origin)}catch(e){}if(say)sgPut({show:"linkee",tv:1});
  setTimeout(()=>{f.remove();document.body.classList.remove("sgon");try{SHOW?.pause?.(false)}catch(e){}draw();setTimeout(()=>{const o=$("#sgc");if(o&&!SG.el){o.classList.remove("on");setTimeout(()=>{if(!SG.el)o.remove()},500)}},260)},700)}
addEventListener("message",e=>{const f=SG.el;if(!f||e.source!==f.contentWindow||e.origin!==location.origin)return;const k=e.data?.lk;
  if(k==="ready"){f.classList.add("on");sgPut({show:"games",g:SG.g,tv:1});setTimeout(()=>{if(SG.el===f){const o=$("#sgc");if(o){o.classList.remove("on");setTimeout(()=>{if(SG.el===f&&!o.classList.contains("on"))o.remove()},500)}}},200)}
  else if(k==="back")sgShut(true);else if(k==="taken")sgShut(false);else if(k==="game")SG.g=e.data.g;else if(k==="click")unlockSound();
  else if(k==="full")try{document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen()}catch(x){}});

/* ----- phones ----- */
const sgChg=()=>`<button type="button" class="linkb sgchg" data-act="tvsw">Change what's on the TV</button>`;
function sgRow(){if(rvPh()||role!=="team"&&role!=="host"||!gReady&&!window.DEMO)return"";const on=sgOn();/* a quiz is under way, but the TV's on something else */if(!sgFree())return on&&role==="team"?`<section class="sgr on"><h3>The TV's on a side game</h3>${sgChg()}</section>`:"";const g=on&&SG.d.g==="double"?"single":SG.d?.g;
  return`<section class="sgr${on?" on":""}"><h3>${on?"On the TV now":"Side games"} <small>${on?"tap to join in":role==="host"?"to play on this phone":"while you wait"}</small></h3><div data-n="${SGL.length}">${SGL.map(([k,n,s,i])=>`<button type="button" data-act="sggo" data-v="${k}" class="${on&&k===g?"now":""}"><img src="ui/g-${i}.webp" alt=""><b>${n}</b><span>${s}</span></button>`).join("")}</div>${on?sgChg():""}</section>`}
/* which version everybody should be on. The question master's page says so as soon as it's open, and every other screen follows. (Saving the
   game says so too, but after a refresh the next save could be a long time coming, and a TV would sit there on the old one) */
const VER={b:null,on:false,said:false};
function verTick(){if(window.DEMO||!db)return;if(!VER.on){VER.on=true;listen(db.doc("voices/z_ver"),s=>{VER.b=String((s.exists&&s.data()?.b)||"0-0");if(VER.b!=="0-0")followBuild(VER.b);verTick()})}
  if(role==="host"&&VER.b!==null&&!VER.said&&buildNum(BUILD)>buildNum(VER.b)){VER.said=true;db.doc("voices/z_ver").set({b:BUILD,at:Date.now()}).catch(()=>{VER.said=false})}}
function sgDraw(){for(const q of["#sgr","#sgrh"]){const e=$(q);if(!e)continue;const h=q==="#sgrh"&&$("#hbh")?.childElementCount?"":sgRow();if(e.dataset.h!==h){e.innerHTML=h;e.dataset.h=h}}sgTick()}
/* who's going? With several people on the phone, ask; otherwise it's whoever's holding it */
function sgGo(g){if(!SGL.some(x=>x[0]===g))return;const P=role==="host"?[qmId()].filter(Boolean):me?padPeople():HB.me.filter(x=>PPL[x]?.av);if(P.length<2){sgLeave(g,P[0]);return}
  $("#sgw")?.remove();const d=document.createElement("div");d.id="sgw";d.innerHTML=`<div class="panel sgw"><h2>Who's playing?</h2><div>${P.map(i=>`<button type="button" data-act="sgme" data-v="${esc(g+":"+i)}">${faceOf(PPL[i],tcol(me))}<b>${esc(PPL[i].name)}</b></button>`).join("")}</div><button type="button" class="linkb" data-act="sgx">Not now</button></div>`;document.body.appendChild(d);fx("pop")}
async function sgLeave(g,id){if(SG.off)return;SG.off=true;const p=id&&PPL[id],n=SGL.find(x=>x[0]===g);if(p?.av)LS.set("pk_me",{...LS.get("pk_me",{}),id,name:p.name,av:p.av});LS.set("pk_role","play");$("#sgw")?.remove();fx("whoosh");
  const o=document.createElement("div");o.id="sgc";o.innerHTML=`<div><img src="ui/g-${n[3]}.webp" alt=""><h1>${n[1]}</h1><p>Look at the TV…</p></div>`;document.body.appendChild(o);void o.offsetWidth;o.className="on";
  if(!sgOn())await Promise.race([sgPut({show:"games",g}),new Promise(r=>setTimeout(r,1200))]);setTimeout(()=>{location.href="games.html?g="+g+"&b="+BUILD+"#play"},280)}
addEventListener("pageshow",e=>{if(e.persisted&&SG.off)location.reload()});
/* the question master can put either one on the TV whenever he likes */
/* anybody can change what's on the TV, from whatever they're looking at: a list, and two taps on the one they want (Matt, 26 Dec) */
function tvSheet(){$("#sgw")?.remove();const g=SG.d?.g==="double"?"single":SG.d?.g,d=document.createElement("div");d.id="sgw";d.innerHTML=`<div class="panel sgw tvs"><h2>Change the TV</h2><p>Tap twice on what you want. It changes for everybody.</p><div>${[["linkee","Linkee"],...SGL].map(([k,n,s,i])=>`<button type="button" data-act="tvgo" data-v="${k}" ${sgOn()&&k===g?"disabled":""}>${k==="linkee"?letImg("L"):`<img src="ui/g-${i}.webp" alt="">`}<b data-n="${n}">${n}</b>${sgOn()&&k===g?"<small>on now</small>":""}</button>`).join("")}</div><button type="button" class="linkb" data-act="sgx">Leave it as it is</button></div>`;document.body.appendChild(d);fx("pop")}
function tvGo(v){const b=document.querySelector(`#sgw [data-v="${v}"]`),t=Date.now();if(!b)return;if(!(SG.arm===v&&t-SG.armAt<3000)){SG.arm=v;SG.armAt=t;document.querySelectorAll("#sgw b[data-n]").forEach(e=>{e.textContent=e.dataset.n;e.parentNode.classList.remove("arm")});const e=b.querySelector("b");e.textContent="Tap again";b.classList.add("arm");setTimeout(()=>{if(SG.arm===v&&Date.now()-SG.armAt>2900&&e.isConnected){e.textContent=e.dataset.n;b.classList.remove("arm");SG.arm=""}},3000);buzzHap(20);return}
  SG.arm="";$("#sgw")?.remove();buzzHap([30,30,60]);const who=hbNames(me?padPeople():HB.me),n=v==="linkee"?"Linkee":SGL.find(x=>x[0]===v)?.[1];sgPut(v==="linkee"?{show:"linkee",who}:{show:"games",g:v,sw:1,force:1,who});SG.d=v==="linkee"?{show:"linkee",at:Date.now()}:{show:"games",g:v,at:Date.now()};draw();toast(v==="linkee"?"Back to Linkee!":n+" is on its way. Tap it to join in.")}
const sgSwitch=()=>`On the TV <button class="chip ${sgOn()?"":"on"}" data-act="sgtv" data-v="linkee">Linkee</button> <button class="chip ${sgOn()?"on":""}" data-act="sgtv" data-v="games">Side games</button><br>`;
function sideClick(a,v){switch(a){case"sggo":sgGo(v);return true;case"sgme":{const i=v.indexOf(":");sgLeave(v.slice(0,i),v.slice(i+1));return true}case"tvsw":tvSheet();return true;case"tvgo":tvGo(v);return true;case"sgx":$("#sgw")?.remove();return true;
  case"sgtv":sgPut(v==="games"?{show:"games",g:SG.d?.g||"single",force:1}:{show:"linkee"});SG.d={show:v,g:SG.d?.g||"single",at:Date.now()};draw();return true}return false}
