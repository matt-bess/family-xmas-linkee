"""Make the 3D edition's index.html from the live game's own page. Every change is an exact, checked replacement."""
import re,json,sys
import os
H=os.path.dirname(os.path.abspath(__file__)); D=H+'/'; REPO=os.path.abspath(H+'/../../..')
if os.path.exists(REPO+'/3d'): SRC,OUT=REPO+'/index.html',REPO+'/3d/index.html'                 # in the repo: tools/3d/src
else: SRC,OUT='/home/claude/family-xmas-linkee/index.html','/home/claude/v3/index.html'      # in the workshop
if os.environ.get('LKOUT'): OUT=os.environ['LKOUT']+'/index.html'                                # a trial copy somewhere else (tests/try.sh)
BUILD=sys.argv[1] if len(sys.argv)>1 and sys.argv[1] else '20261223-1'
s=open(SRC,encoding='utf-8').read(); rd=lambda f:open(D+f,encoding='utf-8').read(); n=0
def r(a,b,cnt=1):
    global s,n
    c=s.count(a); assert c==cnt,(c,a[:140]); s=s.replace(a,b); n+=1
def cut(a,b,new,keep_b=True):
    global s,n
    i=s.index(a); assert s.count(a)==1,('dup',a[:80]); j=s.index(b,i); s=s[:i]+new+s[j if keep_b else j+len(b):]; n+=1
# ---- head
r('<link rel="preconnect" href="https://fonts.googleapis.com">\n<link href="https://fonts.googleapis.com/css2?family=Gochi+Hand&family=Oswald:wght@500;600;700&display=swap" rel="stylesheet">\n','')
r('<meta name="theme-color" content="#0c1b22">','<meta name="theme-color" content="#07151c">\n<meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">')
r('</style>\n</head><body>','</style>\n<style>\n'+rd('theme.css').replace("body:not([data-role=flat])","body").replace('body[data-role=board]{overflow:hidden;background:#000}','body.tv3d{overflow:hidden;background:#000}')+rd('theme2.css')+rd('cast.css')+rd('mates.css')+rd('quick.css')+rd('steal.css')+rd('side.css')+rd('reveal.css')+rd('hub.css')+'</style>\n</head><body>')
snow=re.search(r'<div class="snow">(.*?)</div>',s).group(0)
# scanned off the TV: the family code comes along after the #, so nobody has to type it. It's taken straight off the address, and nothing of the game shows
# (kept for the tab until the reveal's over, in case the page has to fetch a newer copy of itself). A TV stays plain until it knows whether the reveal's on
EARLY='''<script>window.INCODE="";(function(){var m=/^#in=([A-Za-z0-9]{1,20})$/.exec(location.hash),c=m?m[1].toUpperCase():"",d=document.createElement("div");try{if(m){history.replaceState(null,"",location.pathname+location.search);sessionStorage.setItem("lk_in",c);sessionStorage.setItem("lk_intro","1")}else c=sessionStorage.getItem("lk_in")||""}catch(e){}window.INCODE=c;if(c){document.title="Hello";d.id="rvp0";d.innerHTML="<h1>One moment…</h1>";document.body.appendChild(d);return}
try{if(/"board"/.test(localStorage.getItem("lk_role")||"")&&!/^demo/.test(window.name)){d.id="rvt0";document.body.appendChild(d);setTimeout(function(){d.remove()},9000)}}catch(e){}})();</script>\n'''
r('<div id="intro" aria-hidden="true">','<div id="sky" aria-hidden="true">'+snow+'</div>\n'+EARLY+'<div id="intro" aria-hidden="true">')
r('try{skip=sessionStorage.getItem("lk_intro")==="1"||matchMedia','try{skip=/[?&]demo/.test(location.search)||/^demo/.test(window.name)||/"board"/.test(localStorage.getItem("lk_role")||"")||sessionStorage.getItem("lk_intro")==="1"||matchMedia')
# ---- demo: a stand-in database when the page is opened inside demo.html
r('<script src="https://www.gstatic.com/firebasejs/10.12.2/firebase-app-compat.js"></script>\n<script src="https://www.gstatic.com/firebasejs/10.12.2/firebase-auth-compat.js"></script>\n<script src="https://www.gstatic.com/firebasejs/10.12.2/firebase-firestore-compat.js"></script>',
  '<script>window.DEMO=/^demo:/.test(window.name)&&parent!==window</script>\n'+"".join('<script src="https://www.gstatic.com/firebasejs/10.12.2/firebase-%s-compat.js"></script>\n'%m for m in ("app","auth","firestore"))+'<script>if(DEMO)document.write(\'<script src="demo-db.js"><\\/script>\')</script>')
r('const BUILD="20261220-2";','const BUILD="'+BUILD+'";\n/* ENGINE is the live game\'s build this was made from. Saves keep that number, so screens on the original link are left alone\n   and either version can run the same game. NS keeps the demo\'s screens apart in one browser. */\nconst ENGINE="20261220-2",BASE="../",NS=window.DEMO?window.name+":":"",VBASE=window.DEMO&&parent.__voices||"voices/";')
r('(async()=>{try{\n  const t=await fetch(location.pathname+"?check="','(async()=>{if(window.DEMO)return;try{\n  const t=await fetch(location.pathname+"?check="')
r('sessionStorage.getItem("lk_upd")','sessionStorage.getItem("lk_upd3")',2); r('sessionStorage.setItem("lk_upd",','sessionStorage.setItem("lk_upd3",',2)
r('if(G?.build)followBuild(G.build);','if(G?.b3)followBuild(G.b3);'); r('G.v=(G.v|0)+1;G.build=BUILD;','G.v=(G.v|0)+1;G.build=ENGINE;G.b3=BUILD;')
r('const LS={get(k,d){try{const v=localStorage.getItem(k);','const LS={get(k,d){try{const v=localStorage.getItem(NS+k);'); r('set(k,v){try{localStorage.setItem(k,JSON.stringify(v))}','set(k,v){try{localStorage.setItem(NS+k,JSON.stringify(v))}')
r('new Audio("voices/"+id+','new Audio(VBASE+id+'); r('fetch("voices/"+id+','fetch(VBASE+id+');
# this edition has its own, fuller shouts (3d/voices), and four more of them
VO=[("classic","Classic","Three friends and a chime"),("santa","Santa","A big ho ho ho"),("valleys","Valleys lad","There's lovely, mun"),("nan","Valleys nan","Tidy, that is"),("elf","Overexcited elves","Very squeaky"),("robot","Robot","Beep boop"),("butler","Posh butler","Terribly proper"),("pirate","Pirate","And his parrot"),("opera","Opera singer","Breaks a glass"),("commentator","Commentator","The crowd goes wild"),("crowd","The whole pub","Everyone at once"),("choir","Carol singers","In four-part harmony"),("dame","Panto dame","Ooh, boys and girls"),("marley","Marley","Woof")]
m=re.search(r'const VOICES=\[\n.*?\n\];',s,re.S); old={x:y for x,y in re.findall(r'\{id:"(\w+)".*?(,line:.*?)\}',m.group(0))}
s=s.replace(m.group(0),'const VOICES=[\n'+",\n".join('  {id:"%s",name:"%s",tag:"%s"%s}'%(a,b,c,old.get(a,',line:"Linkee!",pitch:1,rate:1,fx:"chime"')) for a,b,c in VO)+'\n];'); n+=1
r('const VOICEV="3";','const VOICEV="4";')
r('<span>Take or choose a photo</span>','<span class="pict"><b class="p1">Add a photo</b><b class="p2">Change the photo</b><small>Take one now or pick one. It hangs in a gold frame on the TV.</small></span>')
r('fetch("pics/"+id+".bin")','fetch(BASE+"pics/"+id+".bin")')
# ---- colours: the accent light follows the team
r('function setTint(hex){try{const r=document.documentElement.style;if(hex)r.setProperty("--bg",tint(hex));else r.removeProperty("--bg")}catch(e){}}','function setTint(hex){setAccent(hex)}')
# ---- views
cut('const VIEWS={','function draw(){','const VIEWS={\n  board:'+re.search(r'\n  board:(\(\)=>`<div class="game tv">.*?`),\n  host:',s,re.S).group(1)+'\n};\n'+rd('views.js').replace('/*QR*/[]',json.dumps(json.load(open(D+'qr.json')),separators=(',',':')))+'\n')
# the flat scoreboard keeps its own QR, but it should open this version
r('if(built!==key){built=key;padRound=null;tfRound=null;lastBackKey=lastFrontKey=lastCl="";cardRound=null;app.innerHTML=VIEWS[key]()}',
  'if(key==="board"&&!FLAT&&!okShape())FLAT=true;const vk=key==="board"&&!FLAT?"board3":key;\n  if(built!==vk){if(SHOW&&vk!=="board3"){try{SHOW.dispose()}catch(e){}SHOW=null;showSt=""}built=vk;padRound=null;tfRound=null;lastBackKey=lastFrontKey=lastCl="";cardRound=null;fitKey="";document.body.classList.toggle("tv3d",vk==="board3");document.body.classList.toggle("flatb",vk==="board");document.body.classList.remove("typing","judging","qspop");$("#you")?.remove();app.innerHTML=VIEWS[vk]();window.scrollTo(0,0);if(vk==="board3")startShow()}')
r('$("#who").innerHTML=role&&key!=="gate"?','$("#who").innerHTML=role&&key!=="gate"&&vk!=="board3"?')
r('  if($("#card"))updCard();','  if($("#card"))updCard();document.body.dataset.v=vk;if(vk==="join"||vk==="team")updPeople();if(vk==="join")updJoin();')
r('if(key==="board"){const ab=$("#ansbar")','flatX();if(vk==="board"){const ab=$("#ansbar")')
r('  if(key==="board")fitTV();','  if(vk==="board")fitTV();if(vk==="board3"){fit3();syncShow()}if(vk==="board"||vk==="board3")sgTick();keepAwake();')
r('const fid=key!=="board"&&(G?.phase','const fid=vk!=="board"&&vk!=="board3"&&(G?.phase')
r('if(key==="team")updTeam();','if(key==="team")updTeam();else{const y=$("#you");y&&y.remove();wasMine=false;if(hhk){hhStop();hhk="";$("#hh")?.remove()}}')
r('document.addEventListener("load",e=>{if(role==="board"&&e.target?.tagName==="IMG"&&e.target.closest?.("#cfront"))fitTV(true)},true);','document.addEventListener("load",e=>{if(role==="board"&&e.target?.tagName==="IMG"&&e.target.closest?.("#cfront")){if(built==="board3"){fitKey="";fit3()}else fitTV(true)}},true);')
r('addEventListener("resize",()=>{if(role==="board")fitTV(true)});','addEventListener("resize",()=>{if(built==="board")fitTV(true);else if(built==="board3")setTimeout(()=>{fitKey="";draw()},60)});')
r('()=>{if(role==="board")fitTV(true)})}catch(e){}','()=>{if(built==="board")fitTV(true);else if(built==="board3"){fitKey="";fit3()}})}catch(e){}')
r('  const el=$("#card"),front=$("#cfront");if(role!=="board"||!el||!front)return;','  const el=$("#card"),front=$("#cfront");if(built!=="board"||!el||!front)return;')
# the 3D card does its own dealing and turning, so skip the flat animation there; phones keep the answers up a bit longer
r('if(!calm()){el.classList.remove("deal")','if(!calm()&&built!=="board3"){el.classList.remove("deal")')
r('setTimeout(()=>{if(wonFx.round===key){wonFx.stage=1;draw()}},4200);','setTimeout(()=>{if(wonFx.round===key){wonFx.stage=1;draw()}},role==="team"?6600:role==="board"?G.reveal?.fin?3000:1800:4200);if(role==="board"&&G.reveal?.fin)setTimeout(()=>{if(wonFx.round===key){wonFx.stage=2;draw()}},G.cr?14500:10000);'); r('setTimeout(()=>{if(deadFx.round===key){deadFx.stage=1;draw()}},4200)','setTimeout(()=>{if(deadFx.round===key){deadFx.stage=1;draw()}},role==="board"&&G.reveal?.fin?4200:6000);if(saw&&role==="board"&&G.reveal?.fin)setTimeout(()=>{if(deadFx.round===key){deadFx.stage=2;draw()}},11200)')
# the answers stay on the TV until the next card (Matt, 26 Dec). A family photo has its few seconds first, then the answers come back
r('const backTurn=live&&G.phase==="won"&&wonFx.round===key&&wonFx.stage>=1;','const backTurn=live&&G.phase==="won"&&wonFx.round===key&&wonFx.stage>=1&&(role!=="board"||wonFx.stage===1&&!!G.reveal?.fin);el._fly=role==="board"&&live&&G.phase==="won"&&wonFx.round===key&&wonFx.stage>=1;')
r('deadFx.round===key&&deadFx.stage>=1),turned','deadFx.round===key&&deadFx.stage===1),turned')
r('wonFx={round:key,stage:saw?0:1};','wonFx={round:key,stage:saw?0:role==="board"?2:1};'); r('deadFx={round:key,stage:saw?0:1};','deadFx={round:key,stage:saw?0:role==="board"?2:1};')
r('wonFx.stage=2;fly()}},5800)}','wonFx.stage=2;fly()}},8300)}')
r('const fb=$("#finbox");if(fb){','ptSub();const fb=$("#finbox");if(fb){'); r(':"";if(fb.dataset.h!==fh)',':ptHTML();if(fb.dataset.h!==fh)')
r('win!</h2><div class="dance" aria-hidden="true">','win!</h2><div id="winp"></div><div class="dance" aria-hidden="true">'); r('${role==="host"?B("start","Play again"):""}${B("closewin","Close",{cls:"ghost"})}</div>','${role==="host"?B("party","Winners\' party"):""}${B("closewin","Close",{cls:"ghost"})}</div>${role==="host"?oopsB():""}')
# ---- rows on phones and the question master's screen use the light-up letters
r('''  return`<div class="trow${fz?" frozen":""}${(POP["f"+key]||0)>now?" fnew":""}" data-id="${esc(id)}">${opt.bare?"":`<div class="tn" style="--c:${tcol(t)}"><i style="background:${tcol(t)}"></i>${t.hat?HATC:""}${avatar(id)}<span class="tnm">${esc(t.name)}</span>${tags}</div>`}<div class="lt">${tiles}<div class="sp${sp.length?"":" none"}">${sp.map(s=>`<span class="mini" style="--c:${COL[s]}">${s[0]}</span>`).join("")}<small>${sp.length} spare${sp.length===1?"":"s"}</small></div></div></div>`;''',
'''  return`<div class="trow${fz?" frozen":""}${(POP["f"+key]||0)>now?" fnew":""}${!opt.bare&&G&&id===G.buzzer&&live()?" ans":""}" data-id="${esc(id)}" style="--rcr:${rcr(t)}">${opt.bare?"":`<div class="tn">${faces(id)}${t.hat?HATC:""}<span class="tnm">${esc(t.name)}</span>${tags}</div>`}<div class="lt">${opt.adjust?tiles:`<div style="flex:1 1 220px;max-width:${opt.bare?"none":"330px"}">${signHTML(c,{pop,need:miss&&live()&&G.letter===miss?miss:null})}<div class="shelf"></div></div>`}<div class="sp${sp.length?"":" none"}">${sp.map(s=>`<span class="mini" style="--c:${COL[s]}">${s[0]}</span>`).join("")}<small>${sp.length} spare${sp.length===1?"":"s"}</small></div></div></div>`;''')
# ---- a phone that can run the game has the cards ready before it's asked to, so going from a team back to question master is instant
r('  listen(db.collection("cards"),s=>{cards={};s.docs.forEach(d=>cards[d.id]=d.data());if(!s.metadata.fromCache)cardsReady=true;onData()},"cards");\n}','  cardSubs();\n}\nlet cardSubbed=false;\nfunction cardSubs(){if(cardSubbed)return;cardSubbed=true;listen(db.collection("cards"),s=>{cards={};s.docs.forEach(d=>cards[d.id]=d.data());if(!s.metadata.fromCache)cardsReady=true;onData()},"cards")}')
r('  if(role==="host")hostSubs();\n  if(role==="board")subBuzzes();','  if(role==="host")hostSubs();else if(canHost&&role!=="board")setTimeout(cardSubs,1800);\n  if(role==="board")subBuzzes();')
r('<meta name="mobile-web-app-capable"','<link rel="apple-touch-icon" href="ui/icon.png"><link rel="icon" type="image/png" href="ui/icon.png"><meta name="mobile-web-app-capable"')
# ---- throws: a phone and a laptop don't always agree what time it is, so any new throw counts as new
r('if(!r||!(+r.at>(rxSeen[id]||0)))continue;rxSeen[id]=+r.at;if(Math.abs(Date.now()-r.at)<30000)try{runRx(id,r)}catch(err){}}','if(!r||!+r.at||+r.at===(rxSeen[id]||0))continue;rxSeen[id]=+r.at;if(Math.abs(Date.now()-r.at)<900000)try{runRx(id,r)}catch(err){}}')
# ---- a family photo is fetched while its card's being played, so it's there the moment it's wanted
r('phase:"back",qs:[],media:[],kind:kindOf(cards[id]),','phase:"back",qs:[],media:[],pre:[cards[id]?.fin,...(cards[id]?.p||[]).map(x=>x?.pic)].filter(Boolean),kind:kindOf(cards[id]),')
r('  if(key==="wait")return;\n','  if(key==="wait")return;if(G?.pre&&G.pk)for(const id of G.pre)getPic(id);\n')
# ---- the clue: big, with fairy lights round it, after a drum roll (Matt, 24 Dec)
r('const clueH=G.clue?`<div class="clue ${anim&&!clueSeen?"newc":""}"><b>Clue:</b> ${esc(G.clue)}</div>`:"";','const clueH=G.clue?rv||role!=="board"?`<div class="clue"><b>Clue:</b> ${esc(G.clue)}</div>`:`<div class="clue bigc${anim&&!clueSeen?" newc":""}"><b>The clue</b><span class="ct">${esc(G.clue)}</span></div>`:"";')
r('    ${G.clue?`<div class="clue ${anim&&!clueSeen?"newc":""}"><b>Clue:</b> ${esc(G.clue)}</div>`:""}\n','    ${clueH}\n')
r('lastFrontKey=fk}}shownSeen=G.shown|0;clueSeen=!!G.clue}','lastFrontKey=fk}}if(built==="board3"&&G.clue&&!clueSeen&&G.phase==="q"&&!G.reveal)tvSfx("clue");shownSeen=G.shown|0;clueSeen=!!G.clue}')
r('!G.reveal)tvSfx("clue");','!G.reveal){tvSfx("clue");qBig("clue",250)}')
# ---- wording that works for a team and for somebody on their own, and a win that can be taken back
r('news(t.name+" spelled LINKEE and win the game!")','news(t.name+" spelled LINKEE and won the game!")')
r('" got it"+(had?" and bank a spare "+lname(G.letter).replace("the ",""):" and win "+lname(G.letter))+"!"','" got it"+(had?" and banked a spare "+lname(G.letter).replace("the ",""):" and won "+lname(G.letter))+"!"')
r('" got it wrong and are frozen out."+','" got it wrong. Frozen out!"+')
r('need.map(id=>teamOf(id)?.name).join(" and ")+" need "+lname(e.l)+"!"','need.map(id=>teamOf(id)?.name).join(" and ")+" "+(need.length===1?vb(need[0],"need"):"need")+" "+lname(e.l)+"!"')
r('"If "+(bz?.name||"they")+" get it wrong, you\'re','"If "+(bz?.name||"they")+" "+vb(G.buzzer,"get")+" it wrong, you\'re') if '"If "+(bz?.name||"they")+" get it wrong, you\'re' in s else r('in line. If "+(bz?.name||"they")+" get it wrong','in line. If "+(bz?.name||"they")+" "+vb(G.buzzer,"get")+" it wrong')
r('case"over":return(G.teams[G.winner]?.name||"A team")+" win!";','case"over":return(G.teams[G.winner]?.name||"A team")+" "+vb(G.winner,"win")+"!";')
r('<h2>${esc(t.name)} win!</h2>','<h2>${esc(t.name)} ${vb(G.winner,"win")}!</h2>')
r('if(d>0)checkWin(id);save()},','if(d>0)checkWin(id);else if(unwin())news("Carry on! Nobody\'s won yet.");save()},')
r('  if(G&&G.phase!=="over")sawLive=true;\n  const here=','  if(G&&G.phase!=="over"){sawLive=true;winSeen=null}\n  const here=')
# ---- the old team and question master updaters are replaced
cut('/* team */\nfunction updTeam(){','function tradeHTML(){',rd('logic.js')+'\n'+rd('duel.js')+'\n'+rd('quick.js')+'\n'+rd('steal.js')+'\n'+rd('host.js')+'\n'+rd('party.js')+'\n'+rd('flat.js')+'\n'+rd('mates.js')+'\n'+rd('cast.js')+'\n'+rd('pad.js')+'\n'+rd('rec.js')+'\n'+rd('deck.js')+'\n'+rd('side.js')+'\n'+rd('lines.js')+'\n'+rd('reveal.js')+'\n'+rd('hub.js')+'\n')
cut('/* host */\nfunction updHost(){','function listQ(k,i){','')
# ---- moments: the 3D TV plays its own
r('  const go=()=>{if(!G||G.deal!==deal||!live()||(G.out||[]).includes(id)||(G.buzzer&&G.buzzer!==id))return;\n    overlay("tko"','  const go=()=>{if(!G||G.deal!==deal||!live()||(G.out||[]).includes(id)||(G.buzzer&&G.buzzer!==id))return;\n    if(built==="board3"){SHOW?.fire("buzz",{id,w:bzIdx(id)});marley("wake");tension(true);if(voiceHere())teamVoice(id);else fx("chime");return}\n    overlay("tko"')
r('function runEv(e){','function runEv(e){if(built==="board3"&&tvEv(e))return;')
r('function runRx(id,r){','function runRx(id,r){if(built==="board3"){tvRx(id,r);return}')
r('if(mine)confetti(120,.5,.42,[tcol(t),...LCOL]);','if(mine){confetti(150,.5,.42,[tcol(t),...LCOL]);wonShow(e)}')
r('case"wrong":\n','case"wrong":if(mine)buzzHap([200,60,300]);\n')
r('const w=$("#win"),t=G?.phase==="over"&&G.teams[G.winner],k=t?G.winner+":"+G.round:"";','const w=$("#win"),t=G?.phase==="over"&&G.teams[G.winner],k=t?G.winner+":"+G.round:"";if(built==="board3"){if(G&&G.phase!=="over")sawLive=true;tvWin(t,k);w.hidden=true;return}')
# ---- team photos big enough for a snow globe
r('c=document.createElement("canvas");c.width=c.height=220;\n    c.getContext("2d").drawImage(bm,(bm.width-s)/2,(bm.height-s)/2,s,s,0,0,220,220);const url=c.toDataURL("image/jpeg",.72),id=getTid(),at=Date.now();','url=await squarePic(f,560,140000),id=getTid(),at=Date.now();')
r('try{const bm=await createImageBitmap(f),s=Math.min(bm.width,bm.height),url=','try{const url=')
# ---- joining with faces
r('picAt:pendingPicAt}:{})})}','picAt:pendingPicAt}:{}),...(jsel.size?{pl:[...jsel]}:{})})}'); r('me={id,name,col,voice};LS.set("lk_team",me);ownTried=false;','me={id,name,col,voice,...(jsel.size?{pl:[...jsel]}:{})};teams[id]=teams[id]||{name,col,voice,vat:now,cat:now,at:now,...(jsel.size?{pl:[...jsel]}:{})};LS.set("lk_team",me);ownTried=false;')
r('.set({name:me.name,col:me.col|0,voice,vat:now,at:now})','.set({name:me.name,col:me.col|0,voice,vat:now,cat:now,at:now,...(Array.isArray(me.pl)?{pl:me.pl}:{})})')
r('gRef=db.doc("game/state");loadOwn();','gRef=db.doc("game/state");loadOwn();loadPeople();sgSub();qvSub();rvSub();hbSub();')
r('    if(member)start();else{gate=true;draw()}','    if(member)start();else if(window.INCODE&&!INCODE.used){INCODE.used=1;enterCode(window.INCODE).then(()=>{if(!started){try{sessionStorage.removeItem("lk_in")}catch(e){}$("#rvp0")?.remove();gate=true;draw()}})}else{gate=true;draw()}')
r('  updWin();\n  updPicBtns();\n  fxTick();\n}','  updWin();\n  updPicBtns();\n  fxTick();\n  rvTick();\n  hbTick();\n}')
r('role==="team"?(me?"team":"join"):(role||"pick")','role==="team"?(me?hbEd()?"join":"team":hbWait()?"hubw":"join"):(role||"pick")')
r('    case"buzz":if(!G||!me)return;','''    case"ppl":pickPerson(v);return;
    case"ppladd":{const f=b.closest(".jstep,section")?.querySelector(".pplfile");f&&f.click();return}
    case"pprm":pplIds=pplIds.filter(x=>x!==v);db.doc("voices/a_index").set({ids:pplIds,at:Date.now()}).catch(()=>{});db.doc("voices/a_"+v).delete().catch(()=>{});break;
    case"tvfull":try{document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen()}catch(e){}return;
    case"tvq":{const i=(Q3.indexOf(LS.get("lk_qs","auto"))+1)%Q3.length,x=Q3[i];LS.set("lk_qs",x);LS.set("lk_q",x==="auto"?null:{i:x,auto:false});SHOW?.quality(x);b.textContent="Picture: "+Q3N[i];return}
    case"tvflat":goFlat(false);LS.set("lk_flat",true);return;
    case"tv3d":LS.set("lk_flat",false);location.reload();return;
    case"buzz":if(!G||!me)return;''')
r('  if(e.target.classList?.contains("picfile")){','  if(e.target.classList?.contains("pplfile")){const f=e.target.files?.[0];e.target.value="";addPerson(f,true);return}\n  if(e.target.id==="facep1"){const f=e.target.files?.[0];e.target.value="";addPerson(f,false);return}\n  if(e.target.id==="facef"){const f=e.target.files?.[0];e.target.value="";(async()=>{const m=$("#facem");try{const j=JSON.parse(await f.text()),l=Object.entries(j).map(([id,p])=>({id,...p}));m.textContent="Adding…";const k=await savePeople(l);m.textContent=k?"Added "+k+(k===1?" person.":" people."):"There were no faces in that file."}catch(e){m.textContent="Couldn\'t read that file."}})();return}\n  if(e.target.classList?.contains("picfile")){')
r('app.addEventListener("input",e=>{','app.addEventListener("input",e=>{if(e.target.id==="tname"){e.target.dataset.typed=e.target.value?"1":"";if(!e.target.value)delete e.target.dataset.typed;updJoin()}')
r('case"role":role=v;LS.set("lk_role",role);','case"role":role=v;LS.set("lk_role",role);if(v==="board"&&LS.get("lk_flat",false)){LS.set("lk_flat",false);location.reload();return}')
r('board:()=>`<div class="game tv"><div class="news" id="news"></div>','board:()=>`<div class="game tv">${okShape()&&!showWhy?`<div class="b3d"><button class="btn small" data-act="tv3d">Back to the 3D room</button></div>`:""}<div class="news" id="news"></div>')
r('  switch(act){\n    case"role":','  if(castClick(act,v))return;\n  switch(act){\n    case"role":')
r('LS.set("lk_team",me);ownTried=false;loadOwn();note("");draw();\n    try{','LS.set("lk_team",me);ownTried=false;loadOwn();note("");draw();joinBye([...jsel],name,TEAMCOL[col]);jstep=0;\n    try{')
r('note("This phone is now playing for "+me.name+".");draw();return}','note("This phone is now playing for "+me.name+".");jstep=0;draw();return}')
r('voice=v;LS.set("lk_voice",voice);shout(v);vnote("");','voice=v;LS.set("lk_voice",voice);shout(v);if(built==="join")castDo("shout");vnote("");')
r('news("New game! Teams, grab your phones.");save()}','news(Object.keys(G.teams).length?"New game! Teams, grab your phones.":"Who\'s here? Pick your character on your phone.");save()}')
r('  if(role==="board")subBuzzes();\n','  if(role==="board")subBuzzes();\n  if(window.DEMO)window.__game={get G(){return G},act:(k,v)=>H[k]&&H[k](v),draw,get SHOW(){return SHOW},x:c=>eval(c)};\n')
# head to head: it can take the place of a deal, no trading during one, and it earns an award
r('  deal(pick){const ids=Object.keys(cards);','  deal(pick){if(G?.duel||G?.steal){hhGive();stGive();G.duel=G.steal=null}else if(!pick&&hhDue()){hhBegin();return}else if(!pick&&stDue()){stBegin();return}const ids=Object.keys(cards);')
r('vtv:G?.vtv,phase:"lobby"','vtv:G?.vtv,...(G?.hh===false?{hh:false}:{}),...(G?.hhn?{hhn:G.hhn}:{}),...(G?.qu?{qu:G.qu}:{}),...(G?.qst?{qst:G.qst}:{}),...(G?.qcn?{qcn:G.qcn}:{}),qm:String(G?.qm||LS.get("lk_qm","")||""),phase:"lobby"')
r('if(G.buzzer||G.phase==="over"){news(t.name+": no trading while someone\'s answering.");return}','if(G.buzzer||G.phase==="over"||hhD()&&!G.duel.given){news(t.name+": no trading while someone\'s "+(G.buzzer?"answering":"competing")+".");return}')
r('${busy?" No trading while someone\'s answering.":""}','${busy?" No trading while someone\'s "+(hhD()&&!G.duel.given?"competing":"answering")+".":""}')
r('busy=!!G.buzzer||G.phase==="over",','busy=!!G.buzzer||G.phase==="over"||!!hhD()&&!G.duel.given,')
r('b=best(s=>s.r||null,(a,c)=>a>c);if(b)A.push(["Card Shark"','b=best(s=>s.hh||null,(a,c)=>a>c);if(b)A.push(["Nerves of Steel",nm(b.ids),"Won "+b.v+" head to head"+(b.v===1?"":"s")]);\n  b=best(s=>s.r||null,(a,c)=>a>c);if(b)A.push(["Card Shark"')
# ---- the booster pack (Matt, 24 Dec): cards marked pack stay out of it until every other card's been played, or he opens it himself
r('let pool=ids.filter(id=>!G.deckUsed.includes(id)),reshuffled=false;\n    if(!pick&&!pool.length){reshuffled=true;G.deckUsed=[];','let pool=ids.filter(id=>!G.deckUsed.includes(id)),reshuffled=false,opened=0;\n    if(!pick&&!G.boost){const m=pool.filter(id=>!cards[id].pack);if(m.length)pool=m;else if(pool.length){G.boost=true;opened=pool.length}}\n    if(!pick&&!pool.length){reshuffled=true;G.deckUsed=[];')
r('pushEv("deal",{l:G.letter,cr:!!G.cr,kd:G.kind||"",','pushEv("deal",{l:G.letter,cr:!!G.cr,kd:G.kind||"",...(opened?{bo:opened}:{}),')
r('news((reshuffled?"Every card\'s been played, so the box is reshuffled. ":"")+"Card "','news((opened?"The booster pack\'s open: "+opened+" brand new cards! ":reshuffled?"Every card\'s been played, so the box is reshuffled. ":"")+"Card "')
r('reshuffle(){if(!G)return;G.deckUsed=G.cardId&&','boost(){const n=Object.entries(cards).filter(([id,k])=>k.pack&&!(G?.deckUsed||[]).includes(id)).length;if(!G||G.boost||!n)return;G.boost=true;news("The booster pack\'s open: "+n+" brand new cards!");pushEv("boost",{n});save()},\n  reshuffle(){if(!G)return;G.boost=false;G.deckUsed=G.cardId&&')
r('...(G?.hh===false?{hh:false}:{}),...(G?.hhn?{hhn:G.hhn}:{})','...(G?.boost?{boost:true}:{}),...(G?.hh===false?{hh:false}:{}),...(G?.hhn?{hhn:G.hhn}:{})')
# in the demo there is no web database to ask
# during a head to head a phone or TV that's gone quiet catches up sooner
r('lim=role==="board"&&live()?6000:15000;','lim=role!=="host"&&hhD()&&!G.duel.given?3500:role==="board"&&live()?6000:15000;')
r('async function rest(path){','async function rest(path){if(window.DEMO)return null;'); r('async function restSet(path,o){','async function restSet(path,o){if(window.DEMO)throw 0;'); r('async function checkBuzzes(){','async function checkBuzzes(){if(window.DEMO)return;')
# ---- join preview and TV moments
r('/* events */\n',r'''/* what each game event looks like in the 3D room. Returns true when it's been dealt with. */
function tvEv(e){if(!SHOW)return true;if(["buzz","right","wrong","dead"].includes(e.k)&&e.dk&&G?.deal&&e.dk!==G.deal)return true;const t=teamOf(e.id),nm=t?.name||"A team";
  switch(e.k){
    case"buzz":{if(earlyBz&&earlyBz.deal===(e.dk||G?.deal)&&earlyBz.id===e.id&&earlyBz.slot===(G?.out||[]).length)break;const go=()=>{SHOW?.fire("buzz",{id:e.id,w:bzIdx(e.id)});marley("wake");tension(true);if(voiceHere())teamVoice(e.id);else fx("chime")},w=frzUntil-Date.now();if(w>0)setTimeout(()=>{if(G&&G.buzzer===e.id&&live())go()},w);else go();break}
    case"right":tension(false);SHOW.fire("right",{id:e.id,cr:e.cr});marley("wag");tvSfx("fanfare");if(e.cr){const k=dk(),j=JOKES[(e.j|0)%JOKES.length];syncShow.jk=k;syncShow.jt=Date.now()+11000;setTimeout(()=>{if(dk()===k)SHOW?.fire("cracker",{id:e.id,name:nm,q:j[0],a:j[1]})},1700)}break;
    case"wrong":tension(false);SHOW.fire("wrong",{id:e.id});frzUntil=Date.now()+2250;setTimeout(()=>fx("wah"),350);break;
    case"dead":{tension(false);const k=dk(),go=()=>{if(dk()===k)SHOW?.fire("dead",{cr:e.cr})},w=frzUntil-Date.now();if(w>0)setTimeout(go,w);else go();break}
    case"deal":{const need=(Array.isArray(e.need)?e.need:[]).filter(id=>teamOf(id)),k=dk(),rk=RND[e.kd];let d=1150;if((G.round|0)===1&&!need.length&&!rk&&!e.cr)qBig("go",900);if(need.length)qBig("need",d+450);if(e.cr||rk)qBig(e.cr?"cracker":e.kd,d+(need.length?3400:0)+1150);if(need.length){setTimeout(()=>{if(dk()===k)SHOW?.fire("need",{ids:need,l:e.l,names:need.map(id=>teamOf(id)?.name).join(" and "),verb:need.length===1?vb(need[0],"need"):"need",lname:lname(e.l)})},d);d+=3400}
      if(e.cr)setTimeout(()=>{if(dk()===k)SHOW?.fire("say",{t:"Cracker card!",sub:rk?rk.n+" · win it for the letter twice":"Win it and get the letter twice",c:"red",sfx:rk?e.kd==="music"?"rmus":"rpic":"pop"})},d);else if(rk)setTimeout(()=>{if(dk()===k)SHOW?.fire("say",{t:rk.n+"!",sub:rk.s,c:e.kd==="music"?"purple":"blue",sfx:e.kd==="music"?"rmus":"rpic"})},d);break}
    case"bin":{const vic=teamOf(e.to),l=lname(e.l).replace("the ","");SHOW.fire("bin",{id:e.id,to:e.to,l:e.l,txt:nm+" binned "+(vic?poss(vic.name):"their")+" "+l});break}
    case"swap":SHOW.fire("swap",{id:e.id});break}return true}
function tvRx(id,r){if(!SHOW)return;const thr=!!r.to&&r.k!=="cheer"&&!!RX[r.k];if(PADK.has(r.k)&&!thr){tvPad(id,r);return}if(r.k==="ch"){SHOW.fire("qsch",{p:r.p|0,n:r.n|0});return}if(thr&&(r.to==="*"||r.to!=="qm"&&r.to!=="tv"&&!hbNm(r.to)))r={...r,to:hbAny(id)};const k=RX[r.k]?r.k:"cheer",from=teamOf(id),to=hbNm(r.to)?{name:hbNm(r.to)}:null,fn=hbNm(id)||"A team";if(k==="cheer"){SHOW.fire("cheer",{id});marley("wag");toast(fn+" "+hbVb(id,"are")+" cheering!",1);return}if(thr&&!to&&(r.to==="qm"||r.to==="tv")){SHOW.fire("lob",{k,to:r.to,from:id});toast(`${fn} threw a ${RX[k].n} at ${r.to==="qm"?G.qm?.name||"the question master":"the telly"}!`,1);return}if(!to)return;SHOW.fire("throw",{k,to:r.to,from:id});if(mar.c==="sleep")setTimeout(()=>marley("wake"),700);toast(`${fn} threw a ${RX[k].n} at ${to.name}!`,1)}
function tvWin(t,k){if(!SHOW||!t||syncShow.fin===k)return;if(!(sawLive||Date.now()-(+G?.news?.at||0)<20*60000))return;syncShow.fin=k;const wait=G.cardWinner===G.winner&&sawLive?(G.cr?15200:6900):300;setTimeout(()=>{if(G?.phase!=="over"||syncShow.fin!==k||!SHOW||G.party)return;SHOW.fire("finale",{id:G.winner,name:t.name,verb:vb(G.winner,"win"),awards:awards()});setTimeout(()=>qvSay(QLINES.win[0],"big"),900);marley("wag");clearInterval(tvWin.t);tvWin.t=setInterval(()=>{if(G?.phase!=="over")clearInterval(tvWin.t);else if(mar.c==="sleep")marley("wag")},7000);if(voiceHere())setTimeout(()=>teamVoice(G.winner),2600)},wait)}
/* events */
''')
r('fx(v==="cheer"?"pop":"whoosh");toast(v==="cheer"?"Cheer sent to the TV!":"Thrown at "+(teamOf(to)?.name||"them")+"!");return}\n','fx(v==="cheer"?"pop":"whoosh");return}\n')
# sounds come from sound.js text
r('/* confetti and fireworks on one canvas over the page */',rd('sound.js')+'\n/* confetti and fireworks on one canvas over the page */')
r('{curTint=TEAMCOL[+e.target.value]||null;setTint(curTint)}});','{curTint=TEAMCOL[+e.target.value]||null;setTint(curTint);updJoin()}});')
r('try{ac=ac||new(window.AudioContext||window.webkitAudioContext)();\n    if(ac.state','try{ac=ac||new(window.AudioContext||window.webkitAudioContext)();if(built==="board3")loadSfx();\n    if(ac.state')
# ---- several phones on one team, and the play pad (mates.js, pad.js)
r('&&!(buzzes[id]&&buzzes[id].at===b.at))){buzzes=nb;onData();reconnect()}','&&!(bzRaw[id]&&bzRaw[id].at===b.at))){setBz(nb);onData();reconnect()}')
r('b.deal===deal&&!(buzzes[id]&&buzzes[id].deal===deal&&buzzes[id].at===b.at));','b.deal===deal&&!(bzRaw[id]&&bzRaw[id].deal===deal&&bzRaw[id].at===b.at));')
r('    buzzes={...buzzes,...nb};onData();','    setBz({...bzRaw,...nb});onData();')
r('for(const[id,b]of Object.entries(buzzes))if(b&&b.deal===G.deal&&!(nb[id]&&nb[id].deal===G.deal))nb[id]=b;\n    buzzes=nb;onData()})}','for(const[id,b]of Object.entries(bzRaw))if(b&&b.deal===G.deal&&!(nb[id]&&nb[id].deal===G.deal))nb[id]=b;\n    setBz(nb);onData()})}')
r('function onData(){','function onData(){buzzes=foldBz(bzRaw);syncMe();')
r('function save(){G.v=(G.v|0)+1;','function save(){G.v=(G.v|0)+1;G.bw=G.buzzer&&Array.isArray(buzzes[G.buzzer]?.w)?buzzes[G.buzzer].w.slice(0,6):null;')
r('const bd={round:G.round,deal:G.deal||null,at:Date.now()},path="buzzes/"+me.id;','const bd={round:G.round,deal:G.deal||null,at:Date.now(),w:mineP()},path=buzzPath();')
r('case"leave":if(me)db.doc("teams/"+me.id).delete().catch(()=>{});me=null;LS.set("lk_team",null);break;','case"leave":leaveTeam();break;')
r('case"rejoin":if(me){const now=Date.now();db.doc("teams/"+me.id).set({name:me.name,col:me.col|0,voice,vat:now,cat:now,at:now,...(Array.isArray(me.pl)?{pl:me.pl}:{})}).catch(()=>note("Couldn\'t rejoin."))}break;','case"rejoin":rejoinTeam()?.catch(()=>note("Couldn\'t rejoin."));break;')
r('if(same){const[sid,st]=same;me={id:sid,name:clip(st.name),col:st.col|0,voice:st.voice||voice};voice=me.voice;LS.set("lk_voice",voice);LS.set("lk_team",me);\n      ownTried=false;loadOwn();note("This phone is now playing for "+me.name+".");jstep=0;draw();return}','if(same){joinMate(same[0]);return}')
r('teams[id]=teams[id]||{name,col,voice,vat:now,cat:now,at:now,...(jsel.size?{pl:[...jsel]}:{})};','const dv={[DK]:{p:[...jsel],at:now}};me.mine=[...jsel];teams[id]=teams[id]||{name,col,voice,vat:now,cat:now,at:now,dv,...(jsel.size?{pl:[...jsel]}:{})};')
r('await db.doc("teams/"+id).set({name,col,voice,vat:now,cat:now,at:now,...(pendingPicAt','await db.doc("teams/"+id).set({name,col,voice,vat:now,cat:now,at:now,dv,...(pendingPicAt')
r('me.voice=v;LS.set("lk_team",me);db.doc("teams/"+me.id).update({voice:v,vat:Date.now()})','me.voice=v;if(teams[me.id])teams[me.id].voice=v;LS.set("lk_team",me);db.doc("teams/"+me.id).update({voice:v,vat:Date.now()})')
r('el.oninput=()=>{tfSt.v[i-1]=el.value;LS.set("lk_pad",tfSt)}});','el.oninput=()=>{tfSt.v[i-1]=el.value;LS.set("lk_pad",tfSt);notePush()}});')
r('${myLink?`<span class="yl">You said: ${esc(myLink)}</span>`:""}`}else lk.hidden=true;\n}','${myLink?`<span class="yl">You said: ${esc(myLink)}</span>`:""}`}else lk.hidden=true;\n  noteDraw()}')
# ---- recording your own shout (rec.js) takes over from the file-only version
cut('async function finishClip(mono,sr){','function shout(id){','')
r('<label class="vc own pick" for="own-${sx}">Our own voice<small>Record or upload a clip</small></label>','<button type="button" class="vc own pick rc" data-act="recopen">Record your own<small>Everyone shout it into the phone</small></button>')
r('For your own voice, film a quick video or record a voice memo of your team shouting "Linkee!". The first couple of seconds are used. <label class="linkb" for="own-${sx}">Record a new clip</label></p>','<button type="button" class="linkb" data-act="recopen">Record a new shout</button> · <label class="linkb" for="own-${sx}">Use a video or voice memo</label></p>')
m=re.search(r'<div class="joinqr"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 37 37".*?</svg>',s,re.S); assert m; s=s.replace(m.group(0),'<div class="joinqr">${qrSVG()}'); n+=1
r('ph!=="lobby"&&ph!=="over";hm.hidden=!isM;','ph!=="lobby"&&ph!=="over"&&!(G.duel&&!G.duel.given)&&!stD();hm.hidden=!isM;')
# ---- a team that's left (host.js)
r('if(!s.metadata.fromCache)teamsReady=true;onData()','teamsLive=!s.metadata.fromCache;if(teamsLive)teamsReady=true;onData()')
r('function hostTick(){','let teamsLive=false;\nfunction hostTick(){')
r('  if(live()){\n    const order=','  if(goneTick())ch=true;\n  if(live()){\n    const order=')
r('const allOut=Object.keys(G.teams).every(id=>G.out.includes(id));','const allOut=Object.keys(G.teams).every(id=>G.out.includes(id)||teamsReady&&!teams[id]);')
# ---- what the question master may also accept is for his eyes only (logic.js: plain)
r('yo.classList.toggle("ok",hit(norm(mine),rv.answers[i]));a.textContent=rv.answers[i]||""','yo.classList.toggle("ok",hit(norm(mine),rv.answers[i]));a.textContent=plain(rv.answers[i])')
r('</small>${esc(rv.link)}${myLink?','</small>${esc(plain(rv.link))}${myLink?')
r('<span class="ans">${esc(rv.answers[i])}</span></div>${G.qs[i]','<span class="ans">${esc(plain(rv.answers[i]))}</span></div>${G.qs[i]')
r('${rv?`<span class="ans">${esc(rv.answers[i])}</span>`:""}</li>`','${rv?`<span class="ans">${esc(plain(rv.answers[i]))}</span>`:""}</li>`')
r('</small>${esc(rv.link)}</div>`}\n','</small>${esc(plain(rv.link))}</div>`}\n')
r('</small>${esc(rv.link)}</div>`:""}`;','</small>${esc(plain(rv.link))}</div>`:""}`;')
# ---- the waiting card says how to play
r('const WAITLINES=["Shuffling the deck…","Warming up the mince pies…","Untangling the fairy lights…","Hiding the sprouts…","Polishing the buzzers…","Marley\'s guarding the cards…","Teaching the elf to spell LINKEE…","Pulling the crackers…"];','const WAITLINES=["Four answers, one link","Know the link? Hit LINKEE!","Get it wrong and you\'re frozen","Win a card, win its letter","First to spell LINKEE wins","Warming up the mince pies…","Hiding the sprouts…","Marley\'s guarding the cards…"];')
r('.pcb>.ans{position:absolute;left:50%;bottom:6px;transform:translateX(-50%) rotate(-2deg);white-space:nowrap;max-width:110%;','.pcb>.ans{position:absolute;left:50%;bottom:6px;transform:translateX(-50%) rotate(-2deg);white-space:nowrap;max-width:none;')
# ---- a team taken out in the middle of a head to head
r('if(G.buzzer===id){G.buzzer=G.queue.shift()||null};db.doc("teams/"+id).delete().catch(()=>{});save()}','if(G.buzzer===id){G.buzzer=G.queue.shift()||null};hhLeft(id);db.doc("teams/"+id).delete().catch(()=>{});save()}')
# ---- iPhones' browser engine loses the words on the waiting card if it's kept ready to turn over in 3D, so it isn't until there's a card
r('  if(!live){bh=waitBack();bk=bh}','  el.classList.toggle("waiting",!live);if(!live){bh=waitBack();bk=bh}')
r('rk=RND[e.kd];let d=1150;','rk=RND[e.kd];let d=1150;if(e.bo){tvBoost(e.bo,d);d+=2700}')
r('    case"swap":SHOW.fire("swap",{id:e.id});break}return true}','    case"boost":tvBoost(e.n,60);break;\n    case"swap":SHOW.fire("swap",{id:e.id});break}return true}\nconst tvBoost=(n,ms)=>setTimeout(()=>SHOW?.fire("say",{t:"Booster pack!",sub:n+" brand new cards",sfx:"fanfare"}),ms);')
# the newer side games: games/extra.json says which are ready ("on"). TRY=id puts one in for testing
xg=[{k:v for k,v in e.items() if k!='on'} for e in json.load(open(D+'games/extra.json',encoding='utf-8')) if e.get('on') or e['id'] in os.environ.get('TRY','').split(',')]
r('/*XG*/[]',json.dumps(xg,ensure_ascii=False,separators=(',',':')))
# whoever starts a team is its captain
r('teams[id]=teams[id]||{name,col,voice,vat:now,cat:now,at:now,dv,...(jsel.size?{pl:[...jsel]}:{})}','teams[id]=teams[id]||{name,col,voice,vat:now,cat:now,at:now,dv,...(jsel.size?{pl:[...jsel],cap:[...jsel][0]}:{})}')
r('{picAt:pendingPicAt}:{}),...(jsel.size?{pl:[...jsel]}:{})})}','{picAt:pendingPicAt}:{}),...(jsel.size?{pl:[...jsel],cap:[...jsel][0]}:{})})}')
# The database is free up to 50,000 reads a day, and every direct look counts (24 Dec). So: less often when nothing's live, and the question master
# doesn't fetch every old buzz there's ever been, because checkBuzzes() already asks for this card's
r('role==="board"&&live()?6000:15000;','live()?role==="board"?8000:15000:rvPh()?90000:45000;')
r("""      if(!live())return;
      const j=await rest("buzzes");if(!j)return;const nb={};(j.documents||[]).forEach(x=>{nb[x.name.split("/").pop()]=fsm(x.fields)});
      if(Object.entries(nb).some(([id,b])=>b.round===G.round&&(!G.deal||b.deal===G.deal)&&!(bzRaw[id]&&bzRaw[id].at===b.at))){setBz(nb);onData();reconnect()}
""","")
r('||document.hidden||!auth?.currentUser)return;\n  bzChecking=true;','||document.hidden||!auth?.currentUser||role==="board"&&Date.now()-(checkBuzzes.at||0)<11000)return;\n  bzChecking=true;checkBuzzes.at=Date.now();')
# the captain changing a team that's already there uses the same screens as starting one
r('if(e.target.id==="joinf"){','if(e.target.id==="joinf"){if(hbEd()){hbEdNext();return}/* Go on the keyboard once the name is typed: on to the shout, not straight into the game */if(jstep<2){$("#tname")?.blur();$("#jnext").click();return}')
r('if(me&&built==="team")db.doc("teams/"+me.id).update({picAt:at})','if(me&&(built==="team"||hbEd()))db.doc("teams/"+me.id).update({picAt:at})')
r('if(me&&built==="team"){me.voice="own";LS.set("lk_team",me);db.doc("teams/"+me.id).update({voice:"own"})','if(me&&(built==="team"||hbEd())){me.voice="own";LS.set("lk_team",me);db.doc("teams/"+me.id).update({voice:"own"})')
r('if(me&&built==="team"){me.voice=v;','if(me&&(built==="team"||hbEd())){me.voice=v;')
r('app.addEventListener("change",e=>{if(e.target.name==="tc"){','app.addEventListener("change",e=>{if(e.target.name==="tc"){if(hbEd())hbEdCol(+e.target.value);')
# a new name goes along the bottom of the TV
r('||g.col!==(t.col|0)){g.name=clip(t.name);','||g.col!==(t.col|0)){if(g.name!==clip(t.name)&&G.phase==="lobby")news(g.name+" "+vb(id,"are")+" now "+clip(t.name)+"!");g.name=clip(t.name);')
open(OUT,'w',encoding='utf-8').write(s); print('ok',n,'changes',len(s)//1024,'KB')
