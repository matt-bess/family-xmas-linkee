/* the demo: one shared store, three real screens in frames, two made-up teams, and a director who can run the show */
(function () {
  "use strict";
  var Q = new URLSearchParams(location.search), data = {}, subs = [], wins = {}, LAG = +(Q.get("lag") || 60);
  var hub = window.__hub = { data: data, wins: wins, log: [], stall: {}, lag: function () { return new Promise(function (r) { setTimeout(r, LAG) }) }, join: function (n, w) { wins[n] = w },
    write: function (path, o, merge, who) { var c = o === null ? null : JSON.parse(JSON.stringify(o)); return hub.lag().then(function () { if (merge) { if (!data[path]) { var e = new Error("no doc"); e.code = "not-found"; throw e } for (var k in c) data[path][k] = c[k] } else if (c === null) delete data[path]; else data[path] = c; hub.log.push([Date.now(), who, path]); fire(path); if (path === "game/state") setTimeout(duelBots, 0) }) },
    listen: function (p, fn, who) { var s = { p: p, fn: fn, who: who, off: false }; subs.push(s); setTimeout(function () { fn() }, LAG); return function () { s.off = true } } };
  function fire(path) { subs = subs.filter(function (s) { var w = wins[s.who]; return !s.off && w && !w.closed && (!s.win || s.win === w) }); subs.forEach(function (s) { if (hub.stall[s.who]) return; if (s.p === path || (s.p.slice(-1) === "/" && path.indexOf(s.p) === 0)) setTimeout(function () { try { s.fn() } catch (e) { console.error(e) } }, LAG) }) }
  /* made-up cards: none of these are in the family's box */
  var C = [];
  C.push(
    { id: "d1", n: 1, level: 1, link: "Bells", clue: "Ding dong!", q: ["What sort of animal wears one so the birds hear it coming?", "Which Disney fairy sprinkles pixie dust?", "What do you call the round, heavy gym weight with a handle on top?", "What does the big clock at Westminster do on the hour?"], a: ["Cat", "Tinker Bell", "Kettlebell", "Chime (accept Bong)"] },
    { id: "d2", n: 2, level: 2, link: "Hats", clue: "Quit while you're a head", q: ["Which game is played on a lawn with jacks and woods?", "What does a magician pull a rabbit out of?", "Which city is the capital of Panama?", "What do cyclists strap on for safety?"], a: ["Bowls (Bowler)", "Top hat", "Panama City", "Helmet"] },
    { id: "d3", n: 3, level: 2, link: "Coats", clue: "Wrap up warm", q: ["What do decorators put on before the gloss?", "Which soldier wears khaki and might be called a Tommy?", "Joseph had an amazing one in many of these. Many what?", "Which bear came from Peru in a blue one?"], a: ["Undercoat", "Trench (coat)", "Colours", "Paddington"] },
    { id: "d4", n: 4, level: 1, type: "picture", link: "Robin", clue: "Cock of the walk at Christmas", q: ["", "", "", ""], p: [{ e: "🦇🦸‍♂️" }, { e: "🏹🌳💰" }, { e: "🎄✉️🐦" }, { e: "🛺3️⃣" }], a: ["Batman's sidekick", "Robin Hood", "Christmas card bird", "Reliant Robin"] },
    { id: "d5", n: 5, level: 2, link: "Star", clue: "Top of the tree", q: ["What five-armed creature lives in a rock pool?", "Which films feature Yoda and Darth Vader?", "Which coffee chain has a green mermaid on its cups?", "What did the wise men follow?"], a: ["Starfish", "Star Wars", "Starbucks", "Star of Bethlehem"] },
    { id: "d6", n: 6, level: 1, link: "Snow", clue: "It's all white", q: ["What do children lie down and flap their arms to make?", "Which drop is the first flower of the year?", "Who lived with seven dwarfs?", "What clears the road in a blizzard?"], a: ["Angels", "Snowdrop", "Snow White", "Plough"] });
  C.forEach(function (c) { data["cards/" + c.id] = c });
  data["config/join"] = { code: "DEMO" }; ["demo:qm", "demo:tv", "demo:p1", "demo:p2", "demo:p3", "demo:p4"].forEach(function (n) { data["members/" + n] = { code: "DEMO", at: 1 } });
  /* made-up players */
  var cast = { elf: ["Elvie", { s: 0, h: 9, hc: 7, e: 3, l: 1, b: 2, m: 1, t: 0, tc: 2, j: 0, x: 4, z: 0, w: 0 }], snow: ["Frosty", { s: 1, h: 8, hc: 10, e: 4, m: 1, n: 1, x: 2, tc: 1, j: 1, z: 1, w: 2 }], ging: ["Ginger", { s: 0, h: 2, hc: 7, e: 1, b: 1, f: 3, m: 1, n: 1, j: 5, z: 2, w: 2 }], robin: ["Robyn", { s: 4, h: 6, hc: 0, e: 0, l: 1, g: 4, gc: 4, m: 1, j: 7, x: 3, z: 1, w: 1 }], deer: ["Rudi", { s: 6, h: 11, hc: 0, e: 0, b: 1, m: 1, n: 1, t: 4, j: 2, z: 2, w: 1 }], holly: ["Holly", { s: 2, h: 13, hc: 1, e: 1, l: 1, b: 2, m: 0, t: 0, tc: 0, j: 4, z: 0, w: 0 }], noel: ["Noel", { s: 5, h: 12, hc: 0, e: 0, b: 1, f: 2, g: 1, gc: 5, m: 1, n: 1, j: 3, z: 1, w: 2 }], carol: ["Carol", { s: 1, h: 4, hc: 11, e: 4, l: 1, g: 2, gc: 6, m: 1, j: 6, x: 5, tc: 4, z: 0, w: 1 }], nick: ["Nick", { s: 3, h: 3, hc: 1, e: 1, b: 1, f: 1, m: 2, n: 2, t: 1, j: 1, z: 2, w: 1 }] };
  Object.keys(cast).forEach(function (id) { data["voices/a_" + id] = { name: cast[id][0], av: cast[id][1] } });
  var bots = [{ id: "tb", name: "Mince Spies", col: 2, voice: "santa", pl: ["ging", "robin"] }, { id: "tc", name: "Sleigh Queens", col: 1, voice: "opera", pl: ["deer"] }], T0 = Date.now();
  function frame(el, name, src) { var f = document.createElement("iframe"); f.name = "demo:" + name; f.setAttribute("allow", "autoplay; fullscreen"); f.allowFullscreen = true; f.src = src || "index.html"; document.getElementById(el).appendChild(f); return f }
  function ls(n, k, v) { try { localStorage.setItem("demo:" + n + ":" + k, JSON.stringify(v)) } catch (e) {} }
  var G = function () { return data["game/state"] }, sleep = function (ms) { return new Promise(function (r) { setTimeout(r, ms) }) };
  var gm = function () { return wins["demo:qm"] && wins["demo:qm"].__game }, act = function (k, v) { var g = gm(); g && g.act(k, v) };
  hub.buzz = function (id, late) { var g = G(); if (g && (g.phase === "q" || g.phase === "back")) hub.write("buzzes/" + id, { round: g.round, deal: g.deal, at: Date.now() + (late || 0) }, false, id) };
  hub.throwIt = function (from, k, to) { if (data["teams/" + from]) hub.write("teams/" + from, { rx: { k: k, to: k === "cheer" ? null : to, at: Date.now() } }, true, from) };
  hub.gm = gm; hub.act = act; hub.bots = bots;
  /* the made-up players take part in head to heads; The Sprockers' phone is yours unless the demo is playing by itself */
  var dk = "";
  function duelBots() { var g = G(), D = g && g.duel; if (hub.nobots || !D || !(g.phase === "won" || g.phase === "dead")) return; var key = D.id + D.ph + D.r; if (key === dk) return; dk = key; var R = Math.random, len = D.r + 2, still = function () { var n = G(), d = n && n.duel; return d && d.id === D.id && d.ph === D.ph && d.r === D.r };
    var say = function (id, o, ms) { setTimeout(function () { if (still() && data["teams/" + id]) hub.write("teams/" + id, { du: Object.assign({ id: D.id, r: D.r, at: Date.now() }, o) }, true, id) }, ms) };
    var p1 = function (sel, type, ms, y) { setTimeout(function () { var w = wins["demo:p1"]; if (!still() || !w || w.closed) return; var e = w.document.querySelector(sel); if (e) e.dispatchEvent(type === "click" ? new w.MouseEvent("click", { bubbles: true }) : new w.PointerEvent(type, { bubbles: true, cancelable: true, clientX: 190, clientY: y || 600, pointerId: 1, isPrimary: true })) }, ms) };
    var step = Math.max(430, 660 - D.r * 45), show = 600 + len * step + 250;
    Object.keys(D.who).forEach(function (id, i) { if ((D.out || []).indexOf(id) >= 0) return; var mine = id === "ta" && wins["demo:p1"]; if (mine && !auto && !hub.allbots) return;
      if (D.ph === "pick") { var t = 7200 + i * 700 + R() * 900; mine ? p1('[data-act="hhrdy"]', "click", t) : say(id, { rdy: D.who[id] || 1, r: 0 }, t) }
      else if (D.ph === "go" && D.g === "clock") { var v = Math.round(1e4 + (R() + R() - 1) * 1900); mine ? p1(".hhstop", "pointerdown", 3000 + v) : say(id, { v: v }, 3000 + v) }
      else if (D.ph === "go" && D.g === "lights") { var ok = R() < (D.r < 3 ? .86 : .55), k = ok ? len : R() * len | 0; if (mine) for (var j = 0; j <= Math.min(k, len - 1); j++) p1(".hhpad button:nth-child(" + ((j < k ? D.seq[j] : (D.seq[j] + 2) % 6) + 1) + ")", "pointerdown", show + 700 + j * 620); else say(id, { v: k, ms: 2000 + R() * 2600 | 0 }, show + 1600 + R() * 2800) }
      else if (D.ph === "go") { var early = R() < .1, q = 230 + R() * 380 | 0, now = 700 + D.dl[D.r - 1]; if (mine) { p1(".hhball", "pointerdown", now - 500, 620); p1("#hh", "pointermove", now + q, 520) } else say(id, { v: early ? "early" : q }, early ? now - 400 : now + q) } }) }
  var auto = Q.get("auto") !== "0", run = 0;
  Promise.resolve().then(function () {
    data["voices/a_index"] = { ids: Object.keys(cast) };
    try { Object.keys(localStorage).filter(function (k) { return k.indexOf("demo:") === 0 }).forEach(function (k) { localStorage.removeItem(k) }) } catch (e) {}
    var F = window.DEMO_FRAMES || [["tv", "tv"], ["ph", "p1"], ["qm", "qm"]], P = [{ id: "ta", name: "The Sprockers", col: 0, voice: "elf", pl: ["elf", "snow"] }].concat(bots);
    F.forEach(function (f) { var n = f[1], i = +n.slice(1) - 1; if (/^qm/.test(n)) ls(n, "lk_role", "host"); else if (/^tv/.test(n)) ls(n, "lk_role", "board"); else if (Q.get("fresh") !== "1" && P[i]) { var t = P[i]; ls(n, "lk_role", "team"); ls(n, "lk_team", t); ls(n, "lk_voice", t.voice); data["teams/" + t.id] = { name: t.name, col: t.col, voice: t.voice, pl: t.pl, at: T0 + i, vat: T0, cat: T0 } } });
    F.forEach(function (f) { data["members/demo:" + f[1]] = { code: "DEMO", at: 1 }; frame(f[0], f[1], f[2]) }); hub.ready = true; if (auto) show(++run) });
  document.getElementById("auto").onclick = function () { auto = !auto; this.classList.toggle("on", auto); this.textContent = auto ? "Playing by itself" : "Play by itself"; if (auto) show(++run); else act("hhset", "1") };
  document.getElementById("full").onclick = function () { var f = document.querySelector("#tv iframe"); (f.requestFullscreen || f.webkitRequestFullscreen || function () {}).call(f) };
  async function show(me) { var on = function () { return auto && run === me }, w = async function (ms) { await sleep(ms); if (!on()) throw 0 }; try {
    while (!gm() || !gm().G && !hub.ready) await w(200); await w(1500); if (!G() || G().phase === "over") { act("start"); await w(1200) } act("hhset", "0"); var hn = 0;
    for (var i = 0; i < bots.length; i++) { var b = bots[i]; if (!data["teams/" + b.id]) { await w(i ? 2600 : 5200); await hub.write("teams/" + b.id, { name: b.name, col: b.col, voice: b.voice, pl: b.pl, at: Date.now(), vat: Date.now(), cat: Date.now() }, false, b.id) } }
    await w(3800); var turn = 0;
    while (on()) { var g = G(); if (!g) { await w(300); continue } if (g.phase === "over") { await w(24000); act("start"); await w(5000); continue }
      if (g.phase === "lobby" || g.phase === "won" || g.phase === "dead") { if (g.phase !== "lobby") await w(9500); if (g.phase !== "lobby" && turn % 2 === 1 && Object.keys(g.teams).length > 1) { act("duel", ["clock", "lights", "draw"][hn++ % 3]); await w(3000); while (G().duel && !G().duel.given) await w(400); await w(3500) } act("deal"); await w(g.cr ? 6500 : 4200) }
      act("flip"); await w(2600); var ids = Object.keys(G().teams), n = 1 + (turn % 3), done = false; for (var k = 0; k < 4 && !done; k++) { act("next"); await w(3800); if (Math.random() < .5) { var o = ids.filter(function (x) { return x !== "ta" }); hub.throwIt(o[Math.random() * o.length | 0], ["sprout", "snow", "pie", "sats", "pud", "cheer"][Math.random() * 6 | 0], ids[Math.random() * ids.length | 0]) } if (k === n) { var who = ids[turn % ids.length], nx = ids[(turn + 1) % ids.length]; hub.buzz(who); if (turn % 2) hub.buzz(nx, 300); await w(6200); if (!G().buzzer) continue; if (turn % 2) { act("wrong"); await w(7600); if (G().buzzer) act("right"); else { hub.buzz(nx); await w(5600); act("right") } } else act("right"); done = true } }
      if (!done) { act("clue"); await w(4000); act("dead") } turn++; await w(1500) } } catch (e) { if (e) console.error(e) } }
})();
