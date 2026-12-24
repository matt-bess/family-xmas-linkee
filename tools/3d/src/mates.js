/* ---------- several phones on one team ----------
   teams/<id>.dv lists the team's phones and who's on each ({<phone>: {p: [person ids], at}}); pl is still everyone on the team.
   Each phone buzzes under its own name (buzzes/<team>~<phone>), and the question master's screen and the TV fold those into one per
   team, earliest first. Everyone's typed answers are shared through voices/n_<team>, which only that team's own phones listen to. */
const DK="d"+PID,FVAL=()=>window.firebase?.firestore?.FieldValue,TEAMMAX=6;
const dvOf=id=>{const d=teams[id]?.dv;return d&&typeof d==="object"&&!Array.isArray(d)?d:{}};
const multi=()=>!!me&&Object.keys(dvOf(me.id)).some(k=>k!==DK);
const dvP=x=>Array.isArray(x?.p)?x.p.map(String):[];
/* the people on this phone; the whole team if it's the only one */
const mineP=()=>{if(!me)return[];const all=plOf(me.id);if(!multi())return all;const m=new Set(dvP(dvOf(me.id)[DK]));return all.filter(x=>m.has(x))};
const myNames=()=>{const n=mineP().map(x=>PPL[x].name);return n.length?n.length>1?n.slice(0,-1).join(", ")+" & "+n.slice(-1):n[0]:"Teammate"};
const setMe=o=>{me=o;LS.set("lk_team",me)};
/* the captain chooses the team's name, colour, shout and photo: picked in the draw, or whoever started the team. If they've gone, anybody can */
const capOf=id=>{const c=String(teams[id]?.cap||"");return c&&plOf(id).includes(c)?c:""},isCap=()=>{if(!me)return false;const c=capOf(me.id);return!c||!multi()||mineP().includes(c)};

/* join a team that's already in the room */
async function joinMate(id){const st=teams[id];if(!st)return;const add=[...jsel],cur=plOf(id),all=[...new Set([...cur,...add])];if(all.length>TEAMMAX){toast("That team's full. Six people at most.",1);return}
  setMe({id,name:clip(st.name),col:st.col|0,voice:st.voice||"classic",pl:all});voice=me.voice;LS.set("lk_voice",voice);const now=Date.now(),dev={p:add,at:now};teams[id]={...st,pl:all,dv:{...dvOf(id),[DK]:dev}};ownTried=false;loadOwn();note("");draw();joinBye(add,me.name,TEAMCOL[me.col]);jstep=0;
  const u={["dv."+DK]:dev};if(add.length)u.pl=FVAL()?.arrayUnion?FVAL().arrayUnion(...add):all;
  try{await db.doc("teams/"+id).update(u)}catch(e){if(me?.id===id)setMe(null);note(e?.code==="permission-denied"?"This phone isn't let in any more. Reload the page and type the family code.":"Couldn't join that team. Try again.");draw()}}
/* leave: the team carries on if there's another phone on it */
function leaveTeam(){if(!me)return;const id=me.id,d=dvOf(id),oth=Object.keys(d).filter(k=>k!==DK),F=FVAL();
  if(oth.length&&F){const keep=new Set(oth.flatMap(k=>dvP(d[k]))),rm=dvP(d[DK]).filter(x=>!keep.has(x)),u={["dv."+DK]:F.delete()};if(rm.length)u.pl=F.arrayRemove(...rm);db.doc("teams/"+id).update(u).catch(()=>{});db.doc("voices/n_"+id).set({[DK]:F.delete()},{merge:true}).catch(()=>{})}
  else db.doc("teams/"+id).delete().catch(()=>{});
  setMe(null);jstep=0;
  /* the next team made on this phone is a new one: none of the old one's letters, but it can keep a shout that was recorded here */
  pendingId=null;const w=voice==="own"&&String(AUD.own?.src||"").split("base64,")[1];if(w)db.doc("voices/"+getTid()).set({wav:w,at:Date.now()}).catch(()=>{})}
/* "A different team", on the screen where you say what this phone's for */
function newTeam(){const b=document.querySelector("[data-act=newteam]"),s=b?.querySelector("span"),t=me&&G?.teams?.[me.id];if(s&&t&&G.phase!=="over"&&(filled(t.c)||(t.won||[]).length)&&!(+b.dataset.sure>Date.now())){b.dataset.sure=Date.now()+6000;s.textContent="Tap again if you're sure. "+poss(clip(me.name))+" letters stay behind.";fx("pop");return}leaveTeam();role="team";LS.set("lk_role",role);draw()}
async function rejoinTeam(){if(!me)return;const now=Date.now(),p=me.mine||me.pl||[],F=FVAL(),dev={p,at:now};if(teams[me.id]){const u={["dv."+DK]:dev};if(p.length&&F)u.pl=F.arrayUnion(...p);return db.doc("teams/"+me.id).update(u)}
  return db.doc("teams/"+me.id).set({name:me.name,col:me.col|0,voice,vat:now,cat:now,at:now,dv:{[DK]:dev},...(p.length?{pl:F?.arrayUnion?F.arrayUnion(...p):p}:{})},{merge:true})}
/* the team's own entry is the truth: a new name, colour, voice or person set on one phone shows on the others */
function syncMe(){if(role!=="team"||!me)return;const t=teams[me.id];if(!t)return;let ch=false;const set=(k,v)=>{if(me[k]!==v){me[k]=v;ch=true}};if(me.name!==clip(t.name)&&!hbEd()&&built==="team"&&!t.ch)toast("You're "+clip(t.name)+" now!",1);set("name",clip(t.name));if(!colFixing)set("col",t.col|0);if(t.voice&&!voiceFixing&&me.voice!==t.voice){set("voice",t.voice);if(multi()){voice=t.voice;LS.set("lk_voice",voice);if(voice==="own"){ownTried=false;loadOwn()}}}
  if(Array.isArray(t.pl)&&t.pl.join()!==(me.pl||[]).join()){me.pl=t.pl.slice();ch=true}const d=dvOf(me.id),mn=d[DK]?dvP(d[DK]):null;if(mn&&mn.join()!==(me.mine||[]).join()){me.mine=mn;ch=true}if(ch)LS.set("lk_team",me);
  /* a phone that was here before its teammates' adds itself to the list */
  if(Object.keys(d).length&&!d[DK]&&!syncMe.on){syncMe.on=true;const taken=new Set(Object.values(d).flatMap(dvP));db.doc("teams/"+me.id).update({["dv."+DK]:{p:(me.pl||[]).filter(x=>!taken.has(x)),at:Date.now()}}).catch(()=>{}).finally(()=>setTimeout(()=>{syncMe.on=false},4000))}}

/* buzzes: raw as they come in, then one per team */
let bzRaw={};
function foldBz(nb){const o={},cur=b=>!!G&&b.deal===G.deal&&b.round===G.round;for(const[id,b]of Object.entries(nb)){if(!b)continue;const t=id.split("~")[0],x=o[t];if(!x||cur(b)&&(!cur(x)||+b.at<+x.at)||!cur(x)&&!cur(b)&&+b.at>+x.at)o[t]=b}return o}
function setBz(nb){bzRaw=nb;buzzes=foldBz(nb)}
const buzzPath=()=>"buzzes/"+me.id+(multi()&&G?.b3?"~"+DK:"");
/* who pressed it: the person, if there's only one on that phone */
const bzWho=(id,w)=>{const a=w||buzzes[id]?.w;return Array.isArray(a)&&a.length===1&&PPL[a[0]]?String(a[0]):""};
const bzIdx=id=>{const w=bzWho(id);return w?plOf(id).indexOf(w):-1};

/* shared answers */
const NT={id:null,un:null,d:{},t:0};
function noteSub(){const want=role==="team"&&me&&multi()?me.id:null;if(NT.id===want)return;if(NT.un){try{NT.un()}catch(e){}NT.un=null}NT.id=want;NT.d={};if(!want||!db)return;NT.un=db.doc("voices/n_"+want).onSnapshot(s=>{NT.d=s.exists?s.data()||{}:{};draw()},()=>{NT.id=null})}
function notePush(){if(!multi())return;clearTimeout(NT.t);NT.t=setTimeout(()=>{if(!me||!tfSt||!multi())return;db.doc("voices/n_"+me.id).set({[DK]:{k:tfSt.key,n:myNames(),v:tfSt.v.map(x=>String(x||"").trim().slice(0,60)),at:Date.now()}},{merge:true}).catch(()=>{})},700)}
const mateNotes=()=>!me||!multi()?[]:Object.entries(NT.d).filter(([k,x])=>k!==DK&&x&&x.k===dk()&&dvOf(me.id)[k]&&Array.isArray(x.v)).map(([,x])=>({n:String(x.n||"Teammate").slice(0,24),v:x.v}));
function noteDraw(){noteSub();const f=document.querySelector("#tplay .front .fnote")||document.querySelector(".fnote"),m=mateNotes(),rv=G?.reveal;if(f&&role==="team"){const s=multi()?"Your team can see your answers":"Answers stay on this phone";if(f.textContent!==s)f.textContent=s}
  for(let i=0;i<5;i++){const inp=$("#pa"+(i+1));if(!inp)continue;const box=i<4?inp.closest("li"):$("#fplink");if(!box)continue;let e=box.querySelector(".mt");const l=m.filter(x=>String(x.v[i]||"").trim()).map(x=>{const s=String(x.v[i]).trim(),ok=rv&&i<4&&hit(norm(s),rv.answers[i]);return`<span class="${ok?"ok":""}"><i>${esc(x.n)}</i>${esc(s)}</span>`}).join("");if(!l){e&&e.remove();continue}if(!e){e=document.createElement("p");e.className="mt";box.appendChild(e)}if(e.dataset.h!==l){e.innerHTML=l;e.dataset.h=l}e.hidden=i<4&&!(i<(G?.shown|0))}}
/* "You're up!": what your teammates think the link is */
const mateLinks=()=>{const l=mateNotes().filter(x=>String(x.v[4]||"").trim());return l.length?`<div class="mine mates"><b>Your team think</b>${l.map(x=>`<div class="l"><i>${esc(x.n)}</i>${esc(String(x.v[4]).trim())}</div>`).join("")}</div>`:""};
const youWho=()=>{const w=bzWho(me.id,G?.bw);return w&&multi()?mineP().includes(w)?"":PPL[w].name+" got there first. ":""};

/* the teams already in the room, on the join screen */
function matesHTML(){const l=Object.keys(teams).filter(id=>id!==(me?.id||pendingId)&&teams[id]?.name).sort((a,b)=>(+teams[a].at||0)-(+teams[b].at||0));return l.map(id=>{const t=teams[id],n=plOf(id).length,full=n+jsel.size>TEAMMAX;return`<button type="button" class="jm" data-act="jmate" data-v="${esc(id)}" style="--c:${TEAMCOL[t.col|0]||"#19b0e6"}" ${full?"disabled":""}>${faces(id)}<b>${esc(clip(t.name))}</b><span>${full?"Full":"Join"}</span></button>`}).join("")}
