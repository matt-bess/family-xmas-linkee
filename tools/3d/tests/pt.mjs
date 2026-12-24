// look at the court: node ct.mjs out "js to run" [w h]   js returns nothing; use shot(name) for pictures
import{serve}from'./rig.mjs';import{chromium}from'/home/claude/build/node_modules/playwright-core/index.mjs';import fs from'fs';
const[,,out,js,w='1280',h='720']=process.argv;const{port,s}=await serve();const b=await chromium.launch({executablePath:'/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell',env:{...process.env,CHROMIUM_WEBGL_RENDERER:'lavapipe'},args:['--ignore-gpu-blocklist','--no-sandbox']});
const pg=await b.newPage({viewport:{width:+w,height:+h}});pg.on('console',m=>{const t=m.text();if(!/GPU stall|GL Driver|KHR_par/.test(t))console.log(m.type(),t.slice(0,400))});pg.on('pageerror',e=>console.log('PE',e.message,String(e.stack).split('\n').slice(0,4).join(' | ')));
await pg.exposeFunction('shot',async n=>{fs.writeFileSync(`${out}-${n}.jpg`,await pg.screenshot({type:'jpeg',quality:88}))});
await pg.goto(`http://localhost:${port}/piano-test.html`);await pg.waitForFunction(()=>window.ready,null,{timeout:60000}).catch(e=>console.log('not ready'));
console.log(JSON.stringify(await pg.evaluate(async js=>{const f=new Function('return (async()=>{'+js+'})()');return await f()},js).catch(e=>e.message.slice(0,600)))??'');await b.close();s.close();
