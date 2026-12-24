/* course.js: the nine holes. Everything about where things are, for the physics (golf.js), the pictures (tools/3d/art/links.py) and the
   plan on the phones. Each hole has its own metres: x right, z towards you, so the ball sets off up the screen (-z). at: where it sits in
   the garden, [x, z, turn]. All the walls are the inside faces of the rails. */
const PI = Math.PI, R2 = n => Math.round(n * 1000) / 1000;
/* a shape with its corners rounded off: [x, z, radius] for each corner */
export function round(P, seg = 5) { const o = [], n = P.length; for (let i = 0; i < n; i++) { const p = P[i], a = P[(i + n - 1) % n], b = P[(i + 1) % n], r = p[2] || 0; if (!r) { o.push([p[0], p[1]]); continue } const ax = a[0] - p[0], az = a[1] - p[1], bx = b[0] - p[0], bz = b[1] - p[1], la = Math.hypot(ax, az), lb = Math.hypot(bx, bz), c = (ax * bx + az * bz) / la / lb, half = Math.acos(Math.max(-1, Math.min(1, c))) / 2, d = Math.min(r / Math.tan(half), la * .5, lb * .5), rr = d * Math.tan(half), A = [p[0] + ax / la * d, p[1] + az / la * d], B = [p[0] + bx / lb * d, p[1] + bz / lb * d], mx = ax / la + bx / lb, mz = az / la + bz / lb, ml = Math.hypot(mx, mz), k = rr / Math.sin(half), C = [p[0] + mx / ml * k, p[1] + mz / ml * k]; let t0 = Math.atan2(A[1] - C[1], A[0] - C[0]), t1 = Math.atan2(B[1] - C[1], B[0] - C[0]), dt = t1 - t0; while (dt > PI) dt -= 2 * PI; while (dt < -PI) dt += 2 * PI; const m = Math.max(2, Math.ceil(seg * Math.abs(dt) / (PI / 2))); for (let j = 0; j <= m; j++) { const t = t0 + dt * j / m; o.push([R2(C[0] + Math.cos(t) * rr), R2(C[1] + Math.sin(t) * rr)]) } } return o }
export const ring = (x, z, r, n = 24, a0 = 0, a1 = 2 * PI) => Array.from({ length: a1 - a0 >= 2 * PI - 1e-6 ? n : n + 1 }, (_, i) => { const t = a0 + (a1 - a0) * i / n; return [R2(x + Math.cos(t) * r), R2(z + Math.sin(t) * r)] });
const box = (x, z, w, d) => [[x - w / 2, z - d / 2], [x + w / 2, z - d / 2], [x + w / 2, z + d / 2], [x - w / 2, z + d / 2]];

/* out: the edge. blk: solid things {p: shape} or {x, z, r}, with what they are (k) and how bouncy (e). prof: how the ground goes up and down along z, [z, height].
   hump: {x, z, rx, rz, h}. zone: a patch with its own grip. mov: moving things. belt: inside
   the windmill, where the floor carries a slow ball on out so it can't stop where nobody can see it */
export const HOLES = [
  { id: "cane", n: "Candy Cane Lane", tip: "Straight up the middle", par: 2, felt: "#2f9a4a", at: [-9.6, 21.5, 0], tee: [0, 0], cup: [.3, -8.3],
    out: round([[-1, .95, .3], [1, .95, .3], [1, -9.3, .5], [-1, -9.3, .5]]),
    blk: [{ x: -.74, z: -2.6, r: .075, k: "cane" }, { x: .74, z: -2.6, r: .075, k: "cane" }, { x: -.5, z: -4.7, r: .075, k: "cane" }, { x: .94, z: -4.7, r: .075, k: "cane" }], hump: [{ x: 0, z: -6.35, rx: 9, rz: .7, h: .1 }] },

  { id: "snowman", n: "Round the Snowman", tip: "Bounce it off the corner", par: 3, felt: "#c8323c", at: [-2.4, 21.5, 0], tee: [0, 0], cup: [4.35, -6.75],
    out: round([[-1.05, .95, .3], [1.05, .95, .3], [1.05, -5.35, .25], [5.6, -5.35, .5], [5.6, -7.45, .5], [.42, -7.45], [-1.05, -5.98]]),
    blk: [{ x: .18, z: -3.1, r: .43, k: "snowman", e: .5 }] },

  { id: "mill", n: "The Windmill", tip: "Mind the sails", par: 3, felt: "#1f7fb8", at: [9.6, 21.5, 0], tee: [0, 0], cup: [.0, -9.1],
    out: [...round([[-1.05, .95, .3], [1.05, .95, .3], [1.05, -6.35, .2], [1.75, -6.75, .3], [1.75, -10.3, .8], [-1.75, -10.3, .8], [-1.75, -6.75, .3], [-1.05, -6.35, .2]])],
    blk: [{ p: [[-1.05, -4.1], [-.36, -4.1], [-.36, -5.7], [-1.05, -5.7]], k: "mill" }, { p: [[.36, -4.1], [1.05, -4.1], [1.05, -5.7], [.36, -5.7]], k: "mill" }],
    belt: { z0: -4.0, z1: -5.85, v: .9 }, mov: [{ k: "sail", x: 0, z: -3.86, hub: 1.62, len: 1.52, w: .36, per: 7.2, n: 4 }] },

  { id: "pond", n: "The Frozen Pond", tip: "Gently, it's slippery", par: 3, felt: "#2f9a4a", at: [10.2, 6.2, 0], tee: [0, 0], cup: [-.1, -9.2],
    out: round([[-.95, .95, .3], [.95, .95, .3], [.95, -1.7, .4], [2.5, -2.5, .9], [2.9, -5.0, 1.2], [1.9, -6.9, .8], [.95, -7.5, .4], [.95, -10.1, .5], [-.95, -10.1, .5], [-.95, -7.5, .4], [-2.1, -6.8, .9], [-2.9, -4.7, 1.2], [-2.3, -2.4, .9], [-.95, -1.7, .4]]),
    zone: [{ k: "ice", p: round([[-1.2, -1.75, .3], [1.2, -1.75, .3], [2.95, -2.3, .9], [3.2, -5.0, 1.2], [2.1, -7.1, .8], [1.0, -7.45, .2], [-1.0, -7.45, .2], [-2.3, -7.1, .9], [-3.2, -4.7, 1.2], [-2.7, -2.1, .9]]) }],
    mov: [{ k: "skate", a: [-1.95, -3.45], b: [1.95, -3.45], r: .24, per: 6.4, ph: 0 }, { k: "skate", a: [2.1, -4.85], b: [-2.1, -4.85], r: .24, per: 5.2, ph: .3 }, { k: "skate", a: [-1.35, -6.2], b: [1.35, -6.2], r: .24, per: 4.4, ph: .6 }] },

  { id: "roof", n: "Down the Chimney", tip: "Hard enough to reach the top", par: 3, felt: "#b3238e", at: [0, 6.2, 0], tee: [0, 0], cup: [.5, -10.2],
    out: round([[-1.15, .95, .3], [1.15, .95, .3], [1.15, -7.4], [1.8, -7.9, .4], [1.8, -11.3, .9], [-1.8, -11.3, .9], [-1.8, -7.9, .4], [-1.15, -7.4]]),
    prof: [[-2.5, 0], [-4.7, .95], [-5.95, .95], [-7.3, 0]], blk: [{ p: [[-.36, -7.2], [0, -6.9], [.36, -7.2], [.36, -7.62], [-.36, -7.62]], k: "fire" }], pipe: { x: 0, z: -5.32, r: .33, to: [0, -7.75], dir: [.125, -1], v: 2.4, t: 1.5 } },

  { id: "train", n: "The Toy Train", tip: "Wait for the gap", par: 3, felt: "#5a3a9a", at: [-10.2, 6.2, 0], tee: [0, 0], cup: [0, -7.9],
    out: [...ring(0, -7.9, 2.65, 30, PI / 2 + .42, PI / 2 + 2 * PI - .42), ...round([[1.075, -4.2], [1.075, .95, .3], [-1.075, .95, .3], [-1.075, -4.2]])],
    mov: [{ k: "train", x: 0, z: -7.9, R: 1.72, v: 1.25, cars: 4, gap: .56, r: .25 }] },

  { id: "sleigh", n: "Santa's Sleigh", tip: "Give it some welly", par: 3, felt: "#2f9a4a", at: [-10.2, -9.4, 0], tee: [0, 0], cup: [.35, -9.7],
    out: round([[-1.05, .95, .3], [1.05, .95, .3], [1.05, -4.5], [1.65, -4.9], [1.65, -10.9, .7], [-1.65, -10.9, .7], [-1.65, -4.9], [-1.05, -4.5]]),
    prof: [[-3.1, 0], [-4.4, .44], [-4.401, -.32], [-6.3, -.32], [-6.301, .0]], gap: { z0: -4.42, z1: -6.28 } },

  { id: "marley", n: "Marley's Patch", tip: "He might pinch it", par: 3, felt: "#5f9f2f", at: [10.2, -9.4, 0], tee: [0, 0], cup: [0, -9.75],
    out: round([[-1.0, .95, .3], [1.0, .95, .3], [1.0, -1.4, .3], [2.2, -2.2, .5], [2.2, -8.1, .6], [.62, -9.0, .1], [.62, -10.25, .2], [-.62, -10.25, .2], [-.62, -9.0, .1], [-2.2, -8.1, .6], [-2.2, -2.2, .5], [-1.0, -1.4, .3]]),
    blk: [{ x: -.95, z: -3.7, r: .34, k: "bush", e: .45 }, { x: 1.05, z: -4.7, r: .34, k: "bush", e: .45 }, { x: .1, z: -2.75, r: .17, k: "bowl" }], mov: [{ k: "dog", a: [-1.35, -6.75], b: [1.35, -6.75], r: .38, per: 9 }] },

  { id: "tree", n: "Light the Tree", tip: "Ping it off the baubles", par: 3, felt: "#c8961e", at: [0, -9.4, 0], tee: [0, 0], cup: [0, -10.1],
    out: round([[-1.05, .95, .3], [1.05, .95, .3], [1.05, -2.3, .3], [2.5, -3.4, .6], [2.5, -7.6, .6], [.55, -9.7, .3], [.55, -10.75, .3], [-.55, -10.75, .3], [-.55, -9.7, .3], [-2.5, -7.6, .6], [-2.5, -3.4, .6], [-1.05, -2.3, .3]]),
    blk: [[-1.15, -4.2, 0], [1.15, -4.2, 1], [0, -5.25, 2], [-1.35, -6.4, 3], [1.35, -6.4, 4], [0, -7.35, 5]].map(([x, z, c]) => ({ x, z, r: .3, k: "bauble", c, e: 1.05, kick: 1.1 })), hump: [] }
];
HOLES.forEach((h, i) => { h.i = i });
/* from a hole's own metres to the garden's, and a direction */
export const toWorld = (h, x, z) => { const [X, Z, a = 0] = h.at, c = Math.cos(a), s = Math.sin(a); return [X + x * c + z * s, Z - x * s + z * c] };
