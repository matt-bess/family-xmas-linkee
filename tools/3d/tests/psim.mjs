// play thousands of rallies: how long are they, who wins, and why do they end? node psim.mjs [matches]
import{Match,LEVELS,HELP,RALLY,HW,HL,K,xpAfter}from'/home/claude/v3/src/games/pickle.js';
const N=+process.argv[2]||60,LATE=+process.env.LATE||0; /* LATE: how many seconds behind the telly runs */
let seed=5;const rnd=()=>{seed=(seed*1664525+1013904223)>>>0;return seed/4294967296};const gs=()=>{let a=0;for(let i=0;i<4;i++)a+=rnd();return(a-2)*1.73};
/* people: how far out their timing is (seconds), how often they miss a ball altogether, how cleverly they aim */
const PEOPLE={new:{sd:.16,bias:.05,sleep:.10,aim:.15},ok:{sd:.10,bias:.02,sleep:.03,aim:.45},good:{sd:.055,bias:0,sleep:.01,aim:.75},steady:{sd:.06,bias:0,sleep:.01,aim:0}};
function run(teams,opt={}){const r={w:[0,0],len:[],why:{},T:0,n:0,xs:[],kinds:{},early:0,late:0,hits:0,un:0,e:[]};
  for(let k=0;k<N;k++){let m,plan=null,serveAt=0;const human=p=>PEOPLE[p.skill];
    m=new Match({rnd,teams:teams.map((t,i)=>t.map((p,j)=>({id:'p'+i+j,name:'p'+i+j,...p,human:!!p.skill}))),rally:opt.rally??true,to:opt.to||7,cap:10,turns:opt.turns,gap:.3,first:k%2,on:e=>{
      if(e.k==='hit'){r.kinds[e.kind]=(r.kinds[e.kind]||0)+1;if(e.p.human){r.hits++;r.e.push(Math.abs(e.e))}}
      if(e.k==='point'){r.len.push(e.n);const w=(e.why==='win'?'winner':e.why)+(e.by.human?' (person)':' (computer)');r.why[w]=(r.why[w]||0)+1;plan=null}
      if(e.k==='early')r.early++;if(e.k==='game')r.w[e.team]++;if(e.k==='toserve'&&e.p.human)serveAt=m.t+.8+rnd();
      if(e.k==='yours'){if(!e.reach)r.un++;const h=human(e.p);plan={p:e.p,t:rnd()<h.sleep?1e9:e.H+h.bias+LATE+gs()*h.sd,h}}}});
    let guard=0;while(!m.over&&guard++<4e5){m.step(1/120);if(serveAt&&m.t>serveAt){serveAt=0;m.swing(m.sv.p.id,{power:.4+rnd()*.5,aim:rnd()*2-1})}
      if(plan&&m.t>=plan.t){const p=plan.p,h=plan.h,pl=m.plan;plan=null;if(pl&&pl.p===p){const o=m.team(1-p.team);let gap=0,bw=-1;for(const x of[-.86,-.45,0,.45,.86]){const d=Math.min(...o.map(q=>Math.abs(q.x-x*HW)))+rnd()*.5;if(d>bw){bw=d;gap=x}}const smart=rnd()<h.aim;const c=rnd();m.swing(p.id,{at:m.t,aim:smart?gap:(rnd()*2-1)*.8,power:pl.Q[1]>1.42?.6+rnd()*.4:c<.2?.15+rnd()*.15:.45+rnd()*.5,lift:c>.9?1:0})}}}
    if(guard>=4e5)console.log('stuck',m.phase,m.score);r.T+=m.t;r.n++;(r.sc=r.sc||[]).push(m.score.join('-'))}
  const L=r.len.slice().sort((a,b)=>a-b),avg=r.len.reduce((a,b)=>a+b,0)/r.len.length;const tot=r.len.length;
  return{wins:r.w.join(':'),rally:avg.toFixed(1),median:L[L.length/2|0],p90:L[L.length*.9|0],longest:L[L.length-1],one:(r.len.filter(x=>x<3).length/tot*100).toFixed(0)+'% under 3',secs:(r.T/r.n).toFixed(0),why:Object.fromEntries(Object.entries(r.why).map(([k,v])=>[k,Math.round(v/tot*100)+'%'])),kinds:Object.fromEntries(Object.entries(r.kinds).map(([k,v])=>[k,Math.round(v/Object.values(r.kinds).reduce((a,b)=>a+b)*100)])),un:(r.un/tot).toFixed(2),early:(r.early/tot).toFixed(2)}}
const show=(n,r)=>r&&console.log(n.padEnd(34),`won ${r.wins}`.padEnd(12),`rally ${r.rally} (mid ${r.median}, 90% ${r.p90}, top ${r.longest}, ${r.one})`.padEnd(58),r.secs+'s',JSON.stringify(r.why),JSON.stringify(r.kinds),'out of reach '+r.un,'early '+r.early);
if(process.env.R)Object.assign(RALLY,JSON.parse(process.env.R));if(process.env.H)for(const[k,v]of Object.entries(JSON.parse(process.env.H)))Object.assign(HELP[k],v);const ONLY=process.env.ONLY;const cpu=l=>[{level:l}],me=(s,l)=>[{skill:s,level:l}];
if(process.argv[3]==='x'){const xp={};for(const s of['new','ok','good']){let x=0;const L=[];for(let i=0;i<60;i++){const lv=x<250?'easy':x<650?'medium':'hard',r=run([me(s,'medium'),cpu(lv)],{});const w=Math.random()*N<+r.wins.split(':')[0];x=xpAfter(x,LEVELS[lv].rate,w);L.push(x)}console.log(s,L.join(' '))}process.exit()}
for(const l of['easy','medium','hard'])show('computer '+l+' v '+l,run([cpu(l),cpu(l)]));
for(const s of['new','ok','good'])for(const l of['easy','medium','hard'])show(`${s} person v ${l}`,run([me(s,l),cpu(l)]));
for(const[a,b,l]of[['steady','steady','easy'],['steady','steady','medium'],['new','new','easy'],['new','ok','easy'],['ok','ok','easy'],['good','good','easy'],['ok','good','easy'],['good','good','medium'],['good','good','hard']])show(`${a} v ${b} people, ${l}`,run([me(a,l),me(b,l)]));show('doubles: four ok people, easy',run([[...me('ok','easy'),...me('ok','easy')],[...me('ok','easy'),...me('ok','easy')]]));show('doubles: four good people, easy',run([[...me('good','easy'),...me('good','easy')],[...me('good','easy'),...me('good','easy')]]));show('ok v ok people, medium',run([me('ok','medium'),me('ok','medium')]));show('good v new (own levels)',run([me('good','hard'),me('new','easy')]));
show('doubles: ok+new v medium x2',run([[...me('ok','medium'),...me('new','easy')],[...cpu('medium'),...cpu('medium')]]));show('doubles, taking turns',run([[...me('ok','medium'),...me('new','easy')],[...cpu('medium'),...cpu('medium')]],{turns:true}));
show('doubles, proper scoring to 11',run([[...me('ok','medium'),...cpu('medium')],[...me('ok','medium'),...cpu('medium')]],{rally:false,to:11}));show('singles, proper scoring to 11',run([me('ok','medium'),cpu('medium')],{rally:false,to:11}));
