/* shuffle-more.js: other games on the same table, with the same stones. Each one's a Game from shuffle-rules.js with a different idea of what
   counts. No pictures in here either, so tests/smore.mjs can play hundreds of them.
     star   Nearest the star: a star lands somewhere new every round. Nearest to it scores 3, and each other one nearer than their best scores 1
     row    Three in a row: stop in a square and it's yours, until they stop in it. Get three in a line
     last   Last one standing: everybody for themselves, one stone each. Off the board, or furthest from the end, and you lose a bauble */
import { B, YF, XM, GY, Game, shoot, speed, pTo } from "./shuffle-rules.js?v=test-1798305752";
const clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, on = p => p.on === 1;

/* every kind of game has: rank(S) who'd count now; good(S, side) how pleased a side would be, for the computer player; aims(S, side, rnd) places
   worth trying for, [x, y] */
export class Star extends Game {
  constructor(o) { super(o); this.kind = "star"; this.rnd = o.rnd || Math.random; this.spot() }
  /* somewhere new: not near the last one, and further down the board each time, so it gets braver */
  spot() { const was = this.star; let p; for (let i = 0; i < 40; i++) { p = [(this.rnd() * 2 - 1) * .19, B.L - .24 - this.rnd() * .60]; if (!was || Math.hypot(p[0] - was[0], p[1] - was[1]) > .22) break } this.star = p }
  far(p) { return Math.hypot(p.x - this.star[0], p.y - this.star[1]) }
  tally(S = this.S) { let best = -1; S.forEach((p, i) => { if (on(p) && (best < 0 || this.far(p) < this.far(S[best]))) best = i }); if (best < 0) return { side: -1, pts: 0, list: [] }; const side = S[best].side; let foe = 1e9; for (const p of S) if (on(p) && p.side !== side) foe = Math.min(foe, this.far(p));
    const list = S.map((p, i) => ({ i, d: this.far(p), p })).filter(q => on(q.p) && q.p.side === side && q.d < foe).sort((a, b) => a.d - b.d).map((q, k) => ({ i: q.i, v: k ? 1 : 3 })); return { side, pts: list.reduce((a, b) => a + b.v, 0), list } }
  good(S, side) { const r = this.tally(S); let v = r.side === side ? r.pts : r.side >= 0 ? -r.pts : 0; for (const p of S) if (on(p)) v += (p.side === side ? 1 : -1) * Math.max(0, .5 - this.far(p)); return v }
  aims() { return [this.star] }
  get goals() { return [pTo(this.star[1])] }
  next() { super.next(); this.spot() } }

const LINES = [[0, 1, 2], [3, 4, 5], [6, 7, 8], [0, 3, 6], [1, 4, 7], [2, 5, 8], [0, 4, 8], [2, 4, 6]];
export class Row extends Game {
  constructor(o) { super({ ...o, per: 5 }); this.kind = "row"; this.to = o.to || 2; this.sq = Array(9).fill(-1); this.line = null }
  /* the nine squares, counted from the far left: 0 1 2 along the end, 6 7 8 nearest us */
  static cell(p) { if (!on(p) || p.y <= B.L - GY * 3) return -1; return Math.min(2, Math.floor((B.L - Math.min(p.y, B.L - 1e-6)) / GY)) * 3 + clamp(Math.floor((p.x + B.W / 2) / (B.W / 3)), 0, 2) }
  static mid(c) { return [(c % 3 - 1) * B.W / 3, B.L - GY * (Math.floor(c / 3) + .5)] }
  /* whose is each square once everything's stopped? It's yours when your stone's the only one in it, or the last one into it; and it stays
     yours, even if your stone's knocked away, until they take it */
  claim(S, sq, side) { const n = Array.from({ length: 9 }, () => [0, 0]); for (const p of S) { const c = Row.cell(p); if (c >= 0) n[c][p.side]++ } const mine = Row.cell(S[S.length - 1]); return sq.map((o, c) => c === mine ? side : n[c][0] && !n[c][1] ? 0 : n[c][1] && !n[c][0] ? 1 : o) }
  static lined(sq, side) { const l = LINES.find(l => sq[l[0]] >= 0 && l.every(c => sq[c] === sq[l[0]]) && (side === undefined || sq[l[0]] === side)); return l ? { side: sq[l[0]], cells: l } : null }
  shoot(sh) { const side = this.side, r = super.shoot(sh), was = this.sq; this.sq = this.claim(this.S, was, side); this.took = this.sq.map((o, c) => o === side && was[c] !== side ? c : -1).filter(c => c >= 0); this.stole = this.took.filter(c => was[c] >= 0).length; this.line = Row.lined(this.sq, side) || Row.lined(this.sq); return r }
  get done() { return !!this.line || super.done }
  /* no line by the end: whoever has more squares takes the round, and if that's level it's played again */
  tally() { const l = this.line, n = [0, 1].map(k => this.sq.filter(q => q === k).length), side = l ? l.side : n[0] === n[1] ? -1 : n[0] > n[1] ? 0 : 1; return { side, pts: side < 0 ? 0 : 1, n, cells: l ? l.cells : null, list: [] } }
  count() { const r = this.tally(); if (r.side >= 0) { this.score[r.side]++; this.first = 1 - r.side } this.log.push({ side: r.side, pts: r.pts }); if (r.side >= 0 && this.score[r.side] >= this.to) { this.over = true; this.won = r.side } return r }
  next() { super.next(); this.sq = Array(9).fill(-1); this.line = null; this.took = [] }
  good(S, side) { const o = this.claim(S, this.sq, side); if (Row.lined(o, side)) return 12; if (Row.lined(o, 1 - side)) return -12; let v = 0; for (const q of LINES) { const a = q.filter(c => o[c] === side).length, b = q.filter(c => o[c] === 1 - side).length; v += b ? 0 : [0, .3, 1.6, 0][a]; v -= a ? 0 : [0, .3, 2.0, 0][b] } return v + o.filter(q => q === side).length * .1 }
  get goals() { return [.5, 1.5, 2.5].map(r => pTo(B.L - GY * r)) }
  aims() { return this.sq.map((o, c) => o === this.side ? null : Row.mid(c)).filter(q => q) } }

export class Last extends Game {
  constructor(o) { super({ ...o, per: 1 }); this.kind = "last"; const n = this.N; this.lives = this.teams.map(() => o.lives || (n > 4 ? 2 : n > 3 ? 3 : 4)); this.max = this.lives[0]; this.order = this.teams.map((_, i) => (i + this.first) % n); this.place = this.teams.map(() => 0); this.lost = [] }
  get side() { return this.order[Math.min(this.thrown, this.order.length - 1)] }
  get player() { return this.teams[this.side][0] }
  get lead() { return this.order[0] }
  get all() { return this.order.length }
  get left() { return this.teams.map((_, k) => this.order.indexOf(k) >= this.thrown && this.lives[k] > 0 ? 1 : 0) }
  get after() { return this.thrown + 1 < this.all ? this.teams[this.order[this.thrown + 1]][0] : null }
  get alive() { return this.lives.map((l, k) => l > 0 ? k : -1).filter(k => k >= 0) }
  /* how many are for it each round: two while there are five or more of them, to keep it moving, and then one */
  get quota() { return this.alive.length > 4 ? 2 : 1 }
  /* who's in trouble. Anybody whose stone's gone, and if that isn't enough of them, whoever's furthest from the end */
  tally(S = this.S) { const gone = S.filter(p => !on(p)).map(p => p.side), full = S.length >= this.all, l = S.filter(on).sort((a, b) => a.y - b.y); let out = [...gone, ...(S.length > 1 ? l.slice(0, Math.max(0, this.quota - gone.length)).map(p => p.side) : [])]; if (full && out.length >= S.length) out = []; return { side: -1, pts: 0, out, list: S.map((p, i) => ({ i, v: 0, p })).filter(q => on(q.p) && out.includes(q.p.side)).map(({ i, v }) => ({ i, v })) } }
  /* the line to get past, to be safe for now: null when enough of them have gone already */
  get beat() { const n = this.quota - this.S.filter(p => !on(p)).length, l = this.S.filter(on).map(p => p.y).sort((a, b) => a - b); return n > 0 && l.length && !this.done ? l[Math.min(n, l.length) - 1] : null }
  count() { const S = this.S, r = this.tally(), near = this.order.filter(k => S.some(p => p.side === k)).sort((a, b) => { const p = S.find(q => q.side === a), q = S.find(z => z.side === b); return (on(q) ? q.y : -1) - (on(p) ? p.y : -1) }); r.near = near[0]; r.dead = []; for (const k of r.out) if (--this.lives[k] === 0) r.dead.push(k); const alive = this.alive; if (!alive.length) { /* the last few all went together: they carry on with one each */ for (const k of r.dead) this.lives[k] = 1; r.dead = []; r.again = true } for (const k of r.dead) this.place[k] = this.alive.length + 1; this.log.push({ out: r.out });
    this.lost = r.out; if (this.alive.length === 1) { this.over = true; this.won = this.alive[0]; this.place[this.won] = 1 } /* the nearest goes first next time: the hardest go to have */ this.nxt = near.filter(k => this.lives[k] > 0); return r }
  next() { super.next(); this.order = this.nxt || this.alive }
  /* somebody's gone home in the middle */
  drop(k) { this.lives[k] = 0; this.place[k] = this.alive.length + 1; const i = this.order.indexOf(k); if (i >= this.thrown) this.order.splice(i, 1) }
  good(S, side) { const p = S.find(q => q.side === side); let v = !p || !on(p) ? -5 : 1.6 * clamp((p.y - YF) / (B.L - YF)); if (p && on(p) && S.some(q => on(q) && q.side !== side && q.y < p.y)) v += 1.5; for (const q of S) if (q.side !== side && !on(q)) v += .9; return v }
  aims(S) { const l = S.filter(on).map(p => p.y).sort((a, b) => a - b); return [[0, B.L - .26], [0, l.length ? Math.min(B.L - .22, l[0] + .22) : B.L - .32]] } }

/* the computer, for any of them: pick somewhere to put it, or somebody to hit, try a few in its head, and throw the best of them as well as it can */
export const LV = { easy: { n: 1, foe: .10, x: .120, p: .165, a: .014 }, medium: { n: 1, foe: .25, x: .080, p: .100, a: .009 }, hard: { n: 3, foe: .40, x: .055, p: .065, a: .006 } };
export function ponder(G, level = "medium", rnd = Math.random) {
  const c = LV[level] || LV.medium, me = G.side, gs = () => (rnd() + rnd() + rnd() + rnd() - 2) * 1.0, copy = () => G.S.map(p => ({ ...p })), T = G.aims(G.S, me, rnd), foe = G.S.filter(p => on(p) && p.side !== me && p.y > YF); let best = null;
  for (let i = 0; i < c.n; i++) { const o = foe.length && rnd() < c.foe ? foe[Math.floor(rnd() * foe.length)] : null, t = T[Math.floor(rnd() * T.length)], s = rnd() < .6 ? 0 : rnd() * 1.6 - .8, x = clamp((o ? o.x + (rnd() - .5) * .04 : t[0] + (G.kind === "last" ? (rnd() - .5) * .3 : 0)) - s * .20, -XM, XM), p = o ? .58 + rnd() * .2 : pTo(t[1]) + (rnd() - .5) * .012, shot = { x, ang: 0, s, v: speed(p), p }, S = copy(); shoot(S, { ...shot, side: me, who: "?" }, false); const v = G.good(S, me) + rnd() * .15; if (!best || v > best.v0) best = { ...shot, v0: v } }
  const p = clamp(best.p + gs() * c.p), x = clamp(best.x + gs() * c.x, -XM, XM); return { x, ang: gs() * c.a, s: best.s, p, v: speed(p) } }

export const MORE = { star: Star, row: Row, last: Last };
