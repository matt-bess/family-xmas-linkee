/* golf.js: crazy golf without any pictures. How a ball rolls, what it bounces off, and the scoring. Runs on the TV, and in node for checking
   that every hole can really be done. Everything's in the hole's own metres (see course.js); time is the hole's own clock, so the sails
   and the train are always where they should be. */
import { HOLES } from "./course.js?v=test-1798286791";
export { HOLES };
export const BR = .075, CUP = .15, G = 9.81, GR = 7, VMAX = 7.9, STEP = 1 / 240, MAXS = 6;
/* how each surface slows a ball: [steady, more the faster it's going] */
export const GRIP = { felt: [.86, .16], ice: [.34, .05] };
/* how fast a ball can be going and still drop in, for somebody with lots of help, some, or a little */
/* how much help. cap: how fast it can be going and still drop. see: how much of the line shows (2: all the way to where it stops, 1: as far as the
   first bounce, 0: only a pointer). off: how far from the right way it's facing to begin with, and sway: how much the aim drifts while they line it
   up, both in radians (Matt, 24 Dec: "still too easy for aiming", "shows you exactly how far it's going even on a little") */
export const HELPG = { easy: { cap: 3.0, see: 2, off: 0, sway: 0 }, medium: { cap: 2.4, see: 1, off: .17, sway: .022 }, hard: { cap: 1.9, see: 0, off: .40, sway: .062 } };
export const speedOf = p => .55 + (VMAX - .55) * Math.pow(Math.max(0, Math.min(1, p)), 1.12);
const clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, TAU = Math.PI * 2;

/* ---------- the shape of the ground ---------- */
const seg = (P, z) => { for (let i = 0; i < P.length - 1; i++) if (z <= P[i][0] && z >= P[i + 1][0]) return i; return -1 };
export function ground(h, x, z) { let y = 0; const P = h.prof; if (P) { if (z > P[0][0]) y = P[0][1]; else if (z < P[P.length - 1][0]) y = P[P.length - 1][1]; else { const i = seg(P, z), a = P[i], b = P[i + 1]; y = a[1] + (b[1] - a[1]) * (z - a[0]) / (b[0] - a[0] || 1) } } for (const b of h.hump || []) { const u = (x - b.x) / b.rx, w = (z - b.z) / b.rz, d = 1 - u * u - w * w; if (d > 0) y += b.h * d * d } return y }
/* which way is uphill, and how steep */
export function slope(h, x, z) { let gx = 0, gz = 0; const P = h.prof; if (P && z <= P[0][0] && z >= P[P.length - 1][0]) { const i = seg(P, z), a = P[i], b = P[i + 1], d = b[0] - a[0]; if (Math.abs(d) > .02) gz = (b[1] - a[1]) / d } for (const b of h.hump || []) { const u = (x - b.x) / b.rx, w = (z - b.z) / b.rz, d = 1 - u * u - w * w; if (d > 0) { gx -= b.h * 2 * d * 2 * u / b.rx; gz -= b.h * 2 * d * 2 * w / b.rz } } return [gx, gz] }
export function inside(P, x, z) { let c = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) { const a = P[i], b = P[j]; if ((a[1] > z) !== (b[1] > z) && x < (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) + a[0]) c = !c } return c }
export const zoneAt = (h, x, z) => { for (const q of h.zone || []) if (inside(q.p, x, z)) return q.k; return "felt" };

/* walls as short straight pieces, worked out once for each hole */
export function walls(h) { if (h.W) return h.W; const W = [], add = (P, e, k, id) => { for (let i = 0; i < P.length; i++) { const a = P[i], b = P[(i + 1) % P.length], dx = b[0] - a[0], dz = b[1] - a[1], L = dx * dx + dz * dz; if (L > 1e-8) W.push({ ax: a[0], az: a[1], dx, dz, L, e, k, id }) } }; add(h.out, .74, "rail", -1); (h.blk || []).forEach((b, i) => { if (b.p) add(b.p, b.e || .6, b.k, i) }); return h.W = W }

/* ---------- things that move. t is the hole's clock ---------- */
const wave = u => .5 - .5 * Math.cos(TAU * u);
export function mover(m, t) {
  if (m.k === "skate" || m.k === "dog") { const u = t / m.per + (m.ph || 0), s = wave(u), v = Math.PI / m.per * Math.sin(TAU * u), dx = m.b[0] - m.a[0], dz = m.b[1] - m.a[1]; return { x: m.a[0] + dx * s, z: m.a[1] + dz * s, vx: dx * v, vz: dz * v, dir: Math.sign(Math.sin(TAU * u)) || 1 } }
  if (m.k === "sail") return { a: TAU * t / m.per };
  if (m.k === "train") { const w = m.v / m.R, L = []; for (let i = 0; i < m.cars; i++) { const a = w * t - i * m.gap / m.R; L.push({ a, x: m.x + Math.cos(a) * m.R, z: m.z + Math.sin(a) * m.R, vx: -Math.sin(a) * m.v, vz: Math.cos(a) * m.v }) } return L }
}
/* where a sail is, down at the height of the ball: how far across, how wide and how fast, or null if it isn't there */
export function sailAt(m, t) { const w = TAU / m.per; for (let i = 0; i < m.n; i++) { let a = w * t + i * TAU / m.n; a = Math.atan2(Math.sin(a), Math.cos(a)); if (Math.abs(a) > 1.2) continue; const H = m.hub - BR, s = H / Math.cos(a); if (s > m.len) continue; return { x: m.x + Math.tan(a) * H, w: m.w / 2 / Math.cos(a), v: w * H / Math.cos(a) ** 2 } } return null }

/* ---------- a ball ---------- */
export class Ball {
  constructor(h, x = h.tee[0], z = h.tee[1], o = {}) { this.h = h; this.x = x; this.z = z; this.y = ground(h, x, z); this.vx = this.vz = this.vy = 0; this.air = false; this.st = "rest"; this.t = 0; this.cap = o.cap || HELPG.easy.cap; this.on = o.on || null; this.rnd = o.rnd || Math.random; this.dist = 0; this.pinch = 0; this.from = [x, z]; this.quiet = !!o.quiet }
  say(k, d) { if (this.on) this.on({ k, ...d }) }
  get sp() { return Math.hypot(this.vx, this.vz) }
  putt(a, p) { const v = speedOf(p); this.from = [this.x, this.z]; this.vx = Math.sin(a) * v; this.vz = -Math.cos(a) * v; this.vy = 0; this.st = "roll"; this.t = 0; this.stopT = 0; this.dogged = false }
  /* one small step. T: the hole's clock */
  step(dt, T) { if (this.st === "rest" || this.st === "in" || this.st === "gone") return; this.t += dt; const h = this.h;
    if (this.st === "pipe") { this.wait -= dt; if (this.wait <= 0) { const p = h.pipe; this.st = "roll"; this.x = p.to[0]; this.z = p.to[1]; this.y = ground(h, this.x, this.z); this.air = false; this.vy = 0; this.vx = p.dir[0] * p.v + this.off * .3 * p.v; this.vz = p.dir[1] * p.v; this.say("out") } return }
    if (this.st === "held") { this.wait -= dt; if (this.wait <= 0) { this.st = "rest"; this.x = this.drop[0]; this.z = this.drop[1]; this.y = ground(h, this.x, this.z); this.vx = this.vz = 0; this.say("dropped"); this.say("stop") } return }
    const k = zoneAt(h, this.x, this.z), gr = GRIP[k] || GRIP.felt; if (k !== this.zn) { this.zn = k; this.say("zone", { z: k }) }
    if (!this.air) { const [gx, gz] = slope(h, this.x, this.z), ax = -GR * gx, az = -GR * gz, sp = this.sp, late = 1 + Math.max(0, this.t - 9) * .5, f = (gr[0] + gr[1] * sp) * late, pull = Math.hypot(ax, az), belt = h.belt && this.z < h.belt.z0 && this.z > h.belt.z1; if (belt && Math.abs(this.vz) < h.belt.v) this.vz += (this.vz > 0 ? 1 : -1) * 3 * dt; if (!belt && sp < .035 && pull < gr[0] * late) { this.vx = this.vz = 0; this.stopT = (this.stopT || 0) + dt; if (this.stopT > .12) { this.st = "rest"; this.say("stop"); return } } else { this.stopT = 0; if (sp > 1e-5) { const d = Math.min(sp, f * dt); this.vx -= this.vx / sp * d; this.vz -= this.vz / sp * d } this.vx += ax * dt; this.vz += az * dt } }
    else this.vy -= G * dt;
    const [g0x, g0z] = this.air ? [0, 0] : slope(h, this.x, this.z), rise = g0x * this.vx + g0z * this.vz; let nx = this.x + this.vx * dt, nz = this.z + this.vz * dt; this.dist += Math.hypot(this.vx, this.vz) * dt;
    [nx, nz] = this.hits(nx, nz, T);
    let y1 = ground(h, nx, nz);
    if (this.air) { const y = this.y + this.vy * dt; if (y <= y1) { if (y1 - y > .09) { /* the face of something: bounce back off it */ this.vz = -this.vz * .45; nz = this.z; nx = this.x; y1 = ground(h, nx, nz); this.y = Math.max(y, y1); this.say("wall", { v: Math.abs(this.vz), w: "step" }) } else { const v = -this.vy; this.y = y1; if (v > 1.1) { this.vy = v * .34; this.vx *= .9; this.vz *= .9 } else { this.vy = 0; this.air = false; this.vx *= .94; this.vz *= .94 } if (v > .35) this.say("land", { v }) } } else this.y = y }
    else { const [g1x, g1z] = slope(h, nx, nz), rise1 = g1x * this.vx + g1z * this.vz; if (y1 - this.y > .06) { this.vz = -this.vz * .45; nx = this.x; nz = this.z; this.say("wall", { v: Math.abs(this.vz), w: "step" }) } else if (this.y - y1 > .05 || rise - rise1 > .42) { this.air = true; this.vy = rise; this.y = Math.max(y1, this.y + rise * dt); this.say("air", { v: this.sp }) } else this.y = y1 }
    this.x = nx; this.z = nz;
    /* fallen in the gap */
    if (h.gap && this.z < h.gap.z0 && this.z > h.gap.z1 && this.y < -.12 && !this.air) { this.st = "gone"; this.say("gap"); return }
    /* down the chimney */
    if (h.pipe) { const p = h.pipe, d = Math.hypot(this.x - p.x, this.z - p.z), top = ground(h, p.x, p.z); if (d < p.r - .03 && this.y < top + .07 && this.sp < 3.9) { this.st = "pipe"; this.wait = p.t; this.off = this.x - p.x; this.say("pipe"); return } }
    /* the hole itself: too fast and it skips over, or runs round the lip */
    const cx = h.cup[0] - this.x, cz = h.cup[1] - this.z, d = Math.hypot(cx, cz); if (d < CUP && this.y < .05 + ground(h, h.cup[0], h.cup[1])) { const sp = this.sp, lim = this.cap * (1 - .55 * (d / CUP) ** 2); if (sp < lim) { this.st = "in"; this.say("cup", { v: sp }); return } if (!this.lip) { this.lip = true; this.say("lip", { v: sp }) } const f = Math.min(sp, 7 * dt); this.vx -= this.vx / sp * f; this.vz -= this.vz / sp * f; const q = 9 * (d / CUP) * dt; this.vx += cx / (d || 1) * q; this.vz += cz / (d || 1) * q } else this.lip = false;
  }
  bounce(nx, nz, e, ux = 0, uz = 0) { const vn = (this.vx - ux) * nx + (this.vz - uz) * nz; if (vn >= 0) return 0; this.vx -= (1 + e) * vn * nx; this.vz -= (1 + e) * vn * nz; return -vn }
  hits(x, z, T) { const h = this.h, r = BR;
    for (const w of walls(h)) { const u = clamp(((x - w.ax) * w.dx + (z - w.az) * w.dz) / w.L), px = w.ax + w.dx * u, pz = w.az + w.dz * u, dx = x - px, dz = z - pz, d2 = dx * dx + dz * dz; if (d2 < r * r && d2 > 1e-10) { const d = Math.sqrt(d2), nx = dx / d, nz = dz / d; x = px + nx * r; z = pz + nz * r; const v = this.bounce(nx, nz, w.e); if (v > .12) this.say("wall", { v, w: w.k, x: px, z: pz, id: w.id }) } }
    (h.blk || []).forEach((b, i) => { if (b.p) return; const dx = x - b.x, dz = z - b.z, d = Math.hypot(dx, dz), R = b.r + r; if (d < R && d > 1e-6) { const nx = dx / d, nz = dz / d; x = b.x + nx * R; z = b.z + nz * R; const v = this.bounce(nx, nz, b.e ?? .7); if (b.kick && v > .25) { const s = this.sp, k = Math.max(s, Math.min(s + b.kick, 3.4)); this.vx *= k / (s || 1); this.vz *= k / (s || 1) } if (v > .12) this.say("bump", { v, w: b.k, id: i, x: b.x + nx * b.r, z: b.z + nz * b.r }) } });
    for (const m of h.mov || []) { if (m.off) continue; if (m.k === "sail") { const s = Math.abs(z - m.z) < r + .035 && this.y < .5 ? sailAt(m, T) : null; if (s && Math.abs(x - s.x) < s.w + r * .7) { const side = this.z >= m.z ? 1 : -1; z = m.z + side * (r + .04); if (this.vz * side < 0) { const v = Math.abs(this.vz); this.vz = -this.vz * .5; this.vx += s.v * .45; this.say("bump", { v, w: "sail", x, z: m.z }) } } continue }
      const L = m.k === "train" ? mover(m, T) : [mover(m, T)]; for (let i = 0; i < L.length; i++) { const c = L[i], dx = x - c.x, dz = z - c.z, d = Math.hypot(dx, dz), R = m.r + r; if (d < R && d > 1e-6) { const nx = dx / d, nz = dz / d; x = c.x + nx * R; z = c.z + nz * R; const v = this.bounce(nx, nz, m.k === "dog" ? .25 : .6, c.vx, c.vz); if (v > .1) this.say("bump", { v, w: m.k, id: i, x: c.x + nx * m.r, z: c.z + nz * m.r }) } } }
    return [x, z] }
}

/* ---------- into the hole ---------- */
/* once it's caught, the ball really falls (Matt, 24 Dec: "improve physics of ball going in hole, needs to be deeper"): over the lip, off the far side if it
   was quick, round the walls, down to the bottom, and it rattles about there until it's still. In three dimensions, from the speed and the place it went in
   at. x and z are from the middle of the cup, and y is how far the ball's middle is above the green. It's already been decided that it's in, so it can hop
   up off the back of the cup but it can't get out again */
export const DEEP = .46;
export class Drop {
  constructor(x, z, vx, vz, on = null) { this.x = x; this.z = z; this.y = BR; this.vx = vx; this.vz = vz; this.vy = 0; this.t = 0; this.n = 0; this.on = on; this.still = false }
  say(k, v) { if (this.on) this.on({ k, v, n: this.n }) }
  step(dt) { if (this.still) return; this.t += dt; this.vy -= G * dt; this.x += this.vx * dt; this.y += this.vy * dt; this.z += this.vz * dt;
    const r = BR, R = CUP, d = Math.hypot(this.x, this.z), ux = d > 1e-6 ? this.x / d : 1, uz = d > 1e-6 ? this.z / d : 0, vr = this.vx * ux + this.vz * uz, out = (nd, nv, keep = 1) => { const tx = this.vx - vr * ux, tz = this.vz - vr * uz; this.x = ux * nd; this.z = uz * nd; this.vx = tx * keep + nv * ux; this.vz = tz * keep + nv * uz };
    if (this.y > 0) { /* (skimming along the edge: round the lip it goes, and in) */ if (d > R - r * .5) { this.vx -= ux * (Math.max(0, vr) * 1.15 + 1.6 * dt); this.vz -= uz * (Math.max(0, vr) * 1.15 + 1.6 * dt); if (d > R) { this.x = ux * R; this.z = uz * R } }
      const a = Math.max(0, R - d), l = Math.hypot(a, this.y); if (l < r) { /* on the edge: it rolls over it, or knocks against it and hops */ const ni = a / (l || 1), nu = this.y / (l || 1), vn = this.vy * nu - vr * ni, nd = d - ni * (r - l); this.y += nu * (r - l); if (vn < 0) { const j = -(1 + (vn < -.5 ? .34 : 0)) * vn; this.vy += j * nu; out(nd, Math.min(vr - j * ni, nd > R - r * .7 ? -.12 : 9)); if (vn < -.35) this.say("lip", -vn) } else out(nd, vr) }
      /* in the air over the hole: gently back over the middle of it */ if (this.y > r * .9) { const k = 26 * dt, q = Math.max(0, 1 - 3 * dt); this.vx = (this.vx - this.x * k) * q; this.vz = (this.vz - this.z * k) * q } }
    else { if (d > R - r) { out(R - r, vr > 0 ? -vr * .48 : vr, .97); if (vr > .10) this.say("wall", vr) }
      if (this.y < r - DEEP) { this.y = r - DEEP; const v = -this.vy; if (v > .38) { this.vy = v * .42; this.vx *= .8; this.vz *= .8; this.n++; this.say("floor", v) } else { this.vy = 0; if (!this.n) this.n = 1; /* the bottom's a shallow dish, so it ends up near the middle */ const q = Math.exp(-3.2 * dt); this.vx = (this.vx - this.x * 9 * dt) * q; this.vz = (this.vz - this.z * 9 * dt) * q; if (Math.hypot(this.vx, this.vz) < .035 && Math.hypot(this.x, this.z) < .035 || this.t > 2.4) { this.still = true; this.say("still", 0) } } } } } }

/* where a shot would go, for the dotted line: up to so many bounces and metres. Moving things aren't counted */
export function preview(h, x, z, a, p, { bounces = 1, metres = 30 } = {}) { const H = { ...h, mov: [], W: walls(h) }, b = new Ball(H, x, z, { cap: 9 }), P = [[x, z]]; let n = 0, stop = false; b.on = e => { if (e.k === "wall" || e.k === "bump") { P.push([b.x, b.z, 1]); if (++n > bounces) stop = true } else if (["cup", "pipe", "gap"].includes(e.k)) stop = true }; b.putt(a, p); let d = 0; for (let i = 0; i < 240 * 9 && !stop && b.st === "roll" && b.dist < metres; i++) { b.step(STEP, 0); if (b.dist - d > .12) { d = b.dist; P.push([b.x, b.z]) } } P.push([b.x, b.z, 2]); return P }
/* play one shot right through, without drawing it. Used by the checks and the computer */
export function whole(b, a, p, T = 0, max = 18) { const ev = []; const on = b.on; b.on = e => { ev.push(e.k + (e.w ? ":" + e.w : "")); on && on(e) }; b.putt(a, p); let t = 0; while (t < max && !["rest", "in", "gone"].includes(b.st)) { b.step(STEP, T + t); t += STEP } b.on = on; if (!["rest", "in", "gone"].includes(b.st)) { b.st = "rest"; b.vx = b.vz = 0 } return { t, ev } }

/* ---------- scoring ---------- */
export const nameFor = (n, par) => n === 1 ? "Hole in one!" : n > MAXS ? "Picked up" : ({ "-3": "Albatross!", "-2": "Eagle!", "-1": "Birdie!", 0: "Par", 1: "Bogey", 2: "Double bogey" })[n - par] || "In at last!";
export const versus = d => d === 0 ? "Level" : d < 0 ? "−" + -d : "+" + d;
/* points: something for turning up, more for playing well, and a bonus for winning */
export const golfXP = (xp, S, won, others) => { let g = 0; for (const [n, par] of S) g += n === 1 ? 14 : n < par ? 8 : n === par ? 5 : n === par + 1 ? 3 : 1; if (won && others) g += 8 + 4 * others; return xp + Math.round(g * clamp(1.15 - xp / 1500, .15, 1)) };
