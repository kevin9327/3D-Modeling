import * as THREE from 'three';
import { EffectComposer } from '/node_modules/three/examples/jsm/postprocessing/EffectComposer.js';
import { RenderPass } from '/node_modules/three/examples/jsm/postprocessing/RenderPass.js';
import { UnrealBloomPass } from '/node_modules/three/examples/jsm/postprocessing/UnrealBloomPass.js';
import { ShaderPass } from '/node_modules/three/examples/jsm/postprocessing/ShaderPass.js';
import { OutputPass } from '/node_modules/three/examples/jsm/postprocessing/OutputPass.js';
import { HorizontalTiltShiftShader } from '/node_modules/three/examples/jsm/shaders/HorizontalTiltShiftShader.js';
import { VerticalTiltShiftShader } from '/node_modules/three/examples/jsm/shaders/VerticalTiltShiftShader.js';

// ---------------------------------------------------------------------------
// Coordinates: metres, x = east, z = south (= image y), y = up.
// Building / tree positions are pixel coords in the zoom-18 satellite mosaic.
// ---------------------------------------------------------------------------
const data = await (await fetch('/build/scene_data.json')).json();
const M = data.m_per_px18;
const ORIGIN = [1110, 1220];
const P = (px, py) => [(px - ORIGIN[0]) * M, (py - ORIGIN[1]) * M];

const params = new URLSearchParams(location.search);
const W = +params.get('w') || window.innerWidth;
const H = +params.get('h') || window.innerHeight;
const PORTRAIT = H > W;
const DURATION = 25;
document.body.classList.toggle('portrait', PORTRAIT);
document.body.classList.toggle('clean', params.has('clean'));   // no text / labels (AI reference frames)

const NE = 44, NW = -46;
const BUILDINGS = [
  { px: 1076, py: 1100, w: 6.5, d: 4.5, ang: NW, fl: 1, roof: '#b4553d' },
  { px: 1085, py: 1109, w: 6.5, d: 4.5, ang: NW, fl: 1, roof: '#c0613f' },
  { px: 1112, py: 1117, w: 13, d: 9, ang: NW, fl: 2, roof: '#6d4c3b' },
  { px: 1131, py: 1141, w: 11, d: 8, ang: NW, fl: 2, roof: '#cfccc4' },
  { px: 1168, py: 1166, w: 9, d: 6, ang: NW, fl: 1, roof: '#7d8288' },
  { px: 1183, py: 1178, w: 9, d: 6, ang: NW, fl: 1, roof: '#6f747a' },
  { px: 1133, py: 1192, w: 18, d: 9, ang: NE, fl: 2, roof: '#4e545c', label: '하늬바람펜션', hero: true, lift: 22 },
  { px: 1153, py: 1204, w: 8, d: 7, ang: NE, fl: 2, roof: '#5a6068' },
  { px: 1111, py: 1223, w: 11, d: 8, ang: NE, fl: 2, roof: '#4d535a' },
  { px: 1096, py: 1237, w: 11, d: 8, ang: NE, fl: 2, roof: '#555b63' },
  { px: 997, py: 1283, w: 22, d: 11, ang: -15, fl: 2, roof: '#5e6e6a', label: '바다향기펜션', lift: 9 },
  { px: 1022, py: 1274, w: 7, d: 6, ang: -15, fl: 1, roof: '#8a8f92' },
  { px: 1100, py: 1300, w: 12, d: 9, ang: NE, fl: 2, roof: '#a2735a' },
  { px: 1135, py: 1313, w: 10, d: 8, ang: NE, fl: 2, roof: '#6c7177' },
  { px: 1146, py: 1338, w: 13, d: 9, ang: NE, fl: 2, roof: '#575d64', label: '노을빛진산펜션', lift: 13 },
  { px: 1081, py: 1344, w: 15, d: 9, ang: -20, fl: 1, roof: '#3f7bcc', pitch: 0.12, noLights: true },
];
const TREE_CLUSTERS = [
  [1060, 1125, 5], [1050, 1110, 3], [1036, 1162, 4], [1032, 1185, 3], [1055, 1198, 4],
  [1158, 1176, 3], [1172, 1212, 5], [1186, 1224, 4], [1192, 1204, 3], [1160, 1144, 3],
  [1112, 1262, 4], [1126, 1272, 5], [1137, 1260, 3], [1118, 1283, 3], [1015, 1305, 4],
  [1031, 1312, 4], [1058, 1312, 6], [1072, 1322, 5], [930, 1318, 4], [1095, 1160, 2],
  [1255, 1120, 6], [1272, 1108, 6], [1287, 1098, 5], [1266, 1136, 5], [1292, 1124, 5],
  [1065, 1238, 3], [1150, 1290, 3],
];
// road the cars drive on (mosaic px): causeway NE -> island -> coastal road SW
const ROAD = [[1642, 809], [1300, 1085], [1090, 1285], [1010, 1340], [650, 1555], [300, 1755]];

// --- sun (golden hour over the West Sea) ------------------------------------
const SUN_AZ = 256, SUN_EL_SKY = 3.5, SUN_EL_LIGHT = 11;
const sunVec = (el) => {
  const a = THREE.MathUtils.degToRad(SUN_AZ), e = THREE.MathUtils.degToRad(el);
  return new THREE.Vector3(Math.sin(a) * Math.cos(e), Math.sin(e), -Math.cos(a) * Math.cos(e)).normalize();
};
const SUN_SKY = sunVec(SUN_EL_SKY), SUN_LIGHT = sunVec(SUN_EL_LIGHT);

// ---------------------------------------------------------------------------
const renderer = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(1);
renderer.setSize(W, H);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.82;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.prepend(renderer.domElement);

const scene = new THREE.Scene();
const FOG = new THREE.Color('#e6b493');
scene.fog = new THREE.FogExp2(FOG, 0.00032);

const camera = new THREE.PerspectiveCamera(PORTRAIT ? 58 : 38, W / H, 6, 20000);

// sky dome (analytic sunset gradient, also used for the environment map)
const SKY = {
  zenith: new THREE.Color('#3f6aa8'), mid: new THREE.Color('#b9a3b4'), horizon: new THREE.Color('#ffbf86'),
  sunCol: new THREE.Color('#ffb15e'), fog: FOG,
};
function makeSky(radius, sunDir) {
  const mat = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: { uZ: { value: SKY.zenith }, uM: { value: SKY.mid }, uH: { value: SKY.horizon }, uS: { value: SKY.sunCol }, uSun: { value: sunDir }, uF: { value: SKY.fog } },
    vertexShader: 'varying vec3 vD; void main(){ vD = normalize(position); vec4 p = projectionMatrix*modelViewMatrix*vec4(position,1.0); gl_Position = p.xyww; }',
    fragmentShader: `
      uniform vec3 uZ, uM, uH, uS, uSun, uF; varying vec3 vD;
      void main(){
        vec3 d = normalize(vD); float e = d.y;
        float s = max(dot(d, uSun), 0.0);
        vec3 h = mix(uH, uH*vec3(1.0,0.82,0.78), 1.0 - pow(s, 2.0));     // horizon warmer toward the sun
        vec3 c = e > 0.0 ? mix(h, uM, smoothstep(0.0, 0.18, e)) : h*0.9;
        c = mix(c, uZ, smoothstep(0.12, 0.65, e));
        c = mix(uF, c, smoothstep(-0.01, 0.07, e));                         // meet the fogged ground seamlessly
        c += uS*(pow(s, 5.0)*0.45 + pow(s, 60.0)*1.6) * smoothstep(-0.05, 0.02, e);
        c += vec3(1.0,0.85,0.6)*smoothstep(0.9993, 0.9997, s)*6.0;           // sun disc
        gl_FragColor = vec4(c, 1.0);
      }`,
  });
  const m = new THREE.Mesh(new THREE.SphereGeometry(radius, 48, 24), mat);
  m.frustumCulled = false;
  return m;
}
const sky = makeSky(9000, SUN_SKY);
sky.renderOrder = -10;
scene.add(sky);
{
  const pm = new THREE.PMREMGenerator(renderer);
  const envScene = new THREE.Scene();
  envScene.add(makeSky(100, SUN_LIGHT));
  scene.environment = pm.fromScene(envScene).texture;
  scene.environmentIntensity = 0.35;
}

scene.add(new THREE.HemisphereLight('#a9c0de', '#6a5644', 0.75));
const sun = new THREE.DirectionalLight('#ffb978', 3.2);
sun.position.copy(SUN_LIGHT).multiplyScalar(700);
sun.castShadow = true;
sun.shadow.mapSize.set(4096, 4096);
Object.assign(sun.shadow.camera, { left: -300, right: 300, top: 300, bottom: -300, near: 100, far: 1500 });
sun.shadow.bias = -0.0005;
sun.shadow.normalBias = 0.6;
scene.add(sun, sun.target);

// --- ground ------------------------------------------------------------------
const loader = new THREE.TextureLoader();
const loadTex = (url, srgb = true) => new Promise((res) => loader.load(url, (t) => {
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = renderer.capabilities.getMaxAnisotropy();
  res(t);
}));
const [tex18, tex17, texMask] = await Promise.all([
  loadTex('/build/ground_z18.jpg'), loadTex('/build/ground_z17.jpg'), loadTex('/build/water_mask.png', false)]);

function edgeFadeTexture(size = 512, margin = 0.08) {
  const c = document.createElement('canvas'); c.width = c.height = size;
  const g = c.getContext('2d'); const img = g.createImageData(size, size);
  for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
    const v = Math.max(0, Math.min(1, Math.min(x, y, size - 1 - x, size - 1 - y) / size / margin));
    const i = (y * size + x) * 4;
    img.data[i] = img.data[i + 1] = img.data[i + 2] = v * v * (3 - 2 * v) * 255; img.data[i + 3] = 255;
  }
  g.putImageData(img, 0, 0);
  return new THREE.CanvasTexture(c);
}
function groundPlane(tex, originPx, sizePx, y, alpha) {
  const size = sizePx * M;
  const geo = new THREE.PlaneGeometry(size, size); geo.rotateX(-Math.PI / 2);
  const mat = new THREE.MeshLambertMaterial({ map: tex });
  if (alpha) { mat.alphaMap = alpha; mat.transparent = true; mat.depthWrite = false; }
  const mesh = new THREE.Mesh(geo, mat);
  const [cx, cz] = P(originPx[0] + sizePx / 2, originPx[1] + sizePx / 2);
  mesh.position.set(cx, y, cz);
  mesh.receiveShadow = true;
  scene.add(mesh);
  return mesh;
}
const o17 = [data.origin17_in18[0] - data.origin18[0], data.origin17_in18[1] - data.origin18[1]];
groundPlane(tex17, o17, data.size17_in18, -0.7);
groundPlane(tex18, [0, 0], data.size18, 0, edgeFadeTexture()).renderOrder = 1;
{ // land beyond the imagery (east) - the water plane covers the west
  const geo = new THREE.PlaneGeometry(40000, 40000); geo.rotateX(-Math.PI / 2);
  const m = new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ color: '#4d5a3f' }));
  m.position.y = -2.0; scene.add(m);
}

// --- water -------------------------------------------------------------------
function waterNormalTexture(size = 256) {
  // tileable height field from random integer-frequency waves -> normal map
  const waves = [];
  for (let i = 0; i < 64; i++) {
    let kx = 0, ky = 0;
    while (kx === 0 && ky === 0) { kx = Math.round((rnd0() - 0.5) * 26); ky = Math.round((rnd0() - 0.5) * 26); }
    const kl = Math.hypot(kx, ky);
    waves.push([kx, ky, 1 / Math.pow(kl, 1.6), rnd0() * Math.PI * 2]);
  }
  const c = document.createElement('canvas'); c.width = c.height = size;
  const g = c.getContext('2d'); const img = g.createImageData(size, size);
  for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
    let dx = 0, dy = 0;
    const u = x / size * Math.PI * 2, v = y / size * Math.PI * 2;
    for (const [kx, ky, a, ph] of waves) { const cs = Math.cos(kx * u + ky * v + ph) * a; dx += cs * kx; dy += cs * ky; }
    const i = (y * size + x) * 4;
    img.data[i] = 128 + Math.max(-127, Math.min(127, dx * 9));
    img.data[i + 1] = 128 + Math.max(-127, Math.min(127, dy * 9));
    img.data[i + 2] = 255; img.data[i + 3] = 255;
  }
  g.putImageData(img, 0, 0);
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.generateMipmaps = true;
  t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = renderer.capabilities.getMaxAnisotropy();
  return t;
}
let seed0 = 99;
const rnd0 = () => ((seed0 = (seed0 * 16807) % 2147483647) / 2147483647);
const texWaveN = waterNormalTexture();
const [ex0, ez0] = P(o17[0], o17[1]);
const EXT = data.size17_in18 * M;
const waterMat = new THREE.ShaderMaterial({
  transparent: true, depthWrite: false,
  uniforms: {
    uMask: { value: texMask }, uWaveN: { value: texWaveN }, uTime: { value: 0 },
    uExt: { value: new THREE.Vector3(ex0, ez0, EXT) },
    uSun: { value: SUN_SKY.clone() },
    uSunCol: { value: new THREE.Color('#ffae5c').multiplyScalar(1.0) },
    uZenith: { value: SKY.zenith }, uHorizon: { value: SKY.horizon },
    uDeep: { value: new THREE.Color('#1c4a50') },
    uFog: { value: FOG }, uFogD: { value: 0.00032 },
  },
  vertexShader: /* glsl */`
    varying vec3 vW;
    void main(){ vec4 w = modelMatrix * vec4(position,1.0); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`,
  fragmentShader: /* glsl */`
    uniform sampler2D uMask, uWaveN; uniform float uTime; uniform vec3 uExt, uSun, uSunCol, uZenith, uHorizon, uDeep, uFog; uniform float uFogD;
    varying vec3 vW;
    vec2 waveGrad(vec2 p){
      vec2 n1 = texture2D(uWaveN, p/41.0 + uTime*vec2(0.011, 0.006)).xy*2.0-1.0;
      vec2 n2 = texture2D(uWaveN, p/13.7 + uTime*vec2(-0.017, 0.013)).xy*2.0-1.0;
      vec2 n3 = texture2D(uWaveN, p/173.0 + uTime*vec2(0.003, -0.002)).xy*2.0-1.0;
      return n1*0.55 + n2*0.35 + n3*0.5;
    }
    vec3 skyCol(vec3 r){
      float e = clamp(r.y,0.0,1.0);
      vec3 c = mix(uHorizon, uZenith, pow(e,0.45));
      float s = max(dot(normalize(vec3(r.x,max(r.y,0.0),r.z)), uSun), 0.0);
      c += uSunCol*(pow(s,6.0)*0.55 + pow(s,40.0)*1.2);
      return c;
    }
    void main(){
      vec2 uv = vec2((vW.x-uExt.x)/uExt.z, 1.0-(vW.z-uExt.y)/uExt.z);
      float mask = texture2D(uMask, clamp(uv, 0.001, 0.999)).r;
      if (uv.x < 0.0) mask = 1.0;               // open sea to the west
      if (mask < 0.01) discard;
      vec3 V = cameraPosition - vW; float dist = length(V); V /= dist;
      vec2 g = waveGrad(vW.xz);
      float flat0 = clamp(dist/2500.0, 0.0, 1.0);
      vec3 N = normalize(vec3(-g.x*mix(0.32,0.14,flat0), 1.0, -g.y*mix(0.32,0.14,flat0)));
      vec3 R = reflect(-V, N);
      float fres = 0.06 + 0.94*pow(1.0-max(dot(N,V),0.0), 5.0);
      vec3 col = mix(uDeep, skyCol(R), fres);
      float sp = pow(max(dot(R,uSun),0.0), 1400.0);
      float sp2 = pow(max(dot(R,uSun),0.0), 120.0);
      col += uSunCol*(sp*45.0 + sp2*2.2);
      float a = mask*clamp(0.42 + fres*1.4 + sp*4.0, 0.0, 1.0);
      float f = 1.0 - exp(-pow(dist*uFogD, 2.0));
      col = mix(col, uFog, f);
      gl_FragColor = vec4(col, a);
    }`,
});
{
  const geo = new THREE.PlaneGeometry(40000, 40000); geo.rotateX(-Math.PI / 2);
  const water = new THREE.Mesh(geo, waterMat);
  water.position.y = 0.3; water.renderOrder = 2;
  scene.add(water);
}

// --- buildings ---------------------------------------------------------------
function wallTextures(color, floors, lights) {
  const mk = () => { const c = document.createElement('canvas'); c.width = 256; c.height = 128 * floors; return c; };
  const c = mk(), e = mk();
  const g = c.getContext('2d'), ge = e.getContext('2d');
  g.fillStyle = color; g.fillRect(0, 0, c.width, c.height);
  ge.fillStyle = '#000'; ge.fillRect(0, 0, e.width, e.height);
  for (let f = 0; f < floors; f++) {
    const y0 = f * 128;
    g.fillStyle = 'rgba(0,0,0,0.08)'; g.fillRect(0, y0 + 122, 256, 6);
    for (let i = 0; i < 3; i++) {
      const x = 22 + i * 80;
      g.fillStyle = '#34424e'; g.fillRect(x, y0 + 34, 50, 56);
      g.fillStyle = 'rgba(190,215,235,0.45)'; g.fillRect(x + 3, y0 + 37, 21, 50);
      g.fillStyle = '#f7f7f4'; g.fillRect(x + 23, y0 + 34, 4, 56); g.fillRect(x - 3, y0 + 88, 56, 5);
      if (lights && ((f * 3 + i) * 7 + floors) % 5 !== 0) {
        const grd = ge.createLinearGradient(0, y0 + 34, 0, y0 + 90);
        grd.addColorStop(0, '#ffd59a'); grd.addColorStop(1, '#ff9f45');
        ge.fillStyle = grd; ge.fillRect(x, y0 + 34, 50, 56);
        ge.fillStyle = '#000'; ge.fillRect(x + 23, y0 + 34, 4, 56);
      }
    }
  }
  const t = new THREE.CanvasTexture(c), te = new THREE.CanvasTexture(e);
  t.colorSpace = te.colorSpace = THREE.SRGBColorSpace;
  t.wrapS = te.wrapS = THREE.RepeatWrapping;
  return [t, te];
}
function gableRoofGeometry(w, d, rise, over) {
  const hw = w / 2 + over, hd = d / 2 + over;
  const v = [
    -hw, 0, -hd, hw, 0, -hd, hw, rise, 0, -hw, 0, -hd, hw, rise, 0, -hw, rise, 0,
    -hw, 0, hd, -hw, rise, 0, hw, rise, 0, -hw, 0, hd, hw, rise, 0, hw, 0, hd,
    -hw, 0, -hd, -hw, rise, 0, -hw, 0, hd,
    hw, 0, -hd, hw, 0, hd, hw, rise, 0,
    -hw, 0, -hd, hw, 0, hd, hw, 0, -hd, -hw, 0, -hd, -hw, 0, hd, hw, 0, hd,
  ];
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(v, 3));
  geo.computeVertexNormals();
  return geo;
}
const labelAnchors = [];
const glowMats = [];
function addBuilding(b) {
  const [x, z] = P(b.px, b.py);
  const floorH = 3.0, h = b.fl * floorH + 0.4;
  const grp = new THREE.Group();
  grp.position.set(x, 0, z);
  grp.rotation.y = THREE.MathUtils.degToRad(b.ang);
  const wallCol = b.wall || '#efeae0';
  const mkMat = (len) => {
    const [t, te] = wallTextures(wallCol, b.fl, !b.noLights);
    const rep = Math.max(1, Math.round(len / 6));
    t.repeat.set(rep, 1); te.repeat.set(rep, 1);
    const m = new THREE.MeshStandardMaterial({ map: t, emissiveMap: te, emissive: new THREE.Color('#ffffff'), emissiveIntensity: 2.2, roughness: 0.85 });
    glowMats.push(m);
    return m;
  };
  const side = mkMat(b.w), end = mkMat(b.d);
  const plain = new THREE.MeshStandardMaterial({ color: wallCol, roughness: 0.9 });
  const body = new THREE.Mesh(new THREE.BoxGeometry(b.w, h, b.d), [end, end, plain, plain, side, side]);
  body.position.y = h / 2; body.castShadow = body.receiveShadow = true; grp.add(body);
  const slab = new THREE.Mesh(new THREE.BoxGeometry(b.w + 1.2, 0.35, b.d + 1.2), new THREE.MeshStandardMaterial({ color: '#b9b4a9', roughness: 1 }));
  slab.position.y = 0.17; slab.receiveShadow = true; grp.add(slab);
  const rise = b.d * (b.pitch ?? 0.36);
  const roof = new THREE.Mesh(gableRoofGeometry(b.w, b.d, rise, 0.6), new THREE.MeshStandardMaterial({ color: b.roof, roughness: 0.55, metalness: 0.1, side: THREE.DoubleSide }));
  roof.position.y = h; roof.castShadow = roof.receiveShadow = true; grp.add(roof);
  if (b.fl >= 2 && !b.pitch) {
    const deck = new THREE.Mesh(new THREE.BoxGeometry(b.w * 0.8, 0.25, 1.6), new THREE.MeshStandardMaterial({ color: '#8b6a4c', roughness: 0.9 }));
    deck.position.set(0, floorH + 0.2, b.d / 2 + 0.8); deck.castShadow = true; grp.add(deck);
    const rail = new THREE.Mesh(new THREE.BoxGeometry(b.w * 0.8, 1.0, 0.08), new THREE.MeshStandardMaterial({ color: '#f5f5f2' }));
    rail.position.set(0, floorH + 0.8, b.d / 2 + 1.55); grp.add(rail);
    // string lights along the deck
    const bulbs = new THREE.InstancedMesh(new THREE.SphereGeometry(0.12, 6, 4), new THREE.MeshBasicMaterial({ color: new THREE.Color('#ffcf7a').multiplyScalar(6) }), 9);
    const dm = new THREE.Object3D();
    for (let i = 0; i < 9; i++) { const u = i / 8 - 0.5; dm.position.set(u * b.w * 0.8, floorH + 2.3 - Math.abs(Math.sin(u * 9)) * 0.25, b.d / 2 + 1.5); dm.updateMatrix(); bulbs.setMatrixAt(i, dm.matrix); }
    grp.add(bulbs);
  }
  scene.add(grp);
  if (b.label) labelAnchors.push({ name: b.label, pos: new THREE.Vector3(x, h + rise, z), hero: !!b.hero, lift: b.lift ?? 14 });
}
BUILDINGS.forEach(addBuilding);

{ // coloured farm roofs detected around the island
  const geo = new THREE.BoxGeometry(1, 1, 1);
  for (const c of data.context) {
    const w = c.w * M, d = c.h * M;
    if (c.kind === 'white' && w * d < 30) continue;
    const hgt = c.kind === 'white' ? 3.2 : 4.5;
    const top = new THREE.Color(`rgb(${c.color.join(',')})`);
    const mats = [0, 1, 2, 3, 4, 5].map((i) => new THREE.MeshStandardMaterial({ color: i === 2 ? top : new THREE.Color('#d9d4c8'), roughness: 0.8 }));
    const m = new THREE.Mesh(geo, mats);
    const [x, z] = P(c.px, c.py);
    m.scale.set(w, hgt, d); m.position.set(x, hgt / 2, z);
    m.rotation.y = THREE.MathUtils.degToRad(-c.ang);
    m.castShadow = m.receiveShadow = true;
    scene.add(m);
  }
}

// --- trees -------------------------------------------------------------------
let seed = 7;
const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
{
  const pts = [];
  for (const [px, py, n] of TREE_CLUSTERS) for (let i = 0; i < n * 2; i++) {
    const a = rnd() * Math.PI * 2, r = Math.sqrt(rnd()) * (5 + n * 1.6);
    pts.push(P(px + Math.cos(a) * r, py + Math.sin(a) * r));
  }
  for (let t = 0; t <= 1; t += 0.018) pts.push(P(1010 + (300 - 1010) * t + (rnd() - 0.5) * 6, 1335 + (1755 - 1335) * t + (rnd() - 0.5) * 6));
  for (let i = 0; i < 260; i++) { const py = 20 + rnd() * 560; pts.push(P(1555 + rnd() * 200 * (0.4 + 0.6 * py / 580), py)); }
  const n = pts.length;
  const crownGeo = new THREE.IcosahedronGeometry(1, 1);
  const trunkGeo = new THREE.CylinderGeometry(0.18, 0.28, 1, 6); trunkGeo.translate(0, 0.5, 0);
  const crowns = new THREE.InstancedMesh(crownGeo, new THREE.MeshStandardMaterial({ color: '#ffffff', flatShading: true, roughness: 0.95 }), n);
  const trunks = new THREE.InstancedMesh(trunkGeo, new THREE.MeshStandardMaterial({ color: '#5a4636' }), n);
  const dummy = new THREE.Object3D(), col = new THREE.Color();
  const greens = ['#2f5a32', '#3b6b38', '#274d2c', '#46743c', '#355f3a'];
  pts.forEach(([x, z], i) => {
    const hgt = 5 + rnd() * 5, r = 2.2 + rnd() * 1.8;
    dummy.position.set(x, 0, z); dummy.rotation.set(0, rnd() * 6.28, 0); dummy.scale.set(1, hgt * 0.55, 1);
    dummy.updateMatrix(); trunks.setMatrixAt(i, dummy.matrix);
    dummy.position.set(x, hgt * 0.55 + r * 0.7, z); dummy.scale.set(r, r * 1.15, r);
    dummy.updateMatrix(); crowns.setMatrixAt(i, dummy.matrix);
    crowns.setColorAt(i, col.set(greens[i % greens.length]).offsetHSL(0, 0, (rnd() - 0.5) * 0.06));
  });
  crowns.castShadow = trunks.castShadow = crowns.receiveShadow = true;
  scene.add(trunks, crowns);
}

// --- cars --------------------------------------------------------------------
const road = ROAD.map(([px, py]) => new THREE.Vector3(P(px, py)[0], 0.8, P(px, py)[1]));
const roadCurve = new THREE.CatmullRomCurve3(road, false, 'centripetal');
const roadLen = roadCurve.getLength();
const cars = [
  { col: '#f2f2f0', s0: 0.30, v: 13, dir: 1, lane: 1.6 },
  { col: '#1f2a36', s0: 0.55, v: 11, dir: -1, lane: -1.6 },
  { col: '#a51e22', s0: 0.12, v: 12, dir: -1, lane: -1.6 },
].map((c) => {
  const g = new THREE.Group();
  const body = new THREE.Mesh(new THREE.BoxGeometry(4.3, 0.9, 1.8), new THREE.MeshStandardMaterial({ color: c.col, roughness: 0.3, metalness: 0.6 }));
  body.position.y = 0.45; body.castShadow = true;
  const cab = new THREE.Mesh(new THREE.BoxGeometry(2.3, 0.7, 1.6), new THREE.MeshStandardMaterial({ color: '#20262c', roughness: 0.2, metalness: 0.5 }));
  cab.position.set(-0.3, 1.2, 0);
  const head = new THREE.MeshBasicMaterial({ color: new THREE.Color('#fff4d6').multiplyScalar(8) });
  const tail = new THREE.MeshBasicMaterial({ color: new THREE.Color('#ff2a1a').multiplyScalar(5) });
  for (const zz of [-0.6, 0.6]) {
    const h1 = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.18, 0.35), head); h1.position.set(2.16, 0.6, zz); g.add(h1);
    const t1 = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.18, 0.35), tail); t1.position.set(-2.16, 0.6, zz); g.add(t1);
  }
  g.add(body, cab); scene.add(g);
  return { ...c, g };
});
function updateCars(t) {
  for (const c of cars) {
    let u = (c.s0 + c.dir * c.v * t / roadLen) % 1; if (u < 0) u += 1;
    const p = roadCurve.getPointAt(u), tan = roadCurve.getTangentAt(u).multiplyScalar(c.dir);
    const side = new THREE.Vector3(-tan.z, 0, tan.x).multiplyScalar(c.lane);
    c.g.position.copy(p).add(side).setY(0.15);
    c.g.rotation.y = Math.atan2(-tan.z, tan.x);
  }
}

// --- gulls -------------------------------------------------------------------
const C = (() => { const [x, z] = P(1110, 1215); return new THREE.Vector3(x, 0, z); })();
const gulls = [];
{
  const wingGeo = new THREE.BufferGeometry();
  wingGeo.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, -0.25, 0, 0, 0.3, 0.95, 0, 0.05], 3));
  wingGeo.computeVertexNormals();
  const mat = new THREE.MeshStandardMaterial({ color: '#fbf7f0', side: THREE.DoubleSide, roughness: 0.6 });
  for (let i = 0; i < 16; i++) {
    const g = new THREE.Group();
    const L = new THREE.Mesh(wingGeo, mat), R = new THREE.Mesh(wingGeo, mat);
    R.scale.x = -1;
    const body = new THREE.Mesh(new THREE.ConeGeometry(0.12, 0.7, 5), mat); body.rotation.x = Math.PI / 2;
    g.add(L, R, body); g.scale.setScalar(1.6);
    scene.add(g);
    gulls.push({ g, L, R, off: new THREE.Vector3((rnd() - 0.5) * 40, (rnd() - 0.5) * 10, (rnd() - 0.5) * 40), ph: rnd() * 6.28, f: 5 + rnd() * 2 });
  }
}
function updateGulls(t) {
  // the flock glides in a wide loop over the island, crossing the camera paths
  const a = 1.2 + t * 0.16;
  const center = C.clone().add(new THREE.Vector3(Math.cos(a) * 120, 38 + Math.sin(t * 0.4) * 6, Math.sin(a) * 90));
  const dir = new THREE.Vector3(-Math.sin(a) * 120, 0, Math.cos(a) * 90).normalize();
  for (const b of gulls) {
    b.g.position.copy(center).add(b.off);
    b.g.lookAt(b.g.position.clone().add(dir));
    const flap = Math.sin(t * b.f + b.ph) * 0.55;
    b.L.rotation.z = flap; b.R.rotation.z = -flap;
  }
}

// --- clouds (the opening shot flies through them) ----------------------------
{
  const c = document.createElement('canvas'); c.width = c.height = 256;
  const g = c.getContext('2d');
  for (let i = 0; i < 40; i++) {
    const x = 128 + (rnd() - 0.5) * 120, y = 128 + (rnd() - 0.5) * 70, r = 30 + rnd() * 50;
    const grd = g.createRadialGradient(x, y, 0, x, y, r);
    grd.addColorStop(0, 'rgba(255,255,255,0.35)'); grd.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = grd; g.fillRect(0, 0, 256, 256);
  }
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace;
  for (let i = 0; i < (params.has('clouds') ? 10 : 0); i++) {
    const m = new THREE.SpriteMaterial({ map: tex, color: new THREE.Color('#ffe6d2'), transparent: true, depthWrite: false, depthTest: true, opacity: 0.7, fog: false });
    const s = new THREE.Sprite(m);
    // spread along the first ~2.5 s of the path, offset to the sides so they whoosh by
    const u = i / 9, side = (i % 2 ? 1 : -1) * (25 + rnd() * 60);
    const px = -1180 + u * 380, pz = 290 - u * 70;
    s.position.set(C.x + px, 300 - u * 70 + (rnd() - 0.5) * 30, C.z + pz + side);
    const sc = 60 + rnd() * 70; s.scale.set(sc * 1.7, sc, 1);
    scene.add(s);
  }
}

// --- post-processing -----------------------------------------------------------
const rt = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: params.has('nomsaa') ? 0 : 4 });
const composer = new EffectComposer(renderer, rt);
composer.setPixelRatio(1); composer.setSize(W, H);
composer.addPass(new RenderPass(scene, camera));
const bloom = new UnrealBloomPass(new THREE.Vector2(W, H), 0.45, 0.6, 1.0);
if (!params.has('nobloom')) composer.addPass(bloom);
const tiltH = new ShaderPass(HorizontalTiltShiftShader);
const tiltV = new ShaderPass(VerticalTiltShiftShader);
composer.addPass(tiltH); composer.addPass(tiltV);
composer.addPass(new OutputPass());
const grade = new ShaderPass({
  uniforms: { tDiffuse: { value: null }, uTime: { value: 0 }, uFade: { value: 1 }, uAspect: { value: W / H } },
  vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }',
  fragmentShader: /* glsl */`
    uniform sampler2D tDiffuse; uniform float uTime, uFade, uAspect; varying vec2 vUv;
    float hash(vec2 p){ return fract(sin(dot(p, vec2(12.9898,78.233)))*43758.5453); }
    void main(){
      vec3 c = texture2D(tDiffuse, vUv).rgb;
      float l = dot(c, vec3(0.299,0.587,0.114));
      // teal shadows / warm highlights
      c += mix(vec3(-0.015,0.012,0.03), vec3(0.035,0.012,-0.03), smoothstep(0.15,0.8,l));
      c = mix(vec3(l), c, 1.12);                       // saturation
      c = c*c*(3.0-2.0*c)*0.35 + c*0.65;               // gentle S-curve
      vec2 q = (vUv-0.5)*vec2(uAspect,1.0)/max(uAspect,1.0);
      c *= 1.0 - 0.55*pow(length(q)*1.15, 2.6);         // vignette
      c += (hash(vUv*vec2(1733.0,977.0)+uTime) - 0.5)*0.025;  // grain
      gl_FragColor = vec4(c*uFade, 1.0);
    }`,
});
composer.addPass(grade);

// --- camera path (keyframe every 2 s, relative to island centre C) -----------
const KEYS = [
  [-1150, 360, 280, 0, 0, 0],
  [-880, 290, 230, 0, 0, 0],
  [-610, 205, 185, 0, 0, 0],
  [-390, 130, 150, 0, 2, 0],
  [-180, 85, 200, 0, 4, 0],
  [-20, 60, 215, 0, 5, 0],
  [115, 46, 165, 0, 6, 0],
  [190, 40, 80, -10, 6, -25],
  [175, 56, -70, -15, 4, -10],
  [230, 100, -80, -25, 2, 0],
  [285, 140, -58, -30, 0, 5],
  [322, 165, -42, -34, 0, 6],
  [342, 177, -33, -36, 0, 6],
  [350, 182, -30, -37, 0, 6],
];
const ps = PORTRAIT ? 1.25 : 1.0;
const camCurve = new THREE.CatmullRomCurve3(KEYS.map((k) => new THREE.Vector3(C.x + k[0] * ps, k[1] * ps, C.z + k[2] * ps)), false, 'centripetal');
const tgtCurve = new THREE.CatmullRomCurve3(KEYS.map((k) => new THREE.Vector3(C.x + k[3], k[4], C.z + k[5])), false, 'centripetal');
const KEY_T = 2 * (KEYS.length - 1);

// --- DOM overlays ------------------------------------------------------------
const labelLayer = document.getElementById('labels');
const labels = labelAnchors.map((a, i) => {
  const el = document.createElement('div');
  el.className = 'pin' + (a.hero ? ' hero' : '');
  el.innerHTML = `<div class="pill"><span class="dot"></span>${a.name}</div><div class="stem"></div>`;
  labelLayer.appendChild(el);
  return { ...a, el, delay: a.hero ? 0 : 0.35 * (i + 1) };
});
const intro = document.getElementById('intro');
const outro = document.getElementById('outro');
const smooth = (a, b, x) => { const t = THREE.MathUtils.clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const v3 = new THREE.Vector3();

function setTime(t) {
  const u = Math.min(1, t / KEY_T);
  camera.position.copy(camCurve.getPoint(u));
  camera.lookAt(tgtCurve.getPoint(u));
  camera.updateMatrixWorld();
  camera.updateProjectionMatrix();
  sky.position.copy(camera.position);

  waterMat.uniforms.uTime.value = t;
  updateCars(t); updateGulls(t);

  // tilt-shift: strongest in the low orbit, focus line follows the island
  v3.copy(C).project(camera);
  const ts = smooth(5, 8.5, t) * (1 - 0.45 * smooth(18, 22, t));
  const focus = THREE.MathUtils.clamp(v3.y * 0.5 + 0.5, 0.25, 0.75);
  tiltH.uniforms.h.value = ts * 2.2 / W; tiltH.uniforms.r.value = focus;
  tiltV.uniforms.v.value = ts * 2.2 / H; tiltV.uniforms.r.value = focus;
  grade.uniforms.uTime.value = t;
  grade.uniforms.uFade.value = smooth(0, 0.8, t) * (1 - smooth(DURATION - 0.6, DURATION, t) * 0.0);
  bloom.strength = 0.45 - 0.15 * smooth(12, 14, t) * (1 - smooth(16, 18, t));

  if (params.has('nopost')) renderer.render(scene, camera); else composer.render();

  // labels (nearest first; later ones are pushed up if they would overlap)
  const placed = [];
  const order = labels.map((l) => ({ l, d: l.pos.distanceTo(camera.position) })).sort((p, q) => p.d - q.d);
  for (const { l } of order) {
    v3.copy(l.pos).project(camera);
    const top = l.pos.clone().add(new THREE.Vector3(0, l.lift * (PORTRAIT ? 1.3 : 1), 0)).project(camera);
    const x = (v3.x * 0.5 + 0.5) * W, y = (-v3.y * 0.5 + 0.5) * H;
    let ty = (-top.y * 0.5 + 0.5) * H;
    const tx = (top.x * 0.5 + 0.5) * W;
    const k = smooth(7 + l.delay, 7.8 + l.delay, t);
    const vis = v3.z < 1 && k > 0.001;
    l.el.style.display = vis ? 'block' : 'none';
    if (!vis) continue;
    const pill = l.el.querySelector('.pill');
    const pw = pill.offsetWidth + 8, ph = pill.offsetHeight + 6;
    for (let it = 0; it < 6; it++) {
      const hit = placed.find((r) => Math.abs(r.x - tx) < (r.w + pw) / 2 && ty > r.y - ph && ty - ph < r.y);
      if (!hit) break;
      ty = hit.y - hit.h - 2;
    }
    placed.push({ x: tx, y: ty, w: pw, h: ph });
    const stem = Math.max(0, y - ty);
    l.el.style.transform = `translate(${tx}px, ${ty}px)`;
    l.el.style.opacity = String(k);
    pill.style.transform = `translate(-50%, -100%) translateY(${(1 - k) * 18}px) scale(${0.7 + 0.3 * k})`;
    l.el.querySelector('.stem').style.height = `${stem * k}px`;
  }
  // titles
  const ki = smooth(0.6, 1.6, t) * (1 - smooth(4.6, 5.6, t));
  intro.style.opacity = String(ki);
  intro.style.letterSpacing = `${(1 - smooth(0.6, 5.6, t)) * 0.08 + 0.0}em`;
  const ko = smooth(19.5, 20.8, t);
  outro.style.opacity = String(ko);
  outro.style.transform = `translateY(${(1 - ko) * 30}px)`;
}

window.DURATION = DURATION;
window.setTime = setTime;
await document.fonts.ready;
setTime(+params.get('t') || 0);
window.READY = true;
if (params.has('play')) {
  const t0 = performance.now();
  const loop = () => { setTime(((performance.now() - t0) / 1000) % DURATION); requestAnimationFrame(loop); };
  loop();
}
