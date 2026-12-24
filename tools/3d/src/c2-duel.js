
  /* ---------- head to head: one player from every team, in the spotlight ----------
     The page tells us where the round has got to (D.ph: pick, go, show, done); this stages it. */
  const hh = { on: false, id: null, over: null, key: "", k: 0, D: null, ps: [], el: null, sign: null, ready: false };
  const hhE = (tag, cls, html) => { const d = document.createElement(tag); d.className = cls; if (html !== undefined) d.innerHTML = html; return d };
  const hhGlow = (g, v) => { g.inU.uB.value = g.picU.uB.value = v };
  const hhRay = (c, ms) => { const a = rayU.uC.value.clone(), b = new T.Color(c); rayGl = 1; stop(hh.rt); hh.rt = tween(ms, e => rayU.uC.value.lerpColors(a, b, e)) };
  const hhMsg = (t, cls = "") => { if (!hh.el) return; const m = hh.el.querySelector(".hhm"); m.className = "hhm " + cls; m.innerHTML = t; m.style.animation = "none"; void m.offsetWidth; m.style.animation = "" };
  const hhHead = (a, b) => { if (!hh.el) return; if (a !== undefined) hh.el.querySelector("h1").innerHTML = a; if (b !== undefined) hh.el.querySelector(".hhs").innerHTML = b };
  /* everyone in a row across the middle; the game with the big sign sits a little lower */
  function hhArena(ms = 760) { const n = hh.ps.length, low = hh.D.g === "lights", eyes = low && hh.eyes, how = hh.D.ph === "pick", R = Math.min(H * (eyes ? .072 : low ? .122 : how ? .134 : .165), W * .86 / (n * 2.3)), y = H * (eyes ? -.218 : low ? -.010 : how ? .042 : .005);
    /* (while they're reading how to play, everyone's a bit smaller and higher up, to leave room for it along the bottom) */ const z = 300 * PX.v, pz = persp(z);
    hh.ps.forEach((p, i) => { const g = p.g, x = (i - (n - 1) / 2) * R * 2.3; p.r.hero = true; p.r.homing = false; p.r.hk = (p.r.hk | 0) + 1; g.hero = [x * pz, (y - R * 1.36) * pz, z, R * (g.kind === "fig" ? .91 : 1) * pz]; stop(g.htw); const h0 = g.h; g.htw = tween(ms, e => { g.h = lerp(h0, 1, e) }, { ease: EASE.back, delay: i * 90 }); g.swirl(1.2); hhGlow(g, 1.2); p.x = x; if (p.el) { p.el.style.left = (W / 2 + x * 1.04) + "px"; p.el.style.top = (H / 2 - (y - R * 1.36) * 1.04 + H * .034) + "px"; p.el.style.width = R * 2.2 + "px" } }) }
  /* the sign to copy: as big as the telly allows and properly lit up while the pattern's showing, then small again at the top (Matt, 24 Dec:
     "bigger and brighter"). Behind each letter there's a glow in its own colour */
  const hhGlowG = new T.PlaneGeometry(1, 1), hhCols = slotCols.map((c, i) => i === 3 ? new T.Color("#dfe8f2") : c.clone().lerp(new T.Color("#ffffff"), .10));
  function hhSign(big, ms = 560) { const z = 260 * PX.v, pz = persp(z), cap = Math.min(W * (big ? .9 : .74) / SIGN.w, H * (big ? .372 : .138)) * pz, y = H * (big ? -.112 : .214) * pz; let s = hh.sign; const put = () => { s.m.scale.setScalar(s.cap); s.g.position.set(-s.w / 2, s.y0, z) };
    if (!s) { s = hh.sign = new Sign(cap); s.snap = true; s.y0 = y; s.u.uC = { value: hhCols }; s.u.uDim.value = 2.0; s.u.uOff.value = .16; put(); s.glow = SLOTS.map((_, i) => { const m = new T.Mesh(hhGlowG, new T.MeshBasicMaterial({ map: glow, color: hhCols[i].clone().multiplyScalar(1.7), transparent: true, opacity: 0, blending: T.AdditiveBlending, depthWrite: false })); m.position.set(SIGN.cx[i], .5, -.16); m.scale.set(2.3, 2.6, 1); m.renderOrder = 4; m.visible = false; s.m.add(m); s.parts.push(m); return m }); s.g.scale.setScalar(.001); tween(420, e => s.g.scale.setScalar(Math.max(.001, e)), { ease: EASE.back }); stage.add(s.g); return s }
    const c0 = s.cap, y0 = s.y0; if (Math.abs(c0 - cap) < 1) return s; stop(s.tw); s.tw = tween(ms, e => { s.cap = lerp(c0, cap, e); s.y0 = lerp(y0, y, e); put() }, { ease: EASE.io || EASE.out }); return s }
  /* how long they've got to copy it, running down */
  const hhBar = ms => { if (!hh.el) return; hh.el.querySelector(".hhbar")?.remove(); if (ms) { const b = hhE("div", "hhbar", "<i></i>"); b.firstChild.style.animationDuration = ms + "ms"; hh.el.appendChild(b) } };
  function hhBuild(D) { const el = hh.el = hhE("div", "hh", `<p class="hhk">Head to head</p><h1>${o.esc(D.n)}</h1><p class="hhs">${o.esc(D.s)}</p><div class="hhm"></div>`); el.dataset.g = D.g; root.appendChild(el);
    hh.ps.forEach(p => { p.el = hhE("div", "hhp", `<b>${o.esc(p.name)}</b><span>${p.name === p.team ? "&nbsp;" : o.esc(p.team)}</span><em></em>`); p.el.style.setProperty("--c", p.col); el.appendChild(p.el) });
    const st = hhE("ol", "hhow", (D.how || []).map(s => `<li>${o.esc(s)}</li>`).join("")); el.appendChild(st) }
  /* the instructions: all three while everybody gets ready; in Copy the lights they stay, with the one you're on lit up */
  const hhHow = (v, on) => { const e = hh.el && hh.el.querySelector(".hhow"); if (!e) return; e.classList.toggle("on", !!v); [...e.children].forEach((x, i) => x.classList.toggle("now", i === on)) }
  const hhLabel = (p, t, k = "") => { if (!p.el) return; const e = p.el.querySelector("em"), s = t + "|" + k; if (e.dataset.s === s) return; e.dataset.s = s; e.innerHTML = t; e.className = k; e.style.animation = "none"; void e.offsetWidth; e.style.animation = "" };
  function hhPeople(D) { return D.ps.map(p => { const r = rows.get(p.id); return r && { ...p, r, g: r.globes[Math.min(p.gi, r.globes.length - 1)] } }).filter(Boolean) }

  function duel(D) {
    if (!D) { if (hh.on) end(); hh.id = null; return }
    if (hh.over === D.id || fin.on) return;
    if (hh.id !== D.id) { hh.id = D.id; hh.D = D; hh.key = ""; hhStart(D); return }
    if (!hh.on) return;
    /* the winning tap was taken back: set the table again and carry on from there */
    if (hh.ready && hh.D.ph === "done" && D.ph !== "done") { hh.D = D; hh.key = ""; hhStart(D); return }
    /* somebody swapped in for a teammate */
    if (hh.ready) hhPeople(D).forEach(n => { const p = hh.ps.find(q => q.id === n.id); if (p && p.g !== n.g) { homeGlobes(p.r); p.g = n.g; p.name = n.name; p.el.querySelector("b").textContent = n.name; p.el.querySelector("span").textContent = n.name === n.team ? "\u00a0" : n.team; if (qs.on) qsSeat(p, hh.ps.indexOf(p), 700); else hhArena(700) } });
    hh.D = D; if (hh.ready) { if (qs.on && qs.g && D.ph === "pick" && qs.cn !== D.cn) { qsLay(D); qsDrop(0) } hhMarks(D); hhStep(D) } }
  const hhStep = D => { if (D.ph !== "pick" && D.g !== "lights" && D.g !== "shot" && hh.ready && !hh.big && D.ph === "go") { hh.big = true; hhArena(520) } const key = D.ph + ":" + D.r + (D.g === "shot" ? ":" + D.rr + (D.rk ? "k" : "") + ":" + D.un : ""); if (key === hh.key) return; hh.key = key; hhBar(0); (D.ph === "pick" ? hhPick : D.ph === "go" ? hhGo : D.ph === "rps" ? qsRps : D.ph === "show" ? hhShowR : hhDone)(D) };
  function hhStart(D) { const late = D.ph !== "pick" || D.age > 9000, k = begin("hh"); hh.k = k; hh.on = true; hh.ready = hh.big = false; hh.ps = hhPeople(D); if (hh.ps.length < 1) { hh.over = D.id; end(); return }
    if (D.ph === "done") { hh.over = D.id; end(); return }
    hideCard(true); setMood({ all: .22, blur: 2.6, key: .75, bulb: .55 }); look(0, 0, .04);
    const arena = () => { if (!is(k)) return; hh.ps = hhPeople(hh.D); hhBuild(hh.D); if (hh.D.g === "shot") qsArena(hh.D, late); else { hhRay("#5d2aa6", 160); rayTo = .96; hhArena() } hh.ready = true; o.sfx("sparkle"); hhMarks(hh.D); hhStep(hh.D) };
    if (late) { arena(); return }
    o.sfx("roll"); o.big && o.big("hh", 500); flash("#b48cff", .4, 500); bigWord("HEAD TO HEAD!", WM.goldw, { y: H * .05, w: .84, h: .24, ms: 1750, stag: 42 });
    /* the spin: every team's globes flicker like a fruit machine, slow down, and stop on one person each */
    later(2150, () => { if (!is(k)) return; const T0 = []; let t = 0, d = 75; while (t < 2300) { T0.push(t); t += d; d *= 1.15 } const N = T0.length; setMood({ all: .16 }); if (D.g === "shot") for (const r of rows.values()) if (!D.ps.some(p => p.id === r.id)) { r.dimTo = .18; r.globes.forEach(g => hhGlow(g, .22)) }
      T0.forEach((at, s) => later(at, () => { if (!is(k)) return; o.sfx("tick"); const last = s === N - 1; hhPeople(hh.D).forEach(p => { const n = p.r.globes.length, gi = p.r.globes.indexOf(p.g), j = n > 1 ? (((gi - (N - 1 - s)) % n) + n) % n : 0; p.r.globes.forEach((g, i) => { const on = i === j && (n > 1 || s % 2 === (N - 1) % 2); hhGlow(g, on ? 1.65 : .30); if (on) g.hop.kick(last ? 240 : 55) }); if (last) { p.r.kick({ y: 90 }); const v = p.g.g.position; sparks(26, v.x, v.y + 60 * p.r.s, v.z + 40, { sp: 420, s: 18 }) } }); if (last) { o.sfx("dock"); shake(.3) } }));
      later(T0[N - 1] + 850, arena) }) }

  function hhPick(D) { hhHead(o.esc(D.n), D.g === "lights" ? "" : o.esc(D.s)); hhMsg(D.g === "shot" ? "" : "Grab your team's phone!"); hhHow(true) }
  /* little marks under each globe as phones report in */
  function hhMarks(D) { D.ps.forEach(n => { const p = hh.ps.find(q => q.id === n.id); if (!p || !p.el) return; p.name = n.name; const out = D.out.includes(n.id), res = D.res[n.id] || {}; p.g.frost = out && !D.sd && !D.nsd || n.in === "early" ? 1 : 0; if (out && (D.sd || D.nsd)) { if (!p.away) { p.away = true; hhGlow(p.g, .32) } hhLabel(p, hhPips(res)); return }
      if (D.g === "shot" && D.ph !== "pick") { const left = D.c[n.id]; hhLabel(p, D.ph === "rps" ? D.rk ? "" : n.rp ? "Picked!" : "Choosing…" : D.ph === "done" ? D.win === n.id ? "Down in one!" : "So close" : left > 0 ? left + (left === 1 ? " coin to go" : " to go") : "For the shot!", D.ph !== "rps" && D.ph !== "done" && left <= 0 || D.ph === "done" && D.win === n.id || n.rp && D.ph === "rps" && !D.rk ? "h-ok" : ""); return }
      if (D.ph === "pick") { hhLabel(p, n.rdy ? "Ready" : D.nofaces.includes(n.id) ? "Pick your player" : "Get ready…", n.rdy ? "h-ok" : ""); if (!n.rdy) p.rd = 0; else if (!p.rd) { p.rd = 1; o.sfx("pop"); p.g.hop.kick(170) } }
      else if (D.ph === "go") { const got = n.in !== undefined && n.in !== null;
        if (D.g === "clock") { if (got) { if (p.mk !== D.r) { p.mk = D.r; p.g.hop.kick(210); hhGlow(p.g, 1.35); o.sfx("thunk") } hhLabel(p, "Stopped", "h-ok") } else hhLabel(p, "…") }
        else if (D.g === "lights") { if (got) { const ok = n.in >= D.len; if (p.mk !== D.r) { p.mk = D.r; o.sfx(ok ? "chime" : "ice"); p.g.hop.kick(ok ? 200 : 60); if (!ok) p.g.tilt.kick(5) } hhLabel(p, ok ? "Got it!" : `${Math.max(0, n.in)} of ${D.len}`, ok ? "h-ok" : "h-no") } else hhLabel(p, hhPips(res)) }
        else { if (n.in === "early") { if (p.mk !== D.r) { p.mk = D.r; o.sfx("ice"); p.g.tilt.kick(-6) } hhLabel(p, "Too soon!", "h-no") } else if (got) { if (p.mk !== D.r) { p.mk = D.r; p.g.hop.kick(200); hhNow() } hhLabel(p, "Thrown!", "h-ok") } else hhLabel(p, hhPips(res)) } } }) }
  const hhPips = r => `<i class="pips">${Array.from({ length: hh.D && hh.D.need || 2 }, (_, i) => i + 1).map(i => `<u class="${(r.p | 0) >= i ? "on" : ""}"></u>`).join("")}</i>`;
  let hhNowR = 0; const hhNow = () => { if (hhNowR === hh.D.r) return; hhNowR = hh.D.r; o.sfx("beat", { on: false }); o.sfx("bang"); flash("#8dffb0", .8, 420); hhRay("#1f9a45", 160); shake(.6); hhMsg("Now!", "m-now") };

  const hhWhen = (ms, f) => manual ? later(ms, f) : setTimeout(f, ms);
  function hhGo(D) { const k = hh.k, r = D.r, w0 = D.wait | 0, ok = () => is(k) && hh.D.r === r && hh.D.ph === "go"; if (D.g !== "lights") hhHow(false); if (D.g === "shot") { qsGo(D); return } hh.ps.forEach(p => { p.g.swirl(.6) });
    if (D.g === "clock") { hhHead(o.esc(D.n), "Closest to 10 seconds wins"); hhMsg("Get ready", "m-sm"); ["3", "2", "1"].forEach((t, i) => hhWhen(w0 + i * 1000, () => { if (ok()) { hhMsg(t, "m-big"); o.sfx("thunk"); shake(.15) } })); hhWhen(w0 + 3000, () => { if (ok()) { hhMsg("Go!", "m-big"); o.sfx("chime"); flash("#ffffff", .35, 300) } }); hhWhen(w0 + 4300, () => ok() && hhMsg("No counting out loud", "m-sm"));
      hhWhen(w0 + 6000, () => { if (!ok()) return; o.sfx("whoosh"); hhRay("#071a3a", 700); rayGl = .12; rayTo = 1; setMood({ all: .03, blur: 3, key: .10, bulb: .1, tk: 0 }); hh.ps.forEach(p => { if (p.mk !== D.r) hhGlow(p.g, .17) }); hh.el.classList.add("h-dark"); hhMsg("Is it 10 yet?", "m-sm") });
      /* noises to put everyone off */
      const put = ["join", "pop", "flip", "tick", "whoosh", "tick"]; let t = w0 + 7100; for (let i = 0; i < 9; i++) { const n = put[Math.random() * put.length | 0]; later(t, () => ok() && o.sfx(n)); t += rnd(650, 1500) } }
    else if (D.g === "lights") { hh.el.classList.remove("h-dark"); hh.eyes = true; hh.el.classList.add("h-eyes"); hhHow(false); hhRay("#120a2c", 420); rayGl = .25; setMood({ all: .05, key: .16 }); const s = hhSign(true); hhArena(560); for (let i = 0; i < 6; i++) s.set(i, false);
      hhHead("Copy the lights", D.sd ? `Sudden death: ${D.len} new letters` : `Round ${r} of ${D.of}: ${D.len} letters`); hhMsg("Watch the lights", "m-sm"); if (D.sd) hhSudden();
      D.seq.slice(0, D.len).forEach((i, j) => { const at = w0 + D.lead + j * D.step; hhWhen(at, () => { if (ok()) { s.set(i, true, true); o.sfx("bulb", { i }) } }); hhWhen(at + D.step * .68, () => { if (is(k) && hh.sign) hh.sign.set(i, false, true) }) });
      hhWhen(w0 + D.showMs, () => { if (!ok()) return; hh.eyes = false; hh.el.classList.remove("h-eyes"); hhSign(false); hhArena(560); hhRay("#5d2aa6", 300); rayGl = 1; setMood({ all: .22, key: .75 }); hhMsg("Now copy it on your phone!"); hhHow(true, 1); o.sfx("chime"); hhBar(D.lim) }) }
    else { hhNowR = 0; hhRay("#17305e", 160); setMood({ all: .14 }); hhHead("Quick draw", D.sd ? `Sudden death: ${D.its}` : `Round ${r} of ${D.of}: ${D.its}`); if (D.sd) hhSudden(); hhMsg("Wait for it…"); o.sfx("beat", { on: true }); hh.ps.forEach(p => { p.g.frost = 0 }); hhWhen(w0 + 700 + D.dl[r - 1], () => ok() && hhNow()) } }

  /* level at the end: whoever wins the next round wins it */
  const hhSudden = () => { o.sfx("bang"); shake(.4); flash("#ff5a3c", .5, 500); bigWord("SUDDEN DEATH!", WM.red, { y: H * .03, w: .80, h: .22, ms: 1500, stag: 34, z: 420 }) }, hhDraws = D => later(1500, () => { if (!is(hh.k) || !D.nsd || hh.D.ph !== "show") return; hhMsg("It's a draw!", ""); o.sfx("roll") });
  /* what happened in a round of quick draw: the quickest pelts everyone else */
  function hhPelt(D) { o.sfx("beat", { on: false }); const w = hh.ps.find(p => p.id === D.rw); hh.ps.forEach(p => { const x = D.res[p.id] || {}; hhLabel(p, x.v === "early" ? "Too soon!" : typeof x.v === "number" ? (x.v / 1000).toFixed(2) + " sec" : "Too slow", (p === w ? "h-ok" : "h-no") + " m-t") });
    if (!w) { hhMsg("Nobody!", "m-sm"); return } hhMsg(o.esc(w.name) + "!", ""); w.g.hop.kick(260); w.g.swirl(1.2); const a = w.g.g.position.clone(); a.y += w.g.hero[3] * 1.4; a.z += w.g.hero[3];
    hh.ps.forEach((p, i) => { if (p !== w) later(260 + i * 90, () => is(hh.k) && throwAt(D.it || "snow", p.r, null, { gl: p.g, from: a })) });
    later(1500, () => { if (is(hh.k)) hh.ps.forEach(p => { const x = D.res[p.id] || {}; hhLabel(p, hhPips(x), "") }) }) }
  /* how a round of copy the lights came out: how long everybody took, then who's won how many */
  function hhCopied(D) { const w = hh.ps.find(p => p.id === D.rw); hhHow(true, 2); hh.ps.forEach(p => { const x = D.res[p.id] || {}; hhLabel(p, x.ok ? (x.t / 1000).toFixed(1) + " sec" : `${x.v | 0} of ${D.len}`, (p === w ? "h-ok" : x.ok ? "" : "h-no") + " m-t") }); if (!w) { hhMsg("Nobody!", "m-sm"); o.sfx("aww", { v: .6 }); return } hhMsg(o.esc(w.name) + "!", ""); o.sfx("sparkle"); w.g.hop.kick(260); w.g.swirl(1.2); later(1700, () => { if (is(hh.k)) hh.ps.forEach(p => hhLabel(p, hhPips(D.res[p.id] || {}), "")) }) }
  function hhShowR(D) { hhDraws(D); if (D.g === "lights") hhCopied(D); else hhPelt(D) }

  /* the result, then the letter */
  function hhDone(D) { const k = hh.k; hh.el.classList.remove("h-dark"); if (D.g !== "shot") { hhRay("#5d2aa6", 260); rayTo = .96; setMood({ all: .22, blur: 2.6, key: .9, bulb: .8 }) } hh.ps.forEach(p => hhGlow(p.g, 1.2)); o.sfx("beat", { on: false });
    if (D.g === "shot") qsWin(D); else if (D.g === "clock") { hhHead("And the closest to 10 is…", ""); hhMsg(""); o.sfx("roll"); const off = p => { const v = (D.res[p.id] || {}).v; return typeof v === "number" ? Math.abs(v - 1e4) : 1e9 }, l = hh.ps.slice().sort((a, b) => off(b) - off(a)); l.forEach(p => hhLabel(p, "…")); l.forEach((p, i) => later(900 + i * 1000, () => { if (!is(k)) return; const v = (D.res[p.id] || {}).v; hhLabel(p, typeof v === "number" ? (v / 1000).toFixed(2) : "Missed it", (p.id === D.win ? "h-ok" : "h-no") + " m-t"); o.sfx("thunk"); p.g.hop.kick(180); shake(.12) })) }
    else if (D.g === "draw") hhPelt(D); else if (D.g === "lights") hhCopied(D); else hhMsg("");
    later(D.winMs, () => { if (!is(k)) return; hhHow(false); if (!D.win) { hhHead("Nobody!", "No letter this time"); hhMsg(""); o.sfx("fizzle"); later(1800, () => { if (is(k)) { hh.over = D.id; end() } }); return }
      const w = hh.ps.find(p => p.id === D.win); if (!w) { hh.over = D.id; end(); return }
      const x = D.res[w.id] || {}; hhHead(o.esc(w.name) + " wins!", w.name === w.team ? "" : "for " + o.esc(w.team)); hhMsg(""); if (D.g === "clock" && typeof x.v === "number") hhHead(undefined, `${Math.abs(x.v - 1e4) < 5 ? "Bang on!" : (Math.abs(x.v - 1e4) / 1000).toFixed(2) + " seconds out"}${w.name === w.team ? "" : ", for " + o.esc(w.team)}`);
      hh.ps.forEach(p => { if (p !== w) { p.el && p.el.classList.add("bye"); homeGlobes(p.r) } }); const z = 330 * PX.v, pz = persp(z), R = H * (w.g.kind === "fig" ? .166 : .185), h0 = w.g.hero.slice(), h1 = [0, (H * -.024 - R * 1.36) * pz, z, R * pz]; tween(620, e => { for (let i = 0; i < 4; i++) w.g.hero[i] = lerp(h0[i], h1[i], e) }, { ease: EASE.back }); w.el.classList.add("bye"); w.g.frost = 0; w.g.crownDance = clock.t + 4.5; w.g.swirl(1.3); hh.ps.forEach(p => { if (p !== w && p.g.mood) p.g.mood("sad", 4) });
      hhRay("#c98a12", 160); flash("#ffd27a", .6, 600); shake(.5); o.sfx("fanfare"); confetti(170, 0, -H * .2, 260, { up: 1700, spread: 1300 }); o.wag && o.wag();
      /* which letter? round and round the sign, slowing down */
      later(2200, () => { if (!is(k)) return; const s = hhSign(false, 300), L2 = SLOTS.indexOf(D.l); for (let i = 0; i < 6; i++) s.set(i, false); hhHead("And the letter is…", ""); hh.el.classList.add("h-up"); o.sfx("roll");
        const T0 = []; let t = 0, d = 70; while (t < 2000) { T0.push(t); t += d; d *= 1.16 } const N = T0.length; T0.forEach((at, j) => later(at, () => { if (!is(k)) return; const i = (((L2 - (N - 1 - j)) % 6) + 6) % 6, last = j === N - 1; for (let q2 = 0; q2 < 6; q2++) s.set(q2, q2 === i, last); o.sfx("bulb", { i }); if (last) { o.sfx("dock"); shake(.4); hhHead(D.lname.replace(/^the /, "The ") + "!", ""); const v = new T.Vector3(); s.slotPos(i, v); toStage(v); sparks(60, v.x, v.y, v.z, { sp: 700, s: 22 }) } })) });
      later(D.letterMs - D.winMs, () => { if (!is(k)) return; const r = rows.get(D.win), from = new T.Vector3(); hh.sign.slotPos(SLOTS.indexOf(D.l), from); toStage(from); r.hhold = D.l; r.hhT = clock.t + 9; const cap = hh.sign.cap; hh.over = D.id; end(); award(r, D.l, 1, { from, size: cap }) }) }) }
  function hhClean() { hh.on = hh.ready = false; qsClean(); stop(hh.rt); rayGl = 1; o.sfx("beat", { on: false }); if (hh.el) { const e = hh.el; hh.el = null; e.classList.add("bye"); setTimeout(() => e.remove(), 420) } if (hh.sign) { const s = hh.sign; hh.sign = null; stage.remove(s.g); s.dispose() } hh.ps.forEach(p => { p.g.frost = 0 }); hh.ps = []; hh.eyes = false }
