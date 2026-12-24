/* dog.js: Marley. Sculpted from distance fields like the people, then covered in fur (thin layers of the same skin, each a little
   further out, with only the strands drawn) and hung on a skeleton. Poses are a few numbers each (how high the hips are, where the
   paws go); the legs work themselves out from the paws. He faces +z, his feet are at y = 0, and he's about 0.7 m tall with his head up. */
/* k: how coarse to sculpt him, and shells: how many layers of fur (1 and 10 on the scoreboard, where he comes up close) */
export default function dog(T, K, { k: kd = 1, shells = 10 } = {}) {
  const { net, ell, cap, uni, spin, smax, cnv } = K, PI = Math.PI, clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, lerp = (a, b, t) => a + (b - a) * t, smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t) };
  const rnd = (a, b) => a + Math.random() * (b - a), V3 = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), both = f => [f(1), f(-1)];

  /* ---------- skeleton: name, parent, where it is when he's standing ---------- */
  const B = [["root", -1, 0, 0, 0], ["hips", 0, 0, .315, -.17], ["spine", 1, 0, .33, -.01], ["chest", 2, 0, .335, .13], ["neck", 3, 0, .385, .205], ["head", 4, 0, .50, .262], ["jaw", 5, 0, .487, .335],
    ...both(s => s).flatMap(s => [["ea" + s, 5, s * .086, .592, .285], ["eb" + s, "ea" + s, s * .118, .52, .288], ["ec" + s, "eb" + s, s * .134, .455, .29]]),
    ["t1", 1, 0, .375, -.255], ["t2", "t1", 0, .44, -.315], ["t3", "t2", 0, .515, -.345],
    ...both(s => s).flatMap(s => [["fa" + s, 3, s * .072, .30, .145], ["fb" + s, "fa" + s, s * .075, .185, .125], ["fc" + s, "fb" + s, s * .075, .062, .148], ["ha" + s, 1, s * .07, .285, -.165], ["hb" + s, "ha" + s, s * .082, .185, -.11], ["hc" + s, "hb" + s, s * .078, .10, -.205]])];
  const BI = {}; B.forEach((b, i) => { BI[b[0]] = i }); B.forEach(b => { if (typeof b[1] === "string") b[1] = BI[b[1]] });

  /* ---------- shape ---------- */
  const legs = s => uni(.028, cap(s * .070, .30, .142, s * .075, .19, .126, .047, .033), cap(s * .075, .19, .126, s * .075, .06, .148, .033, .027), ell(s * .075, .027, .170, .034, .027, .044), ell(s * .060, .021, .200, .014, .018, .018), ell(s * .078, .021, .205, .014, .018, .018), ell(s * .094, .021, .196, .013, .018, .017));
  const hind = s => uni(.030, ell(s * .072, .262, -.158, .050, .090, .080), cap(s * .078, .235, -.135, s * .082, .175, -.115, .048, .036), cap(s * .082, .18, -.112, s * .078, .10, -.203, .035, .025), cap(s * .078, .10, -.205, s * .078, .045, -.185, .025, .024), ell(s * .078, .026, -.165, .032, .026, .044), ell(s * .064, .021, -.134, .013, .018, .017), ell(s * .081, .021, -.129, .013, .018, .017), ell(s * .096, .021, -.137, .012, .017, .016));
  const bodyD = uni(.05, uni(.07, ell(0, .322, -.170, .090, .096, .110), ell(0, .324, -.03, .086, .092, .15), ell(0, .322, .115, .096, .112, .115), ell(0, .362, .185, .074, .088, .078), cap(0, .38, .19, 0, .50, .262, .074, .066)), legs(1), legs(-1), hind(1), hind(-1));
  const headD = uni(.030, ell(0, .556, .298, .100, .092, .100), ell(.044, .520, .335, .050, .046, .052), ell(-.044, .520, .335, .050, .046, .052), cap(0, .515, .365, 0, .505, .442, .049, .041), ell(.021, .489, .432, .029, .029, .044), ell(-.021, .489, .432, .029, .029, .044), ell(0, .540, .400, .024, .020, .050), ell(.038, .594, .362, .030, .017, .022), ell(-.038, .594, .362, .030, .017, .022));
  const jawD = uni(.02, cap(0, .476, .350, 0, .470, .428, .032, .023), ell(0, .474, .432, .022, .014, .022));
  /* a long floppy leaf, with waves in it */
  const earD = s => { const a = V3(s * .080, .606, .284), b = V3(s * .140, .378, .296), u = b.clone().sub(a), L = u.length(); u.normalize(); const n = V3(s, 0, .10); n.addScaledVector(u, -n.dot(u)).normalize(); const w = V3().crossVectors(n, u); return (x, y, z) => { const px = x - a.x, py = y - a.y, pz = z - a.z, t = (px * u.x + py * u.y + pz * u.z) / L, c = clamp(t), wd = .032 + .040 * Math.sin(PI * clamp(c * .80 + .06)), q = px * w.x + py * w.y + pz * w.z, wave = .0055 * Math.sin(q * 95 + t * 7) * smooth(.1, .5, t) + .010 * Math.sin(t * 9 + q * 14) * smooth(.2, 1, t), h = px * n.x + py * n.y + pz * n.z - .010 - wave, th = .015 + .004 * Math.sin(PI * c), e = t < 0 ? t * L / .022 : t > 1 ? (t - 1) * L / .030 : 0, k = Math.sqrt((q / wd) ** 2 + (h / th) ** 2 + e * e); return (k - 1) * th * .9 } };
  const tuftD = uni(.018, ell(0, .630, .282, .068, .022, .062), ell(.020, .634, .345, .024, .016, .026), ell(-.024, .632, .350, .023, .016, .024), ell(.002, .641, .328, .030, .018, .028), ell(.066, .617, .300, .026, .022, .040), ell(-.066, .617, .300, .026, .022, .040), ell(.024, .650, .300, .024, .017, .024), ell(-.022, .652, .284, .026, .018, .026), ell(.040, .640, .262, .024, .017, .028), ell(-.044, .640, .256, .024, .017, .028), ell(-.004, .646, .250, .026, .016, .024));
  const tailD = uni(.02, cap(0, .368, -.245, 0, .44, -.315, .028, .022), cap(0, .44, -.315, 0, .545, -.352, .022, .010), ell(0, .455, -.342, .012, .062, .030));

  /* ---------- colour, fur length, which way it lies, which bones it follows ---------- */
  const C = h => { const c = new T.Color(h); return [c.r, c.g, c.b] }, mix = (a, b, t) => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];
  const CHOC = C("#512f24"), DARK = C("#341e18"), GING = C("#7a4d36"), TAN = C("#6d4735"), WHITE = C("#fffaf0");
  const seg = [["hips", 0, .318, -.21, 0, .32, -.11, .088], ["spine", 0, .325, -.08, 0, .325, .03, .088], ["chest", 0, .325, .07, 0, .335, .165, .098], ["neck", 0, .40, .205, 0, .50, .262, .068], ...both(s => s).flatMap(s => [["fa" + s, s * .072, .285, .143, s * .075, .205, .128, .042], ["fb" + s, s * .075, .175, .127, s * .075, .08, .145, .030], ["fc" + s, s * .075, .048, .150, s * .077, .024, .185, .032], ["ha" + s, s * .074, .262, -.158, s * .081, .20, -.12, .056], ["hb" + s, s * .082, .175, -.115, s * .078, .115, -.195, .030], ["hc" + s, s * .078, .088, -.202, s * .078, .028, -.155, .029]])].map(q => ({ i: BI[q[0]], d: cap(q[1], q[2], q[3], q[4], q[5], q[6], q[7]) }));
  const bodySkin = (x, y, z) => { const d = seg.map(q => [q.i, q.d(x, y, z)]).sort((a, b) => a[1] - b[1]).slice(0, 4), m = d[0][1], w = d.map(q => [q[0], Math.max(0, 1 - (q[1] - m) / .055) ** 2]), t = w.reduce((a, b) => a + b[1], 0); return w.map(q => [q[0], q[1] / t]) };
  const along = (names, ys) => (x, y, z) => { let i = 0; while (i < ys.length - 1 && (ys[0] > ys[1] ? y < ys[i + 1] : y > ys[i + 1])) i++; const j = Math.min(i + 1, ys.length - 1), t = j === i ? 0 : smooth(0, 1, (y - ys[i]) / (ys[j] - ys[i])); return [[BI[names[i]], 1 - t], [BI[names[j]], t]] };
  const PARTS = [
    { f: bodyD, lo: [-.16, -.01, -.30], hi: [.16, .60, .30], h: .0155, skin: bodySkin,
      col: (x, y, z, n) => { const bib = smooth(.066, .036, Math.abs(x) + .012 * Math.sin(y * 70)) * smooth(.185, .23, y) * smooth(.47, .42, y) * smooth(.155, .195, z); let c = mix(CHOC, DARK, smooth(.24, .10, y) * .75 + smooth(-.2, -.8, n[1]) * .4); c = mix(c, TAN, smooth(.1, .8, n[1]) * smooth(.25, .4, y) * .30); return mix(c, WHITE, bib) },
      fur: (x, y, z, n) => y < .05 ? .006 : y < .22 ? (n[2] < -.3 ? .024 : .009) : z > .15 && Math.abs(x) < .06 && y < .46 ? .026 : y < .27 ? .024 : .015, flow: (x, y, z) => y < .24 ? [0, -1, -.35] : z > .15 ? [0, -1, 0] : [0, -.45, -1] },
    { f: headD, lo: [-.13, .43, .17], hi: [.13, .67, .52], h: .0100, skin: () => [[BI.head, 1]],
      col: (x, y, z) => { let c = mix(CHOC, DARK, smooth(.50, .47, y) * .5); c = mix(c, TAN, smooth(.36, .43, z) * .55); c = mix(c, DARK, smooth(.036, .016, Math.hypot(Math.abs(x) - .0445, y - .5555)) * smooth(.34, .38, z) * .8); return mix(c, GING, smooth(.60, .635, y) * .7) },
      fur: (x, y, z) => z > .36 ? .0030 : y > .60 ? .012 : .0065, flow: (x, y, z) => z > .33 ? [x * 4, .3, -1] : [x * 6, -.6, -.8] },
    { thin: 1, f: jawD, lo: [-.05, .43, .30], hi: [.05, .52, .47], h: .0100, skin: () => [[BI.jaw, 1]], col: () => mix(CHOC, DARK, .45), fur: () => .004, flow: () => [0, -.4, -1] },
    ...both(s => ({ thin: 1, f: earD(s), lo: [s > 0 ? .02 : -.20, .33, .18], hi: [s > 0 ? .20 : -.02, .65, .40], h: .0112, skin: along(["ea" + s, "eb" + s, "ec" + s], [.575, .50, .43]),
      col: (x, y, z) => { const g = smooth(.52, .40, y) * .75 + smooth(.57, .61, y) * .6 + .25 * Math.max(0, Math.sin(z * 210 + y * 40)); return mix(mix(CHOC, DARK, .10), GING, clamp(g)) }, fur: (x, y) => lerp(.017, .028, smooth(.55, .40, y)), flow: () => [0, -1, 0] })),
    { f: tuftD, lo: [-.11, .575, .19], hi: [.11, .69, .40], h: .0105, skin: () => [[BI.head, 1]], col: (x, y, z) => mix(GING, C("#8f5e41"), smooth(.64, .68, y) * .6), fur: (x, y, z) => z > .345 ? .015 : .023, flow: (x, y, z) => [Math.sin(z * 80 + x * 40) * .9 + x * 16, -.25, Math.cos(x * 95) * .8 + (z - .29) * 9] },
    { thin: 1, f: tailD, lo: [-.06, .31, -.42], hi: [.06, .58, -.20], h: .0115, skin: along(["t1", "t2", "t3"], [.39, .46, .53]), col: (x, y) => mix(CHOC, GING, smooth(.46, .56, y) * .55), fur: (x, y, z) => .030, flow: () => [0, -.35, -1] }];

  const SH = shells;
  let GEO = null; const geo = () => GEO || (GEO = (() => { const P = [], N = [], CO = [], F = [], FL = [], SI = [], SW = [], S = [], I = [];
    PARTS.forEach(q => { const g = net(q.f, q.lo, q.hi, q.h * (q.thin ? Math.min(kd, 1.2) : kd)), p = g.attributes.position.array, n = g.attributes.normal.array, ix = g.index.array, m = p.length / 3, meta = []; for (let i = 0; i < m; i++) { const x = p[i * 3], y = p[i * 3 + 1], z = p[i * 3 + 2], nn = [n[i * 3], n[i * 3 + 1], n[i * 3 + 2]], sk = q.skin(x, y, z).filter(w => w[1] > .001); while (sk.length < 4) sk.push([0, 0]); const fl = q.flow(x, y, z, nn), l = Math.hypot(...fl) || 1; meta.push({ c: q.col(x, y, z, nn), f: q.fur(x, y, z, nn), fl: fl.map(v => v / l), sk }) }
      for (let s = 0; s < SH; s++) { const o = P.length / 3; for (let i = 0; i < m; i++) { P.push(p[i * 3], p[i * 3 + 1], p[i * 3 + 2]); N.push(n[i * 3], n[i * 3 + 1], n[i * 3 + 2]); const a = meta[i]; CO.push(...a.c); F.push(a.f); FL.push(...a.fl); a.sk.forEach(w => { SI.push(w[0]); SW.push(w[1]) }); S.push(s / (SH - 1)) } for (const k of ix) I.push(k + o) } g.dispose() });
    const g = new T.BufferGeometry(), at = (n, a, k) => g.setAttribute(n, new T.BufferAttribute(a, k)); at("position", new Float32Array(P), 3); at("normal", new Float32Array(N), 3); at("color", new Float32Array(CO), 3); at("aFur", new Float32Array(F), 1); at("aFlow", new Float32Array(FL), 3); at("aS", new Float32Array(S), 1); at("skinIndex", new Uint16Array(SI), 4); at("skinWeight", new Float32Array(SW), 4); g.setIndex(new T.BufferAttribute(new Uint32Array(I), 1)); return g })());

  /* the strands, seen end on: dots of different heights, tapering */
  const strands = (() => { let t = null; return () => { if (t) return t; const n = 256, d = new Uint8Array(n * n * 4), h = new Float32Array(n * n), r = 4.6; for (let k = 0; k < 2300; k++) { const cx = Math.random() * n, cy = Math.random() * n, t2 = .45 + .55 * Math.random(); for (let j = -5; j <= 5; j++) for (let i = -5; i <= 5; i++) { const x = Math.floor(cx) + i, y = Math.floor(cy) + j, e = Math.hypot(x - cx, y - cy) / r; if (e >= 1) continue; const q = ((y + n) % n) * n + (x + n) % n, v = t2 * (1 - e * e * .9); if (v > h[q]) h[q] = v } } for (let i = 0; i < n * n; i++) { d[i * 4] = h[i] * 255; d[i * 4 + 1] = Math.random() * 255; d[i * 4 + 3] = 255 } t = new T.DataTexture(d, n, n, T.RGBAFormat); t.wrapS = t.wrapT = T.RepeatWrapping; t.magFilter = T.LinearFilter; t.minFilter = T.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; return t } })();

  /* Fur is many layers deep, so it has its own very light shader: the lighting is worked out at each corner of the mesh, and each pixel only
     asks "is there a strand here?". `lit` holds the lights: a key light and a second one (directions), the fire (a place), and what comes
     from above and below. */
  const lit = () => ({ uKd: { value: V3(-.45, .62, .64).normalize() }, uKc: { value: new T.Color("#ffd9ae").multiplyScalar(.95) }, uGd: { value: V3(.8, .4, .3).normalize() }, uGc: { value: new T.Color("#9fc4ff").multiplyScalar(.22) }, uFp: { value: V3(0, .4, .3) }, uFc: { value: new T.Color(0, 0, 0) }, uAu: { value: new T.Color("#8f8478") }, uAd: { value: new T.Color("#6a4a38") }, uIc: { value: 0 } });
  function material(U) { return new T.ShaderMaterial({ vertexColors: true, uniforms: Object.assign(U, { tF: { value: strands() } }), vertexShader: `#include <common>
      #include <skinning_pars_vertex>
      attribute float aFur,aS;attribute vec3 aFlow;uniform vec3 uKd,uKc,uGd,uGc,uFp,uFc,uAu,uAd;uniform float uB,uIc;varying vec3 vB,vNb,vC;varying float vS,vF;
      void main(){vec3 nn=normalize(normal),fl=aFlow-nn*dot(aFlow,nn)*.85;float ln=aFur*1.25;vec3 transformed=position+nn*ln*aS*(1.-.42*aS)+fl*ln*aS*aS*.85,objectNormal=normalize(nn+fl*.35*aS);
        #include <skinbase_vertex>
        #include <skinnormal_vertex>
        #include <skinning_vertex>
        vec4 wp=modelMatrix*vec4(transformed,1.);vec3 N=normalize(mat3(modelMatrix)*objectNormal),V=normalize(cameraPosition-wp.xyz),fd=uFp-wp.xyz;float d2=dot(fd,fd);
        vec3 L=mix(uAd,uAu,N.y*.5+.5)+uKc*max(0.,dot(N,uKd)*.82+.18)+uGc*max(0.,dot(N,uGd)*.8+.2)+uFc*max(0.,dot(N,fd)/sqrt(d2)*.75+.25)/pow(max(d2,.04),.7);
        float rim=pow(1.-clamp(dot(N,V),0.,1.),3.);vC=color*uB*L*(1.+rim*.75*aS);vC=mix(vC,vec3(.42,.78,1.12)*(dot(vC,vec3(.3,.6,.1))*1.2+.03),uIc*.6);
        vB=position;vNb=nn;vS=aS;vF=aFur;gl_Position=projectionMatrix*viewMatrix*wp;}`, fragmentShader: `uniform sampler2D tF;varying vec3 vB,vNb,vC;varying float vS,vF;
      void main(){vec3 an=abs(vNb);vec2 fu=an.x>an.y&&an.x>an.z?vB.zy:an.y>an.z?vB.xz:vB.xy;fu*=vec2(1.,.50)*(vF<.0045?7.:4.6);vec2 ft=texture2D(tF,fu).rg;if(vS>0.&&ft.r<.10+.86*vS)discard;
        gl_FragColor=vec4(vC*(mix(.50,1.20,vS)*(.86+.28*ft.g)*(.80+.34*ft.r)),1.);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }` }) }

  /* ---------- poses ----------
     hy hip height, hz hips forward, hp body tipped up, sp and cp extra bend in the back and chest, nk neck (+ up and back), hd head (+ nose up),
     f and h: how wide, how high and how far forward the paws are; pf and ph: how the paws tip; tp tail (+ up) */
  const STAND = { hy: .315, hz: 0, hp: 0, sp: 0, cp: 0, nk: .05, hd: -.05, fx: .075, fy: 0, fz: .160, hx: .078, hhy: 0, hhz: -.175, pf: 0, ph: 0, tp: .15, ro: 0, sq: 0 };
  const POSE = { stand: STAND,
    proud: { ...STAND, nk: .22, hd: -.10, tp: .5 },
    sit: { ...STAND, hy: .125, hz: .02, hp: .80, sp: .06, cp: .04, nk: -.42, hd: -.30, fz: .155, fx: .070, hx: .115, hhz: -.025, ph: .05, tp: -1.15 },
    lie: { ...STAND, hy: .112, hp: .09, sp: .10, cp: .12, nk: .10, hd: -.10, fy: -.022, fz: .420, fx: .078, hx: .105, hhy: .012, hhz: -.470, ph: 1.55, pf: .10, tp: -.75 },
    sleep: { ...STAND, hy: .108, hp: 0, sp: 0, cp: -.02, nk: -1.10, hd: .86, fy: -.022, fz: .425, fx: .066, hx: .110, hhy: .012, hhz: -.470, ph: 1.55, pf: .10, tp: -.95 },
    bow: { ...STAND, hy: .325, hp: -.50, sp: -.05, cp: .10, nk: .75, hd: .02, fz: .345, fx: .085, fy: -.01, hhz: -.165, tp: .75 },
    crouch: { ...STAND, hy: .205, hp: .02, nk: .15, hd: .05, fz: .185, hhz: -.135, tp: .1 },
    leap: { ...STAND, hy: .33, hp: .10, sp: -.06, nk: .10, hd: 0, fz: .33, fy: .16, hhz: -.40, hhy: .10, ph: .9, pf: .5, tp: .5 },
    up: { ...STAND, hy: .268, hz: .055, hp: 1.12, sp: .04, cp: .02, nk: -.62, hd: -.38, fx: .068, fy: .50, fz: .235, pf: -.35, hhz: -.150, tp: -.55 },
    beg: { ...STAND, hy: .125, hz: .02, hp: 1.18, nk: -.70, hd: -.42, fx: .05, fy: .34, fz: .16, pf: .9, hx: .115, hhz: -.02, tp: -1.2 },
    sniff: { ...STAND, nk: -.95, hd: .10, tp: .35 },
    shake: { ...STAND, hy: .30, nk: -.05, hd: 0, fx: .092, hx: .098, tp: .2 } };
  const PK = Object.keys(STAND);

  /* ---------- the little hard parts ---------- */
  const eyeT = () => { const c = cnv(256, 128), x = c.getContext("2d"); x.fillStyle = "#2a150c"; x.fillRect(0, 0, 256, 128); const g = x.createRadialGradient(64, 64, 9, 64, 64, 25); g.addColorStop(0, "#e09a44"); g.addColorStop(.72, "#b06a28"); g.addColorStop(1, "#3a1d0d"); x.fillStyle = g; x.beginPath(); x.arc(64, 64, 27, 0, 7); x.fill(); x.fillStyle = "#050302"; x.beginPath(); x.arc(64, 64, 16.5, 0, 7); x.fill(); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; return t };
  let SHARED = null; const shared = () => SHARED || (SHARED = { eye: new T.MeshPhysicalMaterial({ map: eyeT(), roughness: .06, clearcoat: 1, clearcoatRoughness: .03 }), glint: new T.MeshBasicMaterial({ color: "#ffffff" }), lid: new T.MeshStandardMaterial({ color: "#432519", roughness: .8 }), nose: new T.MeshPhysicalMaterial({ color: "#4a2a22", roughness: .28, clearcoat: .8, clearcoatRoughness: .25 }), dark: new T.MeshStandardMaterial({ color: "#2a0f0d", roughness: .7 }), tongue: new T.MeshPhysicalMaterial({ color: "#e0707f", roughness: .35, clearcoat: .5 }), collar: new T.MeshPhysicalMaterial({ color: "#1c5fd0", roughness: .45, clearcoat: .35 }), gold: new T.MeshStandardMaterial({ color: "#f0b93c", roughness: .22, metalness: 1 }),
    ball: new T.SphereGeometry(1, 24, 18), nose_g: net(uni(.008, ell(0, 0, 0, .0235, .0160, .016), ell(0, -.010, .002, .012, .011, .011)), [-.03, -.03, -.03], [.03, .03, .03], .004), tongue_g: (() => { const g = new T.SphereGeometry(1, 18, 14), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), t = (z + 1) / 2; p.setXYZ(i, x * .019 * (1 + .18 * t), y * .0055 - .030 * t * t - .004 * (1 - x * x) * (y > 0 ? 1 : 0), z * .036 + .036) } g.computeVertexNormals(); return g })(), lid_g: new T.SphereGeometry(1, 20, 12, 0, PI * 2, 0, PI * .5), tor: new T.TorusGeometry(.080, .0125, 12, 40), tag_g: net(uni(.008, cap(-.013, -.004, 0, .013, -.004, 0, .0085), ell(-.018, .003, 0, .0095, .0085, .006), ell(-.018, -.011, 0, .0095, .0085, .006), ell(.018, .003, 0, .0095, .0085, .006), ell(.018, -.011, 0, .0095, .0085, .006), cap(0, .004, 0, 0, .018, 0, .004)), [-.036, -.028, -.014], [.036, .030, .014], .0035) });

  const q1 = new T.Quaternion(), q2 = new T.Quaternion(), X = V3(1, 0, 0), Y = V3(0, 1, 0), Z = V3(0, 0, 1), e1 = new T.Euler(), a1 = V3(), a2 = V3(), a3 = V3(), a4 = V3(), m1 = new T.Matrix4();
  const bp = n => V3(B[BI[n]][2], B[BI[n]][3], B[BI[n]][4]);

  class Dog {
    constructor() { this.g = new T.Group(); this.U = { uB: { value: 1 }, ...lit() }; const bones = this.b = {}, list = B.map((b, i) => { const o = new T.Bone(); o.name = b[0]; bones[b[0]] = o; if (b[1] >= 0) { const p = B[b[1]]; o.position.set(b[2] - p[2], b[3] - p[3], b[4] - p[4]) } return o }); B.forEach((b, i) => { if (b[1] >= 0) list[b[1]].add(list[i]) }); this.g.add(list[0]);
      this.mat = material(this.U); this.mesh = new T.SkinnedMesh(geo(), this.mat); this.mesh.frustumCulled = false; this.g.add(this.mesh); this.g.updateMatrixWorld(true); this.mesh.bind(new T.Skeleton(list)); this.mesh.castShadow = false;
      const S = shared(), add = (bone, g, m, x, y, z, s) => { const o = new T.Mesh(g, m), b = B[BI[bone]]; o.position.set(x - b[2], y - b[3], z - b[4]); if (s) typeof s === "number" ? o.scale.setScalar(s) : o.scale.set(...s); bones[bone].add(o); return o };
      this.eyes = both(s => { const e = add("head", S.ball, S.eye, s * .0445, .5555, .3745, .0272); e.rotation.set(-.04, s * .20, 0); const gl = add("head", S.ball, S.glint, s * .0445 + .0085, .5665, .3985, .0046), lid = add("head", S.lid_g, S.lid, s * .0445, .5555, .3745, .0292); return { e, gl, lid, s } });
      this.nose = add("head", S.nose_g, S.nose, 0, .5265, .4845); this.mouthIn = add("jaw", S.ball, S.dark, 0, .486, .392, [.027, .010, .046]); this.tongue = add("jaw", S.tongue_g, S.tongue, 0, .487, .385); this.tongue.visible = false;
      this.collar = add("neck", S.tor, S.collar, 0, .432, .222); this.collar.rotation.x = PI / 2 + .52; this.collar.scale.set(1, 1.08, 1.5); this.tag = add("neck", S.tag_g, S.gold, 0, .376, .312); this.tag.rotation.x = -.12;
      this.P = { ...STAND }; this.to = STAND; this.name = "stand"; this.t = Math.random() * 9; this.ph = 0; this.speed = 0; this.wag = .3; this.wagT = .3; this.wagP = 0; this.pant = 0; this.pantT = 0; this.jaw = 0; this.jawT = 0; this.lid = 0; this.lidT = 0; this.blink = 2; this.lx = this.ly = 0; this.lxT = this.lyT = 0; this.tiltH = 0; this.tiltT = 0; this.acts = []; this.k = 7; this.y = 0; this.brk = 0; this.shk = 0; this.calm = false; this.br = 0; this.flat = 0;
      this.ear = both(s => ({ s, a: V3(), v: V3(), p: null })); this.step(0) }
    /* change pose; k is how briskly */
    pose(n, k = 7) { if (POSE[n]) { this.to = POSE[n]; this.name = n; this.k = k } return this }
    snap(n) { this.pose(n); Object.assign(this.P, this.to); this.ear.forEach(e => { e.p = null }); return this }
    look(x, y, tilt = 0) { this.lxT = clamp(x, -1.25, 1.25); this.lyT = clamp(y, -.8, .8); this.tiltT = tilt }
    bark() { this.brk = 1 }
    shake() { this.shk = 1 }
    leg(a, b, c, sole, tx, ty, tz, tip, hx, hz) { const bo = this.b, A = bo[a], M = bo[b], E = bo[c], pa = bp(a), pb = bp(b), pc = bp(c); const la = a1.copy(pb).sub(pa).length(), lb = a1.copy(pc).sub(pb).length(); q1.setFromAxisAngle(X, tip); const T2 = a2.copy(pc).sub(sole).applyQuaternion(q1); T2.x += tx; T2.y += ty; T2.z += tz; const S = a1.setFromMatrixPosition(A.matrixWorld).applyMatrix4(this.inv), d = T2.sub(S), L = clamp(d.length(), Math.abs(la - lb) + .004, la + lb - .0015); d.normalize(); const h = a3.set(hx, 0, hz); h.addScaledVector(d, -h.dot(d)).normalize(); const ca = clamp((la * la + L * L - lb * lb) / (2 * la * L), -1, 1), sa = Math.sqrt(1 - ca * ca), m = a4.copy(d).multiplyScalar(ca).addScaledVector(h, sa).multiplyScalar(la);
      const qa = new T.Quaternion().setFromUnitVectors(V3().copy(pb).sub(pa).normalize(), V3().copy(m).normalize()), end = V3().copy(d).multiplyScalar(L).sub(m).normalize(), qb = new T.Quaternion().setFromUnitVectors(V3().copy(pc).sub(pb).normalize(), end), qp = new T.Quaternion().setFromRotationMatrix(m1.multiplyMatrices(this.inv, A.parent.matrixWorld)); A.quaternion.copy(qp).invert().multiply(qa); M.quaternion.copy(qa).invert().multiply(qb); E.quaternion.copy(qb).invert().multiply(q1) }
    step(dt) { const P = this.P, b = this.b, k = 1 - Math.exp(-dt * this.k); this.t += dt; const t = this.t; for (const n of PK) P[n] += (this.to[n] - P[n]) * k;
      const ap = (a, T1, r) => this[a] += (T1 - this[a]) * (1 - Math.exp(-dt * r)); ap("wag", this.wagT, 5); ap("pant", this.pantT, 4); ap("lx", this.lxT, 6); ap("ly", this.lyT, 6); ap("tiltH", this.tiltT, 5);
      /* walking and running: each paw goes back along the floor, then swings forward */
      const v = this.speed, run = smooth(1.0, 2.0, v), mv = smooth(.02, .25, v), stride = lerp(.26, .62, run) * (v < .5 ? .7 + v * .6 : 1); this.ph += dt * v / (stride * 1.85); const off = [0, lerp(.5, .10, run), lerp(.5, .52, run), lerp(0, .62, run)], feet = [[P.fx, P.fy, P.fz], [-P.fx, P.fy, P.fz], [P.hx, P.hhy, P.hhz], [-P.hx, P.hhy, P.hhz]].map((f, i) => { if (mv < .01) return [...f, 0]; const u = ((this.ph + off[i]) % 1 + 1) % 1, st = .54, on = u < st, a = on ? u / st : (u - st) / (1 - st), z = on ? lerp(.5, -.5, a) : lerp(-.5, .5, a * a * (3 - 2 * a)), y = on ? 0 : Math.sin(a * PI) * lerp(.045, .085, run); return [f[0], f[1] + y * mv, f[2] + z * stride * mv, on ? 0 : Math.sin(a * PI) * .8 * mv] });
      const g2 = this.ph * PI * 2, bob = mv * (lerp(.007, .030, run) * Math.sin(run > .5 ? g2 : g2 * 2)), gp = mv * run * .13 * Math.sin(g2 + 1.1);
      /* shaking himself, barking, breathing */
      if (this.shk > 0) this.shk = Math.max(0, this.shk - dt / 1.15); if (this.brk > 0) this.brk = Math.max(0, this.brk - dt / .30); const sk = this.shk > 0 ? Math.sin(t * 46) * Math.sin(this.shk * PI) : 0, bk = this.brk > 0 ? Math.sin(this.brk * PI) : 0, br = Math.sin(t * lerp(1.5, 15, this.pant)) * lerp(.0022, .0036, this.pant);
      b.root.position.y = 0; b.hips.position.set(0, P.hy + bob + br * .6, B[1][4] + P.hz - bk * .012); const wagB = Math.sin(this.wagP) * this.wag * (P.hy > .2 ? .10 : .03); b.hips.rotation.set(-(P.hp + gp), wagB, P.ro + sk * .20); b.spine.rotation.set(-(P.sp - gp * .8), -wagB * 1.2, sk * .18); b.chest.rotation.set(-(P.cp - gp * .6) - br * 2, -wagB * .5, sk * .20); b.chest.scale.setScalar(1 + br * 3);
      const lx = this.lx, ly = this.ly; b.neck.rotation.set(-(P.nk + ly * .35 + bk * .28) + this.pant * .02 * Math.sin(t * 15), lx * .42, sk * .22, "YXZ"); b.head.rotation.set(-(P.hd + ly * .65 + bk * .22), lx * .62, this.tiltH + sk * .42, "YXZ");
      this.wagP += dt * lerp(6, 21, clamp(this.wag)); const wg = Math.sin(this.wagP) * this.wag; b.t1.rotation.set(-P.tp * .8 + .25 * this.wag, wg * .62, wg * .30); b.t2.rotation.set(-P.tp * .25, wg * .45, wg * .15); b.t3.rotation.set(-P.tp * .15, Math.sin(this.wagP - .9) * this.wag * .5, 0);
      /* mouth */
      ap("jaw", Math.max(this.jawT, this.pant * .42), 14); const jo = Math.max(this.jaw + this.pant * .07 * Math.sin(t * 15), bk * .75); b.jaw.rotation.x = jo * .62; const tg = smooth(.25, .8, this.pant); this.tongue.visible = tg > .02 || bk > .2; this.tongue.scale.set(1, 1, .45 + .75 * tg); this.tongue.rotation.x = .10 + .28 * tg + .06 * Math.sin(t * 15 + 1) * this.pant; this.mouthIn.visible = jo > .04;
      /* eyes */
      this.blink -= dt; if (this.blink < -.16) this.blink = rnd(1.8, 5.5); const bl = this.blink < 0 ? Math.sin(-this.blink / .16 * PI) : 0; ap("lid", this.lidT, 7); const lid = clamp(Math.max(.17, this.lid, bl, bk * .3)); this.eyes.forEach(e => { e.lid.rotation.set(lerp(-1.02, 1.12, lid), 0, e.s * lerp(-.20, 0, lid)); e.gl.visible = lid < .55 });
      /* legs, once the body has moved */
      this.g.updateMatrixWorld(true); this.inv = (this.inv || new T.Matrix4()).copy(this.g.matrixWorld).invert(); const fs = V3(.075, 0, .160), hs = V3(.078, 0, -.175);
      feet.forEach((f, i) => { const s = i % 2 ? -1 : 1, F = i < 2; fs.x = hs.x = 0; const so = F ? V3(s * .075, 0, .160) : V3(s * .078, 0, -.175); F ? this.leg("fa" + s, "fb" + s, "fc" + s, so, f[0], f[1], f[2], P.pf + f[3] * .9, s * .10, -1) : this.leg("ha" + s, "hb" + s, "hc" + s, so, f[0], f[1], f[2], P.ph + f[3] * .7, s * (.18 + P.sp * 0), P.ph > 1 ? -.05 : 1) });
      this.ears(dt); this.tag.rotation.z = (mv * .30 + this.wag * .10 + Math.abs(sk) * .6) * Math.sin(t * 17) }
    /* the ears hang down whatever his head's doing, and swing */
    ears(dt) { const H = this.b.head; H.updateMatrixWorld(true); const inv = m1.copy(H.matrixWorld).invert(), sc = this.g.matrixWorld.getMaxScaleOnAxis(); this.ear.forEach(e => { const s = e.s, root = a1.set(s * .086, .092, .023).applyMatrix4(H.matrixWorld), L = .19 * sc; if (!e.p || e.p.distanceTo(root) > L * 3) { e.p = V3().copy(root); e.p.y -= L; e.v.set(0, 0, 0) } const n = Math.max(1, Math.ceil(dt / .008)), h = Math.min(dt, .05) / n; for (let i = 0; i < n; i++) { e.v.y -= 15 * sc * h; e.v.multiplyScalar(Math.exp(-3.2 * h)); e.p.addScaledVector(e.v, h); const d = a2.copy(e.p).sub(root), l = d.length() || 1e-4, c = a3.copy(root).addScaledVector(d, L / l); if (h > .0005) e.v.addScaledVector(a4.copy(c).sub(e.p), .85 / h); e.p.copy(c); /* never through his head */ const q = a4.copy(e.p).applyMatrix4(inv); if (q.x * s < .128) { q.x = s * .128; e.p.copy(q.applyMatrix4(H.matrixWorld)); e.v.multiplyScalar(.7) } }
        const d = a2.copy(e.p).applyMatrix4(inv).sub(a3.set(s * .086, .092, .023)).normalize(), b0 = a3.set(s * .054, -.214, .010).normalize(); q1.setFromUnitVectors(b0, d); const o = this.b["ea" + s], p = this.b["eb" + s], r = this.b["ec" + s]; q2.identity().slerp(q1, .62); o.quaternion.copy(q2); q2.identity().slerp(q1, .28); p.quaternion.copy(q2); q2.identity().slerp(q1, .16); r.quaternion.copy(q2) }) }
    /* something in his mouth */
    hold(o) { if (this.held && this.held !== o) this.b.head.remove(this.held); this.held = o || null; if (o) { o.position.set(0, -.022, .190); this.b.head.add(o) } this.jawT = o ? .34 : 0 }
    dispose() { this.mat.dispose() } }
  return { Dog, POSE, geo };
}
