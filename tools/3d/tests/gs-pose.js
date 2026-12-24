await until(()=>ph(1,()=>__pad.S&&__pad.view==='lobby'),30000,'lobby 1');await wait(900);
const V=[[.30,1.95,.95,-.25],[.10,1.75,1.45,0],[.55,1.35,1.15,.1],[.15,1.50,1.25,.25],[-.05,2.05,1.15,.25],[.75,1.05,.85,0]];for(let i=0;i<V.length;i++){await tv(v=>{window.__PO=v},V[i]);await wait(1300);await snap('v'+i,['tv'])}
