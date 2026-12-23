// the full game in one browser: demo.html with its three screens, driven like people would
import{serve,launch}from'./rig.mjs';import fs from 'fs';
export async function open({page='rig-wall.html',calm=false,tvs='1280x720',screens='p1:390x844,qm:390x844',w=1900,h=2200,auto=0,lag=25,tv3=true,fresh=0,query='',tvsize=null}={}){
  const{port,s}=await serve();const b=await launch();const cx=await b.newContext({viewport:{width:w,height:h},deviceScaleFactor:1,hasTouch:false,reducedMotion:calm?'reduce':'no-preference'});const pg=await cx.newPage();await cx.route(/gstatic\.com|googleapis\.com/,r=>r.fulfill({status:200,contentType:'text/javascript',body:''}));const errs=[];
  pg.on('console',m=>{const t=m.text();if(m.type()==='error'||m.type()==='warning')if(!/GPU stall|swiftshader|Failed to load resource|GL Driver/.test(t))errs.push(m.type()+': '+t.slice(0,300))});pg.on('pageerror',e=>errs.push('PAGEERR '+e.message+'\n'+String(e.stack).split('\n').slice(1,4).join('\n')));
  pg.on('response',r=>{if(r.status()>=400)errs.push(r.status()+' '+r.url().replace(/^http:\/\/[^/]+/,''))});
  await pg.goto(`http://localhost:${port}/${page}?auto=${auto}&lag=${lag}&fresh=${fresh}&tv=${tvs}&s=${screens}${query}`);
  const fr=async n=>{for(let i=0;i<(n==='p1'?40:200);i++){const f=pg.frames().find(f=>f.name()==='demo:'+n);if(f)return f;await pg.waitForTimeout(50)}throw new Error('no frame '+n)};
  const tv=await fr('tv'),qm=await fr('qm'),p1=await fr('p1').catch(()=>null);
  if(tv3){await tv.waitForFunction(()=>window.SHOW||document.body.classList.contains('flatb'),null,{timeout:60000}).catch(()=>errs.push('SHOW never started'));await tv.evaluate(()=>{window.SHOW&&SHOW.manual(true)})}
  const el=async sel=>await pg.$(sel);
  const shot=async(which,file,q=88)=>{const e=await el(page==='demo.html'?{tv:'#tv iframe',p1:'#ph',qm:'#qm iframe'}[which]:'#'+which);await e.screenshot({path:'out/'+file+'.jpg',type:'jpeg',quality:q})};
  const adv=async(ms)=>{await tv.evaluate(ms=>{SHOW.advance(ms,1000/60);SHOW.draw()},ms)};
  const act=async(k,v)=>{await pg.evaluate(([k,v])=>__hub.act(k,v),[k,v]);await pg.waitForTimeout(lag*4+60)};
  const buzz=async(id,late)=>{await pg.evaluate(([i,l])=>__hub.buzz(i,l),[id,late]);await pg.waitForTimeout(lag*6+100)};
  const G=()=>pg.evaluate(()=>JSON.parse(JSON.stringify(__hub.data['game/state']||null)));
  const p2=await(async()=>{const f=pg.frames().find(f=>f.name()==='demo:p2');return f||{}})();return{pg,b,s,tv,p1,p2,qm,fr,errs,shot,adv,act,buzz,G,close:async()=>{await b.close();s.close()}}}
