/* ---------- the winners' party ----------
   The question master starts it from the finale (or it starts by itself after a minute). The TV takes a group photo and shares it with every
   phone through voices/party, so anyone can keep it. */
const ptView=()=>G?.phase==="over"&&G.party&&G.party.id?{id:G.party.id,win:G.winner,name:G.teams[G.winner]?.name||"Somebody",win2:vb(G.winner,"win"),one:solo(G.winner)}:null;
/* the TV shows who's won first, so a tap before that waits its turn */
let ptHold=null;const ptWait=()=>{const at=+G?.news?.at||0;return at?at+(G.cardWinner===G.winner?(G.cr?15200:6900):300)+6200-Date.now():0};
Object.assign(H,{party(){if(G?.phase!=="over"||G.party||ptHold)return;const hold=Math.min(22000,ptWait());if(hold>0){toast("The party starts after the big finish on the TV.");ptHold=setTimeout(()=>{ptHold=null;if(role==="host"&&G?.phase==="over")H.party()},hold);return}G.party={id:Date.now().toString(36),at:Date.now()};winSeen=G.winner+":"+G.round;news("It's party time! Look at the TV.");save()}});
let ptAuto=null;function ptTick(){if(role!=="host"||G?.phase!=="over"||G.party){clearTimeout(ptAuto);ptAuto=null;return}if(!ptAuto)ptAuto=setTimeout(()=>{ptAuto=null;if(role==="host"&&G?.phase==="over"&&!G.party)H.party()},75000)}
/* from the TV: the photo's been taken */
function ptSnap(u){const id=G?.party?.id;if(!id||typeof u!=="string"||u.length>900000)return;db.doc("voices/party").set({pic:u,id,at:Date.now()}).catch(()=>{})}
/* on phones and the question master's screen */
const PTY={id:"",pic:"",un:null};
function ptSub(){{const e=$("#winp"),h=ptHTML();if(e&&e.dataset.h!==h){e.innerHTML=h;e.dataset.h=h;if(h)e.parentNode.scrollTo?.({top:0,behavior:"smooth"})}}const id=G?.phase==="over"&&G.party?.id&&role!=="board"?G.party.id:"";if(PTY.id===id)return;PTY.id=id;PTY.pic="";if(PTY.un){try{PTY.un()}catch(e){}PTY.un=null}if(id&&db)PTY.un=db.doc("voices/party").onSnapshot(s=>{const d=s.exists?s.data():null;if(d&&d.id===PTY.id&&typeof d.pic==="string"&&/^data:image\/jpeg;base64,[A-Za-z0-9+/=]+$/.test(d.pic)){PTY.pic=d.pic;draw()}},()=>{PTY.id=""})}
const ptHTML=()=>PTY.pic?`<div class="ptp"><b>The group photo</b><img src="${PTY.pic}" alt="Everybody at the winners' party"><button type="button" class="btn" data-act="ptsave">Save the photo</button><small>Or press and hold the picture.</small></div>`:"";
async function ptSave(){try{const b=await(await fetch(PTY.pic)).blob(),f=new File([b],"Family Linkee Christmas 2026.jpg",{type:"image/jpeg"});if(navigator.canShare&&navigator.canShare({files:[f]})){await navigator.share({files:[f]});return}const a=document.createElement("a");a.href=URL.createObjectURL(b);a.download=f.name;document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),4000)}catch(e){if(e?.name!=="AbortError")toast("Press and hold the picture to save it.")}}
document.addEventListener("click",e=>{if(e.target.closest?.('[data-act="ptsave"]'))ptSave()});
