/* ---------- the cast: everyone's character, live in 3D on phones ----------
   people.js builds them. Here: loading it when it's needed, one shared see-through canvas that moves to wherever characters are
   showing, little portraits for lists, the three steps of joining, and the "change your look" screen. */
const KIT={p:null,bad:false};
function kit(){return KIT.p||(KIT.p=(async()=>{const[T,m]=await Promise.all([import("./lib/three-b.js"),import("./people.js?v="+BUILD)]);KIT.T=T;KIT.P=m.default(T);KIT.booth=m.booth;return KIT})().catch(e=>{console.error(e);KIT.bad=true;document.body.classList.add("no3d");throw e}))}

/* one canvas, one graphics context, however many places use it */
const CAST={B:null,c:null,host:null,ps:new Map(),raf:0,last:0,after:null};
function castStop(){cancelAnimationFrame(CAST.raf);CAST.raf=0;CAST.host=null;CAST.want=null;CAST.after=null;if(CAST.B){CAST.ps.forEach(p=>CAST.B.remove(p));CAST.ps.clear()}CAST.c?.remove()}
async function castMount(host,list,after){CAST.want=host;let K;try{K=await kit()}catch(e){return}if(CAST.want!==host||!host.isConnected)return;
  if(!CAST.B){try{const c=document.createElement("canvas");c.className="castc";c.setAttribute("aria-hidden","true");CAST.B=K.booth(K.T,c);CAST.c=c;c.addEventListener("webglcontextlost",e=>{e.preventDefault();CAST.ps.clear();CAST.B=null;c.remove();setTimeout(draw,400)})}catch(e){KIT.bad=true;document.body.classList.add("no3d");return}}
  const moved=CAST.host!==host;if(CAST.c.parentNode!==host)host.prepend(CAST.c);CAST.host=host;CAST.after=after||null;const w=host.clientWidth,h=host.clientHeight;if(!w||!h)return;CAST.B.size(w,h);
  const seen=new Set();list.forEach((l,i)=>{seen.add(l.k);let p=CAST.ps.get(l.k);if(!p){p=new K.P.Person(l.look,l.col);CAST.B.add(p,l.x,l.y,l.s);p.at={x:l.x,y:l.y,s:l.s};p.pop=moved?-.04*i:0;CAST.ps.set(l.k,p)}p.set(l.look,l.col);p.to={x:l.x,y:l.y,s:l.s};if(moved)p.at={...p.to};p.quiet=!!l.quiet;p.dim=l.dim||1;p.yaw=l.yaw||0;if(l.mode)p.be(l.mode);if(l.act&&p.lastAct!==l.act){p.lastAct=l.act;p.do(l.act.split(":")[0])}});
  CAST.ps.forEach((p,k)=>{if(!seen.has(k)){CAST.B.remove(p);CAST.ps.delete(k)}});if(!CAST.raf){CAST.last=0;CAST.raf=requestAnimationFrame(castFrame)}}
function castFrame(t){CAST.raf=0;const B=CAST.B;if(!B||!CAST.host||!CAST.host.isConnected){if(CAST.host)castStop();return}CAST.raf=requestAnimationFrame(castFrame);if(document.hidden)return;const dt=CAST.last?Math.min(.05,(t-CAST.last)/1000):1/60;CAST.last=t;
  CAST.ps.forEach(p=>{const a=p.at,b=p.to,q=1-Math.exp(-dt*11);a.x+=(b.x-a.x)*q;a.y+=(b.y-a.y)*q;a.s+=(b.s-a.s)*q;p.pop=Math.min(1,(p.pop||0)+dt*2.6);const e=p.pop<=0?0:p.pop>=1?1:1+2.70158*Math.pow(p.pop-1,3)+1.70158*Math.pow(p.pop-1,2);B.put(p,a.x,a.y,Math.max(.001,a.s*(calm()?1:e)));p.g.rotation.y+=(p.yaw-p.g.rotation.y)*q;const u=p.U.uB;u.value+=(p.dim-u.value)*q});
  CAST.after&&CAST.after(dt);B.step(dt);B.draw()}
const castDo=(n,only)=>CAST.ps.forEach((p,k)=>{if(!only||only.has(k))p.do(n)});
addEventListener("resize",()=>{if(CAST.host)setTimeout(()=>{if(built==="join")castJoin();else if($("#ed"))edStage()},80)});

/* portraits: head and shoulders for lists, badges and buzzes, drawn once per look and remembered on this device */
const lookKey=a=>JSON.stringify(a),POR=LS.get("lk_por2",{});let porQ=new Set(),porT=0;
function portrait(id){const p=PPL[id];if(!p||!p.av)return;const k=lookKey(p.av);if(POR[k]){p.pic=POR[k];return}porQ.add(id);clearTimeout(porT);porT=setTimeout(porRun,60)}
async function porRun(){let K;try{K=await kit()}catch(e){return}const ids=[...porQ];porQ=new Set();if(!ids.length)return;let b=null;try{const c=document.createElement("canvas");b=K.booth(K.T,c,{still:true,dpr:1});b.size(232,232);
    for(const id of ids){const p=PPL[id];if(!p||!p.av)continue;const k=lookKey(p.av);if(!POR[k]){const q=new K.P.Person(p.av,"#e9dfc9");q.blink=1e9;q.gaze.next=1e9;q.fid=1e9;b.add(q,116,452,480);q.shadow.visible=false;for(let i=0;i<20;i++)b.step(1/60);b.draw();POR[k]=c.toDataURL("image/webp",.86);b.remove(q)}p.pic=POR[k]}}catch(e){console.error(e)}finally{b&&b.dispose()}
  const ks=Object.keys(POR);if(ks.length>40)ks.slice(0,ks.length-40).forEach(k=>delete POR[k]);LS.set("lk_por2",POR);draw()}

/* ---------- joining, in three steps ---------- */
const JT=[["Who's on this phone?","Tap up to four. You'll play as one team."],["Name your team","And pick your jumpers."],["Your LINKEE shout","The whole room hears this when you buzz."]];
const FUNNY=["The Sprout Squad","Team Tinsel","The Elf Assessment","The Cracker Jokers","Ho Ho No","The Brussels Pouts","Jingle Belters","Wreath Havoc","Yule Be Sorry","Up to Snow Good","Fleece Navidad","The Stuffing Crew","Pigs in Blankets","Deck the Brains","The Pudding Club","Santa's Swots","Snow Clue","Sleigh Another Day","The Bah Humbugs","Quiz-mas Crackers","Gravy Train","Elfin Marvellous","Tinsel Town Tigers","The Bauble Heads"];
let jstep=0,jact=0;
function joinView(){return`<form id="joinf" class="join wiz" autocomplete="off" data-step="${jstep}"><div class="wtop"><button type="button" class="wback" data-act="jback" aria-label="Back">‹</button><div><h2 id="wh"></h2><p id="ws"></p></div><div class="wdots" aria-hidden="true"><i></i><i></i><i></i></div></div>
    <div class="wstage" id="jstage"><div class="jban" id="jprev"><span class="nm" id="jname"></span></div></div>
    <div class="wp" data-p="0"><div class="cast" id="jppl"></div></div>
    <div class="wp" data-p="1"><div class="jstep" id="jmw" hidden><h3>Join a team that's here</h3><div class="jms" id="jmates"></div><p class="jor"><span>or start your own</span></p></div><div class="jstep"><label for="tname">Team name</label><div class="jnm"><input id="tname" maxlength="24" placeholder="The Sprockers" autocomplete="off"><button type="button" class="dice" data-act="jfun" aria-label="Give us a funny name">🎲</button></div><p class="mute" id="jteams" style="margin:8px 0 0" hidden></p></div>
      <div class="jstep"><h3>Jumper colour</h3><div class="baubs" role="radiogroup" aria-label="Team colour">${TEAMCOL.map((c,i)=>`<label><input type="radio" name="tc" value="${i}" ${i?"":"checked"}><img src="ui/bauble-${i}.webp" alt="" width="200" height="230"><span>${COLN[i]}</span></label>`).join("")}</div><p class="mute" id="jcols" style="margin:8px 0 0" hidden></p></div>
      <div class="jstep"><h3>Team photo</h3>${picBtn("join")}</div></div>
    <div class="wp" data-p="2"><div class="jstep">${voiceGrid("join")}</div></div>
    <div class="jgo"><button type="button" class="btn" id="jnext" data-act="jnext">Next</button><button type="button" class="linkb" id="jskip" data-act="jskip">Carry on without a character</button></div></form>`}
/* who can be picked, as a line-up. The canvas sits behind these buttons */
function castHTML(sel,mine){const busy={};for(const[id,t]of Object.entries(teams))if(id!==mine&&Array.isArray(t?.pl))t.pl.forEach(p=>{busy[p]=clip(t.name)});
  return pplIds.filter(i=>PPL[i]).map(i=>{const p=PPL[i],on=sel.has(i),b=busy[i]&&!on;return`<div class="pc${on?" on":""}${b?" busy":""}" data-k="${esc(i)}"><button type="button" data-act="ppl" data-v="${esc(i)}" aria-pressed="${on}">${p.av?`<span class="p3" data-i="${esc((p.name[0]||"?").toUpperCase())}"></span>`:faceOf(p,"#2a5a70")}<b>${esc(p.name)}</b>${b?`<small>${esc(busy[i])}</small>`:""}</button>${on&&p.av?`<button type="button" class="ped" data-act="pplook" data-v="${esc(i)}">Change look</button>`:""}</div>`}).join("")+`<div class="pc new"><button type="button" data-act="pplnew"><span class="p3 plus">+</span><b>${pplIds.length?"Someone new":"Make your person"}</b></button></div>`}
function castList(host,sel,col){const hr=host.getBoundingClientRect();return[...host.querySelectorAll(".pc[data-k]")].map(e=>{const id=e.dataset.k,p=PPL[id];if(!p?.av)return null;const r=e.getBoundingClientRect(),on=sel.has(id),b=e.classList.contains("busy"),h=Math.min(r.height-(on?50:44),(r.width+26)*1.28);return{k:id,look:p.av,col:on?col:"#8d98a3",x:r.left-hr.left+r.width/2,y:r.top-hr.top+r.height-(on?56:42),s:h*(on?1.03:.94),dim:b?.42:on?1.06:.86,quiet:b,act:on?"cheer:"+(e.dataset.at||0):""}}).filter(Boolean)}
/* the chosen ones, side by side */
function rowList(host,ids,col,{mode="",act="",top=0,foot=14}={}){const w=host.clientWidth,h=host.clientHeight,l=ids.filter(i=>PPL[i]?.av),n=l.length||1,s=Math.min((h-top-foot)*.94,w/(n+.25)*1.75),gap=Math.min(w/(n+.35),s*.66);return l.map((id,i)=>({k:id,look:PPL[id].av,col,x:w/2+(i-(n-1)/2)*gap,y:h-foot-(i%2)*4,s,yaw:(i-(n-1)/2)*-.10,mode,act}))}
const jcol=()=>TEAMCOL[+(document.querySelector("#joinf input[name=tc]:checked")?.value||0)];
function castJoin(){if(built!=="join")return;const c=jcol(),el=jstep===0?$("#jppl"):$("#jstage");if(!el)return;castMount(el,jstep===0?castList(el,jsel,c):rowList(el,[...jsel],c,{top:jstep===1?54:46,act:jact?["","cheer","shout"][jstep]+":"+jact:""}))}
function updJoin(){const f=$("#joinf");if(!f)return;f.dataset.step=jstep;const[h,s]=JT[jstep],set=(q,t)=>{const e=$(q);if(e&&e.textContent!==t)e.textContent=t};set("#wh",h);set("#ws",s);document.querySelectorAll(".wdots i").forEach((d,i)=>d.className=i===jstep?"on":i<jstep?"done":"");
  const g=$("#jppl"),mine=me?.id||pendingId,k=castHTML(jsel,mine);if(g.dataset.h!==k){const top=scrollY;g.querySelectorAll(".pc,.none").forEach(e=>e.remove());g.insertAdjacentHTML("beforeend",k);g.dataset.h=k;scrollTo(0,top)}
  const n=$("#tname"),nm=n.value.trim();set("#jname",nm||"Your team name");$("#jprev").style.setProperty("--n",nm.length>14?.8:1);
  const b=$("#jnext"),names=[...jsel].map(i=>PPL[i]?.name).filter(Boolean),t=jstep===0?names.length?"Next":"Who's playing?":jstep===1?"Next":"Join the game";set("#jnext",t);b.classList.toggle("off",jstep===0&&!names.length||jstep===1&&!nm);$("#jskip").hidden=jstep!==0||names.length>0;b.classList.toggle("go",jstep===2);
  {const mh=jstep===1?matesHTML():"",mw=$("#jmw"),ml=$("#jmates");if(ml&&ml.dataset.h!==mh){ml.innerHTML=mh;ml.dataset.h=mh}mw.hidden=!mh;if(jstep===1&&mh){set("#wh","New team, or join one?");set("#ws","Play together on as many phones as you like.")}const jt=$("#jteams");if(jt)jt.hidden=true}
  const sig=[jstep,g.dataset.h.length,[...jsel].join(),jcol(),jact,innerWidth,Object.values(PPL).filter(p=>p.av).length,document.fonts?.status].join("|");if(f.dataset.sig!==sig||CAST.host?.isConnected!==true){f.dataset.sig=sig;requestAnimationFrame(castJoin)}}
function jgoto(i){jstep=Math.max(0,Math.min(2,i));jact=Date.now();const n=$("#tname");if(jstep===1&&n&&!n.dataset.typed)autoName();scrollTo(0,0);draw();fx("pop")}
function autoName(){const n=$("#tname");if(!n)return;const a=[...jsel].map(i=>PPL[i]?.name).filter(Boolean);n.value=a.length?(a.length>1?a.slice(0,-1).join(", ")+" & "+a.slice(-1):a[0]).slice(0,24):""}
/* they wave, walk off the side of the phone, and turn up in the room on the TV */
function joinBye(ids,name,col){if(calm()||KIT.bad||!ids.some(i=>PPL[i]?.av))return;const o=document.createElement("div");o.id="bye";o.style.setProperty("--tcr",rcr({col:TEAMCOL.indexOf(col)}));o.innerHTML=`<div class="byes"></div><h2>${esc(name)}</h2><p>You're in! Look at the TV…</p>`;document.body.appendChild(o);let t=0,go=false;const host=o.querySelector(".byes");
  castMount(host,rowList(host,ids,col,{act:"wave:"+Date.now()}),dt=>{t+=dt;if(t>1.25){if(!go){go=true;fx("whoosh");CAST.ps.forEach(p=>{p.be("walk");p.yaw=1.25;p.act=null})}CAST.ps.forEach(p=>{p.to.x+=dt*250;p.at.x=p.to.x})}});setTimeout(()=>o.classList.add("out"),3000);setTimeout(()=>{if(CAST.host===host)castStop();o.remove();draw()},3400)}

/* ---------- change your look ---------- */
let ED=null;
const EDT=[["h","Hair",[["h",0],["hc",1]]],["s","Skin",[["s",1]]],["e","Eyes",[["e",1],["l",0],["b",0]]],["g","Glasses",[["g",0],["gc",1]]],["f","Beard",[["f",0]]],["t","Hats",[["t",0],["tc",1]]],["j","Jumper",[["j",0]]],["x","Extras",[["x",0],["tc",1]]],["m","Face",[["m",0],["n",0]]],["z","Shape",[["z",0],["w",0]]]];
const EDN={h:"Style",hc:"Colour",s:"",e:"Colour",l:"Lashes",b:"Eyebrows",g:"Frames",gc:"Colour",f:"",t:"Hat",tc:"Colour",j:"Pattern",x:"Extras",m:"Smile",n:"Nose",z:"Height",w:"Build"};
async function edOpen(id,forTeam){let K;try{K=await kit()}catch(e){vnote("This phone can't show the characters.");return}const p=id&&PPL[id];ED={id:id||"p"+Date.now().toString(36)+Math.random().toString(36).slice(2,5),fresh:!p,team:!!forTeam,av:K.P.clean(p?.av||K.P.random()),tab:"h",yaw:0};$("#ed")?.remove();const o=document.createElement("div");o.id="ed";o.innerHTML=`<div class="edst" id="edst"></div><div class="edp"><div class="edh"><input id="edn" maxlength="16" placeholder="Their name" autocomplete="off" value="${esc(p?.name||"")}" aria-label="Name"><button type="button" class="dice" data-act="edrnd" aria-label="Surprise me">🎲</button></div><div class="edt" id="edt"></div><div class="edo" id="edo"></div><div class="edb"><button type="button" class="btn ghost" data-act="edx">Cancel</button><button type="button" class="btn" data-act="edsave">Save</button></div></div>`;document.body.appendChild(o);document.body.classList.add("editing");
  const st=o.querySelector("#edst");let d=null;st.addEventListener("pointerdown",e=>{d={x:e.clientX,y:ED.yaw};try{st.setPointerCapture(e.pointerId)}catch(q){}});st.addEventListener("pointermove",e=>{if(d){ED.yaw=d.y+(e.clientX-d.x)*.012;edStage()}});st.addEventListener("pointerup",e=>{if(d&&Math.abs(e.clientX-d.x)<5)castDo(["wave","jump","laugh","cheer"][Math.random()*4|0]);d=null});edDraw();if(!p)setTimeout(()=>$("#edn")?.focus(),350)}
function edStage(act){const h=$("#edst");if(!h||!ED)return;const w=h.clientWidth,q=h.clientHeight;castMount(h,[{k:"ed",look:ED.av,col:built==="join"?jcol():tcol(me),x:w/2,y:q-22,s:Math.min(q-44,w*1.35),yaw:ED.yaw,act:act?act+":"+Date.now():""}])}
function edDraw(act){const P=KIT.P,a=ED.av;$("#edt").innerHTML=EDT.map(([k,n])=>`<button type="button" class="${k===ED.tab?"on":""}" data-act="edtab" data-v="${k}">${n}</button>`).join("");const cols={hc:P.HAIRC,s:P.SKIN,e:P.EYEC,gc:P.FRAME,tc:P.TINT},g=EDT.find(t=>t[0]===ED.tab)[2];
  $("#edo").innerHTML=g.map(([k,sw])=>{if(k==="gc"&&!a.g||k==="tc"&&(ED.tab==="t"?!(a.t===2||a.t===3||a.t===5):!(a.x===1||a.x===2||a.x===5)))return"";const n=P.LIM[k],lab=k==="l"?["No lashes","Lashes"]:P.LIST[k];return(EDN[k]?`<h4>${EDN[k]}</h4>`:"")+`<div class="${sw?"sws":"chs"}">${Array.from({length:n},(_,i)=>sw?`<button type="button" class="${a[k]===i?"on":""}" style="--c:${cols[k][i]}" data-act="edset" data-v="${k}:${i}" aria-label="${EDN[k]||"Skin"} ${i+1}" aria-pressed="${a[k]===i}"></button>`:`<button type="button" class="${a[k]===i?"on":""}" data-act="edset" data-v="${k}:${i}" aria-pressed="${a[k]===i}">${lab[i]}</button>`).join("")}</div>`}).join("");edStage(act)}
function edClose(){$("#ed")?.remove();document.body.classList.remove("editing");ED=null;castStop();const f=$("#joinf");if(f)f.dataset.sig="";draw()}

/* buttons that belong to all this. Returns true when it's dealt with */
function castClick(a,v){if(rvClick(a,v)||padClick(a,v)||sideClick(a,v)||qvClick(a,v)||recClick(a,v)||qsClick(a,v)||dkClick(a,v))return true;switch(a){
  case"jmate":joinMate(v);return true;case"hhtake":hhl.take=hhD()?.id;hhk="";hhPhone();return true;
  case"newteam":newTeam();return true;
  case"jback":if(jstep)jgoto(jstep-1);else{role=null;LS.set("lk_role",null);jsel.clear();castStop();draw()}return true;
  case"jnext":if($("#jnext").classList.contains("off")){fx("wah");if(jstep===1)$("#tname").focus();return true}if(jstep<2)jgoto(jstep+1);else $("#joinf").requestSubmit();return true;
  case"jskip":jgoto(1);setTimeout(()=>$("#tname")?.focus(),60);return true;
  case"jfun":{const n=$("#tname"),l=FUNNY.filter(x=>x!==n.value&&!Object.values(teams).some(t=>norm(t?.name)===norm(x)));n.value=l[Math.random()*l.length|0];n.dataset.typed="1";jact=Date.now();draw();fx("pop");return true}
  case"pplnew":edOpen(null,true);return true;case"pplook":edOpen(v);return true;
  case"edtab":ED.tab=v;edDraw();return true;case"edset":{const[k,i]=v.split(":");ED.av={...ED.av,[k]:+i};edDraw(k==="t"||k==="j"?"spin":"");fx("pop");return true}
  case"edrnd":ED.av=KIT.P.random();edDraw("spin");fx("pop");return true;case"edx":edClose();return true;
  case"edsave":{const n=$("#edn"),name=clip(n.value.trim()).slice(0,16);if(!name){n.focus();n.classList.add("ask");fx("wah");setTimeout(()=>n.classList.remove("ask"),700);return true}const{id,av,fresh,team}=ED;savePeople([{id,name,av}]).catch(()=>note("That didn't save. Try again."));if(fresh&&team){if(built==="join"){if(jsel.size<4)jsel.add(id)}else pickPerson(id)}edClose();return true}}
  return false}
