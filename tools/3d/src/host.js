/* ---------- the quiz master's own character ----------
   Pick yourself and you're on the TV too: by the tree with a microphone while people join, then popping up with a word when somebody's right,
   wrong or nobody's got a clue. You can type something for yourself to say as well. */
const qmId=()=>{const q=String(G?.qm||"");return q&&PPL[q]?.av?q:""};
function qmPick(){const busy=new Set(Object.values(teams).flatMap(t=>Array.isArray(t?.pl)?t.pl:[])),l=pplIds.filter(i=>PPL[i]?.av&&(!busy.has(i)||i===qmId())),me2=qmId();if(!l.length)return"";return`<div class="qmp"><h3>Which one are you? <small>You'll be on the TV with a microphone</small></h3><div>${l.map(i=>`<button type="button" class="${i===me2?"on":""}" data-act="qmset" data-v="${esc(i)}" aria-pressed="${i===me2}">${faceOf(PPL[i],"#d08a12")}<span>${esc(PPL[i].name)}</span></button>`).join("")}</div></div>`}
const QSAY=["Quiet, please!","Phones down!","Have a drink","That's my final answer","Any more for any more?","Turn the telly up"];
const qmSayHTML=()=>qmId()?`<form id="qmf" autocomplete="off"><input id="qmt" maxlength="60" placeholder="Say something on the TV…" aria-label="Say something on the TV" enterkeyhint="send"><button class="btn small">Say it</button></form><div class="pads">${QSAY.map(s=>`<button type="button" class="chip" data-act="qmsay" data-v="${esc(s)}">${esc(s)}</button>`).join("")}</div>`:"";
Object.assign(H,{qmset(i){if(!G||!PPL[i]?.av)return;G.qm=G.qm===i?"":i;LS.set("lk_qm",G.qm);save()},qmsay(t){t=String(t||"").replace(/\s+/g," ").trim().slice(0,60);if(!G||!t)return;G.qsay={t,at:Date.now()};save();toast("Said it!")}});
document.addEventListener("submit",e=>{if(e.target.id==="qmf"){e.preventDefault();e.stopPropagation();const i=$("#qmt");H.qmsay(i.value);i.value="";i.blur()}},true);
/* for the TV */
const qmView=()=>{const q=qmId();return q?{k:q+lookKey(PPL[q].av),av:PPL[q].av,name:PPL[q].name}:null};
let qsayAt=0;function qmTalk(){const s=G?.qsay;if(!s||!s.at||s.at===qsayAt)return;const first=!qsayAt;qsayAt=s.at;if(first&&Date.now()-s.at>8000)return;SHOW.fire("qsay",{t:String(s.t||"").slice(0,60)})}
document.addEventListener("click",e=>{const b=e.target.closest?.("#hbtns [data-act],[data-act=duel],[data-act=steal]");if(b&&built==="host"&&["deal","flip","next","clue","dead","duel","steal"].includes(b.dataset.act)&&scrollY>60)scrollTo({top:0,behavior:matchMedia("(prefers-reduced-motion:reduce)").matches?"auto":"smooth"})});

/* a second press in a hurry. The big buttons change job under your finger, so a press only counts if it's half a second behind the last one:
   a double tap on Deal can't flip the card as well. The same goes for anything that asks you to tap again to be sure. (The + and - for letters,
   and the buttons on a team's phone, can be tapped as fast as you like.) */
let tapAt=-1e9;
document.addEventListener("click",e=>{const b=e.target.closest?.("button[data-act]");if(!b||b.disabled||!(b.dataset.arm||built==="host"&&(b.closest("#hbtns,#judge")||["duel","steal"].includes(b.dataset.act))))return;
  const n=performance.now();if(n-tapAt<450){e.preventDefault();e.stopImmediatePropagation();return}tapAt=n},true);
/* a team whose last phone has left. With nothing won it just goes; one with letters stays on its shelf, "gone home", in case it comes back */
const goneAt={};
function goneTick(){if(!teamsReady||!teamsLive||G.phase==="over")return false;let ch=false;const now=Date.now();for(const id of Object.keys(G.teams)){if(teams[id]){delete goneAt[id];continue}const t=G.teams[id];
  if(!goneAt[id]){goneAt[id]=now;setTimeout(()=>{if(role==="host")hostTick()},2600);continue}
  if(now-goneAt[id]<2500||filled(t.c)||(t.won||[]).length||G.buzzer===id||hhD()&&!G.duel.given&&id in G.duel.who||stD()&&!G.steal.given)continue;
  delete G.teams[id];G.out=(G.out||[]).filter(x=>x!==id);G.queue=(G.queue||[]).filter(x=>x!==id);delete goneAt[id];ch=true}return ch}

/* ---------- Right, pressed by mistake ----------
   Until the next card's dealt the letter can be taken back, even if it was the one that won the game. The answers are out by then, so nobody
   else gets a go at that card. */
{const right=H.right;H.right=()=>{const id=G?.buzzer,t=G?.teams?.[id];if(!t)return;const s=t.st||{};G.oops={id,d:G.deal,r:s.r|0,fast:s.fast??null,fq:s.fq??null,cr:s.cr|0,hat:!!t.hat};right.call(H)}}
const canOops=()=>{const o=G?.oops;return!!o&&o.d===G.deal&&(G.phase==="won"||G.phase==="over")&&!!G.teams[o.id]&&G.cardWinner===o.id&&!G.duel&&!G.steal};
const oopsB=()=>canOops()?`<button type="button" class="linkb oops" data-act="oops" data-arm="Tap again to take it back">Not right after all? Take it back</button>`:"";
/* and Wrong, pressed by mistake: that team can still be given the letter, whatever's happened to the card since */
{const wrong=H.wrong;H.wrong=()=>{const id=G?.buzzer;if(!G?.teams?.[id])return;G.oopw={id,d:G.deal};wrong.call(H)}}
const canOopw=()=>{const o=G?.oopw;return!!o&&o.d===G.deal&&(G.phase==="q"||G.phase==="dead")&&!!G.teams[o.id]&&(G.out||[]).includes(o.id)&&!G.duel&&!G.steal};
const oopwB=()=>canOopw()?`<button type="button" class="linkb oops" data-act="wasright" data-arm="Tap again: ${esc(G.teams[G.oopw.id].name)} got it">Right after all? Give it to ${esc(G.teams[G.oopw.id].name)}</button>`:"";
/* a game that's been won isn't any more if the winner's lost a letter (that, or Fix letters) */
function unwin(){const t=G.teams[G.winner];if(G.phase!=="over"||t&&filled(t.c)===6)return false;G.phase="dead";G.winner=G.cardWinner=G.party=null;return true}
Object.assign(H,{wasright(){if(!canOopw())return;const id=G.oopw.id,s=stOf(G.teams[id]);s.w=Math.max(0,(s.w|0)-1);G.out=G.out.filter(x=>x!==id);G.oopw=null;G.phase="q";G.buzzer=id;G.queue=[];H.right()},
 oops(){if(!canOops())return;const o=G.oops,t=G.teams[o.id],s=stOf(t);t.c[G.letter]=Math.max(0,(t.c[G.letter]|0)-(G.cr?2:1));t.won=(t.won||[]).filter(w=>w.r!==G.round);s.r=o.r;s.cr=o.cr;for(const k of["fast","fq"])if(o[k]===null)delete s[k];else s[k]=o[k];t.hat=o.hat;
  G.oops=null;if(G.phase!=="over")G.phase="dead";else unwin();if(G.phase==="dead")G.cardWinner=null;news("Hold on, that wasn't right after all! "+lname(G.letter).replace("the ","The ")+" goes back in the box.");save()}});
