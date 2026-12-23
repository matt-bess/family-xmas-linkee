/* the TV's sounds: small recordings made for this edition (sfx/*.mp3), decoded once sound is on */
const SFXN=["whoosh","splat","thunk","bulb","dock","peel","deal","slap","flip","freeze","ice","join","sparkle","crash","bang","burn","firework","fanfare","finale","roll","cheer","tick","pop","chime","bark","bark2","woof","whine","pant","sniff","shake","paw","paw2","snore","leap","land","chomp","bounce","doorbell","step","step2","boo","aww","ooh","sleigh","camera","sneak","fire","party"],SFXB={};let sfxAsked=false,tenseSrc=null,tenseT=0;
function loadSfx(){if(sfxAsked||!ac)return;sfxAsked=true;SFXN.concat(["tense"]).forEach(n=>{fetch("sfx/"+n+".mp3?v="+BUILD).then(r=>{if(!r.ok)throw 0;return r.arrayBuffer()}).then(b=>new Promise((y,x)=>ac.decodeAudioData(b,y,x))).then(b=>{SFXB[n]=b}).catch(()=>{})})}
const SFXV={thunk:.5,bulb:.5,slap:.7,whoosh:.55,splat:.8,flip:.5,deal:.55,firework:.55,ice:.5,tick:.4,join:.7,dock:.8,sparkle:.6,bark:.5,bark2:.45,woof:.55,whine:.35,pant:.25,sniff:.3,shake:.45,paw:.16,paw2:.16,snore:.14,leap:.35,land:.45,chomp:.5,bounce:.5,doorbell:.6,step:.14,step2:.14,boo:.45,aww:.45,ooh:.4,sleigh:.75,camera:.7,sneak:.6,party:.7,fire:.2};
const SFXR={bark:["bark","bark","bark2","woof"],step:["step","step2"],paw:["paw","paw2"]};
function playSfx(n,o={}){loadSfx();const b=SFXB[n];if(!ac||ac.state!=="running"||!b)return false;const s=ac.createBufferSource(),g=ac.createGain();s.buffer=b;s.playbackRate.value=o.r||1;g.gain.value=(o.v??SFXV[n]??.8);s.connect(g).connect(ac.destination);if(o.loop)s.loop=true;s.start();return{s,g}}
const PENTA=[1,1.122,1.26,1.498,1.682,2];
function tvSfx(n,o={}){if(n==="beat"){beat(!!o.on);return}try{const alt=SFXR[n],m=alt?alt[Math.random()*alt.length|0]:{bulbs:"bulb"}[n]||n,r=m==="bulb"?PENTA[(o.i|0)%6]:m==="thunk"||m==="ice"?1+(Math.random()-.5)*.16:m==="splat"||m==="whoosh"||m==="firework"||m==="bounce"?1+(Math.random()-.5)*.3:alt?.94+Math.random()*.12:1;if(playSfx(m,{r,v:o.v===undefined?undefined:(SFXV[m]??.8)*o.v}))return;const f={whoosh:"whoosh",splat:"splat",bang:"bang",crash:"crash",fanfare:"fanfare",roll:"roll",cheer:"cheer",pop:"pop",chime:"chime",dock:"chime",join:"bells",freeze:"fizzle",finale:"fanfare",fizzle:"fizzle",sparkle:"pop"}[m];if(f)fx(f)}catch(e){}}
/* a quiet ticking heartbeat while somebody's answering */
function tension(on){clearTimeout(tenseT);if(tenseSrc){try{const x=tenseSrc,t=ac.currentTime;x.g.gain.setTargetAtTime(0,t,.12);setTimeout(()=>{try{x.s.stop()}catch(e){}},600)}catch(e){}tenseSrc=null}if(on)tenseT=setTimeout(()=>{if(G?.buzzer&&live()&&musOn<0)tenseSrc=playSfx("tense",{loop:true,v:.34})||null},2300)}
/* a heartbeat under "Wait for it…" in quick draw */
let beatSrc=null;function beat(on){if(beatSrc){try{const x=beatSrc;x.g.gain.setTargetAtTime(0,ac.currentTime,.05);setTimeout(()=>{try{x.s.stop()}catch(e){}},300)}catch(e){}beatSrc=null}if(on)beatSrc=playSfx("tense",{loop:true,v:.5})||null}
/* the fire, crackling away quietly all the time: one long recording, each go fading into the next so there's never a gap. Quieter
   during a question, and silent while a music clip or a voice is playing */
const amb={cur:null,vol:0,t:0};
function ambientStep(){const b=SFXB.fire,on=built==="board3"&&window.SHOW&&ac&&ac.state==="running"&&!document.hidden&&!calmSnd();loadSfx();
  const want=!on||!b?0:musOn>=0?0:G&&live()?G.buzzer?.03:.08:!G||G.phase==="lobby"||G.phase==="over"?.24:.13;
  if(want>0&&b&&(!amb.cur||ac.currentTime>amb.cur.end-1.6)){const s=ac.createBufferSource(),f=ac.createGain();s.buffer=b;if(!amb.g){amb.g=ac.createGain();amb.g.gain.value=0;amb.g.connect(ac.destination)}s.connect(f).connect(amb.g);const t=ac.currentTime,d=b.duration;f.gain.setValueAtTime(0,t);f.gain.linearRampToValueAtTime(1,t+1.4);f.gain.setValueAtTime(1,t+d-1.5);f.gain.linearRampToValueAtTime(0,t+d-.05);s.start();amb.cur={s,end:t+d}}
  if(amb.g&&amb.vol!==want){amb.vol=want;amb.g.gain.setTargetAtTime(want,ac.currentTime,.5)}}
setInterval(()=>{try{ambientStep()}catch(e){}},500);
function calmSnd(){try{return localStorage.getItem("lk_nofire")==="1"}catch(e){return false}}
