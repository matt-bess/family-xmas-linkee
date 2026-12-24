// shuffleboard on different tellies: eight people with some long names, every screen at every size, frozen while the pictures are taken
// ./try.sh shuffle; LKROOT=/home/claude/try3d node g.mjs shsz "$(cat gs-shsizes.js)" "auto=0&phones=8" 2000 3200
const N=+(process.env.N||8),SZ=(process.env.SIZES||'1280x720,1920x1080,1024x768').split(',').map(s=>s.split('x').map(Number));
await pg.evaluate(()=>{const n={tilly:'Wilhelmina',otto:'Christopher',ivy:'Maximilian'};for(const k in n)__hub.write('voices/a_'+k,{name:n[k]},true,'x')});await wait(400);
for(let k=3;k<=N;k++){await until(()=>ph(k,()=>window.__pad&&__pad.view==='pick'),150000,'phone '+k);await wait(300);await tap(k,'.who button',k-1);await wait(150);await tap(k,'[data-a=in]')}
for(let k=1;k<=N;k++)await until(()=>ph(k,()=>__pad.S&&__pad.view==='lobby'),40000,'lobby '+k);
await tap(1,'[data-f=game][data-v=shuffle]');await until(()=>tv(()=>__tv.E&&__tv.E.id==='shuffle'),90000,'the pub');await tv(()=>__tv.C.skip());await wait(1200);await tap(1,`[data-f=kind][data-v=${process.env.KIND||'team'}]`);await wait(500);await tap(1,'[data-f=xlen][data-v=quick]');await wait(2500);
await pg.evaluate(()=>{const q=s=>document.querySelector(s);q('.bar')&&(q('.bar').style.display='none');q('.r').style.cssText='position:absolute;left:0;top:1120px;width:1990px;display:flex;flex-wrap:wrap';q('.w').style.cssText='padding:0;max-width:none;display:block'});
const size=(w,h)=>pg.evaluate(([w,h])=>{document.querySelector('.tv').style.cssText=`width:${w}px;height:${h}px;border-radius:0;box-shadow:none;aspect-ratio:auto`},[w,h]);
let c=0;const at=async name=>{c++;await tv(()=>__tv.C.manual(true));for(const[w,h]of SZ){await size(w,h);await wait(350);await tv(()=>__tv.C.draw());const e=await pg.$('#tv');await e.screenshot({path:`out/${process.env.TAG||'shsz'}-${w}x${h}-${String(c).padStart(2,'0')}-${name}.jpg`,type:'jpeg',quality:84,timeout:90000}).catch(e=>console.log('no picture',name,w,e.message.slice(0,80)))}await size(...SZ[0]);await wait(200);await tv(()=>__tv.C.manual(false))};
if(process.env.GM){await tap(1,`[data-f=xgame][data-v=${process.env.GM}]`);await wait(1000)}await at('lobby');for(let k=1;k<=N;k++)await sbot(k,{sd:.10,slow:2600});await tap(1,'[data-a=start]');await until(()=>ph(1,()=>__pad.view==='xplay'),20000,'playing');await wait(900);await at('vs');
const up=(f,ms,w)=>until(()=>tv(f),ms,w);
await up(()=>{const g=__tv.E.g;return g.ph==='aim'&&g.cur&&g.cur.up&&g.cur.n===1},30000,'aim');await wait(500);await at('aim');
await up(()=>{const g=__tv.E.g;return g.ph==='go'&&g.film&&g.film.t>1.0},30000,'go');await at('ride');
await up(()=>{const g=__tv.E.g;return g.ph==='rest'&&g.G.thrown>=3},90000,'rest');await wait(500);await at('rest');
await up(()=>{const g=__tv.E.g;return g.ph==='aim'&&g.cur&&g.cur.n===6&&g.cur.up},90000,'later aim');await wait(500);await at('aim6');
await up(()=>__tv.E.g.ph==='count',90000,'count');await wait(3000);await at('count');
if(process.env.GM)return;await up(()=>__tv.E.g.ph==='over',240000,'over');await wait(3500);await at('over');
