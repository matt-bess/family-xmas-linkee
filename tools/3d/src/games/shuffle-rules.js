/* shuffle-rules.js: how the stones slide, bump and fall, and how shuffleboard is scored. No pictures in here, so tests/ssim.mjs can play
   thousands of games in Node. Metres and seconds. x: across the board, 0 in the middle; y: how far down it, 0 at the near end, L at the far end.
   A whole shot is worked out the moment it's let go and written down as a film (shoot()), so the TV knows what's coming: it can slow down
   for a near miss, pick a camera, or show it again. */
export const B = { L: 5.2, W: .62, R: .036, Y0: .30, D3: .24, D2: .48, DF: 1.22 };             // D3, D2, DF: how far the lines are from the far end
/* how deep each of the nine squares is in three in a row (all three rows fit in the scoring end) */
export const GY = .36;
export const Y3 = B.L - B.D3, Y2 = B.L - B.D2, YF = B.L - B.DF, XM = B.W / 2 - B.R - .008;
export const K = { A: .62, E: .93, MU: .10, CURL: .058, W0: 4.6, DT: 1 / 240, FPS: 120 };           // A: how quickly they slow; CURL: how much spin bends them
const clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, R2 = B.R * 2;

/* how hard, 0 to 1, to how fast. GOOD's a perfect length on an empty board; somebody's ordinary flick is .55 (NORM), which lands safely a bit short of
   that, so going for the 3 takes a little more, and risks the edge. It's steep on purpose (Matt, 24 Dec: "a small throw needs to be shorter,
   long really long, so trickier"): a gentle flick stops well short of the scoring end, and a big one sails off it */
export const NORM = .55, GOOD = .595, reach = p => { const q = clamp(p, 0, 1) - GOOD; return Math.max(.35, B.L - B.D3 * .9 - B.Y0 + 8.6 * q + 4 * q * q * q) }, speed = p => Math.sqrt(2 * K.A * reach(p));
/* help: a flick that's a bit out is brought nearer to a good one. Hard ones are left alone, because they're usually meant */
/* dead: how much a flick can curve, in radians, before it counts as spin */
export const HELP = { easy: { p: .58, a: .30, x: .5, dead: .17 }, medium: { p: .80, a: .60, x: 0, dead: .11 }, hard: { p: 1, a: 1, x: 0, dead: .07 } };
/* the spin's in the flick. pts: the finger's way up the screen, [x, y] in pixels, y downwards. A curve through them all gives how much it turned on the
   way, to the right (+) or left; and the way it set off, which is where the stone's sent. own: how much this person's thumb always turns */
export function curl(pts, help = "easy", own = 0) {
  const h = HELP[help] || HELP.easy, a = pts[0], z = pts[pts.length - 1], H = a && z ? a[1] - z[1] : 0, none = { s: 0, turn: 0, lean: H > 0 ? Math.atan2(z[0] - a[0], H) : 0 }; if (pts.length < 5 || H < 40) return none;
  let n = 0, S1 = 0, S2 = 0, S3 = 0, S4 = 0, X0 = 0, X1 = 0, X2 = 0; for (const [x, y] of pts) { const s = (a[1] - y) / H, q = x - a[0], s2 = s * s; n++; S1 += s; S2 += s2; S3 += s2 * s; S4 += s2 * s2; X0 += q; X1 += q * s; X2 += q * s2 }
  /* x = c0 + c1 s + c2 s² */ const D = n * (S2 * S4 - S3 * S3) - S1 * (S1 * S4 - S3 * S2) + S2 * (S1 * S3 - S2 * S2); if (Math.abs(D) < 1e-9) return none;
  const c1 = (n * (X1 * S4 - S3 * X2) - X0 * (S1 * S4 - S3 * S2) + S2 * (S1 * X2 - X1 * S2)) / D, c2 = (n * (S2 * X2 - X1 * S3) - S1 * (S1 * X2 - X1 * S2) + X0 * (S1 * S3 - S2 * S2)) / D, turn = Math.atan2(c1 + 2 * c2, H) - Math.atan2(c1, H), d = turn - own, w = clamp((Math.abs(d) - h.dead) / .50), s = Math.sign(d) * w;
  return { s, turn, lean: none.lean - clamp(d, -.8, .8) / 2 * Math.min(1, w * 4) } }
/* (goals: how hard a perfect one would be. There can be a few, like the rows of squares in three in a row; it's helped towards the nearest) */
export const near = (p, goals) => goals && goals.length ? goals.reduce((a, b) => Math.abs(b - p) < Math.abs(a - p) ? b : a) : GOOD;
export const steady = (p, h, goals) => { const g = near(p, goals), q = p - g, k = (HELP[h] || HELP.easy).p, w = clamp((Math.abs(q) - .20) / .16); return clamp(g + q * (k + (1 - k) * w), 0, 1) };
/* how hard it has to be to stop at y */
export const pTo = y => { let a = .02, b = 1; for (let i = 0; i < 22; i++) { const m = (a + b) / 2; B.Y0 + reach(m) < y ? a = m : b = m } return (a + b) / 2 };

/* a stone. on: 1 on the board, 2 gone over the edge, 3 taken off because it fell short */
export const stone = (side, who, x = 0, y = B.Y0) => ({ side, who, x, y, vx: 0, vy: 0, a: 0, w: 0, s: 0, on: 1 });
const still = o => o.vx === 0 && o.vy === 0;

/* two stones meet: they bounce apart, and rub a little, which passes some of the spin on */
function knock(p, q) {
  const dx = q.x - p.x, dy = q.y - p.y, d = Math.hypot(dx, dy) || 1e-9, nx = dx / d, ny = dy / d, vn = (p.vx - q.vx) * nx + (p.vy - q.vy) * ny; if (vn <= 0) return 0;
  const j = (1 + (vn < .05 ? .4 : K.E)) * vn / 2; p.vx -= j * nx; p.vy -= j * ny; q.vx += j * nx; q.vy += j * ny;
  const tx = -ny, ty = nx, vt = (p.vx - q.vx) * tx + (p.vy - q.vy) * ty + (p.w + q.w) * B.R, f = clamp(vt / 6, -K.MU * j, K.MU * j); p.vx -= f * tx; p.vy -= f * ty; q.vx += f * tx; q.vy += f * ty; const dw = 2 * f / B.R; p.w -= dw; q.w -= dw; p.s *= .3; q.s = clamp(-q.w / 14, -.3, .3); return vn }

/* move everything on by dt, stopping at each bump on the way so nothing can pass through anything else */
function slide(S, dt, hit) {
  let left = dt; const n = S.length;
  for (let g = 0; g < 40 && left > 1e-9; g++) {
    let t = left, any = false;
    for (let i = 0; i < n; i++) { const p = S[i]; if (p.on !== 1) continue; const sp = still(p); for (let j = i + 1; j < n; j++) { const q = S[j]; if (q.on !== 1 || sp && still(q)) continue; const dx = q.x - p.x, dy = q.y - p.y, vx = q.vx - p.vx, vy = q.vy - p.vy, b = dx * vx + dy * vy; if (b >= 0) continue; const c = dx * dx + dy * dy - R2 * R2; if (c <= 1e-9) { t = 0; any = true; continue } const a = vx * vx + vy * vy, h = b * b - a * c; if (h < 0) continue; const u = (-b - Math.sqrt(h)) / a; if (u <= t) { t = Math.max(0, u); any = true } } }
    if (t > 0) for (const p of S) if (p.on === 1) { p.x += p.vx * t; p.y += p.vy * t }
    left -= t; if (!any) break;
    /* a knock can pass along a row of touching stones, so go round until nothing's still pushing */
    for (let k = 0; k < 12; k++) { let more = false; for (let i = 0; i < S.length; i++) { const p = S[i]; if (p.on !== 1) continue; for (let j = i + 1; j < S.length; j++) { const q = S[j]; if (q.on !== 1) continue; const dx = q.x - p.x, dy = q.y - p.y; if (dx * dx + dy * dy > R2 * R2 + 1e-7) continue; const v = knock(p, q); if (v > 0) { hit && v > .015 && hit(i, j, v, (p.x + q.x) / 2, (p.y + q.y) / 2); if (v > 1e-4) more = true } } } if (!more) break } } }

function step(S, dt, on = {}) {
  slide(S, dt, on.hit);
  /* a hair's breadth of overlap left by rounding is taken out, moving the one that's moving */
  for (let i = 0; i < S.length; i++) for (let j = i + 1; j < S.length; j++) { const p = S[i], q = S[j]; if (p.on !== 1 || q.on !== 1 || still(p) && still(q)) continue; const dx = q.x - p.x, dy = q.y - p.y, d = Math.hypot(dx, dy), o = R2 - d; if (o > 0 && d > 0) { const m = still(p) ? 0 : still(q) ? 1 : .5; p.x -= dx / d * o * m; p.y -= dy / d * o * m; q.x += dx / d * o * (1 - m); q.y += dy / d * o * (1 - m) } }
  for (let i = 0; i < S.length; i++) { const p = S[i]; if (p.on !== 1) continue; const v = Math.hypot(p.vx, p.vy); if (v > 0) { const n = v - K.A * dt; if (n <= 0) { p.vx = p.vy = p.w = 0; on.rest && on.rest(i) } else { const k = n / v, c = K.A * K.CURL * p.s * 2 * dt / v; let vx = p.vx * k, vy = p.vy * k; p.vx = vx + vy * c; p.vy = vy - vx * c; const m = n / (Math.hypot(p.vx, p.vy) || 1); p.vx *= m; p.vy *= m; p.w *= Math.max(0, 1 - K.A * dt / v * .9) } } else p.w = 0; p.a += p.w * dt; if (Math.abs(p.x) > B.W / 2 || p.y > B.L || p.y < 0) { p.on = 2; on.off && on.off(i, p) } } }

/* one shot, from letting go to everything coming to rest. S: the stones already there (they're changed); shot: {side, who, x, ang, s: spin -1 to 1, v}
   Gives back { T, n, x: positions (three numbers for each stone in each frame: x, y, turn), on, ev: what happened and when } */
export function shoot(S, shot, film = true) {
  const p = stone(shot.side, shot.who, clamp(shot.x, -XM, XM)); p.vx = Math.sin(shot.ang || 0) * shot.v; p.vy = Math.cos(shot.ang || 0) * shot.v; p.s = clamp(shot.s || 0, -1, 1); p.w = -p.s * K.W0; S.push(p);
  const n = S.length, me = n - 1, ev = [], X = [], O = [], every = Math.round(1 / K.DT / K.FPS), keep = film ? () => { for (const q of S) { X.push(q.x, q.y, q.a); O.push(q.on) } } : () => {}; let t = 0, k = 0; const last = {};
  const on = { hit(i, j, v, x, y) { const id = i * 100 + j, o = last[id]; if (o && t - o.t < .02) { o.v = Math.max(o.v, v); return } ev.push(last[id] = { t, k: "hit", i, j, v, x, y }) }, off(i, q) { ev.push({ t, k: "off", i, x: q.x, y: q.y, vx: q.vx, vy: q.vy, w: q.w, end: q.y > B.L ? 1 : 0 }) }, rest(i) { ev.push({ t, k: "rest", i }) } };
  keep(); while (t < 30) { step(S, K.DT, on); t += K.DT; if (++k % every === 0) keep(); if (S.every(q => q.on !== 1 || still(q))) break } if (k % every) keep();
  for (const q of S) q.w = 0;
  /* anything that isn't clear of the foul line comes off */
  S.forEach((q, i) => { if (q.on === 1 && q.y - B.R < YF) { q.on = 3; ev.push({ t, k: "short", i }) } });
  return { T: t, n, me, x: Float32Array.from(X), on: Uint8Array.from(O), ev, fps: K.FPS } }

/* the way a stone would go with nothing in its path: a list of [x, y] */
export function path(shot, gap = .12) { const p = stone(0, 0, clamp(shot.x, -XM, XM)); p.vx = Math.sin(shot.ang || 0) * shot.v; p.vy = Math.cos(shot.ang || 0) * shot.v; p.s = clamp(shot.s || 0, -1, 1); const o = [[p.x, p.y]], S = [p]; let g = 0; while (p.on === 1 && !still(p) && g++ < 9000) { step(S, 1 / 240); const l = o[o.length - 1]; if (Math.hypot(p.x - l[0], p.y - l[1]) > gap) o.push([p.x, p.y]) } o.push([p.x, p.y]); return o }

/* ---------- what it's worth ---------- */
export const hanging = p => p.on === 1 && p.y + B.R > B.L;
export const worth = p => p.on !== 1 ? 0 : p.y + B.R > B.L ? 4 : p.y - B.R >= Y3 ? 3 : p.y - B.R >= Y2 ? 2 : p.y - B.R >= YF ? 1 : 0;
/* only the side with the stone furthest down scores, and only its stones that are past everybody else's best. {side: -1 if nobody, pts, list: [{i, v}]} */
export function tally(S) { let best = -1; S.forEach((p, i) => { if (worth(p) && (best < 0 || p.y > S[best].y)) best = i }); if (best < 0) return { side: -1, pts: 0, list: [] }; const side = S[best].side; let other = -1; S.forEach(p => { if (worth(p) && p.side !== side) other = Math.max(other, p.y) }); const list = S.map((p, i) => ({ i, v: worth(p), y: p.y, side: p.side })).filter(q => q.v && q.side === side && q.y > other).sort((a, b) => b.y - a.y).map(({ i, v }) => ({ i, v })); return { side, pts: list.reduce((a, b) => a + b.v, 0), list } }

/* ---------- a game ---------- */
/* how long: first to 7 or 15, or a set number of rounds (then the higher score wins, with extra rounds if it's level) */
export const LEN = { quick: { rounds: 3 }, seven: { to: 7 }, full: { to: 15 } };
export class Game {
  constructor({ teams, len = "seven", per = 4, first = 0 }) { this.teams = teams; this.N = teams.length; this.len = LEN[len] || LEN.seven; this.per = per; this.first = first; this.score = teams.map(() => 0); this.round = 1; this.thrown = 0; this.S = []; this.go = teams.map(() => 0); this.log = []; this.over = false; this.won = -1 }
  /* whose go it is. Everybody in a team takes a turn before anybody has another, and it carries on into the next round */
  get side() { return (this.first + this.thrown) % this.N }
  get player() { const t = this.teams[this.side]; return t[this.go[this.side] % t.length] }
  get all() { return this.per * this.N }
  get left() { return this.teams.map((_, k) => this.per - Math.floor((this.thrown + this.N - 1 - ((k - this.first + this.N) % this.N)) / this.N)) }
  get lastStone() { return this.thrown === this.all - 1 }
  /* who's after this one, for telling them to get ready */
  get after() { if (this.thrown + 1 >= this.all) return null; const k = (this.first + this.thrown + 1) % this.N, t = this.teams[k], g = this.go[k] + (k === this.side ? 1 : 0); return t[g % t.length] }
  /* who starts this round; who'd score if it finished now; how hard a good one would be (null: as far as you dare) */
  get lead() { return this.first }
  tally() { return tally(this.S) }
  get goals() { return null }
  get level() { const m = Math.max(...this.score); return this.score.filter(s => s === m).length > 1 }
  shoot(shot) { const side = this.side, r = shoot(this.S, { ...shot, side, who: this.player.id }); this.go[side]++; this.thrown++; return r }
  get done() { return this.thrown >= this.all }
  /* everything's been thrown: count up. The side that scored goes first next time, so the others have the last stone; if nobody did, it stays as it was */
  count() { const r = this.tally(); if (r.side >= 0) { this.score[r.side] += r.pts; this.first = r.side } this.log.push({ side: r.side, pts: r.pts }); const m = Math.max(...this.score), lead = this.score.indexOf(m), one = this.score.filter(s => s === m).length === 1; if (one && (this.len.to ? m >= this.len.to : this.round >= this.len.rounds)) { this.over = true; this.won = lead } return r }
  next() { this.S = []; this.thrown = 0; this.round++ } }

/* ---------- a computer player ---------- */
/* it tries a few dozen shots in its head, keeps the one that leaves its side best off, and then throws it as well as somebody of its level would */
export const CPU = { easy: { n: 2, foe: .2, x: .100, p: .110, a: .014 }, medium: { n: 3, foe: .35, x: .075, p: .078, a: .009 }, hard: { n: 7, foe: .45, x: .048, p: .048, a: .006 } };
export function think(G, level = "medium", rnd = Math.random) {
  const c = CPU[level] || CPU.medium, me = G.side, gs = () => (rnd() + rnd() + rnd() + rnd() - 2) * 1.0, copy = () => G.S.map(p => ({ ...p })), value = S => { const r = tally(S); let v = r.side === me ? r.pts * 1.0 : r.side >= 0 ? -r.pts * 1.0 : 0; for (const p of S) if (p.on === 1 && worth(p)) v += (p.side === me ? 1 : -1) * (.12 * worth(p)); return v };
  let best = null; const foe = G.S.filter(p => p.on === 1 && p.side !== me && worth(p));
  for (let i = 0; i < c.n; i++) { const o = foe.length && rnd() < c.foe ? foe[Math.floor(rnd() * foe.length)] : null, s = rnd() < .55 ? 0 : rnd() * 2 - 1, x = o ? clamp(o.x + (rnd() - .5) * .05 - s * .16, -XM, XM) : (rnd() * 2 - 1) * XM * .92, p = o ? .57 + rnd() * .22 : GOOD - .030 + rnd() * .050, shot = { x, ang: 0, s, v: speed(p), p }, S = copy(); shoot(S, { ...shot, side: me, who: "?" }, false); /* and what if it's a touch out? */ let v = value(S); const S2 = copy(); shoot(S2, { ...shot, x: x + c.x * .6, v: speed(clamp(p + c.p * .5)), side: me, who: "?" }, false); v = v * .6 + value(S2) * .4 + rnd() * .15; if (!best || v > best.v0) best = { ...shot, v0: v } }
  const p = clamp(best.p + gs() * c.p), x = clamp(best.x + gs() * c.x, -XM, XM); return { x, ang: gs() * c.a, s: best.s, p, v: speed(p) } }

/* points towards their rank: a bit for playing, more for winning, and something for good shots. r: { won, hang, three, off } */
export const xpFor = r => 6 + (r.won ? 14 : 0) + Math.min(12, (r.hang || 0) * 4 + (r.three || 0) * 2 + (r.off || 0));
