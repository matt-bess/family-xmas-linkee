/* pickle.js: the pickleball match itself. No drawing and no phones in here, so thousands of rallies can be played through in a
   test to get the difficulty right. Units are metres and seconds. x is across the court, z along it (z > 0 is the near end), y up.
   Team 0 starts at the near end (side +1), team 1 at the far end (side -1).

   Players run by themselves. A person decides when to swing, which way, and how hard. Computer players decide the same things,
   as well or as badly as their level. Everybody goes through hit(), so nobody plays by different rules. */
export const HW = 3.05, HL = 6.705, K = 2.134, G = 9.81, BR = .037;
export const netY = x => .864 + .05 * Math.min(1, (x / HW) ** 2);
const DRAG = .34, REST = .62, SKID = .74;
const clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, lerp = (a, b, t) => a + (b - a) * t;

/* how good the computer is. sd: how far out its timing is (1 = the edge of the window); bad: chance of a plain mistake on any
   shot; aim: how often it hits away from you; pace: how hard; rate: its XP */
export const LEVELS = {
  easy: { name: "Easy", sd: .44, bad: .10, aim: .22, pace: .47, speed: 2.65, react: .42, rate: 150, smash: .30 },
  medium: { name: "Medium", sd: .32, bad: .065, aim: .52, pace: .60, speed: 3.1, react: .30, rate: 450, smash: .65 },
  hard: { name: "Hard", sd: .25, bad: .05, aim: .68, pace: .70, speed: 3.4, react: .25, rate: 850, smash: .9 }
};
/* how much help a person gets. win: half the swing window in seconds; pace: how fast the ball comes at them; fix: how far a badly
   timed shot is nudged back into the court */
/* How far from the ball's moment somebody's swings come: the middle of their last dozen, believed more the more there are of them. A telly
   can show everything up to a third of a second late, and this moves the game to meet it within a swing or two. o has bias, and raw to keep them in */
export const learn = (o, d) => { if (!o.raw) { o.raw = []; o.b0 = o.bias } const r = o.raw; r.push(d); if (r.length > 12) r.shift(); const s = [...r].sort((a, b) => a - b), n = s.length, m = n % 2 ? s[n >> 1] : (s[n / 2 - 1] + s[n / 2]) / 2; o.bias = clamp(lerp(o.b0, m, n / (n + (o.known ? 4 : 1))), -.09, .36) };
export const HELP = {
  easy: { win: .36, pace: .84, fix: .92, speed: 3.7, react: .18, min: .95 },
  medium: { win: .28, pace: 1, fix: .70, speed: 3.35, react: .23, min: .80 },
  hard: { win: .21, pace: 1.12, fix: .45, speed: 3.35, react: .24, min: .66 }
};

export const RALLY = { win0: 5, win: .93, leg0: 4, leg: .04, smash: .16, quick0: 3, quick: .06, quickMax: .80, tuneIn: .97, tuneOut: 1.03, tuneMiss: 1.10, tuneMin: .55, dbl: 1.4 };

/* a ball in flight: worked out once when it's hit, then read off at any moment */
const S = t => (1 - Math.exp(-DRAG * t)) / DRAG;
export class Path {
  constructor(p, v, t0, soft) { this.t0 = t0; this.seg = [{ t: 0, p: [...p], v: [...v] }]; this.b = []; this.net = null; let s = this.seg[0];
    for (let n = 0; n < 5; n++) { const vy = s.v[1], y = s.p[1] - BR, tb = (vy + Math.sqrt(Math.max(0, vy * vy + 2 * G * Math.max(0, y)))) / G; if (!(tb > 1e-4)) break;
      if (!this.net && s.v[2] && Math.sign(s.p[2]) !== Math.sign(s.p[2] + s.v[2] * S(tb))) { const k = -s.p[2] / s.v[2] * DRAG; if (k < 1) { const tn = -Math.log(1 - k) / DRAG; if (tn < tb) { const x = s.p[0] + s.v[0] * S(tn), yn = s.p[1] + vy * tn - G * tn * tn / 2; this.net = { t: s.t + tn, x, y: yn, over: yn - BR > netY(x) || Math.abs(x) > HW + .35 } } } }
      const e = Math.exp(-DRAG * tb), q = [s.p[0] + s.v[0] * S(tb), BR, s.p[2] + s.v[2] * S(tb)], up = soft ? .34 * (G * tb - vy) : Math.max(REST * (G * tb - vy), n ? 0 : 3.35); this.b.push({ t: s.t + tb, x: q[0], z: q[2], vy: G * tb - vy }); s = { t: s.t + tb, p: q, v: [s.v[0] * e * SKID, n ? up * .8 : up, s.v[2] * e * SKID] }; this.seg.push(s) }
  }
  /* where the ball is t seconds after it was hit */
  at(t, out = [0, 0, 0]) { let i = this.seg.length - 1; while (i > 0 && this.seg[i].t > t) i--; const s = this.seg[i], u = Math.max(0, t - s.t), k = S(u); out[0] = s.p[0] + s.v[0] * k; out[1] = Math.max(BR, s.p[1] + s.v[1] * u - G * u * u / 2); out[2] = s.p[2] + s.v[2] * k; return out }
}
/* aim a ball from p to land at (x, z) after tf seconds */
const launch = (p, x, z, tf) => { const k = S(tf); return [(x - p[0]) / k, (BR - p[1] + G * tf * tf / 2) / tf, (z - p[2]) / k] };

export class Match {
  /* o.teams: [[{id, name, human, level, hand}], […]]; o.to, o.rally (every rally scores), o.turns (doubles: strictly take turns) */
  constructor(o) {
    this.o = { to: 11, by: 2, rally: false, turns: false, cap: 0, ...o }; this.t = 0; this.rnd = o.rnd || Math.random; this.ev = o.on || (() => {});
    this.score = [0, 0]; this.pl = []; this.stats = { rallies: 0, shots: 0, longest: 0, points: [[], []] };
    o.teams.forEach((tm, i) => tm.forEach((p, j) => { const hum = !!p.human, L = LEVELS[p.level] || LEVELS.medium, h = HELP[p.level] || HELP.medium; this.pl.push({ ...p, human: hum, L, h, team: i, slot: j, hand: p.hand === -1 ? -1 : 1, x: 0, z: 0, tx: 0, tz: 0, go: 0, speed: hum ? h.speed : L.speed, react: hum ? h.react : L.react, turns: 0, tune: p.tune || 1, bias: p.bias || 0, hits: 0, wins: 0, errs: 0, face: 0, run: 0, mv: null, sw: null, st: "idle" }) }));
    this.dbl = o.teams[0].length > 1; this.side = [1, -1]; this.serveTeam = this.rnd() < .5 ? 0 : 1; if (o.first !== undefined) this.serveTeam = o.first; this.server = [0, 0]; this.num = this.dbl ? 2 : 1; this.flip = [0, 0]; this.phase = "wait"; this.wait = .6; this.shot = null; this.rallyN = 0; this.over = false; this.setup() }
  team(i) { return this.pl.filter(p => p.team === i) }
  /* which side of the court a player starts on: 1 is their own right */
  half(p) { if (!this.dbl) return this.score[this.serveTeam] % 2 ? -1 : 1; return (p.slot + this.flip[p.team]) % 2 ? -1 : 1 }
  /* right-hand side of the court for this team, as x */
  rx(team) { return this.side[team] }
  srv() { const T = this.team(this.serveTeam); return this.dbl ? T[this.server[this.serveTeam] % T.length] : T[0] }
  setup() { const s = this.srv(), st = this.serveTeam, rt = 1 - st, hs = this.half(s); this.sv = { p: s, half: hs }; const place = (p, x, z, now) => { p.tx = x; p.tz = z; p.mv = { x0: p.x, z0: p.z, t0: this.t, t1: this.t + (now ? .01 : Math.max(.5, Math.hypot(x - p.x, z - p.z) / 3.4)) }; if (now) { p.x = x; p.z = z } p.st = "ready" };
    const first = this.stats.rallies === 0 && !this.placed; this.placed = true; place(s, hs * this.rx(st) * 1.15, this.side[st] * (HL + .42), first); this.team(st).filter(p => p !== s).forEach(p => place(p, -hs * this.rx(st) * 1.5, this.side[st] * (HL - .35), first));
    /* the ball goes to the box diagonally opposite, which is the receiver's right when it comes from the server's right */
    const R = this.team(rt); let rc = R[0]; if (this.dbl) rc = R.find(p => this.half(p) === hs) || R[0]; this.rc = rc; place(rc, hs * this.rx(rt) * 1.35, this.side[rt] * (HL + .30), first); R.filter(p => p !== rc).forEach(p => place(p, -hs * this.rx(rt) * 1.5, this.side[rt] * (K + 1.6), first));
    this.phase = "ready"; this.readyAt = this.t + (first ? this.o.first0 ?? .8 : 1.25); this.rallyN = 0; this.lastHit = null; this.path = null; this.plan = null; this.hand = null; this.held = { p: s } }

  /* ---------- hitting ---------- */
  /* a swing. at: when it happened, on this clock. power 0 to 1, aim -1 to 1 (which way across the court, as x), lift 0 to 1 (a scoop) */
  swing(id, { at = this.t, power = .6, aim = 0, lift = 0, auto = false } = {}) { const p = this.pl.find(q => q.id === id); if (!p || this.over) return "no"; if (p.cool > this.t && !auto) return "no";
    if (this.phase === "ready") { if (this.sv.p !== p || this.t < this.readyAt || this.holdBall) return "no"; this.serve(p, power, aim, lift); return "serve" }
    const pn = this.plan; if (this.phase !== "rally" || !pn || pn.p !== p || pn.used) { p.cool = this.t + .25; p.sw = { t: this.t, k: "air", fore: 1 }; this.ev({ k: "air", p }); return "air" }
    const w = this.win(p), dt = at - pn.H - p.bias; if (dt < -w) { if (p.human && !auto && dt > -w - .16) learn(p, at - pn.H); p.cool = this.t + .30; p.sw = { t: this.t, k: "air", fore: pn.fore }; this.ev({ k: "early", p, dt }); return "early" } if (dt > w + .02) { if (p.human && !auto && dt < w + .3) learn(p, at - pn.H); return "late" }
    pn.used = true; if (p.human && !auto) learn(p, at - pn.H); pn.in = { e: clamp(dt / w, -1, 1), power: clamp(power), aim: clamp(aim, -1, 1), lift: clamp(lift), dt }; pn.do = Math.max(pn.H, this.t); p.sw = { t: Math.min(this.t, pn.do - .02), hit: pn.do, k: pn.Q[1] > 1.42 ? "smash" : pn.Q[1] < .42 ? "scoop" : "swing", fore: pn.fore }; return "hit" }
  /* a rally that goes on gets harder for everybody: the ball's quicker, there's less time to hit it, and legs get tired */
  win(p) { return Math.max(.055, (p.human ? p.h.win * p.tune : .30) * RALLY.win ** (Math.max(0, this.rallyN - RALLY.win0) * (this.dbl ? RALLY.dbl : 1))) }
  /* how long after the moment somebody's swing can still be on its way: a phone on the slow route, or a telly that shows things late */
  slow(p) { return p.human ? (p.lag || 0) + Math.max(0, p.bias - .05) : 0 }
  legs(p) { return p.speed * Math.max(.45, 1 - Math.max(0, this.rallyN - RALLY.leg0) * RALLY.leg) }
  serve(p, power, aim, lift) { const s = this.side[p.team], hs = this.sv.half, rt = 1 - p.team, tx0 = hs * this.rx(rt), from = [p.x + p.hand * s * .42, .72, p.z - s * .30]; let d = lerp(K + 1.15, HL - .55, clamp(power * 1.05 + lift * .1)), x = tx0 * lerp(.45, HW - .45, clamp(.5 + aim * tx0 * .5)); const bad = !p.human && this.rnd() < p.L.bad * .45; if (bad) { if (this.rnd() < .5) d = HL + .5; else d = K - .4 } else if (p.human && p.level === "hard" && power > .97) d = HL + .35;
    const tf = lerp(1.30, .98, clamp(power)) * (lift > .6 ? 1.3 : 1); this.go(p, from, x, -s * d, tf, "serve"); p.sw = { t: this.t - .10, hit: this.t, k: "serve", fore: 1 } }
  /* send the ball on its way and work out who's going to get it */
  go(p, from, x, z, tf, kind, { e = 0, q = 1, pow = .5, fault = null, pop = false } = {}) { const s = this.side[p.team]; let v = launch(from, x, z, tf), path = new Path(from, v, this.t);
    /* over the net, unless it's meant to be a mistake: lift it a little at a time */
    if (fault === "net") { let n = 0; while ((!path.net || path.net.over) && n++ < 40) { tf *= .95; v = launch(from, x, z * .8, tf); path = new Path(from, v, this.t) } if (path.net && path.net.over) { v[1] *= .4; path = new Path(from, v, this.t) } }
    else { let n = 0; const need = (kind === "drop" ? .16 : kind === "smash" ? .10 : .20) + (pop ? .55 : 0); while (path.net && path.net.y < netY(path.net.x) + need && n++ < 60) { tf *= 1.03; v = launch(from, x, z, tf); path = new Path(from, v, this.t) } }
    this.path = path; this.lastHit = p; this.held = null; this.phase = "rally"; this.nb = 0; this.netDone = false; if (kind !== "serve") this.rallyN++; else this.rallyN = 1; p.hits++; this.stats.shots++; this.shot = { kind, p, t: this.t, from, x, z, tf, e, q, pow }; p.cool = this.t + .2;
    this.ev({ k: "hit", p, kind, from, e, q, pow, n: this.rallyN }); this.recover(p, kind); this.think() }
  /* back to a sensible place after playing a shot */
  base(p) { const s = this.side[p.team]; if (!this.dbl) return [clamp((this.path ? this.path.b[0]?.x || 0 : 0) * .16, -.5, .5), s * (p.up ? K + 1.35 : HL * .80)]; const h = this.half(p) * this.rx(p.team); return [h * 1.42, s * (p.up ? K + .62 : HL * .70)] }
  recover(p, kind) { if (kind === "drop") p.up = 1; else if (kind === "lob") p.up = this.dbl ? 1 : 0; else if (kind === "serve") p.up = 0; else if (kind === "smash") p.up = 1; if (this.dbl) this.team(p.team).forEach(q => { if (q !== p && (kind === "drop" || kind === "smash")) q.up = 1 }); this.team(p.team).forEach(q => { const [x, z] = this.base(q); this.move(q, x, z, this.t + .28, q.speed * .74) }) }
  move(p, x, z, from, sp, by) { const d = Math.hypot(x - p.x, z - p.z), t0 = Math.max(this.t, from); p.mv = { x0: p.x, z0: p.z, t0, t1: by !== undefined ? Math.max(t0 + .05, by) : t0 + Math.max(.05, d / sp) }; p.tx = x; p.tz = z }
  /* who plays the next ball, when, and where from */
  think() { const h = this.lastHit, rt = 1 - h.team, s = this.side[rt], P = this.path, mustBounce = this.rallyN <= 2, T = this.team(rt); let best = null; const b1 = P.b[0], b2 = P.b[1]; this.plan = null; if (!b1 || !P.net || !P.net.over) { T.forEach(p => { const [x, z] = this.base(p); this.move(p, x, z, this.t + .3, 2) }); return }
    const inCourt = Math.abs(b1.x) <= HW + BR && Math.abs(b1.z) <= HL + BR && Math.sign(b1.z) === s;
    /* let it go if it's sailing well out, most of the time */
    const cand = this.dbl ? this.whose(T, P, mustBounce) : T; const q = [0, 0, 0];
    const hard = this.shot.kind === "smash" ? RALLY.smash * (.4 + .6 * this.shot.pow) * this.shot.q : 0; for (const p of cand) { const hum = p.human, sp = this.legs(p) * (this.o.turns && this.dbl ? 1.22 : 1); for (let t = Math.max(.25, P.net.t); t < (b2 ? b2.t : b1.t + 1) - .04; t += .0167) { const vol = t < b1.t; if (vol && (mustBounce || !inCourt && Math.abs(b1.z) > HL + .5)) continue; P.at(t, q); const y = q[1]; if (y < .22 || y > 2.12 || Math.sign(q[2]) !== s || Math.abs(q[2]) < .35) continue;
        for (const fore of [1, -1]) { const fx = q[0] - fore * p.hand * s * .52, fz = q[2] + s * .34; if (vol && Math.abs(fz) < K + .12) continue; if (Math.abs(fz) < .55) continue; const d = Math.hypot(fx - p.x, fz - p.z), need = p.react + hard + Math.max(0, d - .12) / sp, slack = t - need; let c = y > 1.42 ? .02 + Math.abs(y - 1.72) * .22 : Math.abs(y - .82) * .85; c += t * .16 + (fore < 0 ? .10 : 0) + (slack < .1 ? (.1 - slack) * 5 : 0) + d * .03; if (hum && t < p.h.min) c += (p.h.min - t) * 3.2; if (y > 1.42 && Math.abs(fz) < HL * .92) c -= .10; if (slack < -.20) c += 9 + -slack * 10; if (!best || c < best.c) best = { c, p, H: this.t + t, Q: [...q], fx, fz, fore, vol, slack, late: t } } } }
    if (!best) { T.forEach(p => this.move(p, clamp(b1.x, -HW, HW), b1.z + s * .5, this.t + p.react, p.speed)); return }
    const p = best.p; p.turns++; best.st = clamp(-best.slack / .20); best.reach = best.slack > -.20; best.w = this.win(p); this.plan = best; this.missed = best.reach ? p : null; const k = best.reach ? 1 : .62; this.move(p, lerp(p.x, best.fx, k), lerp(p.z, best.fz, k), this.t + p.react * (best.slack < .05 ? .5 : 1), p.speed, best.H - (best.slack > .3 ? .16 : .03)); T.filter(q => q !== p).forEach(q => { const [x, z] = this.base(q); this.move(q, x, z, this.t + .2, q.speed * .7) });
    if (!p.human) this.ai(p, best); else this.ev({ k: "yours", p, H: best.H, w: best.w, high: best.Q[1] > 1.42, reach: best.reach }) }
  whose(T, P, mustBounce) { if (this.o.turns) { const lt = T.slice().sort((a, b) => a.turns - b.turns || (a === this.rc ? -1 : 1)); return this.rallyN === 1 ? [this.rc] : [lt[0]] } if (this.rallyN === 1) return [this.rc]; const x = (P.b[0] ? P.b[0].x : 0), s = Math.sign(this.half(T[0]) * this.rx(T[0].team)) || 1, a = T[0], b = T[1]; if (Math.abs(x) < .55) return [a.turns <= b.turns ? a : b]; return [Math.sign(x) === s ? a : b] }

  /* ---------- the computer's mind ---------- */
  gauss() { let a = 0; for (let i = 0; i < 4; i++) a += this.rnd(); return (a - 2) * 1.73 }
  ai(p, pn) { const L = p.L, lead = this.score[p.team] - this.score[1 - p.team], ease = clamp((lead - 2) / 5) * .8, sd = L.sd * (1 + ease * .8), e = clamp(this.gauss() * sd + pn.st * .35, -.98, .98), opp = this.team(1 - p.team), s = this.side[p.team]; const R = this.rnd;
    /* where the gap is */
    let gap = 0, bw = -1; for (const x of [-.86, -.45, 0, .45, .86]) { const d = Math.min(...opp.map(q => Math.abs(q.x - x * HW))); const v = d + R() * .5; if (v > bw) { bw = v; gap = x } } const aim = R() < L.aim * (1 - ease * .6) ? gap : (R() * 2 - 1) * .55; const deep = opp.every(q => Math.abs(q.z) > K + 1.8), close = opp.some(q => Math.abs(q.z) < K + 1.5), mine = Math.abs(pn.fz); let power = clamp(L.pace + (R() - .5) * .34), lift = 0; const r = R();
    if (pn.Q[1] > 1.42) power = R() < L.smash ? .75 + R() * .25 : .5; else if (pn.st > .5) { if (r < .55) lift = 1; else power = .25 } else if (mine < K + 1.7 && r < .52) power = .16 + R() * .14; else if (deep && r < .17 + L.aim * .10) power = .15 + R() * .15; else if (close && r < .26) lift = 1;
    pn.bot = { t: pn.H + e * .10, e, aim, power, lift, bad: R() < L.bad * (1 + ease) + pn.st * .22 } }

  /* the shot a swing makes */
  play(p, pn) { const I = pn.in, s = this.side[p.team], q = [...pn.Q], rt = 1 - p.team, y = q[1], e = I.e, ae = Math.abs(e), st = pn.st || 0, hum = p.human, h = p.h, opp = this.team(rt), pace = opp.some(o => o.human) ? Math.min(...opp.filter(o => o.human).map(o => o.h.pace)) : 1.05, quick = 1 + Math.min(RALLY.quickMax, Math.max(0, this.rallyN - RALLY.quick0) * RALLY.quick);
    let kind = I.lift > .6 && y < 1.6 ? "lob" : y > 1.42 && I.power > .34 ? "smash" : I.power < .36 ? "drop" : "drive"; if (st > .6 && kind !== "lob" && kind !== "smash") kind = I.power < .36 ? "drop" : "float";
    if (hum) p.tune = clamp(p.tune * (ae < .38 ? RALLY.tuneIn : ae > .62 ? RALLY.tuneOut : 1), RALLY.tuneMin, 1.12); const good = clamp(1 - ae ** 1.7 * .85 - st * .35), mid = Math.abs(q[2]); let x = I.aim * (HW - .32), d, tf, fault = null;
    if (kind === "drive") { d = lerp(HL * .60, HL * .90, clamp((I.power - .36) / .64)); const D = Math.hypot(x - q[0], d + mid); tf = D / lerp(8.6, 13.4, clamp((I.power - .36) / .64)) / quick / pace } else if (kind === "drop") { d = lerp(K * .42, K * .95, clamp(I.power / .36)); tf = lerp(.92, 1.10, clamp((mid - 1) / 5)) / Math.sqrt(pace) } else if (kind === "lob") { d = HL * .84; tf = 1.95 } else if (kind === "smash") { d = lerp(HL * .52, HL * .80, I.power); const D = Math.hypot(x - q[0], d + mid); tf = D / lerp(12, 17, I.power) / pace } else { d = HL * .62; tf = 1.45 }
    /* poor timing: early drags it across the body, late leaves it behind; both cost length */
    const wob = (1 - good), pop = good < .62 && kind !== "lob" && kind !== "smash"; if (pop) tf *= 1 + (.62 - good) * .85; else if (hum && ae < .24 && st < .3 && (kind === "drive" || kind === "smash")) tf *= .84; x += e * p.hand * s * pn.fore * .9 * wob; if (kind !== "drop") d += (e < 0 ? 1 : -.6) * wob * (kind === "smash" || I.power > .8 ? 1.5 : .85); else d += wob * 1.1;
    if (hum) { /* pull it back into the court by as much as this player's help allows */ const lx = HW - .16, lz = HL - .22; if (Math.abs(x) > lx) x = Math.sign(x) * lerp(Math.abs(x), lx, h.fix); if (d > lz) d = lerp(d, lz, h.fix); if (ae > .86 && I.power > .72 && this.rnd() > h.fix) fault = e > 0 ? "net" : null } else if (I.bad) { const r = this.rnd(); if (r < .42) fault = "net"; else if (r < .75) d = HL + .25 + this.rnd() * .8; else x = Math.sign(x || 1) * (HW + .18 + this.rnd() * .6) } else { x = clamp(x, -(HW - .14), HW - .14); d = Math.min(d, HL - .16) }
    p.perfect = ae < .24 && st < .3; this.go(p, q, x, -s * d, tf, kind, { e, q: good, pow: I.power, fault, pop }) }

  /* ---------- time passing ---------- */
  step(dt) { if (this.over) { this.t += dt; this.walk(dt); return } this.t += dt; this.walk(dt); const t = this.t;
    /* the ball's still on its way back to the server (holdBall). There's a limit to how long anybody waits for a dog */
    if (this.phase === "ready") { if (this.holdBall) { if (t < this.readyAt + 3) return; this.holdBall = null } if (t >= this.readyAt && !this.told) { this.told = true; this.ev({ k: "toserve", p: this.sv.p }) } const p = this.sv.p; if (!p.human && t > this.readyAt + .55 + p.L.react) { const a = (this.rnd() * 2 - 1) * (.3 + p.L.aim * .6); this.told = false; this.serve(p, clamp(p.L.pace + .1 + (this.rnd() - .5) * .3), a, 0) } else if (p.human && t > this.readyAt + (this.o.autoServe || 14)) { this.told = false; this.serve(p, .5, 0, 0) } return }
    this.told = false; if (this.phase === "point") { if (t > this.wait) { if (this.won !== undefined && this.won !== null) { this.over = true; this.phase = "over"; this.ev({ k: "game", team: this.won }) } else this.setup() } return }
    if (this.phase !== "rally") return; const P = this.path, u = t - P.t0, pn = this.plan;
    if (pn && pn.bot && !pn.used && pn.reach && t >= pn.H - .12) { const b = pn.bot; pn.used = true; pn.in = { e: b.e, power: b.power, aim: b.aim, lift: b.lift, bad: b.bad }; pn.do = Math.max(pn.H, t); pn.p.sw = { t: t, hit: pn.do, k: pn.Q[1] > 1.42 ? "smash" : pn.Q[1] < .42 ? "scoop" : "swing", fore: pn.fore } }
    if (pn && pn.used && t >= pn.do) { this.plan = null; this.missed = null; if (pn.reach) { this.play(pn.p, pn); return } this.ev({ k: "stretch", p: pn.p }) }
    if (P.net && !this.netDone && u >= P.net.t) { this.netDone = true; if (!P.net.over) { /* it stops there: off the net, down, and a little way back towards whoever hit it */ const N = P.net, a = P.at(N.t - .02), b = P.at(N.t), s = this.side[this.lastHit.team]; this.ev({ k: "net", x: N.x, y: N.y }); this.path = new Path([N.x, clamp(N.y, BR + .01, netY(N.x) - .02), s * .08], [(b[0] - a[0]) * 6, -.3, s * clamp(Math.abs(b[2] - a[2]) * 4, .25, 1.1)], P.t0 + N.t, true); this.end(1 - this.lastHit.team, "net"); return } }
    while (this.nb < P.b.length && u >= P.b[this.nb].t) { if (this.nb === 1 && pn && !pn.used && pn.reach && this.slow(pn.p) && t < Math.max(pn.H + pn.w, P.t0 + P.b[1].t) + this.slow(pn.p) + .05) break; const b = P.b[this.nb++]; this.ev({ k: "bounce", x: b.x, z: b.z, n: this.nb, vy: b.vy }); if (this.nb === 1) { const h = this.lastHit, rt = 1 - h.team, s = this.side[rt], serve = this.shot.kind === "serve"; let bad = null; if (Math.sign(b.z) !== s) bad = "net"; else if (Math.abs(b.x) > HW + BR || Math.abs(b.z) > HL + BR) bad = "out"; else if (serve) { const half = this.sv.half * this.rx(rt); if (Math.abs(b.z) < K) bad = "kitchen"; else if (Math.sign(b.x) !== Math.sign(half) && Math.abs(b.x) > BR) bad = "box" } if (bad) { this.end(rt, bad); return } } else if (this.nb === 2) { this.end(this.lastHit.team, "win"); return } } }
  walk(dt) { for (const p of this.pl) { const m = p.mv, x0 = p.x, z0 = p.z; if (m && this.t >= m.t0) { const k = clamp((this.t - m.t0) / (m.t1 - m.t0)), e = k * k * (3 - 2 * k) * .55 + k * .45; p.x = lerp(m.x0, p.tx, e); p.z = lerp(m.z0, p.tz, e); if (k >= 1) p.mv = null } p.vx = dt ? (p.x - x0) / dt : 0; p.vz = dt ? (p.z - z0) / dt : 0 } }

  /* ---------- points ---------- */
  end(team, why) { const h = this.lastHit, st = this.serveTeam; this.phase = "point"; this.plan = null; this.stats.rallies++; this.stats.longest = Math.max(this.stats.longest, this.rallyN); (this.lens = this.lens || []).push(this.rallyN); if (why === "win") h.wins++; else h.errs++; const mp = this.missed; if (mp && mp.human && why === "win") mp.tune = Math.min(1.12, mp.tune * RALLY.tuneMiss); this.missed = null; let scored = false, side = false;
    if (this.o.rally) { this.score[team]++; scored = true; if (team !== st) { this.serveTeam = team; side = true; if (this.dbl) this.server[team] = this.score[team] % 2 ? this.pick(team, -1) : this.pick(team, 1) } }
    else if (team === st) { this.score[team]++; scored = true; if (this.dbl) this.flip[team] ^= 1 } else if (this.dbl && this.num === 1) { this.num = 2; this.server[st] ^= 1 } else { side = true; this.serveTeam = team; this.num = 1; if (this.dbl) this.server[team] = this.pick(team, 1) }
    const [a, b] = this.score, top = Math.max(a, b); this.won = null; if (top >= this.o.to && (Math.abs(a - b) >= this.o.by || this.o.cap && top >= this.o.cap)) this.won = a > b ? 0 : 1; this.wait = this.t + (this.won !== null ? 1.5 : this.o.gap || 2.7); this.pl.forEach(p => { p.up = 0 });
    this.ev({ k: "point", team, why, scored, side, by: h, n: this.rallyN, score: [a, b], game: this.won !== null, gp: this.won === null && this.gamePoint() }) }
  /* which of a team's two players is standing on the given side */
  pick(team, half) { const T = this.team(team), i = T.findIndex(p => this.half(p) === half); return i < 0 ? 0 : i }
  gamePoint() { const o = this.o, st = this.serveTeam; for (const i of [0, 1]) { if (!o.rally && i !== st) continue; const a = this.score[i] + 1, b = this.score[1 - i]; if (a >= o.to && (a - b >= o.by || o.cap && a >= o.cap)) return i + 1 } return 0 }
  /* the ball now, for drawing. It hangs a moment at the bat while a person has the chance to hit it, which also hides the time a
     swing takes to get here from the phone */
  ball(out = [0, 0, 0]) { if (this.phase === "ready" || !this.path) { const p = this.sv.p, s = this.side[p.team]; out[0] = p.x + p.hand * s * .40; out[1] = .86; out[2] = p.z - s * .30; return out } let u = this.t - this.path.t0; const pn = this.plan; if (pn && pn.p.human && pn.reach && this.t > pn.H) { const o = this.t - pn.H, w = pn.w + this.slow(pn.p), a = Math.min(o, w) * .28; u = pn.H - this.path.t0 + (o <= w ? a : Math.min(o, a + (o - w) * 2.4)) } else if (this.hang) u -= this.hang; return this.path.at(u, out) }
}

/* ---------- XP: chess-style, starting from nothing. 1,000 is a pro ---------- */
export const PRO = 1000;
export function xpAfter(xp, opp, won, margin = 0) { const e = 1 / (1 + 10 ** ((opp - xp) / 400)), k = won ? 96 + margin * 3 : 52, d = Math.round(k * ((won ? 1 : 0) - e)); return Math.max(0, xp + (won ? Math.max(6, d) : Math.min(-2, d))) }
