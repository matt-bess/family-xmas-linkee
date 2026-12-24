  /* ---------- between cards ----------
     A few seconds after a card's finished with, it slides away and the shelves go up: everybody's down on the rug to dance, throw things and
     play with Marley until the next card's dealt (Matt, 24 Dec). The scores shrink to a row of little letters over each team's head. */
  const rest = { on: false, t: 0, el: null };
  const restOK = () => (S.phase === "won" || S.phase === "dead") && !!S.key && S.rest !== false && !hh.on && !fin.on && !party.on && !party.busy && !(S.steal && !S.steal.given) && MD.name !== "steal";
  /* how long the finished card stays up: long enough to see who won it, a bit longer to read the answers nobody got, longest for a photo */
  const restMs = () => S.turned === "photo" ? 7 : S.phase === "won" ? 3.4 : 6.5;
  /* who won it can change while everybody's down here: a Right taken back, or a Wrong that was right after all */
  const restWho = () => { const w = S.phase === "won" && rows.get(S.winner); return w ? `<b style="--c:${w.t.col}">${o.esc(w.t.name)}</b> won it` : "Nobody got it" };
  function restStep(dt) { if (rest.on) { if (!restOK()) { restStop(); return } const h = restWho(); if (rest.el && rest.who !== h) { rest.who = h; rest.el.querySelector("span").innerHTML = h } return } const w = S.phase === "won" && rows.get(S.winner); if (!restOK() || mo.name || w && (w.flying || w.hold === S.key && !w.landed)) { rest.t = 0; return } if ((rest.t += dt) > restMs()) restStart() }
  function restStart(fast) { if (rest.on) return; rest.on = true; const c = card(), x0 = c.p.x, z0 = c.p.rz; stop(c.tw); elTo = 0; rest.elA = elA; if (fast) c.g.visible = false; else { c.tw = tween(820, e => { c.p.x = lerp(x0, -W * .5 - L.cw * .8, e); c.p.rz = lerp(z0, .16, e) }, { ease: x => x * x * (2.2 - 1.2 * x), end: () => { if (rest.on) c.g.visible = false } }); o.sfx("whoosh") } roomView(true, fast); calmDown(); restPanel(); Q.next = clock.t + rnd(5, 9) }
  function restStop(fast) { if (!rest.on) return; rest.on = false; rest.t = 0; if (rest.el) { const e = rest.el; rest.el = null; e.classList.remove("on"); setTimeout(() => e.remove(), 600) } const c = card();
    /* the same card back again (a Right taken back, a head to head, Marley on the prowl). A head to head's just hidden it, though, so there its
       words and pictures stay away: they'd hang in front of the players all the way through */
    if (S.key && c.key === S.key) { stop(c.tw); c.g.visible = true; elTo = hh.on ? 0 : 1; const x0 = c.p.x, z0 = c.p.rz; if (fast) { c.p.x = L.cx; c.p.rz = 0 } else c.tw = tween(760, e => { c.p.x = lerp(x0, L.cx, e); c.p.rz = lerp(z0, 0, e) }) } else { c.p.x = L.cx; c.p.rz = 0 }
    if (!(S.phase === "none" || S.phase === "lobby") && !party.on) roomView(false, fast); calmDown() }
  function restPanel() { const e = rest.el = document.createElement("div"), l = String(S.link || "").trim(); e.className = "restp"; e.innerHTML = `<p>The link was</p><h3>${o.esc(l || "?")}</h3><span>${rest.who = restWho()}</span><em>Grab your phones! Dance, throw something, call Marley over.</em>`; root.appendChild(e); requestAnimationFrame(() => requestAnimationFrame(() => e.classList.add("on"))) }
