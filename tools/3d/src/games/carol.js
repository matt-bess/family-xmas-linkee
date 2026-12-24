/* carol.js: judging the carols. One Part for each person playing: what they should have tapped, what they did, and what it's worth.
   No drawing, sound or phones in here, so thousands of songs can be played through in a test to get the difficulty right.
   Times are seconds on the recording's own clock. A note is [time, lane, how long to hold it, star phrase (0 for none), its own pitch]. */
const clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x;
/* win: how far out a tap can be and still count; gold: how close is perfect */
export const CLV = { easy: { name: "Easy", win: .175, gold: .070, lanes: 3, xp: .6, worth: 10000 }, medium: { name: "Medium", win: .140, gold: .055, lanes: 4, xp: 1, worth: 12500 }, hard: { name: "Hard", win: .110, gold: .045, lanes: 4, xp: 1.4, worth: 15000 } };
export const STAR = [.10, .28, .52, .76, .97], PWR = 9;           // share of a tidy score each star needs; seconds of Marley power from a full meter
const PTS = { perfect: 100, good: 75, ok: 50 };

export class Part {
  constructor({ chart, lv = "easy", bias = 0, sure = false, on = () => {} }) { this.L = CLV[lv] || CLV.easy; this.lv = lv; this.ev = on; this.n = chart.notes.map((x, i) => ({ i, t: x[0], l: x[1], h: x[2] || 0, s: x[3] || 0, m: x[4] || 0, st: 0 })); this.bias = bias; this.score = 0; this.streak = 0; this.best = 0; this.hits = 0; this.gold = 0; this.missed = 0; this.meter = 0; this.pow = 0; this.t = -9; this.hold = {}; this.from = 0; this.ph = {}; this.alive = true; this.cheer = .5; this.raw = []; this.sure = sure; /* notes with clear air either side in their own lane: there's no mistaking which one a tap was meant for */ const la = {}; for (const x of this.n) { const p = la[x.l]; x.gap = p ? x.t - p.t : 9; if (p) p.after = x.gap; x.after = 9; la[x.l] = x }
    for (const x of this.n) if (x.s) (this.ph[x.s] = this.ph[x.s] || { n: 0, got: 0, bad: false }).n++; /* a tidy run through: every note good, the multiplier building up, no Marley power */ let k = 0; this.par = this.n.reduce((a, x) => a + PTS.good * Part.mult(k++) + x.h * 40, 0) || 1; /* so nobody loses for choosing an easier level, a tidy run is worth much the same on all of them */ this.k = this.L.worth / this.par }
  /* how far out a tap can be. A bit more to begin with, until we know how late this telly runs */
  get w() { return this.L.win + (this.sure ? 0 : Math.max(0, .09 - this.raw.length * .018)) }
  /* A telly can show its picture and play its sound late, sometimes by a quarter of a second, and then everybody's taps are late together. So
     how far out each tap is gets noted, whether it counted or not. Once the last few agree with each other, the game moves to meet them */
  learn(l, t) { let b = null, bd = 9; for (let i = Math.max(0, this.from - 8); i < this.n.length; i++) { const x = this.n[i]; if (x.t > t + .15) break; if (x.l !== l || x.t < t - .46 || x.gap < .6 || x.after < .6 || x.lt) continue; const d = Math.abs(t - x.t - this.bias); if (d < bd) { bd = d; b = x } }
    if (!b) return; b.lt = 1; const r = this.raw; r.push(t - b.t); if (r.length > 7) r.shift(); if (r.length < 4) return; const s = [...r].sort((a, c) => a - c), n = s.length, med = n % 2 ? s[n >> 1] : (s[n / 2 - 1] + s[n / 2]) / 2, sp = s[Math.ceil(n * .75) - 1] - s[Math.floor(n * .25)]; if (sp > .10) return;
    const was = this.bias; if (Math.abs(med - was) > .045) this.bias = clamp(was + (med - was) * .85, -.10, .42); if (!this.sure || this.bias !== was) { this.sure = true; this.ev({ k: "timing", bias: this.bias }) } }
  static mult(s) { return s >= 30 ? 4 : s >= 20 ? 3 : s >= 10 ? 2 : 1 }
  get mult() { return Part.mult(this.streak) * (this.pow > 0 ? 2 : 1) }
  get shown() { return Math.round(this.score * this.k / 5) * 5 }
  get stars() { const r = this.score / this.par; return STAR.filter(x => r >= x).length }
  /* a finger down in a lane at time t */
  tap(l, t) { this.learn(l, t); const T = t - this.bias, w = this.w; let b = null; for (let i = this.from; i < this.n.length; i++) { const x = this.n[i]; if (x.t > T + w) break; if (x.st || x.l !== l) continue; const d = Math.abs(T - x.t); if (d <= w && (!b || d < Math.abs(T - b.t) - .02)) b = x }
    if (!b) { /* nothing there. Near a note but in the wrong lane counts as fluffing it; a stray tap in a gap costs nothing on easy */ const near = this.n.some((x, i) => i >= this.from && !x.st && Math.abs(T - x.t) < w * .8); if (this.lv !== "easy" && near) this.trip(); this.ev({ k: "stray", l, near }); return "stray" }
    const d = T - b.t, a = Math.abs(d); this.bias = clamp(this.bias + d * .10, -.10, .42); b.st = 1; b.d = d; const q = a <= this.L.gold ? "perfect" : a <= this.L.win * .68 ? "good" : "ok"; this.streak++; this.best = Math.max(this.best, this.streak); this.hits++; if (q === "perfect") this.gold++; const up = Part.mult(this.streak) > Part.mult(this.streak - 1), pts = PTS[q] * this.mult; this.score += pts; this.alive = true; this.cheer = clamp(this.cheer + .045); if (b.h) this.hold[l] = { x: b, to: b.t + b.h, at: Math.max(T, b.t) };
    if (b.s) { const p = this.ph[b.s]; p.got++; if (p.got === p.n && !p.bad) { this.meter = Math.min(1, this.meter + .5); this.ev({ k: "phrase", meter: this.meter }) } } this.ev({ k: "hit", x: b, q, d, pts, up, l }); return q }
  /* and up again */
  lift(l, t) { const h = this.hold[l]; if (!h) return; delete this.hold[l]; const T = Math.min(t - this.bias, h.to); this.held(h, T); this.ev({ k: "lift", l, x: h.x, full: T > h.to - .16 }) }
  held(h, T) { if (T > h.at) { const p = (T - h.at) * 40 * this.mult; this.score += p; h.at = T } }
  trip() { const s = this.streak; this.streak = 0; if (s >= 10) this.ev({ k: "trip", s }) }
  /* Marley power: everything counts double while it lasts */
  power() { if (this.pow > 0 || this.meter < .5) return false; this.pow = this.meter * PWR; this.powN = this.pow; this.meter = 0; this.ev({ k: "power", secs: this.pow }); return true }
  step(t) { const dt = Math.max(0, Math.min(.2, t - this.t)); this.t = t; const T = t - this.bias - (this.lag || 0); if (this.pow > 0) { this.pow = Math.max(0, this.pow - dt); if (!this.pow) this.ev({ k: "powerEnd" }) }
    for (const l in this.hold) { const h = this.hold[l]; this.held(h, Math.min(T, h.to)); if (T >= h.to) { delete this.hold[l]; this.score += 25 * this.mult; this.ev({ k: "held", l: +l, x: h.x }) } }
    while (this.from < this.n.length) { const x = this.n[this.from]; if (x.st) { this.from++; continue } if (T <= x.t + this.w + .012) break; x.st = 2; this.missed++; this.alive = false; this.cheer = clamp(this.cheer - .055); if (x.s) this.ph[x.s].bad = true; this.trip(); this.ev({ k: "miss", x }); this.from++ }
    /* anything further on that's gone by (two notes together, one hit) */
    for (let i = this.from; i < this.n.length && this.n[i].t < T - this.w - .012; i++) { const x = this.n[i]; if (!x.st) { x.st = 2; this.missed++; this.alive = false; if (x.s) this.ph[x.s].bad = true; this.trip(); this.ev({ k: "miss", x }) } } }
  result() { const n = this.n.length; return { score: this.shown, stars: this.stars, hits: this.hits, n, gold: this.gold, best: this.best, pc: Math.round(this.hits / n * 100) } }
}
/* points towards your rank: more for more stars and a harder level, less the nearer you are to the top */
export const carolXP = (xp, stars, lv) => { const g = [0, 4, 9, 18, 30, 45][stars] * (CLV[lv]?.xp || 1) * clamp(1.15 - xp / 1500, .15, 1); return xp + Math.round(g) };
