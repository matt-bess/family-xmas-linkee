/* quality.js: how good a picture this laptop can manage, for the court and the piano. It starts on the best and only steps down if drawing is
   what's slow. The rules are the scoreboard's (qJudge in a-core.js): a laptop saving its battery holds the browser at 30 a second however
   little there is to draw, and a rougher picture wouldn't help that. */
export const QUAL = [{ mp: 2.1, ms: 4, sh: 1 }, { mp: 2.1, ms: 2, sh: 1 }, { mp: 1.5, ms: 2, sh: 1 }, { mp: 1.1, ms: 2, sh: 1 }, { mp: 1.0, ms: 2, sh: 0 }, { mp: .7, ms: 2, sh: 0 }, { mp: .42, ms: 0, sh: 0 }];   // mp: million pixels drawn (2.1 is full 1080p; a 4K TV is still drawn at that)
const qWeight = i => QUAL[i].mp * (1 + QUAL[i].ms * .12) + .15;
/* m: what we know so far. fps: the frame rate; cost: how long a whole frame takes to draw, in milliseconds. Returns the step to use */
export function qJudge(m, i, fps, cost, now, same) { const last = QUAL.length - 1, slow = fps < 46, iv = 1000 / fps, down = () => { let j = i; do j++; while (j < last && same(i, j)); return cost > room * 2.5 && j < last ? j + 1 : j };
  if (fps > 50) m.cap = m.from = 0; else if (slow && cost < 14) m.cap = iv; const room = m.cap ? m.cap * .8 : 14.5;
  if (slow && cost > room) { m.good = 0;
    if (m.from && fps > m.from.fps * 1.12) m.from = 0;
    if (m.from && cost < iv * .8 && qWeight(i) <= qWeight(m.from.i) * .56) { const b = m.from.i; m.cap = iv; m.from = m.bad = 0; return b }
    if (++m.bad < 2 || i >= last) return i; m.bad = 0; if (m.up && now - m.up < 25) m.top = i + 1; if (!m.from && cost < iv * .8) m.from = { i, fps }; return down() }
  m.bad = 0; let j = i; do j--; while (j > m.top && same(i, j)); if (j < m.top || same(i, j) || cost * qWeight(j) / qWeight(i) > room * .85) { m.good = 0; return i } if (++m.good < 3) return i; m.good = 0; m.up = now; return j }
/* watches the frame rate two seconds at a time, and times a few whole frames when it's low or the picture could be better.
   q: { i, auto }; prOf(i): the scale step i would draw at; set(i): change to it */
export function keeper(q, { gl, prOf, set, now }) {
  const P = { n: 0, t: 0, fps: 0, cost: 0, skip: 1500, probe: 0, long: 0, p: [], m: { bad: 0, good: 0, cap: 0, top: 0, up: 0, from: 0 } }, px = new Uint8Array(4), same = (a, b) => Math.abs(prOf(a) / prOf(b) - 1) < .07 && QUAL[a].ms === QUAL[b].ms && QUAL[a].sh === QUAL[b].sh;
  return { P, start: () => P.probe && q.auto ? performance.now() : 0,
    frame(ms, a) { if (document.hidden) return; if (a) { gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); P.p.push(performance.now() - a); if (--P.probe) return; P.cost = P.p.sort((x, y) => x - y)[P.p.length >> 1]; P.p = []; const i = qJudge(P.m, q.i, P.fps, P.cost, now(), same); if (i !== q.i) { P.skip = 900; set(i) } return }
      /* one long gap is a hiccup; several in a row is a slow machine */ if (ms > 400) { if (++P.long < 4) return; ms = 400 } else P.long = 0; if (P.skip > 0) { P.skip -= ms; return } P.n++; P.t += ms; if (P.t < 2000) return; P.fps = P.n * 1000 / P.t; P.n = P.t = 0; if (q.auto && (P.fps < 46 || q.i > P.m.top)) P.probe = 5 },
    /* a new scene takes a moment to settle */ rest(ms = 1500) { P.skip = Math.max(P.skip, ms); P.n = P.t = 0 } } }
