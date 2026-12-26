/* blank-tv.js: an empty side game, to copy. It shows everything tv.js asks of a newer game (see tools/3d/WORKING.md). Never switched on for real:
   TRY=blank tools/3d/build.sh ... puts it in for the tests. The game itself: every tap on a phone drops a ball, first side to three wins. */
import { makeStage, T, PI } from "./stage.js?v=test-1798286791";
export function game(H, def) {
  const { S, hud, esc, snd, net } = H, $ = s => H.root.querySelector(s), COL = ["#19b0e6", "#f04323"]; let A = null, sides = [[], []], score = [0, 0], on = false; const g = {};
  /* ---------- the place. Called when this game's chosen, on a fresh canvas. Give back something with size(w, h), later(ms, f) and dispose(): makeStage does all three */
  g.open = async o => { A = await makeStage({ ...o, base: "gset/", free: { eye: [0, 2.6, 4.6], look: [0, .4, 0], env: "env", envM: 3 }, frame: dt => { for (const b of A.balls) { b.v -= 9.8 * dt; b.position.y += b.v * dt; if (b.position.y < .2) { b.position.y = .2; b.v *= -.4 } } } }); A.balls = [];
    const { scene } = A; scene.background = new T.Color("#0a1a2c"); const key = new T.DirectionalLight("#fff0dc", 3); key.position.set(-3, 6, 4); key.castShadow = true; scene.add(key, new T.HemisphereLight("#8fb0ff", "#4a4030", 1.2)); const t = new T.Mesh(new T.BoxGeometry(4, .2, 2), new T.MeshStandardMaterial({ color: "#8a5a33", roughness: .4 })); t.position.y = -.1; t.receiveShadow = true; scene.add(t); A.start(); return A };
  g.close = () => { A = null };                                            // the canvas is about to go
  /* ---------- sides. L: the people playing, in order. Give back two or more lists. If Linkee's draw put them on sides, keep to it */
  g.sides = L => { const s = [[], []]; L.forEach(p => { const d = H.inDraft(p); s[d >= 0 ? d % 2 : s[0].length <= s[1].length ? 0 : 1].push(p) }); s.forEach((l, i) => l.forEach(p => { p.col = COL[i] })); return s };
  /* ---------- waiting for somebody to press Start. lobby(): the page has just been cleared. refresh(): somebody's come, gone or changed something */
  g.lobby = () => { on = false; hud.insertAdjacentHTML("beforeend", `<div class="title"><p>Family Xmas</p><h1>${esc(def.n)}</h1></div><div class="set"></div>${H.scan()}<p class="hint"></p>`); g.refresh() };
  g.refresh = () => { const e = $(".set"); if (!e) return; const s = g.sides(H.players()); e.innerHTML = `<b>${esc(def.kinds.find(k => k.k === S.kind)?.n || "")}</b><span>${s.map(l => esc(H.list(l.map(p => p.name)) || "nobody yet")).join(" v ")}</span>`; $(".hint").innerHTML = s[0].length ? "<b>Tap Start on a phone</b>" : "Waiting for a phone to join" };
  /* ---------- a game. While S.screen is this game's id, everything a phone sends comes to got() */
  g.start = () => { sides = g.sides(H.players()); if (!sides[0].length) return; score = [0, 0]; on = true; S.screen = def.id; S.res = null; H.clear(); H.root.dataset.s = def.id; hud.insertAdjacentHTML("beforeend", `<div class="call"></div>`); H.call("Go!", "", "big"); H.tell() };
  g.got = (peer, m) => { if (!on || m.k !== "drop") return; const i = sides.findIndex(l => l.some(p => p.pid === peer.id)); if (i < 0) return; const b = new T.Mesh(new T.SphereGeometry(.2, 24, 16), new T.MeshStandardMaterial({ color: COL[i], roughness: .3 })); b.position.set((i ? 1 : -1) * (.4 + score[i] * .5), 2, 0); b.castShadow = true; b.v = 0; A.balls.push(b); A.scene.add(b); score[i]++; snd.play("pop"); net.send(peer, { k: "x", n: score[i] }); H.call(score.join(" – ")); if (score[i] === 3) over(i) };
  function over(i) { on = false; S.screen = def.id + "over"; const put = {}, gain = {}; sides.forEach((l, k) => l.forEach(p => { if (!p.pk) return; const a = H.xpOf(p.pk), b = a + (k === i ? 20 : 5); gain[p.pid] = [a, b]; put[p.pk] = { n: p.name, xp: b } })); H.xpSave(put); S.res = { x: 1, won: i, names: sides.map(l => H.list(l.map(p => p.name))), score, gain }; H.clear(); H.root.dataset.s = def.id + "over"; hud.insertAdjacentHTML("beforeend", `<div class="win"><p>Game!</p><h1>${esc(S.res.names[i])} win${sides[i].length > 1 ? "" : "s"}</h1><h2>${score.join(" – ")}</h2></div><p class="hint"><b>Tap Play again on a phone</b></p>`); snd.play("fanfare"); H.tell() }
  g.stop = () => { on = false; if (A) for (const b of A.balls.splice(0)) A.scene.remove(b) };             // called off, or leaving
  /* ---------- the rest is optional */
  g.state = () => ({ score });                                             // sent to every phone with everything else, as S
  g.left = pid => { if (on && !sides.flat().some(p => S.pl.some(q => q.pid === p.pid))) { g.stop(); H.home() } };                 // a phone's gone
  g.back = q => {};                                                        // or come back
  return g }
