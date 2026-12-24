/* show.js: the scoreboard as a real room on Christmas Eve.
   The room is one path-traced picture whose light sources were rendered separately (fire, fairy lights, moonlight, lamps),
   so the page can flicker, dim or freeze the light live. Everything that moves (cards, shelves, letters, snow globes, things
   thrown) is real 3D in front of it. The page (index.html) runs the game and calls sync() on every change and fire() for each moment.
   All foreground sizes are in screen pixels: one stage unit is one CSS pixel when the camera is at rest. */
import * as T from "./lib/three-b.js";

const SLOTS = ["L", "I", "N", "K", "E1", "E2"];
const COL = { L: "#19b0e6", I: "#b3238e", N: "#8dc740", K: "#2b2b30", E1: "#f04323", E2: "#46ac4d" };
const FOV = 36, D0 = 3.1;                                   // rest camera: vertical field of view, metres to the stage plane
const CAM = new T.Vector3(0, 1.95, 5.6), TGT = new T.Vector3(0, 1.12, 0);
const PI = Math.PI, rnd = (a = 1, b) => b === undefined ? Math.random() * a : a + Math.random() * (b - a);
const clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, lerp = (a, b, t) => a + (b - a) * t;
const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t) };
const EASE = {
  lin: x => x, out: x => 1 - (1 - x) ** 3, out5: x => 1 - (1 - x) ** 5, in: x => x ** 3, io: x => x < .5 ? 4 * x ** 3 : 1 - (-2 * x + 2) ** 3 / 2,
  back: x => 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2, soft: x => x * x * (3 - 2 * x),
  bounce: x => { const n = 7.5625, d = 2.75; if (x < 1 / d) return n * x * x; if (x < 2 / d) return n * (x -= 1.5 / d) * x + .75; if (x < 2.5 / d) return n * (x -= 2.25 / d) * x + .9375; return n * (x -= 2.625 / d) * x + .984375 },
  elastic: x => x === 0 || x === 1 ? x : 2 ** (-9 * x) * Math.sin((x * 8 - .75) * (2 * PI) / 3) + 1
};
/* a spring: x follows `to`, kick() gives it a push */
class Spring { constructor(x = 0, k = 120, c = 12) { this.x = this.to = x; this.v = 0; this.k = k; this.c = c }
  step(dt) { const n = Math.max(1, Math.ceil(dt / .006)), h = dt / n; for (let i = 0; i < n; i++) { this.v += (-(this.x - this.to) * this.k - this.v * this.c) * h; this.x += this.v * h } return this.x }
  kick(v) { this.v += v } snap(x) { this.x = this.to = x; this.v = 0 } }

const NOISE = `
float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){float a=.5,s=0.;for(int i=0;i<4;i++){s+=a*vn(p);p=p*2.03+vec2(17.1,9.2);a*=.5;}return s;}`;

export async function createShow(o) {
  const base = o.base || "./set/", canvas = o.canvas, root = o.root;
  const S = { phase: "none", teams: [] };                   // last state from the page
  const clock = { t: 0, dt: 0 };                            // seconds, advanced by the loop (or by advance() in tests)
  let W = 1920, H = 1080, disposed = false;

  /* ---------- tweens ---------- */
  const tws = new Set();
  const tween = (ms, fn, { ease = EASE.out, delay = 0, end } = {}) => { const w = { t0: clock.t + delay / 1000, d: Math.max(.001, ms / 1000), fn, ease, end, off: false }; tws.add(w); return w };
  const later = (ms, fn) => tween(1, () => {}, { delay: ms, end: fn });
  const stop = w => { if (w) w.off = true };
  function stepTweens() { for (const w of [...tws]) { if (w.off) { tws.delete(w); continue } const p = (clock.t - w.t0) / w.d; if (p < 0) continue; const q = Math.min(1, p); w.fn(w.ease(q), q); if (p >= 1) { tws.delete(w); if (w.end && !w.off) w.end() } } }

  /* ---------- renderer and quality ---------- */
  const renderer = new T.WebGLRenderer({ canvas, antialias: false, alpha: false, depth: false, stencil: false, powerPreference: "high-performance" });
  if (!renderer.capabilities.isWebGL2) throw new Error("no webgl2");
  renderer.toneMapping = T.NoToneMapping; renderer.outputColorSpace = T.LinearSRGBColorSpace; renderer.autoClear = true;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = T.PCFSoftShadowMap;
  const maxAniso = Math.min(8, renderer.capabilities.getMaxAnisotropy());
  /* quality steps, best first; the page starts on the best and steps down only if the screen can't keep up */
  const QUAL = [{ mp: 2.3, ms: 4, sh: 1 }, { mp: 1.6, ms: 4, sh: 1 }, { mp: 1.1, ms: 4, sh: 1 }, { mp: 1.1, ms: 2, sh: 0 }, { mp: .7, ms: 2, sh: 0 }, { mp: .45, ms: 0, sh: 0 }, { mp: .28, ms: 0, sh: 0 }];   // mp: million pixels drawn (2.1 is full 1080p; a 4K TV is still drawn at about that)
  const prOf = i => Math.min(window.devicePixelRatio || 1, 2, Math.sqrt(QUAL[i].mp * 1e6 / (W * H)));
  const q = { i: 0, auto: true, ...(o.quality || {}) };
  /* Which quality step to be on, from the frame rate and how long a whole frame takes to draw. The two aren't the same thing: a
     laptop saving its battery holds the browser at 30 a second however little there is to draw, and a rougher picture wouldn't help.
     Its graphics chip slows down to suit, too, so a frame can seem to take longer than it needs. So: if a frame is quick to draw, or
     halving the picture makes no difference to the rate, we're being held. Go back to the best picture and stay there. Otherwise
     step down until it's smooth, and back up again if it was only a slow patch.
     m: what we know so far. Returns the step to use. */
  const qWeight = i => QUAL[i].mp * (1 + QUAL[i].ms * .12) + .15;
  function qJudge(m, i, fps, cost, now, same) { const last = QUAL.length - 1, slow = fps < 46, iv = 1000 / fps, down = () => { let j = i; do j++; while (j < last && same(i, j)); return cost > room * 2.5 && j < last ? j + 1 : j };
    if (fps > 50) m.cap = m.from = 0; else if (slow && cost < 14) m.cap = iv; const room = m.cap ? m.cap * .8 : 14.5;
    if (slow && cost > room) { m.good = 0;
      if (m.from && fps > m.from.fps * 1.12) m.from = 0;
      if (m.from && cost < iv * .8 && qWeight(i) <= qWeight(m.from.i) * .56) { const b = m.from.i; m.cap = iv; m.from = m.bad = 0; return b }
      if (++m.bad < 2 || i >= last) return i; m.bad = 0; if (m.up && now - m.up < 25) m.top = i + 1; if (!m.from && cost < iv * .8) m.from = { i, fps }; return down() }
    m.bad = 0; let j = i; do j--; while (j > m.top && same(i, j)); if (j < m.top || same(i, j) || cost * qWeight(j) / qWeight(i) > room * .85) { m.good = 0; return i } if (++m.good < 3) return i; m.good = 0; m.up = now; return j }
  const scene = new T.Scene(), cam = new T.PerspectiveCamera(FOV, 16 / 9, .1, 60);
  cam.position.copy(CAM); cam.lookAt(TGT); cam.updateMatrixWorld();
  const restQ = cam.quaternion.clone(), FWD = TGT.clone().sub(CAM).normalize(), RIGHT = new T.Vector3(1, 0, 0).applyQuaternion(restQ), UP = new T.Vector3(0, 1, 0).applyQuaternion(restQ);

  /* ---------- loading ---------- */
  const texs = new T.TextureLoader();
  const loadTex = (u, { srgb = false, mip = true, rep = false } = {}) => new Promise((res, rej) => texs.load(u, t => { t.colorSpace = srgb ? T.SRGBColorSpace : T.NoColorSpace; t.generateMipmaps = mip; t.minFilter = mip ? T.LinearMipmapLinearFilter : T.LinearFilter; t.anisotropy = maxAniso; if (rep) t.wrapS = t.wrapT = T.RepeatWrapping; res(t) }, undefined, () => rej(new Error("couldn't load " + u))));
  const getJ = u => fetch(u).then(r => { if (!r.ok) throw new Error(u); return r.json() }), getB = u => fetch(u).then(r => { if (!r.ok) throw new Error(u); return r.arrayBuffer() });
  const V = o.v ? "?v=" + o.v : "";
  const [meta, glyphs, depthBuf, tFire, tTree, tMoon, tRoom, envT, wood, frostT, treats] = await Promise.all([
    getJ(base + "meta.json" + V), getJ(base + "glyphs.json" + V), getB(base + "depth.bin" + V),
    ...["fire", "tree", "moon", "room"].map(n => loadTex(base + n + ".jpg" + V)), loadTex(base + "env.jpg" + V, { mip: false }), loadTex(base + "wood.jpg" + V, { srgb: true, rep: true }), loadTex(base + "frost.jpg" + V, { rep: true }),
    getJ(base + "treats.json" + V).then(async j => ({ j, b: await getB(base + "treats.bin" + V) })).catch(() => null)]);
  const marleyT = meta.marley ? await Promise.all(["fire", "tree", "moon", "room"].map(n => loadTex(base + "marley-" + n + ".jpg" + V, { mip: false }))).catch(() => null) : null;

  /* ---------- post: glow, exposure, film curve ---------- */
  const quadCam = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1), quad = new T.Mesh(new T.PlaneGeometry(2, 2)), qScene = new T.Scene(); quad.frustumCulled = false; qScene.add(quad);
  const QV = `varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}`;
  const pass = (fs, u) => new T.ShaderMaterial({ vertexShader: QV, fragmentShader: "varying vec2 vUv;\n" + fs, uniforms: u, depthTest: false, depthWrite: false });
  const mPre = pass(`uniform sampler2D t;uniform vec2 px;uniform float thr;vec3 f(vec2 u){vec3 c=min(texture2D(t,u).rgb,vec3(24.));float l=max(c.r,max(c.g,c.b));c*=max(l-thr,0.)/max(l,1e-4);return c/(1.+l*.18);}
    void main(){vec3 s=f(vUv+px*vec2(-1.,-1.))+f(vUv+px*vec2(1.,-1.))+f(vUv+px*vec2(-1.,1.))+f(vUv+px*vec2(1.,1.));gl_FragColor=vec4(s*.25,1.);}`, { t: { value: null }, px: { value: new T.Vector2() }, thr: { value: 1.0 } });
  const mDown = pass(`uniform sampler2D t;uniform vec2 px;void main(){vec3 s=texture2D(t,vUv).rgb*4.;s+=texture2D(t,vUv+px).rgb+texture2D(t,vUv-px).rgb+texture2D(t,vUv+vec2(px.x,-px.y)).rgb+texture2D(t,vUv+vec2(-px.x,px.y)).rgb;gl_FragColor=vec4(s/8.,1.);}`, { t: { value: null }, px: { value: new T.Vector2() } });
  const mUp = pass(`uniform sampler2D t,t2;uniform vec2 px;uniform float k;void main(){vec3 s=texture2D(t,vUv+vec2(-px.x*2.,0.)).rgb+texture2D(t,vUv+vec2(px.x*2.,0.)).rgb+texture2D(t,vUv+vec2(0.,px.y*2.)).rgb+texture2D(t,vUv+vec2(0.,-px.y*2.)).rgb;
    s+=(texture2D(t,vUv+vec2(-px.x,px.y)).rgb+texture2D(t,vUv+px).rgb+texture2D(t,vUv+vec2(px.x,-px.y)).rgb+texture2D(t,vUv-px).rgb)*2.;gl_FragColor=vec4(s/12.*k+texture2D(t2,vUv).rgb,1.);}`, { t: { value: null }, t2: { value: null }, px: { value: new T.Vector2() }, k: { value: 1 } });
  const post = { uExp: { value: 1.45 }, uBloom: { value: .245 }, uVig: { value: .62 }, uFade: { value: 0 }, uFlash: { value: new T.Color(0, 0, 0) }, uT: { value: 0 }, tS: { value: null }, tB: { value: null }, uSat: { value: 1 }, uFrost: { value: 0 }, tF: { value: frostT }, uAsp: { value: 1.78 } };
  const mOut = pass(`uniform sampler2D tS,tB,tF;uniform float uExp,uBloom,uVig,uFade,uT,uSat,uFrost,uAsp;uniform vec3 uFlash;
    vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
    float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
    void main(){vec2 q=vUv-.5;vec2 uv=vUv;float fr=0.;
      if(uFrost>.001){float e=smoothstep(.62-.34*uFrost,.86,length(q*vec2(1.18,1.25)));float f=texture2D(tF,vUv*vec2(uAsp,1.)*1.1).r;fr=clamp(e*(.35+f*1.1)*uFrost,0.,1.);uv+=(f-.5)*.018*fr;}
      vec3 c=texture2D(tS,uv).rgb+texture2D(tB,uv).rgb*uBloom;
      float l=dot(c,vec3(.2126,.7152,.0722));c=mix(vec3(l),c,uSat);
      c*=uExp*(1.-uVig*dot(q,q)*1.7);c=mix(c,vec3(.62,.86,1.05)*(.55+l),fr*.85);c+=uFlash;c=aces(c)*uFade;
      c=mix(c*12.92,1.055*pow(max(c,vec3(1e-5)),vec3(1./2.4))-.055,step(vec3(.0031308),c));
      c+=(h(vUv*vec2(1920.,1080.)+fract(uT)*61.)-.5)*.012;gl_FragColor=vec4(c,1.);}`, post);
  const RTs = { main: null, b: [] };
  const mkRT = (w, h, ms, d) => new T.WebGLRenderTarget(Math.max(2, w | 0), Math.max(2, h | 0), { type: T.HalfFloatType, samples: ms, depthBuffer: d, resolveDepthBuffer: false, minFilter: T.LinearFilter, magFilter: T.LinearFilter, generateMipmaps: false });
  function sizeRT() {
    const Q = QUAL[q.i], pr = prOf(q.i), w = Math.round(W * pr), h = Math.round(H * pr), ms = o.noMSAA ? 0 : Q.ms;
    renderer.setPixelRatio(1); renderer.setSize(w, h, false); canvas.style.width = "100%"; canvas.style.height = "100%";
    RTs.main && RTs.main.dispose(); RTs.b.forEach(p => p.forEach(r => r.dispose())); RTs.main = mkRT(w, h, ms, true); RTs.b = []; let bw = w / 2, bh = h / 2;
    for (let i = 0; i < 4; i++) { bw = bw / 2; bh = bh / 2; RTs.b.push([mkRT(bw, bh, 0, false), mkRT(bw, bh, 0, false)]) } RTs.w = w; RTs.h = h; RTs.pr = pr;
    renderer.shadowMap.enabled = !!Q.sh; scene.traverse(m => { if (m.material) (Array.isArray(m.material) ? m.material : [m.material]).forEach(x => { x.needsUpdate = true }) });
  }
  const blit = (m, rt) => { quad.material = m; renderer.setRenderTarget(rt); renderer.render(qScene, quadCam) };
  /* sh: whether to redraw the shadows too. In play that's every other frame: nobody can see it, and it saves a little on every one */
  function render(sh = 1) { renderer.shadowMap.autoUpdate = false; renderer.shadowMap.needsUpdate = !!sh;
    renderer.setRenderTarget(RTs.main); renderer.render(scene, cam);
    const B = RTs.b; mPre.uniforms.t.value = RTs.main.texture; mPre.uniforms.px.value.set(1 / RTs.w, 1 / RTs.h); blit(mPre, B[0][0]);
    for (let i = 1; i < 4; i++) { mDown.uniforms.t.value = B[i - 1][0].texture; mDown.uniforms.px.value.set(.5 / B[i - 1][0].width, .5 / B[i - 1][0].height); blit(mDown, B[i][0]) }
    let src = B[3][0]; for (let i = 2; i >= 0; i--) { mUp.uniforms.t.value = src.texture; mUp.uniforms.t2.value = B[i][0].texture; mUp.uniforms.px.value.set(.5 / src.width, .5 / src.height); mUp.uniforms.k.value = 1.05; blit(mUp, B[i][1]); src = B[i][1] }
    post.tS.value = RTs.main.texture; post.tB.value = src.texture; post.uT.value = clock.t; blit(mOut, null); renderer.setRenderTarget(null);
  }

  /* ---------- reflections: the same room, seen from where the shelves hang ---------- */
  const env = (() => { const rt = new T.WebGLRenderTarget(1024, 512, { type: T.HalfFloatType, depthBuffer: false });
    blit(pass(`uniform sampler2D t;uniform float m;void main(){vec3 c=texture2D(t,vUv).rgb;gl_FragColor=vec4(c*c*m,1.);}`, { t: { value: envT }, m: { value: meta.M.env } }), rt); renderer.setRenderTarget(null);
    rt.texture.mapping = T.EquirectangularReflectionMapping; const g = new T.PMREMGenerator(renderer), e = g.fromEquirectangular(rt.texture).texture; g.dispose(); rt.dispose(); envT.dispose(); return e })();
  scene.environment = env; scene.environmentIntensity = 1.5;

  /* ---------- the room ---------- */
  const light = { fire: 1, tree: 1, moon: 1, room: 1, all: 1, ice: 0, blur: 0, tint: new T.Color(1, 1, 1), tintK: 0 };   // what the moments change
  const roomU = { tA: { value: tFire }, tB: { value: tTree }, tC: { value: tMoon }, tD: { value: tRoom }, w: { value: new T.Vector4(1, 1, 1, 1) }, M: { value: new T.Vector4(meta.M.fire, meta.M.tree, meta.M.moon, meta.M.room) }, uIce: { value: 0 }, uBlur: { value: 0 }, uTint: { value: new T.Color(1, 1, 1) }, uTk: { value: 0 } };
  const ROOMF = `uniform sampler2D tA,tB,tC,tD;uniform vec4 w,M;uniform float uIce,uBlur,uTk;uniform vec3 uTint;varying vec2 vUv;
    vec3 d(sampler2D t,vec2 u,float m,float k){vec3 c=texture2D(t,u,uBlur).rgb;return c*c*m*k;}
    vec3 light4(vec2 u){vec3 a=d(tA,u,M.x,w.x),b=d(tB,u,M.y,w.y),c=d(tC,u,M.z,w.z),e=d(tD,u,M.w,w.w);
      vec3 s=a+b+c+e;float l=dot(e+b*.35+a*.3,vec3(.3,.5,.2));s=mix(s,vec3(.32,.72,1.18)*l*1.25+c*1.6,uIce);s=mix(s,uTint*dot(s,vec3(.33)),uTk);return s;}`;
  const ROOMV = `varying vec2 vUv;void main(){vUv=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`;
  const plateCam = new T.PerspectiveCamera(meta.fov, 2, .1, 60); plateCam.position.copy(CAM); plateCam.lookAt(TGT); plateCam.updateMatrixWorld();
  const tV = Math.tan(meta.fov * PI / 360), tH = tV * 2, dep = new Uint16Array(depthBuf), NX = meta.nx, NY = meta.ny;
  const depthAt = (u, v) => { const i = clamp(Math.round(u * NX), 0, NX), j = clamp(Math.round(v * NY), 0, NY); return dep[j * (NX + 1) + i] * meta.dz };
  const unproj = (u, v, z, out = new T.Vector3()) => out.set((2 * u - 1) * tH * z, (2 * v - 1) * tV * z, -z).applyMatrix4(plateCam.matrixWorld);
  function plateGeo(u0, v0, u1, v1, nx, ny, zf) { const p = new Float32Array((nx + 1) * (ny + 1) * 3), uv = new Float32Array((nx + 1) * (ny + 1) * 2), ix = [], v3 = new T.Vector3(); let a = 0, b = 0;
    for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) { const s = i / nx, t = j / ny, u = lerp(u0, u1, s), v = lerp(v0, v1, t); unproj(u, v, zf(u, v, s, t), v3); p[a++] = v3.x; p[a++] = v3.y; p[a++] = v3.z; uv[b++] = s; uv[b++] = t; if (i < nx && j < ny) { const k = j * (nx + 1) + i; ix.push(k, k + 1, k + nx + 2, k, k + nx + 2, k + nx + 1) } }
    const g = new T.BufferGeometry(); g.setAttribute("position", new T.BufferAttribute(p, 3)); g.setAttribute("uv", new T.BufferAttribute(uv, 2)); g.setIndex(ix); return g }
  const room = new T.Group(); scene.add(room);
  const plate = new T.Mesh(plateGeo(0, 0, 1, 1, NX, NY, depthAt), new T.ShaderMaterial({ vertexShader: ROOMV, fragmentShader: ROOMF + `void main(){gl_FragColor=vec4(light4(vUv),1.);}`, uniforms: roomU }));
  plate.frustumCulled = false; plate.renderOrder = -20; room.add(plate);
  /* More floor in front, so there's room for everybody to stand (Matt, 24 Dec). The picture stops where the floor's FZ metres out; from there
     the boards and the rug simply carry on towards us. The boards run this way, so the last of them is drawn out; the rug's pattern repeats
     every .191 m, so the last bit of it is laid down again and again. The walls at the sides get a sliver more too, folded over, for wide screens */
  const FZ = CAM.z - CAM.y / Math.tan(Math.atan2(CAM.y - TGT.y, CAM.z - TGT.z) + meta.fov * PI / 360); { const g = new T.PlaneGeometry(7, 1.5, 1, 1); g.rotateX(-PI / 2); g.translate(0, .004, FZ + .62);
    const m = new T.Mesh(g, new T.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { ...roomU, uP: { value: new T.Matrix4().multiplyMatrices(plateCam.projectionMatrix, plateCam.matrixWorldInverse) }, uZ: { value: FZ } }, vertexShader: `varying vec2 vF;void main(){vF=position.xz;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`, fragmentShader: ROOMF.replace("varying vec2 vUv;", "varying vec2 vF;uniform mat4 uP;uniform float uZ;") + `
      vec3 at(float x,float z){vec4 p=uP*vec4(x,0.,z,1.);return light4(p.xy/p.w*.5+.5);}
      void main(){float z=vF.y,x=vF.x,a=smoothstep(uZ-.115,uZ-.02,z);if(a<=0.)discard;float zr=uZ-.206+mod(z-uZ+.206,.191);vec3 rug=at(x,zr),wood=at(x,min(z,uZ-.02));
        gl_FragColor=vec4(mix(rug,wood,smoothstep(1.40,1.43,abs(x)))*(1.-.42*smoothstep(uZ,uZ+.95,z)),a);}` })); m.frustumCulled = false; m.renderOrder = -19; room.add(m) }
  for (const sd of [0, 1]) { const n = 8, ny = 60, wd = .07, p = [], uv = [], ix = [], q3 = new T.Vector3(); for (let j = 0; j <= ny; j++) for (let i = 0; i <= n; i++) { const e = i / n * wd, v = j / ny, u = sd ? 1 + e : -e, um = sd ? 1 - e : e; unproj(u, v, depthAt(sd ? 1 : 0, v), q3); p.push(q3.x, q3.y, q3.z); uv.push(um, v); if (i < n && j < ny) { const k = j * (n + 1) + i; sd ? ix.push(k, k + 1, k + n + 2, k, k + n + 2, k + n + 1) : ix.push(k, k + n + 2, k + 1, k, k + n + 1, k + n + 2) } } const g = new T.BufferGeometry(); g.setAttribute("position", new T.Float32BufferAttribute(p, 3)); g.setAttribute("uv", new T.Float32BufferAttribute(uv, 2)); g.setIndex(ix); const m = new T.Mesh(g, plate.material); m.frustumCulled = false; m.renderOrder = -20; room.add(m) }

  /* Marley: a small moving patch cut from the same picture, one frame per pose */
  let marley = null;
  if (marleyT) { const m = meta.marley, u = { ...roomU, tA: { value: marleyT[0] }, tB: { value: marleyT[1] }, tC: { value: marleyT[2] }, tD: { value: marleyT[3] }, M: { value: new T.Vector4(...m.M) }, uBlur: { value: -10 }, fa: { value: 0 }, fb: { value: 0 }, mx: { value: 0 }, gr: { value: new T.Vector2(m.cols, m.rows) } };
    const mesh = new T.Mesh(plateGeo(...m.rect, 40, 24, (uu, vv) => depthAt(uu, vv) - .12), new T.ShaderMaterial({ vertexShader: ROOMV, transparent: true, depthWrite: false, uniforms: u, fragmentShader: ROOMF + `uniform float fa,fb,mx;uniform vec2 gr;
      vec2 cell(float f){float c=mod(f,gr.x),r=floor(f/gr.x);vec2 k=clamp(vUv,.006,.994);return vec2((c+k.x)/gr.x,1.-(r+1.-k.y)/gr.y);}
      void main(){vec3 a=light4(cell(fa));if(mx>.002)a=mix(a,light4(cell(fb)),mx);vec2 e=smoothstep(vec2(0.),vec2(.07,.09),vUv)*smoothstep(vec2(0.),vec2(.07,.09),1.-vUv);gl_FragColor=vec4(a,e.x*e.y);}` }));
    mesh.renderOrder = -15; room.add(mesh); marley = { u, m, clip: "sleep", t: 0, next: 0 } }
  const MAR = { play(name) { if (!marley || !marley.m.clips[name]) return; marley.clip = name; marley.t = 0 } };
  function stepMarley(dt) { if (!marley) return; const c = marley.m.clips[marley.clip]; marley.t += dt; const n = c.f.length, p = marley.t * c.fps;
    if (!c.loop && p >= n - 1) { marley.u.fa.value = c.f[n - 1]; marley.u.mx.value = 0; if (c.then) MAR.play(c.then); return }
    const i = Math.floor(p) % n, j = (i + 1) % n, f = p % 1; marley.u.fa.value = c.f[i]; marley.u.fb.value = c.f[j]; marley.u.mx.value = smooth(0, 1, f) }

  /* fairy lights: a glow on every bulb in the picture, so each one can twinkle by itself */
  const bl = meta.bulbs, bp = new Float32Array(bl.length * 3), bi = new Float32Array(bl.length * 2);
  bl.forEach((b, i) => { bp.set([b[0], b[2], -b[1] + .05], i * 3); bi.set([Math.random(), b[3] === 2 ? 3.4 : 1], i * 2) });
  const bg = new T.BufferGeometry(); bg.setAttribute("position", new T.BufferAttribute(bp, 3)); bg.setAttribute("a", new T.BufferAttribute(bi, 2));
  const twk = { uT: { value: 0 }, uPx: { value: 1 }, uK: { value: 1 }, uParty: { value: 0 }, uC: { value: new T.Color("#ffffff") }, uCk: { value: 0 }, uChase: { value: 0 } };
  const twinkle = new T.Points(bg, new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: T.AdditiveBlending, uniforms: twk, vertexShader: `attribute vec2 a;uniform float uT,uPx,uK,uParty,uCk,uChase;uniform vec3 uC;varying vec3 vC;
    vec3 pal(float h){return h<.17?vec3(.02,.42,.8):h<.34?vec3(.6,.03,.35):h<.5?vec3(.3,.62,.06):h<.67?vec3(.95,.08,.02):h<.84?vec3(.08,.45,.1):vec3(1.,.62,.05);}
    void main(){vec4 p=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*p;float s=.5+.5*sin(uT*(1.1+a.x*2.3)+a.x*90.);float k=.45+.75*s*s;k=mix(k,step(.5,fract(a.x*7.+uT*3.2))*1.9+.25,uChase);
      vC=mix(vec3(1.,.58,.2),pal(fract(a.x*13.)),uParty);vC=mix(vC,uC,uCk)*k*uK;gl_PointSize=uPx*.062*a.y*(.75+.5*k)/-p.z;}`, fragmentShader: `varying vec3 vC;void main(){float d=length(gl_PointCoord-.5)*2.;float g=exp(-d*d*5.)*.26+exp(-d*d*42.)*1.2;g*=smoothstep(1.,.7,d);gl_FragColor=vec4(vC*g,1.);}` }));
  twinkle.renderOrder = -12; twinkle.frustumCulled = false; room.add(twinkle);

  /* the fire */
  const fireU = { uT: { value: 0 }, uK: { value: 1 }, uH: { value: 1 }, uIce: { value: 0 } };
  const flameM = new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: T.AdditiveBlending, uniforms: { ...fireU, uS: { value: 0 } }, vertexShader: ROOMV, fragmentShader: `varying vec2 vUv;uniform float uT,uK,uH,uS,uIce;${NOISE}
    void main(){vec2 p=vUv;float t=uT*1.05+uS*7.;float x=(p.x-.5)*2.;vec2 k=vec2(x*2.1+uS*3.,p.y*2.1/uH-t*1.5);float n=fbm(k+vec2(fbm(k*1.6+t*.3)*.9,0.));float n2=fbm(k*2.3+vec2(4.,-t*1.1));
      float env=1.-smoothstep(.35,1.,abs(x)+.12*sin(t*1.9+x*4.));float tongues=.55+.45*vn(vec2(x*3.4+uS*9.,t*.9));float hgt=p.y/(uH*(.34+.62*tongues*env)+.02);
      float f=env*(1.25-hgt)+(n-.5)*1.35*(.35+p.y)+(n2-.5)*.35;f=clamp(f,0.,1.4);f*=smoothstep(0.,.07,p.y)*smoothstep(1.,.8,p.y);
      vec3 c=mix(vec3(.9,.07,.0),vec3(1.,.30,.02),smoothstep(.08,.45,f));c=mix(c,vec3(1.,.68,.2),smoothstep(.42,.85,f));c=mix(c,vec3(1.,.93,.66),smoothstep(.9,1.35,f));c=mix(c,vec3(.12,.45,1.)*(.4+f),uIce);
      float a=smoothstep(.06,.5,f);gl_FragColor=vec4(c*a*uK*1.5,1.);}` });
  [[0, .115, .155, .84, .60, 0], [-.1, .10, .20, .6, .46, 1], [.13, .10, .235, .56, .42, 2]].forEach(([x, y, z, w, h, s]) => { const m = flameM.clone(); m.uniforms = { ...fireU, uS: { value: s } }; const f = new T.Mesh(new T.PlaneGeometry(w, h), m); f.position.set(x, y + h / 2, z); f.renderOrder = -11 + s * .1; room.add(f) });
  /* candles */
  const candM = new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: T.AdditiveBlending, uniforms: { uT: twk.uT, uPx: twk.uPx, uK: { value: 1 } }, vertexShader: `uniform float uT,uPx;varying float k;void main(){vec4 p=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*p;k=.8+.2*sin(uT*9.+position.x*40.)*sin(uT*5.3+position.x*9.);gl_PointSize=uPx*.20*k/-p.z;}`, fragmentShader: `uniform float uK;varying float k;void main(){float d=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(vec3(1.,.55,.18)*(exp(-d*d*6.)*.5+exp(-d*d*60.)*1.4)*k*uK*smoothstep(1.,.6,d),1.);}` });
  const cg = new T.BufferGeometry(); cg.setAttribute("position", new T.BufferAttribute(new Float32Array(meta.flames.flatMap(f => [f[0], f[2], -f[1] + .02])), 3)); const candles = new T.Points(cg, candM); candles.renderOrder = -11; candles.frustumCulled = false; room.add(candles);

  /* snow falling outside, one quad per window pane */
  const snowU = { uT: { value: 0 }, uK: { value: 1 }, uWind: { value: .25 } };
  const paneM = new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: T.AdditiveBlending, uniforms: snowU, vertexShader: `varying vec2 vW;void main(){vec4 w=modelMatrix*vec4(position,1.);vW=w.xy;gl_Position=projectionMatrix*viewMatrix*w;}`, fragmentShader: `varying vec2 vW;uniform float uT,uK,uWind;${NOISE}
    void main(){float s=0.;for(int i=0;i<6;i++){float f=float(i),sc=7.+f*5.5;vec2 p=vW*sc;p.y+=uT*(1.5+f*.42);p.x+=uT*uWind*(1.+f*.3)+sin(uT*.6+f*2.+p.y*.35)*.35;vec2 c=floor(p);vec2 q=fract(p)-.5;float h=h21(c+f*31.);q+=vec2(h-.5,fract(h*57.)-.5)*.55;float r=.045+.075*fract(h*91.);s+=smoothstep(r,r*.25,length(q))*step(.45,h)*(.95-f*.11);}gl_FragColor=vec4(vec3(.62,.76,1.)*s*uK*.62,1.);}` });
  meta.panes.forEach(([x0, x1, z0, z1, y]) => { const m = new T.Mesh(new T.PlaneGeometry(x1 - x0, z1 - z0), paneM); m.position.set((x0 + x1) / 2, (z0 + z1) / 2, -y); m.renderOrder = -13; room.add(m) });

  /* picture frames on the wall: little prints to start with; photo finishes get hung here as the night goes on */
  const FR = [[1.2, 2.13, .3, .24], [1.2, 1.76, .24, .3], [1.2, 1.33, .3, .24], [-1.27, 1.95, .24, .3], [-1.27, 1.5, .3, .24]];
  const wallU = { uL: { value: 1 }, uIce: roomU.uIce, uBlur: roomU.uBlur };
  const frames = FR.map(([x, z, w, h], i) => { const m = new T.Mesh(new T.PlaneGeometry(w - .044, h - .044), new T.ShaderMaterial({ uniforms: { t: { value: null }, ...wallU, uGl: { value: 0 } }, vertexShader: ROOMV, fragmentShader: `uniform sampler2D t;uniform float uL,uIce,uGl,uBlur;varying vec2 vUv;void main(){vec3 c=texture2D(t,vUv,uBlur*.6).rgb;float g=smoothstep(.9,1.,vUv.y+vUv.x*.35-.12)*.05;c=c*(.10+uGl)*uL+g*uL;c=mix(c,vec3(.4,.8,1.2)*dot(c,vec3(.33))*1.5,uIce);gl_FragColor=vec4(c,1.);}` })); m.position.set(x, z, .0135); m.renderOrder = -14; m.userData = { w: w - .044, h: h - .044 }; room.add(m); return m });

  /* dust in the lamplight, near the camera */
  const DN = 90, dp = new Float32Array(DN * 3), da = new Float32Array(DN); for (let i = 0; i < DN; i++) { dp.set([rnd(-2.2, 2.2), rnd(.4, 2.7), rnd(.6, 4.2)], i * 3); da[i] = Math.random() }
  const dg = new T.BufferGeometry(); dg.setAttribute("position", new T.BufferAttribute(dp, 3)); dg.setAttribute("a", new T.BufferAttribute(da, 1));
  const dustU = { uT: twk.uT, uPx: twk.uPx, uK: { value: 1 }, uC: { value: new T.Color(1, .72, .38) } };
  const dust = new T.Points(dg, new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: T.AdditiveBlending, uniforms: dustU, vertexShader: `attribute float a;uniform float uT,uPx;varying float k;void main(){vec3 q=position;q.x+=sin(uT*.11+a*40.)*.4;q.y=.3+mod(position.y-.3+uT*(.012+.02*a),2.6);q.z+=sin(uT*.09+a*70.)*.3;vec4 p=modelViewMatrix*vec4(q,1.);gl_Position=projectionMatrix*p;k=(.35+.65*sin(uT*(.5+a)+a*80.))*smoothstep(.5,1.4,-p.z);gl_PointSize=uPx*(.006+.016*a*a)/-p.z;}`, fragmentShader: `uniform vec3 uC;uniform float uK;varying float k;void main(){float d=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(uC*smoothstep(1.,.2,d)*max(k,0.)*.16*uK,1.);}` }));
  dust.frustumCulled = false; scene.add(dust);
