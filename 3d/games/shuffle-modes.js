/* shuffle-modes.js: how the other games on the table look, and what's said about them. What's painted on the board is painted on the map as well,
   by the same few lines, so they always match. The rules are in shuffle-more.js; shuffle-tv.js runs the show. */
import { B, YF, GY, worth, hanging } from "./shuffle-rules.js?v=test-1798286791";
import { Row } from "./shuffle-more.js?v=test-1798286791";
const PI = Math.PI, INK = "#3a1c0c";
/* a colour for each side, or for each person when it's everybody for themselves */
export const COLS = ["#19b0e6", "#f04323", "#46ac4d", "#f2b63a", "#9a5be0", "#ff6fb0", "#ff8a1f", "#20c4b4"];

/* the mark on each side's stones: snowflake, star, heart, tree. r: how big */
export function mark(x, px, py, r, side, col = "#fff") {
  x.save(); x.translate(px, py); x.fillStyle = x.strokeStyle = col; x.lineCap = "round"; x.beginPath();
  if (side % 4 === 0) { x.lineWidth = r * .24; for (let j = 0; j < 6; j++) { const a = j * PI / 3; x.moveTo(0, 0); x.lineTo(Math.sin(a) * r, -Math.cos(a) * r); if (r > 9) for (const s of [-1, 1]) { x.moveTo(Math.sin(a) * r * .55, -Math.cos(a) * r * .55); x.lineTo(Math.sin(a + s * .42) * r * .88, -Math.cos(a + s * .42) * r * .88) } } x.stroke() }
  else if (side % 4 === 1) { for (let j = 0; j < 10; j++) { const a = j * PI / 5 - PI / 2, z = j % 2 ? r * .46 : r * 1.06; x[j ? "lineTo" : "moveTo"](Math.cos(a) * z, Math.sin(a) * z) } x.fill() }
  else if (side % 4 === 2) { x.moveTo(0, r * .95); x.bezierCurveTo(-r * 1.5, -r * .1, -r * .8, -r * 1.05, 0, -r * .35); x.bezierCurveTo(r * .8, -r * 1.05, r * 1.5, -r * .1, 0, r * .95); x.fill() }
  else { x.moveTo(0, -r); x.lineTo(r * .82, r * .10); x.lineTo(r * .40, r * .10); x.lineTo(r * .95, r * .85); x.lineTo(-r * .95, r * .85); x.lineTo(-r * .40, r * .10); x.lineTo(-r * .82, r * .10); x.closePath(); x.fill() }
  x.restore() }

/* f says where things go: X(x) and Y(y) turn metres into pixels, k and v are how many pixels to a metre across and down */
const star = (x, f, G) => { const [sx, sy] = G.star, cx = f.X(sx), cy = f.Y(sy), at = r => { x.beginPath(); x.ellipse(cx, cy, r * f.k, r * f.v, 0, 0, 7) }, disc = (r, c, a) => { x.globalAlpha = a; x.fillStyle = c; at(r); x.fill(); x.globalAlpha = .75; x.strokeStyle = INK; x.lineWidth = .0045 * f.k; x.stroke() };
  disc(.262, "#1f7a45", .78); disc(.190, "#f7ecd4", .80); disc(.122, "#c9322b", .86); x.globalAlpha = 1; x.beginPath(); for (let j = 0; j < 10; j++) { const a = j * PI / 5 - PI / 2, r = j % 2 ? .040 : .092; x[j ? "lineTo" : "moveTo"](cx + Math.cos(a) * r * f.k, cy + Math.sin(a) * r * f.v) } x.closePath(); x.lineJoin = "round"; x.lineWidth = .014 * f.k; x.strokeStyle = INK; x.stroke(); x.fillStyle = "#ffd23f"; x.fill() };
const row = (x, f, G) => { const w = B.W / 3, win = G.line ? G.line.cells : []; for (let c = 0; c < 9; c++) { const [mx, my] = Row.mid(c), px = f.X(mx - w / 2), py = f.Y(my + GY / 2), pw = w * f.k, ph = GY * f.v, o = G.sq[c]; x.globalAlpha = o < 0 ? c % 2 ? .20 : .34 : .84; x.fillStyle = o < 0 ? c % 2 ? "#7a4a24" : "#fff3dc" : COLS[o]; x.fillRect(px, py, pw, ph); if (o >= 0) { x.globalAlpha = .92; x.save(); x.translate(f.X(mx), f.Y(my)); x.scale(1, f.v / f.k); mark(x, 0, 0, .062 * f.k, o); x.restore() } }
  x.globalAlpha = .92; x.fillStyle = INK; const t = Math.max(2, .0085 * f.k); for (const i of [1, 2]) x.fillRect(f.X(-B.W / 2 + w * i) - t / 2, f.Y(B.L), t, GY * 3 * f.v); for (const i of [1, 2, 3]) x.fillRect(f.X(-B.W / 2), f.Y(B.L - GY * i) - t / 2, B.W * f.k, t);
  x.globalAlpha = 1; if (win.length) { x.strokeStyle = "#ffd23f"; x.lineWidth = .022 * f.k; for (const c of win) { const [mx, my] = Row.mid(c); x.strokeRect(f.X(mx - w / 2) + .011 * f.k, f.Y(my + GY / 2) + .011 * f.v, (w - .022) * f.k, (GY - .022) * f.v) } } };
const last = (x, f, G) => { const y = G.beat, top = f.Y(B.L); x.globalAlpha = .16; x.fillStyle = "#fff6e4"; x.fillRect(f.X(-B.W / 2), top, B.W * f.k, 1.22 * f.v); if (y === null) return; const py = f.Y(y), x0 = f.X(-B.W / 2), w = B.W * f.k; x.globalAlpha = .34; x.fillStyle = "#c9322b"; x.fillRect(x0, py, w, f.Y(YF) - py); x.globalAlpha = 1; const t = Math.max(3, .013 * f.k); x.fillStyle = INK; x.fillRect(x0, py - t * .9, w, t * 1.8); x.fillStyle = "#ffd23f"; x.fillRect(x0, py - t * .5, w, t);
  if (f.board) { x.save(); x.translate(f.X(0), py + .098 * f.v); x.scale(1, f.v / f.k * 1.25); x.font = `700 ${.088 * f.k}px Oswald,sans-serif`; x.textAlign = "center"; x.textBaseline = "middle"; x.lineJoin = "round"; x.lineWidth = .012 * f.k; x.strokeStyle = INK; x.strokeText("BEAT THIS", 0, 0); x.fillStyle = "#fff6e4"; x.fillText("BEAT THIS", 0, 0); x.restore() } };

const any = l => l[Math.floor(Math.random() * l.length)];
/* what's said after each stone. q: { me, mine, foe: how many of theirs went off, names: whose, off, short, near, hits }. tone: 3 marvellous, 2 good, 1 fine, 0 well, -1 oh dear */
export const LOOK = {
  star: { paint: star, foot: G => `Round ${G.round}  ·  First to ${G.len.to || 7}`, intro: "Nearest the star scores 3",
    said(G, q) { const t = G.tally(), d = G.far(q.mine); if (q.off || q.short) return null; if (d < .05) return ["Right on the star!", "Three points, if it stays there", 3, "gold"]; if (t.list.length && t.list[0].i === q.me) return [any(["Nearest!", "That's the one!"]), q.foe ? "And it knocked them off" : "Three points as it stands", q.foe ? 3 : 2, q.foe ? "gold" : ""]; if (q.foe) return ["Knocked off!", "", 2]; if (t.list.some(l => l.i === q.me)) return ["That counts too!", "Another point as it stands", 1]; /* which way it missed, so they know what to change */ const dx = q.mine.x - G.star[0], dy = q.mine.y - G.star[1]; return [d < .2 ? "Not far off" : Math.abs(dy) < Math.abs(dx) ? any(["A bit wide", "Wide of the star"]) : dy < 0 ? any(["A bit short", "Short of the star"]) : any(["A bit long", "Past the star"]), `About ${Math.round(d * 20) * 5} cm away`, 0] } },
  row: { paint: row, foot: G => `Round ${G.round}  ·  First to win ${G.to}`, intro: "Stop in a square to claim it",
    said(G, q) { if (G.line && G.line.side === q.side) return ["Three in a row!", "", 3, "gold"]; if (q.off) return null; if (G.stole) return [G.stole > 1 ? "Pinched two!" : "Pinched it!", "That square was theirs", 3, "gold"]; if (G.took.length > 1) return ["Two at once!", "Two squares claimed", 2]; if (G.took.length) return [any(["Got it!", "Claimed!"]), "That square's yours", 1]; if (Row.cell(q.mine) < 0 || q.short) return ["Too soft!", "It has to reach the squares", -1]; return ["Already yours", "Safe, but no new square", 0] } },
  last: { paint: last, foot: G => `Round ${G.round}  ·  ${G.alive.length} still in`, intro: "Last ones each round lose a bauble",
    said(G, q) { if (q.foe) return ["Knocked off!", `Sorry, ${q.names}!`, 3, "gold"]; if (q.off || q.short) return null; if (hanging(q.mine)) return ["Hanger!", "Nobody's beating that", 3, "gold"]; const l = G.S.filter(p => p.on === 1); if (l.length === 1) return ["That's the one to beat", "", 1]; if (G.tally().out.includes(q.side)) return ["In trouble!", G.quota > 1 ? "One of the last two so far" : "Furthest from the end so far", 0]; return q.mine.y > B.L - .30 ? [any(["Lovely!", "Safe as houses!"]), "", 2] : ["Safe!", "For now", 1] } } };
/* and when the stone's gone: what that means in this game */
export const LOST = { star: "", row: "", last: "That'll cost a bauble" };
