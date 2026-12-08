/* 3D-visning af huset med Three.js: gulv med heatmap, vægge, vinduer, møbler med lys og bløde skygger, og Wi-Fi-punkter.
   Kaldes fra dashboard.html med færdigberegnede data (meter), så al logik om vægge og heatmap bliver ét sted. */
import {THREE, tableLamp, buildFurniture, setEnv, mat, box, rbox, cyl, rod, blob, ring, fabric, woodM, metal, chrome, glowMat, darker, lighter, legs, mesh, rot} from './furniture3d.js';
import {RoomEnvironment} from './RoomEnvironment.js';

/* Vores møbelnøgler → modeller i floorplan-3d (type og farve). Sammensatte ting (spisebord med stole, køkken) bygges her. */
const MAP = {
  bed2: ["bed", "#9a9da2"], bed1: ["bed", "#a9b8c6"], nightstand: ["nightstand", "#e8e4dc"], wardrobe: ["wardrobe", "#efebe4"], dresser: ["dresser", "#efe6d8"],
  sofa: ["sofa", "#c9ccd0"], sofa2: ["sofa", "#c9ccd0"], corner: ["cornersofa", "#c9ccd0"], armchair: ["armchair", "#d2d4d7"], coffee: ["coffeetable", "#5a4a40"],
  rug: ["rug", "#e4e1db"], tvbench: ["tvstand", "#4a3d34"], tvwall: ["tv", "#1d1d1f"], shelf: ["bookshelf", "#c8a57e"], plant: ["plant", "#a9c39b"],
  fridge: ["fridge", "#dfe4e8"], dishwasher: ["dishwasher", "#c9ced3"], toilet: ["toilet", "#ffffff"], sink: ["vanity", "#eef1f3"], shower: ["shower", "#e4edf2"],
  bathtub: ["bathtub", "#eef3f6"], washer: ["washer", "#e6ebee"], dryer: ["dryer", "#e6ebee"], desk: ["desk", "#d8c2a2"], officechair: ["officechair", "#4a4f55"],
  floorlamp: ["floorlamp", "#2d2f33"], sidetable: ["sidetable", "#f2efea"], plantbig: ["plant", "#9fbd8f"],
};
/* Lamper: hvor lyset sidder (lokalt i møblet), så de kan tænde om aftenen og natten. */
const LAMP = {floorlamp: [0, 1.4, 0], tablelamp: [0, .86, 0], pendant: null};   /* spot bygges direkte i scenen */
let CEIL = 2.5;
const f0 = (type, w, d, x, z, rotDeg, color) => buildFurniture({type, w: w * 1000, d: d * 1000, cx: x * 1000, cy: z * 1000, rot: rotDeg || 0, color, id: ""});

function custom(it) {
  const g = new THREE.Group(), w = it.w, d = it.d, bz = -d / 2;
  switch (it.k) {
    case "dining4": case "dining6": {
      const n = it.k === "dining6" ? 3 : 2, tw = w * (n === 3 ? .82 : .72), td = d * .58;
      g.add(f0("table", tw, td, 0, 0, 0, "#f1efea"));
      const xs = n === 3 ? [-.36, 0, .36] : [-.33, .33];
      for (const f of xs) { g.add(f0("chair", .45, .48, f * tw, -d / 2 + .26, 0, "#b9bcc0")); g.add(f0("chair", .45, .48, f * tw, d / 2 - .26, 180, "#b9bcc0")); }
      break; }
    case "kitchen": {
      const sw = Math.min(.8, w * .34), cw = Math.min(.75, w * .3), rest = w - sw - cw;
      g.add(f0("ksink", sw, d, -w / 2 + sw / 2, 0, 0, "#e1e6ea"), f0("counter", sw, d, -w / 2 + sw / 2, 0, 0, "#d6a15e"));
      if (rest > .05) g.add(f0("counter", rest, d, -w / 2 + sw + rest / 2, 0, 0, "#d6a15e"));
      g.add(f0("counter", cw, d, w / 2 - cw / 2, 0, 0, "#d6a15e"), f0("stove", cw, d, w / 2 - cw / 2, 0, 0, "#dcdcdc"));
      break; }
    case "island": {
      const id = d * .72; g.add(f0("island", w, id, 0, -d / 2 + id / 2, 0, "#f3f2ef"));
      for (const f of [-.3, 0, .3]) g.add(f0("barstool", .4, .4, f * w, d / 2 - .2, 180, "#b23e38"));
      break; }
    case "oven": g.add(f0("counter", w, d, 0, 0, 0, "#e9e5de"), f0("stove", w, d, 0, 0, 0, "#dcdcdc")); break;
    case "tv": { const t = f0("tv", w, Math.max(d, .08), 0, 0, 0, "#1d1d1f"); t.position.y = -.42; g.add(t, cyl(.16, .18, .02, "#2a2a2c", 0, 0, 0, 32), cyl(.02, .02, .45, "#2a2a2c", 0, 0, -.02, 12)); break; }
    case "stove": { /* brændeovn med glas, glød og røgrør */
      const k = mat("#26282b", {roughness:.55, metalness:.4});
      g.add(rbox(w, .08, d, k, 0, 0, 0, .02), rbox(w * .92, .82, d * .88, k, 0, .08, 0, .03), box(w * .6, .42, .01, glowMat("#3a1608", "#ff7a2a", 1.2), 0, .28, d * .44 + .006));
      g.add(cyl(.08, .08, 1.3, k, 0, .9, -d * .1, 20)); break; }
    case "aquarium": {
      g.add(rbox(w, .72, d, woodM("#4e3f37"), 0, 0, 0, .01));
      g.add(box(w - .02, .44, d - .02, new THREE.MeshPhysicalMaterial({color: "#8fd0e6", roughness: .05, transmission: .6, transparent: true, opacity: .55}), 0, .72, 0));
      for (let i = 0; i < 6; i++) g.add(blob(.04, .1 + (i % 3) * .04, .03, "#4f8f42", -w / 2 + .12 + i * (w - .24) / 5, .78, (i % 2 - .5) * d * .4, 10));
      g.add(blob(.05, .025, .02, glowMat("#f28a3a", "#f28a3a", .3), w * .1, 1.0, 0, 10)); break; }
    case "rack": {
      const m = metal(); for (const [a, b] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) g.add(box(.03, 1.8, .03, m, a * (w / 2 - .015), 0, b * (d / 2 - .015)));
      for (let i = 0; i < 4; i++) g.add(box(w, .02, d, m, 0, .1 + i * .55, 0));
      for (let i = 0; i < 3; i++) for (let j = 0; j < Math.max(2, Math.round(w / .35)); j++) { const n = Math.max(2, Math.round(w / .35)); g.add(rbox(w / n - .05, .28, d - .08, ["#c9a271", "#d7d2c8", "#8da3b5"][(i + j) % 3], -w / 2 + (j + .5) * w / n, .12 + i * .55, 0, .01)); }
      break; }
    case "bike": {
      const fr = mat("#2f7f7a", {metalness:.5, roughness:.35}), ty = mat("#1a1b1d", {roughness:.8});
      for (const z of [-d / 2 + .34, d / 2 - .34]) { const r = mesh(new THREE.TorusGeometry(.32, .025, 10, 40), ty); r.rotation.y = Math.PI / 2; r.position.set(0, .34, z); g.add(r); }
      g.add(rod([0, .34, d / 2 - .34], [0, .55, 0], .015, fr), rod([0, .55, 0], [0, .78, -d / 2 + .42], .015, fr), rod([0, .34, -d / 2 + .34], [0, .78, -d / 2 + .42], .015, fr), rod([0, .34, d / 2 - .34], [0, .78, .05], .015, fr), rod([0, .55, 0], [0, .78, .05], .015, fr));
      g.add(rod([-.25, .95, -d / 2 + .38], [.25, .95, -d / 2 + .38], .013, chrome()), rod([0, .78, -d / 2 + .42], [0, .95, -d / 2 + .38], .015, fr), rbox(.12, .05, .24, "#222", 0, .82, .1, .02)); break; }
    case "car": return car(it);
    case "tablelamp": tableLamp(g, 0, .55, 0, 1.15); break;   /* står typisk på et natbord eller sidebord */
    case "pendant": { /* trådkugle under loftet med pære og ledning */
      const r = Math.min(w, d) * .45, y = CEIL - .7 - r, wm = mat("#1d1e21", {roughness: .6, metalness: .3});
      for (let i = 0; i < 18; i++) { const t = mesh(new THREE.TorusGeometry(r * (.86 + (i % 4) * .045), .0035, 4, 56), wm); t.position.y = y; t.rotation.set(i * 2.1, i * 1.37, i * .73); g.add(t); }
      g.add(blob(.045, .045, .045, glowMat("#fff", "#ffe2b0", 1.4), 0, y, 0, 14), rod([0, y + r * .9, 0], [0, CEIL, 0], .004, wm)); g.userData.lampY = y; break; }
    case "mirror": { /* stående spejl lænet mod væggen */
      const h = 1.7, f = woodM("#c79a64"), m = new THREE.Group(); m.add(rbox(w, h, .035, f, 0, 0, 0, .012), box(w - .07, h - .07, .006, mat("#e6eef3", {metalness: 1, roughness: .03}), 0, .035, .02));
      m.position.z = bz + .16; m.rotation.x = -.09; g.add(m); break; }
    case "radiator": { const m = mat("#f3f4f5", {roughness: .45}); g.add(rbox(w, .58, Math.max(.06, d * .8), m, 0, .12, 0, .015));
      for (let x = -w / 2 + .05; x < w / 2 - .03; x += .06) g.add(box(.012, .5, Math.max(.07, d * .8) + .004, mat("#e3e5e8", {roughness: .5}), x, .16, 0));
      for (const s of [-1, 1]) g.add(cyl(.012, .012, .12, metal(), s * (w / 2 - .08), 0, 0, 10)); break; }
  }
  return g;
}

/* Bil bygget af en sideprofil, der trækkes ud i bredden med afrundede kanter: karosseri, glasparti og tag, hjul med fælge og lygter. Fronten vender mod -z. */
function car(it) {
  const g = new THREE.Group(), W = it.w, L = it.d, paint = new THREE.MeshPhysicalMaterial({color: "#6a93c4", metalness: .3, roughness: .3, clearcoat: 1, clearcoatRoughness: .08});
  const glass = new THREE.MeshPhysicalMaterial({color: "#1d2630", metalness: .2, roughness: .05, clearcoat: 1}), z0 = -L / 2;
  const prof = (pts, width, m, bev) => { const s = new THREE.Shape(); pts.forEach(([z, y], i) => s[i ? "lineTo" : "moveTo"](z, y)); s.closePath();
    const geo = new THREE.ExtrudeGeometry(s, {depth: width - 2 * bev, bevelEnabled: true, bevelThickness: bev, bevelSize: bev, bevelSegments: 5, curveSegments: 12}); geo.rotateY(-Math.PI / 2); geo.translate(width / 2 - bev, 0, 0);
    const o = mesh(geo, m); return o; };
  const body = new THREE.Shape(), q = (a, b, c, e) => body.quadraticCurveTo(a, b, c, e);
  body.moveTo(z0 + .08, .3); q(z0 - .02, .32, z0 + .02, .55); q(z0 + .06, .72, z0 + .4, .76); body.lineTo(z0 + 1.2, .84); body.lineTo(L / 2 - .7, .88); q(L / 2 - .1, .86, L / 2, .66); q(L / 2 + .02, .34, L / 2 - .1, .3); body.lineTo(z0 + .08, .3);
  const bev = .09, geo = new THREE.ExtrudeGeometry(body, {depth: W - 2 * bev, bevelEnabled: true, bevelThickness: bev, bevelSize: bev, bevelSegments: 6, curveSegments: 16}); geo.rotateY(-Math.PI / 2); geo.translate(W / 2 - bev, 0, 0);
  g.add(mesh(geo, paint));
  const cab = [[z0 + 1.15, .84], [z0 + 1.95, 1.36], [L / 2 - 1.35, 1.38], [L / 2 - .72, .9], [L / 2 - .72, .86], [z0 + 1.15, .82]];
  g.add(prof(cab, W * .82, glass, .07));
  g.add(prof([[z0 + 2.0, 1.33], [L / 2 - 1.4, 1.35], [L / 2 - 1.35, 1.43], [z0 + 2.02, 1.42]], W * .78, paint, .06));
  const tire = mat("#141518", {roughness: .9}), rim = mat("#c9ced3", {metalness: .9, roughness: .25});
  for (const zz of [z0 + .78, L / 2 - .78]) for (const s of [-1, 1]) { const t = mesh(new THREE.CylinderGeometry(.33, .33, .22, 32), tire); t.rotation.z = Math.PI / 2; t.position.set(s * (W / 2 - .12), .33, zz);
    const r = mesh(new THREE.CylinderGeometry(.2, .2, .23, 24), rim); r.rotation.z = Math.PI / 2; r.position.copy(t.position); g.add(t, r); }
  for (const s of [-1, 1]) { g.add(box(.34, .06, .04, glowMat("#fffaf0", "#fff2d0", .9), s * (W / 2 - .3), .62, z0 + .02), box(.32, .07, .04, glowMat("#a01818", "#ff2a2a", .7), s * (W / 2 - .3), .68, L / 2 - .02));
    g.add(rbox(.1, .07, .14, paint, s * (W / 2 + .03), .95, z0 + 1.25, .03)); }
  return g;
}

function furniture(it) {
  const m = MAP[it.k]; let g;
  if (m) g = f0(m[0], it.w, it.d, 0, 0, 0, m[1]); else g = custom(it);
  const o = new THREE.Group(); o.add(g); o.position.set(it.x, 0, it.z); o.rotation.y = -(it.rot || 0) * Math.PI / 180;
  if (it.k in LAMP) o.userData.lamp = LAMP[it.k] || [0, g.userData.lampY || 1.8, 0]; return o;
}
/* Belysning: dag (sol og himmel), aften (lav varm sol, lys tændt) og nat (måne, spots i loftet, lamper og oplyste vinduer). */
const LIGHT = {
  day: {hemi: 1.25, amb: .35, sun: 1.5, sunCol: 0xfffaf2, sky: 0xffffff, gnd: 0xe2e7ee, env: 1, on: 0, win: 0, shadow: .22, sunPos: [-.9, 1.9, .75], bg: ""},
  dusk: {hemi: .5, amb: .1, sun: .85, sunCol: 0xffa060, sky: 0xaab8dc, gnd: 0x4a3c34, env: .45, on: .75, win: .45, shadow: .14, sunPos: [-1.4, .95, .9], bg: "linear-gradient(180deg,#1b2140 0%,#3b3c63 48%,#9a6b66 82%,#c98c63 100%)"},
  night: {hemi: .2, amb: .05, sun: .2, sunCol: 0x9fb6ff, sky: 0x4a5f8f, gnd: 0x101114, env: .12, on: 1, win: .85, shadow: .35, sunPos: [.8, 1.7, -.9], bg: "radial-gradient(120% 90% at 50% 20%,#141b2b 0%,#0a0e17 60%,#05070b 100%)"},
};
let POOL = null;
function poolTex() { if (POOL) return POOL; const c = document.createElement("canvas"); c.width = c.height = 256; const g = c.getContext("2d"), gr = g.createRadialGradient(128, 128, 0, 128, 128, 128);
  gr.addColorStop(0, "rgba(255,214,150,1)"); gr.addColorStop(.25, "rgba(255,200,130,.55)"); gr.addColorStop(.6, "rgba(255,190,120,.16)"); gr.addColorStop(1, "rgba(255,190,120,0)"); g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
  POOL = new THREE.CanvasTexture(c); POOL.colorSpace = THREE.SRGBColorSpace; return POOL; }

export function create(host) {
  const renderer = new THREE.WebGLRenderer({antialias: true, alpha: true, preserveDrawingBuffer: true});
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2)); renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = THREE.NoToneMapping;   /* uden farvekorrektion forbliver hvide vægge hvide */ renderer.outputColorSpace = THREE.SRGBColorSpace; renderer.localClippingEnabled = true;
  renderer.domElement.className = "v3gl"; host.prepend(renderer.domElement);
  const ov = document.createElement("div"); ov.className = "v3gl-ov"; host.appendChild(ov);
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(32, 1, .1, 400);
  const pm = new THREE.PMREMGenerator(renderer), env = pm.fromScene(new RoomEnvironment(), .04).texture; pm.dispose(); setEnv(renderer, env, .9);
  const hemi = new THREE.HemisphereLight(0xffffff, 0xe2e7ee, 1.25), sun = new THREE.DirectionalLight(0xfffaf2, 1.5);
  scene.add(new THREE.AmbientLight(0xffffff, .35));
  sun.castShadow = true; sun.shadow.mapSize.setScalar(4096); sun.shadow.bias = -.0004; sun.shadow.normalBias = .02; sun.shadow.radius = 4;
  scene.add(hemi, sun, sun.target);
  const amb = scene.children.find(o => o.isAmbientLight); let mode = "day", night = [], glassRef = null, catcherRef = null;
  function light(m) {
    mode = LIGHT[m] ? m : "day"; const L = LIGHT[mode]; hemi.intensity = L.hemi; hemi.color.setHex(L.sky); hemi.groundColor.setHex(L.gnd); amb.intensity = L.amb;
    sun.intensity = L.sun; sun.color.setHex(L.sunCol); sun.position.set(L.sunPos[0] * size, L.sunPos[1] * size, L.sunPos[2] * size);
    host.style.background = L.bg; if (catcherRef) catcherRef.material.opacity = L.shadow;
    root.traverse(o => { const ms = o.material ? (Array.isArray(o.material) ? o.material : [o.material]) : []; for (const x of ms) if (x.userData && x.userData.env != null) x.envMapIntensity = x.userData.env * .9 * L.env; });
    for (const n of night) { if (n.isLight) { n.intensity = n.userData.base * L.on; n.visible = L.on > 0; } else { n.visible = L.on > 0; if (n.material.opacity != null && n.userData.op != null) n.material.opacity = n.userData.op * L.on; } }
    if (glassRef) { glassRef.emissive.setHex(0xffc98a); glassRef.emissiveIntensity = L.win; glassRef.opacity = .3 + L.win * .35; }
    kick(); }
  const root = new THREE.Group(); scene.add(root);
  let data = null, size = 10, cam = {rot: -28, tilt: 55, zoom: 1}, cur = null, raf = 0, apEls = [];
  const resize = () => { const w = host.clientWidth, h = host.clientHeight; if (!w || !h) return; renderer.setSize(w, h, false); renderer.domElement.style.width = w + "px"; renderer.domElement.style.height = h + "px"; camera.aspect = w / h; camera.updateProjectionMatrix(); kick(); };
  const ro = new ResizeObserver(resize); ro.observe(host);

  function place() {
    const t = Math.max(.1, cur.tilt) * Math.PI / 180, a = -cur.rot * Math.PI / 180, dist = size * 1.9 / cur.zoom;
    camera.position.set(Math.sin(t) * Math.sin(-a) * dist, Math.cos(t) * dist, Math.sin(t) * Math.cos(-a) * dist); camera.up.set(0, 1, 0);
    if (cur.tilt < .5) camera.up.set(Math.sin(-a) * -1, 0, -Math.cos(-a)); camera.lookAt(0, 0, 0);
  }
  function frame() {
    raf = 0; if (!cur) cur = {...cam}; const k = .16; let moving = false;
    for (const p of ["rot", "tilt", "zoom"]) { const d = cam[p] - cur[p]; if (Math.abs(d) > (p === "zoom" ? .001 : .05)) { cur[p] += d * k; moving = true; } else cur[p] = cam[p]; }
    place(); renderer.render(scene, camera); labels(); if (moving) kick();
  }
  function kick() { if (!raf) raf = requestAnimationFrame(frame); }
  /* Wi-Fi-punkter og navne som HTML oven på billedet, så teksten er skarp. */
  function labels() {
    if (!data) return; const w = host.clientWidth, h = host.clientHeight, v = new THREE.Vector3();
    data.aps.forEach((a, i) => { const el = apEls[i]; if (!el) return; v.set(a.x, .03, a.z).project(camera); el.mk.style.transform = `translate(${((v.x + 1) / 2 * w).toFixed(1)}px,${((1 - v.y) / 2 * h).toFixed(1)}px)`;
      if (el.lb) { v.set(a.x, data.lblH, a.z).project(camera); el.lb.style.transform = `translate(${((v.x + 1) / 2 * w).toFixed(1)}px,${((1 - v.y) / 2 * h).toFixed(1)}px)`; } });
  }
  function clear() { root.traverse(o => { if (o.geometry) o.geometry.dispose(); }); root.clear(); ov.innerHTML = ""; apEls = []; }

  function update(d) {
    data = d; clear(); const W = d.W, D = d.D; size = Math.max(W, D);
    Object.assign(sun.shadow.camera, {left: -size * .75, right: size * .75, top: size * .75, bottom: -size * .75, near: 1, far: size * 6}); sun.shadow.camera.updateProjectionMatrix();
    sun.target.position.set(0, 0, 0); night = []; CEIL = H0(d);
    /* sokkel efter husets omrids, gulv med tegningen (heatmap, gulve, tæpper, rumnavne) */
    const sh = new THREE.Shape(); d.bounds.forEach(([x, z], i) => sh[i ? "lineTo" : "moveTo"](x, -z));
    const slab = new THREE.ExtrudeGeometry(sh, {depth: .3, bevelEnabled: false}); slab.rotateX(-Math.PI / 2); slab.translate(0, -.3, 0);
    const sm = mesh(slab, mat("#f2f1ee", {roughness: .9})); sm.castShadow = false; root.add(sm);
    const tex = new THREE.CanvasTexture(d.floor); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
    const fl = new THREE.Mesh(new THREE.PlaneGeometry(W, D), new THREE.MeshStandardMaterial({map: tex, roughness: .8, transparent: true, alphaTest: .02}));
    fl.rotation.x = -Math.PI / 2; fl.position.y = .002; fl.receiveShadow = true; root.add(fl);
    const catcher = new THREE.Mesh(new THREE.PlaneGeometry(size * 8, size * 8), new THREE.ShadowMaterial({opacity: .22})); catcher.rotation.x = -Math.PI / 2; catcher.position.y = -.31; catcher.receiveShadow = true; root.add(catcher); catcherRef = catcher;
    /* vægge: hvide med toppen i materialets farve; vinduer med brystning og glas */
    /* vægge som før: lyse sider, der bliver lidt mørkere mod gulvet, toppen i materialets farve og en fin kant langs toppen */
    const H = d.H, wallM = new THREE.MeshLambertMaterial({color: "#ffffff", map: wallTex()}), edgeM = new THREE.LineBasicMaterial({color: "#7d8796", transparent: true, opacity: .55}), glassM = new THREE.MeshPhysicalMaterial({color: "#cfe6ef", roughness: .05, transparent: true, opacity: .3, depthWrite: false, side: THREE.DoubleSide}); glassRef = glassM;
    if (H > 0) for (const w of d.walls) {
      const len = Math.hypot(w.bx - w.ax, w.by - w.ay); if (len < .02) continue; const ang = Math.atan2(w.by - w.ay, w.bx - w.ax), cx = (w.ax + w.bx) / 2, cz = (w.ay + w.by) / 2;
      const cap = new THREE.MeshLambertMaterial({color: new THREE.Color(w.col).lerp(new THREE.Color("#ffffff"), .06)}), mats = [wallM, wallM, cap, wallM, wallM, wallM];
      const seg = (y0, y1, t, m) => { if (y1 - y0 < .005) return; const o = new THREE.Mesh(new THREE.BoxGeometry(len, y1 - y0, t), m); o.position.set(cx, (y0 + y1) / 2, cz); o.rotation.y = -ang; o.castShadow = o.receiveShadow = true; root.add(o);
        if (m !== glassM && y1 - y0 > .05) { /* kun kanten rundt om toppen, så samlinger mellem vægstykker ikke ses som streger */
          const hx = len / 2, hz = t / 2, y = y1 + .001, P = [[-hx, -hz], [hx, -hz], [hx, hz], [-hx, hz]], pts = [];
          for (let i = 0; i < 4; i++) { const [ax, az] = P[i], [bx, bz] = P[(i + 1) % 4]; pts.push(new THREE.Vector3(ax, y, az), new THREE.Vector3(bx, y, bz)); }
          const e = new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(pts), edgeM); e.position.set(cx, 0, cz); e.rotation.y = -ang; root.add(e); } };
      if (w.kind === "glass") { const s = Math.min(H, .9); seg(0, s, w.t, mats); if (H > s) { seg(s, H, Math.max(.02, w.t * .25), glassM); seg(H - .04, H, Math.max(.04, w.t * .4), [cap, cap, cap, cap, cap, cap]); } }
      else if (w.kind === "door") { /* døråbning: intet over gulvet, kun et tyndt dørtrin */ seg(0, .015, w.t, mats); }
      else seg(0, H, w.t, mats);
    }
    /* møbler i fuld højde (et skåret klædeskab ligner en sort kasse oppefra) */
    /* Lys om aftenen og natten. Lamper man selv har sat (spots, loftlamper, gulv- og bordlamper) lyser rummet op; rum uden egne loftlamper får spots automatisk. */
    let nl = 0; const MAXL = 16, fixM = new THREE.MeshBasicMaterial({color: 0xfff1d6}), ringM = new THREE.MeshLambertMaterial({color: 0xeceae6, emissive: 0x6b5a45});
    const pool = (x, z, r, op) => { const m = new THREE.Mesh(new THREE.CircleGeometry(r, 48), new THREE.MeshBasicMaterial({map: poolTex(), transparent: true, opacity: op, blending: THREE.AdditiveBlending, depthWrite: false}));
      m.rotation.x = -Math.PI / 2; m.position.set(x, .006 + nl * 1e-4, z); m.userData.op = op; root.add(m); night.push(m); };
    const plight = (x, y, z, base, dist, decay, parent) => { if (nl >= MAXL) return; const p = new THREE.PointLight(0xffc98f, 1, dist, decay); p.position.set(x, y, z); p.userData.base = base; (parent || root).add(p); night.push(p); nl++; };
    const fixture = (x, z) => { if (H < 2) return; const fx = new THREE.Group(); fx.add(cyl(.036, .036, .01, ringM, 0, 0, 0, 20)); const b = new THREE.Mesh(new THREE.CircleGeometry(.026, 16), fixM); b.rotation.x = Math.PI / 2; b.position.y = -.001; fx.add(b); fx.position.set(x, H - .012, z); root.add(fx); night.push(fx); fx.material = {}; };
    const ceilY = Math.max(H, 2.4), inRoom = (r, x, z) => x >= Math.min(r.x0, r.x1) && x <= Math.max(r.x0, r.x1) && z >= Math.min(r.z0, r.z1) && z <= Math.max(r.z0, r.z1);
    const own = d.items.filter(it => it.k === "spot" || it.k === "pendant");
    for (const it of d.items) { if (it.k === "spot") { fixture(it.x, it.z); pool(it.x, it.z, 1.15, .5); plight(it.x, ceilY - .5, it.z, 1.3, 4.5, 1.6); continue; }
      const o = furniture(it); root.add(o);
      if (o.userData.lamp) { const [lx, ly, lz] = o.userData.lamp, L = {pendant: [3.2, 9, 1.3, 2.6, .5], floorlamp: [1.9, 6.5, 1.4, 1.9, .5], tablelamp: [.8, 3.5, 1.6, 1.0, .45]}[it.k];
        plight(lx, ly, lz, L[0], L[1], L[2], o); pool(it.x, it.z, L[3], L[4]); } }
    for (const r of d.rooms || []) {
      const rw = Math.abs(r.x1 - r.x0), rd = Math.abs(r.z1 - r.z0); if (rw < .8 || rd < .8) continue; const x0 = Math.min(r.x0, r.x1), z0 = Math.min(r.z0, r.z1), mine = own.filter(it => inRoom(r, it.x, it.z));
      if (mine.some(it => it.k === "pendant")) continue;   /* loftlampen lyser rummet op */
      if (!mine.length) { const nx = Math.max(1, Math.min(4, Math.round(rw / 1.8))), nz = Math.max(1, Math.min(4, Math.round(rd / 1.8))), pr = Math.min(1.25, rw / nx * .62, rd / nz * .62);
        for (let i = 0; i < nx; i++) for (let j = 0; j < nz; j++) { const x = x0 + rw * (i + .5) / nx, z = z0 + rd * (j + .5) / nz; pool(x, z, pr, .45); fixture(x, z); } }
      plight(x0 + rw / 2, ceilY - .65, z0 + rd / 2, Math.min(6, 1.4 + rw * rd * .2) * Math.max(.35, Math.min(1, Math.min(rw, rd) / 2.6)) * (mine.length ? .6 : 1), Math.max(3.5, Math.hypot(rw, rd) * .85), 1.6); }
    /* Wi-Fi-punkter: glød på gulvet, mærke og navn som HTML */
    for (const a of d.aps) {
      const gl = new THREE.Mesh(new THREE.CircleGeometry(Math.max(.9, size * .05), 48), new THREE.MeshBasicMaterial({map: glowTex(a.led), transparent: true, depthWrite: false})); gl.rotation.x = -Math.PI / 2; gl.position.set(a.x, .01, a.z); root.add(gl);
      if (d.names) { const ln = new THREE.Line(new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(a.x, .02, a.z), new THREE.Vector3(a.x, d.lblH, a.z)]), new THREE.LineBasicMaterial({color: a.led, transparent: true, opacity: .8})); root.add(ln); }
      const mk = document.createElement("div"); mk.className = "v3gl-mk"; mk.style.setProperty("--led", a.led); mk.innerHTML = d.wifiSvg; ov.appendChild(mk);
      let lb = null; if (d.names) { lb = document.createElement("div"); lb.className = "v3gl-lb"; lb.innerHTML = `<span class="v3-lbl" style="--led:${a.led}"><b></b>${a.nameHtml}</span>`; ov.appendChild(lb); }
      apEls.push({mk, lb});
    }
    light(d.light || mode); resize(); kick();
  }
  const H0 = d => d.H >= 2 ? d.H : 2.5;
  let WT = null;
  /* lodret toning på væggens sider: helt hvid foroven, let skygge nederst (som den gamle visning) */
  function wallTex() { if (WT) return WT; const c = document.createElement("canvas"); c.width = 4; c.height = 256; const g = c.getContext("2d"), gr = g.createLinearGradient(0, 0, 0, 256);
    gr.addColorStop(0, "#ffffff"); gr.addColorStop(.2, "#fbfcfe"); gr.addColorStop(.72, "#e9eef5"); gr.addColorStop(1, "#d2dae5"); g.fillStyle = gr; g.fillRect(0, 0, 4, 256);
    WT = new THREE.CanvasTexture(c); WT.colorSpace = THREE.SRGBColorSpace; return WT; }
  const GT = {};
  function glowTex(c) { if (GT[c]) return GT[c]; const cv = document.createElement("canvas"); cv.width = cv.height = 256; const g = cv.getContext("2d"), gr = g.createRadialGradient(128, 128, 0, 128, 128, 128);
    gr.addColorStop(0, c + "aa"); gr.addColorStop(.35, c + "44"); gr.addColorStop(1, c + "00"); g.fillStyle = gr; g.fillRect(0, 0, 256, 256); g.strokeStyle = c + "88"; g.lineWidth = 3; g.beginPath(); g.arc(128, 128, 60, 0, 7); g.stroke();
    const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; return GT[c] = t; }

  return {
    update, light,
    view(v, now) { cam = {...v}; if (!cur || now) cur = {...v}; kick(); },
    dispose() { cancelAnimationFrame(raf); ro.disconnect(); clear(); renderer.dispose(); renderer.domElement.remove(); ov.remove(); },
    snap() { renderer.render(scene, camera); return renderer.domElement.toDataURL("image/png"); },
  };
}
