/* blank-pad.js: the phone's half of the empty game (see blank-tv.js). P has everything a phone screen needs: P.root to draw in, P.send(m) to tell the TV
   something, P.buzz(ms), P.pock(), P.T(ms) to turn this phone's time into the TV's, P.S for the latest news from the TV */
export function pad(P, def) {
  const g = {}, { esc } = P;
  /* the middle of the waiting screen, under the choice of singles or teams. s.ppl: everybody, with t for their side */
  g.lobby = s => `<div class="card line"><ul>${s.ppl.filter(p => !p.t).map(li).join("")}</ul><i>v</i><ul>${s.ppl.filter(p => p.t).map(li).join("")}</ul></div>`; const li = p => `<li style="--c:${p.c}" class="${p.p === P.pid ? "you" : ""}">${esc(p.n)}</li>`;
  /* playing: draw the whole screen once. data-a="quit" on a button gives the usual "tap again to stop" */
  g.play = s => { P.root.innerHTML = `<div class="gate"><h1>${esc(P.me.name)}</h1><h2 id="bn">0</h2><button class="go" data-a="drop">Drop one</button><button class="lnk" data-a="quit">Stop</button></div>` };
  g.click = (a, v, el) => { if (a === "drop") { P.send({ k: "drop" }); P.pock(); P.buzz(20) } };                  // any data-a the usual ones don't use
  g.msg = m => { const e = P.$("#bn"); if (e) e.textContent = m.n };                                               // {k: "x", ...} from the TV
  g.state = s => {};                                                                                              // fresh news from the TV while playing
  g.quit = () => { const e = P.$("[data-a=quit]"); if (e) e.textContent = "Tap again to stop" };                   // first tap on quit
  g.leave = () => {};                                                                                             // tidy up: listeners, timers
  g.over = s => { const r = s.res || {}, me = s.you; return `<h1>${me.on ? r.won === me.t ? "You won!" : "So close!" : esc(r.names?.[r.won] || "") + " won"}</h1><p>${(r.score || []).join(" – ")}</p>${P.xpLine(r.gain && r.gain[P.pid], me.col)}` };
  return g }
