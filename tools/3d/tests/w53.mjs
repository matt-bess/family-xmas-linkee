// the TV reloads in the middle of a card: are the shelves there? node w53.mjs
import{serve}from'./rig.mjs';import{chromium}from'/home/claude/build/node_modules/playwright-core/index.mjs';
const{port,s}=await serve();const b=await chromium.launch({executablePath:'/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell',env:{...process.env,CHROMIUM_WEBGL_RENDERER:'lavapipe'},args:['--ignore-gpu-blocklist','--no-sandbox','--autoplay-policy=no-user-gesture-required']});
const pg=await(await b.newContext({viewport:{width:1300,height:900}})).newPage();await pg.route(/gstatic\.com|googleapis\.com/,r=>r.fulfill({status:200,contentType:'text/javascript',body:''}));pg.on('pageerror',e=>console.log('PE',e.message));
await pg.goto(`http://localhost:${port}/rig-wall.html?auto=0&lag=30&fresh=0&tv=1280x720&s=qm:390x844`);const W=ms=>pg.waitForTimeout(ms);const fr=async n=>{for(let i=0;i<300;i++){const f=pg.frames().find(f=>f.name()==='demo:'+n);if(f)return f;await W(50)}};
let tv=await fr('tv'),qm=await fr('qm');const pump=()=>tv.evaluate(()=>{SHOW.manual(true);clearInterval(window.__pump);let l=performance.now();window.__pump=setInterval(()=>{const n=performance.now(),d=Math.min(500,n-l);l=n;SHOW.advance(d,1000/60)},40)});
await qm.waitForFunction(()=>window.__game,null,{timeout:60000});const act=(a,v)=>qm.evaluate(([a,v])=>__game.act(a,v),[a,v]).catch(e=>console.log('act',e.message.slice(0,200)));
await tv.waitForFunction(()=>window.SHOW,null,{timeout:90000});await tv.evaluate(()=>SHOW.skipIntro());await pump();
await pg.evaluate(()=>{const D=__hub.data;__hub.nobots=true;const t=Date.now();[['ta','The Sprockers',0,['elf','snow']],['tb','Mince Spies',2,['ging']],['tc','Sleigh Queens',1,['robin']]].forEach(([id,name,col,pl],i)=>__hub.write('teams/'+id,{name,col,voice:'elf',pl,at:t+i,vat:t,cat:t},false,id))});
console.log(Object.keys(await qm.evaluate(()=>__game)));
await act('start');await W(1500);await act('deal');await W(6000);console.log(await qm.evaluate(()=>__game.x('G.phase')));
const shot=async n=>{await tv.evaluate(()=>SHOW.draw());await(await pg.$('#tv')).screenshot({path:'out/w53-'+n+'.jpg',type:'jpeg',quality:84});console.log(n,JSON.stringify(await tv.evaluate(()=>SHOW.stats())),JSON.stringify(await tv.evaluate(()=>SHOW.dbg?SHOW.dbg():null)))};await shot('a');
await act('flip');await W(1500);await tv.evaluate(()=>location.reload());await W(2500);tv=await fr('tv');await tv.waitForFunction(()=>window.SHOW,null,{timeout:180000});await tv.evaluate(()=>SHOW.skipIntro()).catch(e=>console.log('skip',e.message));await pump();await W(4000);await shot('b');
await b.close();s.close();
