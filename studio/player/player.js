import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {GTAOPass} from 'three/addons/postprocessing/GTAOPass.js';
import {SMAAPass} from 'three/addons/postprocessing/SMAAPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';

const $ = id => document.getElementById(id);
// Everything about the episode comes from files beside this page, written by make.py
const [EP, talk, CAPS] = await Promise.all(['episode.json', 'talk.json', 'captions.json'].map(f => fetch(f).then(r => r.ok ? r.json() : {}).catch(() => ({}))));
const FPS = EP.fps || 30, SHOTS = EP.shots;
let acc = 0;
for (const s of SHOTS) { s.n = s.timing.at(-1)[0]; s.start = acc; acc += s.n; }   // lengths in output frames
const TOTAL = acc;
// output frame -> source frame (the frame inside the Blender file)
function source(s, o) {
  for (let i = 1; i < s.timing.length; i++) { const [o0, s0] = s.timing[i - 1], [o1, s1] = s.timing[i]; if (o <= o1) return s0 + (s1 - s0) * (o - o0) / (o1 - o0); }
  return s.timing.at(-1)[1];
}

/* ---------- renderer ---------- */
const stage = $('stage');
const renderer = new THREE.WebGLRenderer({antialias:false, powerPreference:'high-performance', preserveDrawingBuffer:true});
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFShadowMap;
renderer.toneMapping = THREE.NeutralToneMapping;   // same colour transform as the Blender files
stage.prepend(renderer.domElement);
const camera = new THREE.PerspectiveCamera(40, 9/16, .3, 220);
camera.matrixAutoUpdate = false;
const pmrem = new THREE.PMREMGenerator(renderer);

// Surroundings used for reflections and soft fill light (Z is up, as in Blender)
function makeEnv(top, side, floor) {
  const s = new THREE.Scene(), g = new THREE.SphereGeometry(20, 32, 24), p = g.attributes.position, col = [], c = new THREE.Color();
  for (let i = 0; i < p.count; i++) {
    const z = p.getZ(i) / 20;
    z > 0 ? c.copy(side).lerp(top, Math.min(1, z * 1.6)) : c.copy(side).lerp(floor, Math.min(1, -z * 5));
    col.push(c.r, c.g, c.b);
  }
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  s.add(new THREE.Mesh(g, new THREE.MeshBasicMaterial({vertexColors:true, side:THREE.BackSide})));
  const box = (x, y, z, w, h, k) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({color:new THREE.Color(k, k, k * .95), side:THREE.DoubleSide})); m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m); };
  box(-9, -9, 8, 6, 6, 4); box(9, 6, 9, 5, 5, 4);
  return pmrem.fromScene(s, .02).texture;
}
const C = (r, g, b) => new THREE.Color(r, g, b);
const ENV = {
  sky: makeEnv(C(.27,.47,.78), C(.42,.55,.75), C(.38,.29,.25)),
  studio: makeEnv(C(.56,.64,.75), C(.6,.64,.72), C(.4,.38,.42))
};

// half: half the width of the area with shadows. A very wide shot sets "shadow" in episode.json.
function addLights(scene, half = 9) {
  const sun = new THREE.DirectionalLight(new THREE.Color(1, .93, .8), 3.6);
  const dir = new THREE.Vector3(0, 0, 1).applyEuler(new THREE.Euler(48*Math.PI/180, 6*Math.PI/180, -38*Math.PI/180, 'ZYX'));
  sun.position.copy(dir).multiplyScalar(30); sun.target.position.set(0, 0, 1);
  sun.position.add(sun.target.position);
  sun.castShadow = true; sun.shadow.mapSize.setScalar(matchMedia('(pointer:coarse)').matches ? 2048 : 4096);
  Object.assign(sun.shadow.camera, {left:-half, right:half, top:half, bottom:-half, near:1, far:70});
  sun.shadow.camera.up.set(0, 0, 1);
  sun.shadow.radius = 2.2; sun.shadow.normalBias = .03; sun.shadow.bias = -.0003;
  scene.add(sun, sun.target);
  const rim = new THREE.PointLight(new THREE.Color(1, .75, .5), 70); rim.position.set(3, 4, 4);
  const fill = new THREE.PointLight(new THREE.Color(.75, .88, 1), 34); fill.position.set(-4, -4, 3);
  scene.add(rim, fill);
}

/* ---------- loading ---------- */
const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const cache = new Map();
function load(i) {
  if (cache.has(i)) return cache.get(i);
  const p = build(SHOTS[i]); cache.set(i, p); p.catch(() => cache.delete(i));
  return p;
}
async function build(s) {
  const [gltf, meta] = await Promise.all([loader.loadAsync(`m/${s.id}.glb`), fetch(`m/${s.id}.json`).then(r => r.json())]);
  const scene = new THREE.Scene(), root = gltf.scene;
  scene.background = s.studio ? C(.56,.64,.75) : C(.262,.465,.75);
  if (s.sky) scene.background = C(...s.sky);   // "sky": [r, g, b] in a shot, such as [.004, .006, .02] for space
  scene.environment = s.studio ? ENV.studio : ENV.sky; scene.environmentIntensity = .95;
  addLights(scene, s.shadow); scene.add(root);
  const by = {}; root.traverse(o => { if (o.userData.name) by[o.userData.name] = o; });
  // GLTFLoader cleans names, so also index the cleaned form
  const find = n => root.getObjectByName(THREE.PropertyBinding.sanitizeNodeName(n)) || by[n];
  const max = renderer.capabilities.getMaxAnisotropy();
  root.traverse(o => { if (!o.isMesh) return;
    o.frustumCulled = false; o.castShadow = o.receiveShadow = true;
    const m = o.material; if (m.map) m.map.anisotropy = max; if (m.emissiveMap) m.emissiveMap.anisotropy = max;
    if (m.transparent || /Cloud|Screen/.test(m.name)) o.castShadow = false;
    if (m.metalness > .7) { m.envMapIntensity = 1.9; m.envMap = null; }
    if (m.name === 'Grid') m.roughness = .9;
  });
  const rig = new THREE.Group(); // objects fixed to the camera, such as the phone
  rig.matrixAutoUpdate = false; scene.add(rig);
  for (const n of meta.camkids) { const o = find(n); if (o) rig.add(o); }
  const tracks = Object.entries(meta.anim).map(([n, a]) => ({o:find(n), ...a})).filter(t => t.o);
  const flaps = [];
  for (const [n, ph] of Object.entries(meta.flap)) { if (/^Swarm/.test(n)) continue; const o = find(n); o?.traverse(m => m.morphTargetInfluences && flaps.push([m, ph])); }
  const swarms = []; const bird = find('SWARMBIRD');
  if (bird && meta.swarm) {
    const src = []; bird.updateWorldMatrix(true, true); bird.traverse(m => m.isMesh && src.push(m));
    const inv = bird.matrixWorld.clone().invert(); bird.visible = false;
    meta.swarm.forEach((w, q) => { const N = w.cloud.length / 3;
      const base = new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(...w.rot, 'ZYX')).scale(new THREE.Vector3(w.scale, w.scale, w.scale));
      const parts = src.map(m => { const im = new THREE.InstancedMesh(m.geometry, m.material, N); im.frustumCulled = false; im.morphTargetInfluences = [0]; im.morphTargetDictionary = m.morphTargetDictionary; scene.add(im); return [im, base.clone().multiply(inv).multiply(m.matrixWorld)]; });
      swarms.push({...w, N, parts, ph:q * 1.6}); });
  }
  const N = {}; // nodes moved by the acting layer, with their rest pose
  for (const n of ['Lid0','Lid1','Beak_low_pivot','Head_pivot','GUTTU_root','Wing_L_pivot','AUTO_root','DRIVER_head_pivot','DRIVER_arm_L_pivot','DRIVER_arm_R_pivot']) {
    const o = find(n); if (o) N[n] = {o, p:o.position.clone(), q:o.quaternion.clone(), s:o.scale.clone(), tr:!!meta.anim[n]?.t}; }
  // Any other character talks and blinks if its empties are named NAME_mouth_pivot, NAME_head_pivot, NAME_lid..._pivot
  // ("G_..." is the shape inside an empty, not the empty: turning it as well would turn the part twice)
  const cast = [];
  root.traverse(o => { const m = /^(?!G_)(.+?)_(mouth|head|lid\w*)_pivot/.exec(o.name); if (m && m[1] !== 'DRIVER') cast.push({o, who:m[1].toLowerCase(), part:m[2].slice(0, 3), q:o.quaternion.clone(), moved:Object.keys(meta.anim).some(k => meta.anim[k].t && find(k) === o)}); });
  const birds = Object.keys(meta.flap).filter(n => !/^Swarm/.test(n) && !meta.anim[n]).map(find).filter(Boolean).map(o => ({o, p:o.position.clone()}));
  let flashLight; if (s.acting?.flash) { flashLight = new THREE.PointLight(new THREE.Color(.92, .96, 1), 0); scene.add(flashLight); }
  return {flashLight, scene, root, rig, meta, tracks, flaps, swarms, N, cast, birds, id:s.id, shot:s};
}

/* ---------- acting layer: blinks, lip-sync, squash and shake on top of the blocked keys ---------- */
// How far the eyelids must turn to close, for each expression
const CLOSE = {smug:.95, idea:1.95, shock:2.5, fail:.9};
const X = new THREE.Vector3(1, 0, 0), Y = new THREE.Vector3(0, 1, 0), Q = new THREE.Quaternion();
const spin = (n, axis, a) => n && n.o.quaternion.multiply(Q.setFromAxisAngle(axis, a));
const spring = (f, hits) => (hits || []).reduce((s, [at, k]) => f >= at ? s + k * Math.exp(-(f - at) * .2) * Math.cos((f - at) * .75) : s, 0);
function act(S, f, t = f) {
  const A = S.shot.acting || {}, N = S.N, talks = !!talk[S.id]?.guttu, env = who => { const e = talk[S.id]?.[who]; if (!e) return 0; const i = Math.floor(t); return mix(e[i] || 0, e[i + 1] || 0, t - i); };
  for (const k in N) if (!N[k].tr) { N[k].o.quaternion.copy(N[k].q); N[k].o.scale.copy(N[k].s); N[k].o.position.copy(N[k].p); }
  const g = env('guttu'), d = env('driver');
  let b = 0; for (const at of A.blink || []) { const u = t - at; if (u > -2 && u < 4) b = Math.max(b, 1 - Math.abs(u - .7) / 2.8); }
  for (const k of ['Lid0', 'Lid1']) if (N[k]) spin(N[k], X, Math.max(0, Math.min(1, b * 1.3)) * (CLOSE[A.mood || 'smug'] || 1));
  if (N.Beak_low_pivot && talks && (!N.Beak_low_pivot.tr || g > .02)) { N.Beak_low_pivot.o.quaternion.copy(N.Beak_low_pivot.q); spin(N.Beak_low_pivot, X, g * .75); }
  spin(N.Head_pivot, X, -g * .09); spin(N.Head_pivot, Y, Math.sin(t * .13) * .035);
  spin(N.Wing_L_pivot, Y, Math.sin(t * .5) * .12 * (A.waving || .25) + Math.sin(t * .5) * .12 * g);
  const q = spring(f, A.hits) + Math.sin(t * .16) * .006;
  if (N.GUTTU_root) { const s = N.GUTTU_root.s; N.GUTTU_root.o.scale.set(s.x * (1 + q * .6), s.y * (1 + q * .6), s.z * (1 - q)); }
  const aq = spring(f, A.auto_hits);
  if (aq) spin(N.AUTO_root, Y, aq * .35);
  if (N.AUTO_root && aq) { const s = N.AUTO_root.s; N.AUTO_root.o.scale.set(s.x * (1 + aq * .5), s.y * (1 + aq * .5), s.z * (1 - aq)); }
  if (A.flail && f >= A.flail[0]) { const w = .35 + d * .4;
    spin(N.DRIVER_arm_L_pivot, Y, Math.sin(t * .8) * w); spin(N.DRIVER_arm_R_pivot, Y, Math.sin(t * .8 + 1.4) * w);
    spin(N.DRIVER_head_pivot, Y, Math.sin(t * .55) * .14); spin(N.DRIVER_head_pivot, X, -d * .22); }
  for (const c of S.cast) {   // mouth opens with the voice, head bobs, lids close on each blink
    if (!c.moved) c.o.quaternion.copy(c.q);
    const e = env(c.who), a = c.part === 'mou' ? e * .6 : c.part === 'hea' ? -e * .09 : Math.min(1, b * 1.3) * (A.close?.[c.who] ?? 1.3);
    c.o.quaternion.multiply(Q.setFromAxisAngle(X, a));
  }
  S.birds.forEach((x, i) => x.o.position.set(x.p.x, x.p.y, x.p.z + Math.sin(t * 1.15 + i * 1.7) * .03));
}
function shake(S, f, t = f) { for (const [a, b, k] of S.shot.acting?.shake || []) if (f >= a && f <= b) { const e = k * Math.min(1, (f - a) / 4, (b - f) / 6); V.x += Math.sin(t * 2.1) * e; V.z += Math.sin(t * 2.9 + 1) * e; } }

/* ---------- pose one frame (f may be fractional) ---------- */
const qa = new THREE.Quaternion(), qb = new THREE.Quaternion(), M = new THREE.Matrix4(), T = new THREE.Matrix4(), V = new THREE.Vector3(), W = new THREE.Vector3();
let yaw = 0, pitch = 0;
const mix = (a, b, k) => a + (b - a) * k;
function pose(S, f, t = f) {
  const n = S.meta.frames, g = Math.min(n - 1, f), a = Math.floor(g), b = Math.min(n - 1, a + 1), k = g - a;
  for (const {o, t, v} of S.tracks) {
    if (t) { const A = t[a], B = t[b];
      o.position.set(mix(A[0],B[0],k), mix(A[1],B[1],k), mix(A[2],B[2],k));
      o.quaternion.copy(qa.set(A[3],A[4],A[5],A[6])).slerp(qb.set(B[3],B[4],B[5],B[6]), k);
      o.scale.set(mix(A[7],B[7],k), mix(A[8],B[8],k), mix(A[9],B[9],k)); }
    if (v) o.visible = !!v[a];
  }
  const K = S.shot.acting?.sky_to;   // "sky_to": [from frame, to frame, [r, g, b]]: the background changes colour inside the shot
  if (K) { S.sky0 ??= S.scene.background.clone(); S.scene.background.copy(S.sky0).lerp(new THREE.Color(...K[2]), Math.min(1, Math.max(0, (f - K[0]) / (K[1] - K[0])))); }
  act(S, f, t);
  const wing = ph => .5 + .5 * Math.sin((t + 1) * 1.15 + ph);
  for (const [m, ph] of S.flaps) m.morphTargetInfluences[0] = wing(ph);
  for (const w of S.swarms) { const u = mix(w.v[a], w.v[b], k);
    if (w.last !== u) { w.last = u;
      for (const [im, B] of w.parts) { for (let i = 0; i < w.N; i++) { const j = i * 3;
          M.makeTranslation(mix(w.cloud[j], w.letters[j], u), mix(w.cloud[j+1], w.letters[j+1], u), mix(w.cloud[j+2], w.letters[j+2], u)).multiply(B); im.setMatrixAt(i, M); }
        im.instanceMatrix.needsUpdate = true; } }
    for (const [im] of w.parts) im.morphTargetInfluences[0] = wing(w.ph); }
  const c = S.meta.cam.k, A = c[a], B = c[b];
  V.set(mix(A[0],B[0],k), mix(A[1],B[1],k), mix(A[2],B[2],k));
  qa.set(A[3],A[4],A[5],A[6]).slerp(qb.set(B[3],B[4],B[5],B[6]), k);
  shake(S, f, t);
  // optional push-in on a face, e.g. for a punchline; anything fixed to the camera slides away
  let punch = 0; const P = S.shot.punch_in;
  if (P && f > P.from) { punch = Math.min(1, (f - P.from) / (P.over || 7)); punch = 1 - (1 - punch) ** 3;
    const to = new THREE.Vector3(...P.camera); to.y += Math.max(0, f - P.from - 7) * .004;
    M.lookAt(to, new THREE.Vector3(...P.look), new THREE.Vector3(0, 0, 1)); qb.setFromRotationMatrix(M);
    V.lerp(to, punch); qa.slerp(qb, punch); }
  if (yaw || pitch) { W.set(0, 0, -7.5).applyQuaternion(qa).add(V);
    const side = new THREE.Vector3(1, 0, 0).applyQuaternion(qa), r = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 0, 1), yaw).multiply(new THREE.Quaternion().setFromAxisAngle(side, pitch));
    V.sub(W).applyQuaternion(r).add(W); qa.premultiply(r); }
  camera.matrix.compose(V, qa, W.set(1, 1, 1)); camera.matrixWorldNeedsUpdate = true; S.rig.matrix.copy(camera.matrix); if (punch) S.rig.matrix.multiply(T.makeTranslation(0, -5 * punch, 0));
  if (camera.fov !== S.meta.cam.vfov) { camera.fov = S.meta.cam.vfov; camera.updateProjectionMatrix(); }
}

/* ---------- camera flashes: "flash": [[source frame, x 0-1, y 0-1, size, light 0-1], ...] in a shot's acting ---------- */
const FX = new THREE.Scene(), fxCam = new THREE.OrthographicCamera(0, 9/16, 1, 0, -1, 1);
const starMap = (() => { const n = 512, c = document.createElement('canvas'), g = c.getContext('2d'), h = n / 2; c.width = c.height = n;
  const r = g.createRadialGradient(h, h, 0, h, h, h * .62); r.addColorStop(0, 'rgba(225,238,255,.95)'); r.addColorStop(.2, 'rgba(190,215,255,.4)'); r.addColorStop(.5, 'rgba(175,208,255,.1)'); r.addColorStop(1, 'rgba(160,200,255,0)'); g.fillStyle = r; g.fillRect(0, 0, n, n);
  g.fillStyle = '#fff'; g.translate(h, h); g.rotate(.1); for (let i = 0; i < 8; i++) { const L = i % 2 ? h * .5 : h * .98; g.beginPath(); g.moveTo(0, -L); g.lineTo(13, 0); g.lineTo(-13, 0); g.fill(); g.rotate(Math.PI / 4); }
  g.beginPath(); g.arc(0, 0, 34, 0, 7); g.fill(); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; })();
const stars = Array.from({length:6}, () => { const s = new THREE.Sprite(new THREE.SpriteMaterial({map:starMap, blending:THREE.AdditiveBlending, depthTest:false, depthWrite:false, transparent:true})); s.visible = false; FX.add(s); return s; });
const FADE = [1, .85, .5, .24, .1];   // brightness on each frame after the flash fires
function flashes(S, f) { const L = S.shot.acting?.flash; stars.forEach(s => s.visible = false); if (!L) return false;
  let i = 0, glow = 0; for (const [at, x, y, size, light = 0] of L) { const u = Math.floor(f - at + 1e-6); if (u < 0 || u >= FADE.length || i >= stars.length) continue;
    const s = stars[i++], k = FADE[u]; s.visible = true; s.position.set(x * 9 / 16, 1 - y, 0); s.scale.setScalar(size * .3 * (.8 + .2 * k + .06 * u)); s.material.opacity = Math.min(1, k * 1.2); s.material.color.setScalar(1 + 3 * k); s.material.rotation = at * .37 % .3; glow = Math.max(glow, light * k); }
  if (S.flashLight) { S.flashLight.position.setFromMatrixPosition(camera.matrix); S.flashLight.position.x += 1.2; S.flashLight.position.z += 1; S.flashLight.intensity = glow * 150; }
  return i > 0; }

/* ---------- drawing ---------- */
let composer, passR, passAO, passF, useAO = true, dpr = Math.min(devicePixelRatio || 1, 2), size = [0, 0];
function resize(w = stage.clientWidth, h = stage.clientHeight, r = dpr) {
  size = [w, h]; renderer.setPixelRatio(r); renderer.setSize(w, h, false);
  composer?.dispose();
  composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(w * r, h * r, {type:THREE.HalfFloatType, samples:4}));
  passR = new RenderPass(new THREE.Scene(), camera); composer.addPass(passR);
  passAO = new GTAOPass(passR.scene, camera, w * r, h * r);
  passAO.updateGtaoMaterial({radius:.45, distanceExponent:1.6, thickness:1.2, scale:1.15, samples:16});
  passAO.blendIntensity = .7; passAO.enabled = useAO; composer.addPass(passAO);
  passF = new RenderPass(FX, fxCam); passF.clear = false; passF.enabled = false; composer.addPass(passF); composer.addPass(new OutputPass()); composer.addPass(new SMAAPass());   // smooth edges: the soft-shadow pass leaves them jagged
}
function draw(S, f, t = f) { pose(S, f, t); passF.enabled = flashes(S, f); passR.scene = passAO.scene = S.scene; composer.render(); }

let cur = 0, frame = 0, playing = false, loopShot = false, S = null, last = 0, dirty = true, manual = false, drag = null, capKey = '';
const sound = $('sound');
// Load the whole mix first: simple local servers can't jump around inside a sound file
if (!window.__filming) fetch('mix.wav').then(r => r.ok ? r.blob() : null).then(b => { if (b) { sound.src = URL.createObjectURL(b); sync(); } }).catch(() => {});
function caption() {   // captions.json: [start, end, [[text, colour]...], height, size, tilt] in seconds
  const t = (SHOTS[cur].start + frame) / FPS, on = (CAPS.items || []).filter(c => t >= c[0] && t < c[1]), key = on.map(c => c[0]).join();
  if (key === capKey) return; capKey = key; $('caps').replaceChildren(...on.map(c => { const d = document.createElement('div');
    d.style.cssText = `top:${c[3] * 100}%;font-size:${c[4] / 10.8}cqw;rotate:${-c[5]}deg`;
    for (const [w, [r, g, b]] of c[2]) { const e = document.createElement('span'); e.textContent = w; e.style.color = `rgb(${r},${g},${b})`; d.append(e); } return d; }));
}
function sync() { if (!sound.src) return; const t = (SHOTS[cur].start + frame) / FPS; if (Math.abs(sound.currentTime - t) > .12) sound.currentTime = t; if (playing && S) sound.play().catch(() => {}); else sound.pause(); }
async function go(i, f = 0) {
  cur = i; frame = f; S = null; sound.pause(); document.querySelectorAll('#shots button').forEach((b, k) => b.setAttribute('aria-pressed', k === cur)); $('load').hidden = false; $('load').textContent = 'Loading ' + SHOTS[i].name;
  try { const r = await load(i); if (cur !== i) return; S = r; $('load').hidden = true; dirty = true; last = performance.now(); sync(); load((i + 1) % SHOTS.length).catch(() => {});
    for (const [k, p] of cache) if (cache.size > 3 && k !== i && k !== (i + 1) % SHOTS.length) { cache.delete(k); p.then(x => x.scene.traverse(o => { o.geometry?.dispose(); o.material?.dispose?.(); })); }
  } catch (e) { console.error(e); $('load').textContent = 'This shot could not load. Run make.py web again.'; }
}
let fc = 0, ft = performance.now(), slow = 0;
function tick(now) {
  requestAnimationFrame(tick); if (manual || !S) return;
  const dt = Math.max(0, Math.min(.1, (now - last) / 1000)); last = now;
  if (!drag && (yaw || pitch)) { yaw *= .88; pitch *= .88; if (Math.abs(yaw) + Math.abs(pitch) < .002) yaw = pitch = 0; dirty = true; }
  if (playing) { frame += dt * FPS; dirty = true; sync();
    if (frame >= SHOTS[cur].n) { if (loopShot) frame = 0; else return void go((cur + 1) % SHOTS.length); } }
  if (!dirty) return; dirty = false;
  draw(S, source(SHOTS[cur], frame), frame); caption(); $('seek').value = SHOTS[cur].start + Math.round(frame);
  $('stat').textContent = `Shot ${SHOTS[cur].id}: output frame ${Math.round(frame)}, source frame ${Math.round(source(SHOTS[cur], frame))}. Episode time ${((SHOTS[cur].start + frame) / FPS).toFixed(2)} s`;
  if (++fc && now - ft > 1000) { const fps = fc * 1000 / (now - ft); fc = 0; ft = now;
    if (playing && fps < 24 && ++slow > 1) { slow = 0; if (useAO) { useAO = false; resize(); } else if (dpr > 1) { dpr = Math.max(1, dpr - .5); resize(); } } else if (fps >= 24) slow = 0; }
}

/* ---------- controls ---------- */
document.title = EP.title || 'Episode preview'; $('title').textContent = EP.title || 'Episode preview'; $('seek').max = TOTAL - 1;
stage.addEventListener('pointerdown', e => { drag = [e.clientX, e.clientY]; stage.setPointerCapture(e.pointerId); });
stage.addEventListener('pointermove', e => { if (!drag) return; yaw = Math.max(-.9, Math.min(.9, yaw - (e.clientX - drag[0]) * .006)); pitch = Math.max(-.45, Math.min(.12, pitch - (e.clientY - drag[1]) * .004)); drag = [e.clientX, e.clientY]; dirty = true; });
for (const t of ['pointerup', 'pointercancel']) stage.addEventListener(t, () => drag = null);
$('play').onclick = () => { playing = !playing; $('play').textContent = playing ? 'Pause' : 'Play'; sync(); };
$('loop').onclick = () => { loopShot = !loopShot; $('loop').setAttribute('aria-pressed', loopShot); };
$('seek').oninput = e => { const v = +e.target.value, i = SHOTS.findLastIndex(s => v >= s.start); if (i !== cur) go(i, v - SHOTS[i].start); else { frame = v - SHOTS[i].start; dirty = true; sync(); } };
SHOTS.forEach((s, i) => { const b = document.createElement('button'); b.textContent = s.name; b.onclick = () => go(i); $('shots').append(b); });
const ro = new ResizeObserver(() => { if (!manual && (stage.clientWidth !== size[0] || stage.clientHeight !== size[1])) { resize(); dirty = true; } }); ro.observe(stage);
resize(); requestAnimationFrame(tick);
// Used by film.mjs: draw one exact output frame of the whole episode
window.totalFrames = TOTAL;
window.exportFrame = async (g, w = 1080, h = 1920) => { if (!manual || size[0] !== w) { manual = true; useAO = true; resize(w, h, 1); }
  const i = SHOTS.findLastIndex(s => g >= s.start), o = g - SHOTS[i].start; draw(await load(i), source(SHOTS[i], o), o); return true; };
if (!window.__filming) go(0);
