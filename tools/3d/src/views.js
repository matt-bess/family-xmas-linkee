/* ---------- views for the 3D edition ---------- */
const SW={L:163,I:105,N:186,K:203,E1:163,E2:163};
const signHTML=(c,o={})=>`<div class="sign" aria-label="${esc(SLOTS.filter(s=>c[s]>0).map(s=>lname(s).replace("the ","")).join(", ")||"no letters yet")}">${SLOTS.map(s=>`<span class="${c[s]>0?"lit":""}${o.pop?o.pop(s):""}${o.need===s?" need":""}" style="flex:${SW[s]} 1 0"><img src="ui/let-${s}-off.webp" alt="" width="${SW[s]}" height="300"><img class="on" src="ui/let-${s}-on.webp" alt=""></span>`).join("")}</div>`;
const letImg=(s,on=true)=>`<img src="ui/let-${SLOTS.includes(s)?s:"L"}-${on?"on":"off"}.webp" alt="">`;
const dots='<span class="dots"><i>.</i><i>.</i><i>.</i></span>';
const TREATS=[["sprout","Sprout"],["snow","Snowball"],["pie","Mince pie"],["sats","Satsuma"],["pud","Pudding"],["cheer","Cheer"]];
const sideHTML=l=>`<div class="side">${l.map(([k,n])=>`<button type="button" data-rx="${k}" aria-label="${k==="cheer"?"Cheer on the TV":"Throw a "+n.toLowerCase()}"><img src="ui/t-${k}.webp" alt=""></button>`).join("")}</div>`;
const pplGrid=id=>`<div class="ppl" id="${id}"></div><input type="file" id="${id}-f" class="pplfile vh" accept="image/*" tabindex="-1">`;
const STEPS7=[["Deal"],["Flip"],["1"],["2"],["3"],["4"],["Clue"]];
Object.assign(VIEWS,{
  pick:()=>`<section class="pick"><p class="herot">Family Xmas</p><div class="hero">${signHTML({L:1,I:1,N:1,K:1,E1:1,E2:1})}</div><h1 style="text-align:center;margin:14px 0 4px">Who's this screen for?</h1>
    <button class="choice" data-act="role" data-v="team" style="--c:#f04323"><b>Play as a team</b><span>Your buzzer, your answers, and things to throw</span><img class="art" src="ui/buzz-2-on.webp" alt=""></button>
    <button class="choice" data-act="role" data-v="board" style="--c:#19b0e6"><b>The TV</b><span>The big screen. Best on a laptop plugged into the telly</span><img class="art" src="ui/bauble-0.webp" alt="" style="width:92px;right:14px"></button>
    <button class="choice" data-act="${canHost?"role":"qmsign"}" data-v="host" style="--c:#46ac4d"><b>Question master</b><span>${canHost?"Deal, reveal and judge":"Sign in with Google to run the game"}</span><img class="art" src="ui/t-pud.webp" alt="" style="width:96px;right:12px"></button></section>`,
  gate:()=>`<section class="pick"><p class="herot">Family Xmas</p><div class="hero">${signHTML({L:1,I:1,N:1,K:1,E1:1,E2:1})}</div><div class="panel"><h2>Family code, please</h2><form id="gatef" autocomplete="off"><label for="gcode" style="margin:10px 0 12px;text-transform:none;font:400 16px/1.45 var(--text)">Type the code the question master gave you. You only need to do this once on each phone.</label>
    <input id="gcode" maxlength="24" placeholder="Family code" required autocomplete="off" autocapitalize="characters" spellcheck="false" style="text-transform:uppercase;letter-spacing:.1em">
    <button class="btn red" style="width:100%;margin-top:16px;min-height:60px;font-size:25px">Let me in</button></form>
    <p class="mute" style="margin:18px 0 0;text-align:center">Running the game? <button class="linkb" data-act="qmsign">Question master sign-in</button></p></div></section>`,
  join:()=>`<form id="joinf" class="join" autocomplete="off"><h2>Your team</h2>
    <div class="jprev" id="jprev"><div class="row"><span id="jfaces"></span><div><div class="nm" id="jname">Your team name</div><small id="jsub">This is how you'll look on the TV</small></div></div></div>
    <div class="jstep" id="jpplw" hidden><h3>Who's playing? <small>tap everyone on your team</small></h3>${pplGrid("jppl")}</div>
    <div class="jstep"><label for="tname">Team name</label><input id="tname" maxlength="24" placeholder="The Sprockers" required autocomplete="off"><p class="mute" id="jteams" style="margin:8px 0 0" hidden></p></div>
    <div class="jstep"><h3>Colour</h3><div class="baubs" role="radiogroup" aria-label="Team colour">${TEAMCOL.map((c,i)=>`<label><input type="radio" name="tc" value="${i}" ${i?"":"checked"}><img src="ui/bauble-${i}.webp" alt="" width="200" height="230"><span>${COLN[i]}</span></label>`).join("")}</div><p class="mute" id="jcols" style="margin:8px 0 0" hidden></p></div>
    <div class="jstep"><h3>Your LINKEE voice <small>tap one to hear it</small></h3>${voiceGrid("join")}</div>
    <div class="jstep"><h3>Team photo <small>optional, for anyone who isn't above</small></h3>${picBtn("join")}</div>
    <div class="jgo"><button class="btn">Join the game</button></div></form>`,
  team:()=>`<div class="tm"><div class="thead"><span id="tfaces"></span><div class="nm">${esc(me?.name)}</div><button class="linkb" data-act="change">Change</button></div>
    <nav class="tabs">${TABS.map(([k,l])=>`<button data-act="tab" data-v="${k}" data-tab="${k}">${l}${k==="cards"?`<span class="badge" id="wbadge" hidden></span>`:""}</button>`).join("")}</nav>
    <div class="news" id="news"></div>
    <div id="tplay">${cardShell()}<div id="nextup" hidden><div class="ndeck" aria-hidden="true"><span></span><span></span><span></span></div><p>Shuffling the deck${dots}</p></div><div class="status" id="status"></div><div id="finbox"></div></div>
    <div id="tcards" hidden><section class="panel big1"><h3>Your sign</h3><div id="mine"></div></section>
      <section class="panel"><h3>Cards you've won <small id="wcount"></small></h3><div id="wonlist"></div></section>
      <section class="panel trade"><h3>Spare letters</h3><div id="trade"></div></section>
      <section class="panel" id="tpplw" hidden><h3>Who's playing? <small>tap to change</small></h3>${pplGrid("tppl")}</section>
      <section class="panel"><h3>Your LINKEE voice <small>tap one to hear it</small></h3>${voiceGrid("cards")}</section>
      <section class="panel"><h3>Team photo <small>shows on the TV if nobody's picked above</small></h3>${picBtn("cards")}</section>
      <p style="text-align:center"><button class="linkb" data-act="leave" data-arm="Tap again to leave">Leave this team</button></p></div>
    <div id="tboard" hidden><section class="panel"><h3>Leaderboard</h3><div id="board"></div></section></div></div>
    <div class="dock" id="dock"><div class="dockin">${sideHTML(TREATS.slice(0,3))}<div class="bzw" id="bzw"><div class="cap" id="bcap" aria-live="polite"></div><div class="pic" aria-hidden="true"><img class="u" src="ui/buzz-${me?.col|0}-up.webp" alt=""><img class="o" src="ui/buzz-${me?.col|0}-on.webp" alt=""><img class="d" src="ui/buzz-${me?.col|0}-down.webp" alt=""></div><button id="buzz" data-act="buzz" aria-label="LINKEE!">LINKEE!</button></div>${sideHTML(TREATS.slice(3))}</div></div>`,
  board3:()=>`<div id="tv3" class="tv"><canvas id="gl"></canvas>${cardShell()}<div class="tick" id="tick"><div class="logo" aria-hidden="true">${SLOTS.map(s=>`<span style="--c:${COL[s]}">${s[0]}</span>`).join("")}</div><div class="news" id="news"></div><div id="sndbar"></div></div>
    <div id="mar" class="zz" aria-hidden="true"><i>z</i><i>z</i><i>z</i></div><div class="qrs off" id="qrs"><b>Join in</b>${qrSVG()}</div><div class="tvm"><button data-act="tvfull">Full screen</button><button data-act="tvq" id="tvq">Picture: auto</button><button data-act="tvflat">Simple scoreboard</button><button data-act="change">Change screen</button></div><div class="tv3l" id="tv3l">Lighting the fire…</div></div>`,
  host:()=>`<div class="qm"><div class="news" id="news"></div><div class="qbar" id="qbar"></div>
    <div class="qcols"><div><div class="cue" id="cue"></div><div id="finbox"></div></div>
      <div><section class="panel qteams"><h3>Teams <button class="linkb" data-act="adj" id="adjb">Fix letters</button></h3><div id="board"></div></section>
        <section class="panel" style="margin-top:14px"><div id="hcard"></div><div id="hvtv" class="mute" style="margin-top:12px"></div><div id="hhvtv" class="mute" style="margin-top:10px"></div><div class="tools"><button class="btn ghost small" data-act="start" data-arm="Tap again: wipes scores">New game</button><button class="btn ghost small" data-act="herep" id="herep">Sound here: off</button></div></section></div></div>
    <div class="qmore">
    <details class="panel" id="mkp"><summary>Make a card <small>a new link, any time</small></summary>
      <form id="mkf" class="cform" autocomplete="off">
        <label>The link (the final answer)<input id="mklink" maxlength="60" placeholder="e.g. Boxing Day" required></label>
        <div><label style="margin-bottom:6px">How hard?</label><div class="opts" id="mklv">${LV.map((l,i)=>`<button type="button" class="chip" data-act="mklv" data-v="${i+1}">${i+1} · ${l}</button>`).join("")}</div></div>
        <div class="btns"><button class="btn" id="mkgo">Write the card</button></div>
      </form><p class="mute" id="mkmsg" aria-live="polite" style="margin:10px 0 0"></p><div id="mkout" class="mkout"></div></details>
    <details class="panel"><summary>Cards <small id="ccount"></small></summary><div id="cdeck"></div><div id="clist"></div></details>
    <details class="panel" id="facep"><summary>Faces <small id="facec"></small></summary><p class="mute" style="margin:0 0 12px">These are the people teams can pick from. Each one gets a snow globe on the TV. Only phones with the family code can see them.</p><div class="facel" id="facel"></div>
      <div class="btns"><label class="btn small" for="facef" style="display:grid;place-items:center">Add the faces file</label><label class="btn small ghost" for="facep1" style="display:grid;place-items:center">Add someone from a photo</label></div><input type="file" id="facef" class="vh" accept=".json,application/json" tabindex="-1"><input type="file" id="facep1" class="vh" accept="image/*" tabindex="-1"><p class="mute" id="facem" aria-live="polite" style="margin:10px 0 0"></p></details>
    <details class="panel"><summary>Remove a team <small id="tcount"></small></summary><div id="hteams"></div></details>
    <details class="panel" id="codep"><summary>Family code <small id="codecur"></small></summary>
      <p class="mute" style="margin:0 0 10px">Send the family this page's link and the code. Each phone types the code once.</p>
      <p style="margin:0 0 12px;overflow-wrap:anywhere"><b id="gameurl"></b></p>
      <form id="codef" class="cform" autocomplete="off"><label>Change the code<input id="codein" maxlength="20" placeholder="e.g. SPROCKER" autocapitalize="characters" spellcheck="false" style="text-transform:uppercase"></label>
        <div class="btns"><button class="btn small">Save code</button></div></form>
      <p class="mute" style="margin:14px 0 0">Phones already in stay in when you change the code. <button class="linkb" data-act="kickall" data-arm="Tap again: every phone needs the code again">Make every phone enter the code again</button></p>
      <p class="mute" id="codemsg" aria-live="polite" style="margin:8px 0 0"></p></details>
    <details class="panel" id="impp"><summary>Import cards <small>paste a card list</small></summary>
      <p class="mute" style="margin:0 0 10px">Paste a card list Claude gave you, then tap Add. A card with the same id as one in the box replaces it.</p>
      <textarea id="imptxt" rows="5" spellcheck="false" placeholder='[{"id":"c13","link":"…","clue":"…","q":["…","…","…","…"],"a":["…","…","…","…"],"level":2}]' style="width:100%;font:13px ui-monospace,Menlo,monospace"></textarea>
      <div class="btns" style="margin-top:10px">${B("impgo","Add these cards",{cls:"small"})}</div><p class="mute" id="impmsg" aria-live="polite" style="margin:8px 0 0"></p></details></div></div>
    <div class="qdock"><div><div id="hmus" class="hmus" hidden></div><p class="qhint" id="hstat"></p><div id="hbtns" class="qgo"></div><div id="judge"></div></div></div>`
});
const QRM=/*QR*/[];
function qrSVG(){let d="";QRM.forEach((r,y)=>[...r].forEach((c,x)=>{if(c==="1")d+=`M${x+3} ${y+3}h1v1h-1z`}));const n=QRM.length+6;return`<svg viewBox="0 0 ${n} ${n}" shape-rendering="crispEdges" role="img" aria-label="QR code to join"><rect width="${n}" height="${n}" fill="#fffdf4"/><path d="${d}" fill="#0c1b22"/></svg>`}

/* ---------- people: the family's faces, kept in the game's private database (voices/a_<id>, listed in voices/a_index) ---------- */
const PPL={},PPLQ={};let pplIds=[],jsel=new Set();
const okPic=p=>typeof p==="string"&&p.length<420000&&/^data:image\/(webp|jpeg|png);base64,[A-Za-z0-9+/=]+$/.test(p),okId=i=>/^[a-z0-9_-]{1,24}$/.test(String(i));
function loadPeople(){if(!db)return;listen(db.doc("voices/a_index"),s=>{const ids=(s.exists&&Array.isArray(s.data()?.ids)?s.data().ids:[]).map(String).filter(okId).slice(0,40);pplIds=ids;ids.forEach(getPerson);draw()})}
function getPerson(id,again){if(PPLQ[id]&&!again)return;PPLQ[id]=1;db.doc("voices/a_"+id).get().then(s=>{const d=s.exists?s.data():null;if(d&&okPic(d.pic)){PPL[id]={name:clip(d.name),pic:d.pic,dep:typeof d.dep==="string"&&/^[A-Za-z0-9+/=]+$/.test(d.dep)?d.dep:"",g:(d.g|0)||48};draw()}}).catch(()=>{delete PPLQ[id]})}
const plOf=id=>{const a=teams[id]?.pl;return Array.isArray(a)?a.map(String).filter(x=>PPL[x]).slice(0,4):[]};
const faceOf=(p,c)=>`<span class="fc${p.dep?"":" sq"}" style="--c:${c}"><img src="${p.pic}" alt=""></span>`;
function faces(id,col){const t=teamOf(id),c=col||tcol(t),p=plOf(id);if(p.length)return`<span class="fcs">${p.map(x=>faceOf(PPL[x],c)).join("")}</span>`;
  return`<span class="fcs"><span class="fc sq" style="--c:${c}">${PICS[id]?`<img src="${PICS[id]}" alt="">`:`<b>${esc((String(t?.name||me?.name||"?").trim()[0]||"?").toUpperCase())}</b>`}</span></span>`}
function pplHTML(sel){const mine=me?.id||pendingId,busy={};for(const[id,t]of Object.entries(teams))if(id!==mine&&Array.isArray(t?.pl))t.pl.forEach(p=>{busy[p]=clip(t.name)});
  return pplIds.filter(i=>PPL[i]).map(i=>`<button type="button" class="${sel.has(i)?"on":""}${busy[i]&&!sel.has(i)?" busy":""}" data-act="ppl" data-v="${esc(i)}" aria-pressed="${sel.has(i)}" ${busy[i]?`title="Playing for ${esc(busy[i])}"`:""}>${faceOf(PPL[i],"#2a5a70")}<span>${esc(PPL[i].name)}</span></button>`).join("")+`<button type="button" class="add" data-act="ppladd"><span class="fc"><b>+</b></span><span>Someone else</span></button>`}
function updPeople(){for(const[g,w]of[["#jppl","#jpplw"],["#tppl","#tpplw"]]){const el=$(g);if(!el)continue;const sel=g==="#jppl"?jsel:new Set(plOf(me?.id)),h=pplHTML(sel);$(w).hidden=false;if(el.dataset.h!==h){el.innerHTML=h;el.dataset.h=h}}}
async function savePeople(list){let n=0;for(const p of list){if(!okId(p.id)||!okPic(p.pic))continue;await db.doc("voices/a_"+p.id).set({name:clip(p.name),pic:p.pic,dep:p.dep||"",g:p.g|0,at:Date.now()});PPL[p.id]={name:clip(p.name),pic:p.pic,dep:p.dep||"",g:p.g|0||48};PPLQ[p.id]=1;if(!pplIds.includes(p.id))pplIds.push(p.id);n++}
  if(n)await db.doc("voices/a_index").set({ids:pplIds,at:Date.now()});draw();return n}
/* a square photo of one person, shrunk on this phone before it's sent */
async function squarePic(f,size,max){const bm=await createImageBitmap(f),s=Math.min(bm.width,bm.height),c=document.createElement("canvas");let z=size,q=.8,u="";do{c.width=c.height=z;c.getContext("2d").drawImage(bm,(bm.width-s)/2,(bm.height-s)*.35,s,s,0,0,z,z);u=c.toDataURL("image/jpeg",q);if(q>.55)q-=.1;else z=Math.round(z*.85)}while(u.length>max&&z>120);return u}
async function addPerson(f,forTeam){if(!f)return;const say=t=>{const m=$("#facem");if(m)m.textContent=t;else vnote(t)};try{const name=(await askText("Who's this?","Their name"))||"";if(!name.trim())return;say("Getting the photo ready…");const id="x"+Date.now().toString(36);await savePeople([{id,name:name.trim(),pic:await squarePic(f,420,130000),dep:"",g:0}]);if(forTeam)pickPerson(id);say(name.trim()+" is in.")}catch(e){say("Couldn't use that photo. Try another one.")}}
/* a small question box, since pages can't always use the browser's own */
function askText(title,ph){return new Promise(res=>{const d=document.createElement("div");d.className="fxo crx tap";d.style.zIndex=70;d.innerHTML=`<form class="panel" style="width:min(92vw,420px);text-align:left"><h2>${esc(title)}</h2><input maxlength="24" placeholder="${esc(ph)}" style="margin:14px 0"><div class="btns"><button class="btn">Add</button><button type="button" class="btn ghost">Cancel</button></div></form>`;document.body.appendChild(d);const i=d.querySelector("input"),end=v=>{d.remove();res(v)};d.querySelector("form").onsubmit=e=>{e.preventDefault();e.stopPropagation();end(i.value)};d.querySelector(".ghost").onclick=()=>end("");setTimeout(()=>i.focus(),60)})}
function pickPerson(v){if(built==="join"){jsel.has(v)?jsel.delete(v):jsel.size<4&&jsel.add(v);const n=$("#tname");if(n&&!n.dataset.typed){const a=[...jsel].map(i=>PPL[i]?.name).filter(Boolean);n.value=a.length?(a.length>1?a.slice(0,-1).join(", ")+" & "+a.slice(-1):a[0]).slice(0,24):""}draw();return}
  if(!me)return;const s=new Set(plOf(me.id));s.has(v)?s.delete(v):s.size<4&&s.add(v);const pl=[...s];me.pl=pl;LS.set("lk_team",me);if(teams[me.id])teams[me.id].pl=pl;db.doc("teams/"+me.id).update({pl}).catch(()=>{});draw()}
