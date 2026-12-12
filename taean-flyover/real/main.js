import * as THREE from 'three';

// Photoreal shots built only from real imagery.
//   ?shot=A  satellite zoom-in onto the island (Esri imagery, AI-upscaled island crop)
//   ?shot=B  drone shot: the real aerial photo turned into a 3D depth mesh (Depth Anything V2)
//            and flown through with a small camera move -> parallax like real drone footage
const params = new URLSearchParams(location.search);
const W = +params.get('w') || innerWidth, H = +params.get('h') || innerHeight;
const SHOT = params.get('shot') || 'B';
const PORTRAIT = H > W;
document.body.classList.toggle('portrait', PORTRAIT);
document.body.classList.add('shot' + SHOT);
const DURATION = SHOT === 'A' ? 8 : 13;

const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(W, H);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.setClearColor('#cfd6da');
document.body.prepend(renderer.domElement);
const scene = new THREE.Scene();
const loader = new THREE.TextureLoader();
const tex = (u) => new Promise((r) => loader.load(u, (t) => { t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 16; r(t); }));
const smooth = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const easeIO = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
const pins = [];
let camera, update;

function addPin(name, pos, hero, delay) {
  const el = document.createElement('div');
  el.className = 'pin' + (hero ? ' hero' : '');
  el.innerHTML = `<div class="pill"><span class="dot"></span>${name}</div><div class="stem"></div>`;
  document.getElementById('labels').appendChild(el);
  pins.push({ el, pos, delay });
}
function placePins(t, t0, liftPx) {
  const v = new THREE.Vector3();
  for (const p of pins) {
    v.copy(p.pos).project(camera);
    const k = smooth(t0 + p.delay, t0 + p.delay + 0.7, t);
    p.el.style.display = k > 0 && v.z < 1 ? 'block' : 'none';
    const x = (v.x * 0.5 + 0.5) * W, y = (-v.y * 0.5 + 0.5) * H;
    p.el.style.transform = `translate(${x}px, ${y - liftPx}px)`;
    p.el.style.opacity = String(k);
    p.el.querySelector('.pill').style.transform = `translate(-50%, -100%) translateY(${(1 - k) * 14}px) scale(${0.75 + 0.25 * k})`;
    p.el.querySelector('.stem').style.height = `${liftPx * k}px`;
  }
}

if (SHOT === 'A') {
  // ---------------------------------------------------------------- satellite
  const data = await (await fetch('/build/scene_data.json')).json();
  const M = data.m_per_px18, ORIGIN = [1110, 1215];
  const P = (px, py) => [(px - ORIGIN[0]) * M, (py - ORIGIN[1]) * M];
  const fade = (() => {
    const c = document.createElement('canvas'); c.width = c.height = 256;
    const g = c.getContext('2d'), img = g.createImageData(256, 256);
    for (let y = 0; y < 256; y++) for (let x = 0; x < 256; x++) {
      const e = Math.min(1, Math.min(x, y, 255 - x, 255 - y) / 256 / 0.12), i = (y * 256 + x) * 4;
      img.data[i] = img.data[i + 1] = img.data[i + 2] = e * e * (3 - 2 * e) * 255; img.data[i + 3] = 255;
    }
    g.putImageData(img, 0, 0); return new THREE.CanvasTexture(c);
  })();
  const plane = (t, x0, y0, sizePx, y, alpha) => {
    const g = new THREE.PlaneGeometry(sizePx * M, sizePx * M); g.rotateX(-Math.PI / 2);
    const m = new THREE.MeshBasicMaterial({ map: t, transparent: !!alpha, alphaMap: alpha || null, depthWrite: !alpha });
    const mesh = new THREE.Mesh(g, m);
    const [cx, cz] = P(x0 + sizePx / 2, y0 + sizePx / 2);
    mesh.position.set(cx, y, cz); scene.add(mesh); return mesh;
  };
  const [t17, t18, tsr] = await Promise.all([tex('/build/ground_z17.jpg'), tex('/build/ground_z18.jpg'), tex('/build/sat_island_sr.jpg')]);
  const o17 = [data.origin17_in18[0] - data.origin18[0], data.origin17_in18[1] - data.origin18[1]];
  plane(t17, o17[0], o17[1], data.size17_in18, 0);
  plane(t18, 0, 0, data.size18, 0.05, fade).renderOrder = 1;
  plane(tsr, 790, 880, 640, 0.1, fade).renderOrder = 2;
  camera = new THREE.PerspectiveCamera(PORTRAIT ? 52 : 36, W / H, 5, 20000);
  const poi = [['하늬바람펜션', 1130, 1196, true], ['바다향기펜션', 997, 1283, false], ['노을빛진산펜션', 1146, 1338, false]];
  poi.forEach(([n, px, py, hero], i) => { const [x, z] = P(px, py); addPin(n, new THREE.Vector3(x, 0, z), hero, hero ? 0 : 0.3 * i); });
  update = (t) => {
    const u = easeIO(Math.min(1, t / DURATION));
    const h = THREE.MathUtils.lerp(1900, PORTRAIT ? 470 : 380, u);
    const yaw = THREE.MathUtils.degToRad(THREE.MathUtils.lerp(-28, 0, u));
    const tilt = THREE.MathUtils.degToRad(THREE.MathUtils.lerp(0.5, 22, smooth(0.35, 1, u)));
    // camera hangs above the island, tilting to look a little forward (north) as it descends
    const back = Math.tan(tilt) * h;
    camera.position.set(Math.sin(yaw) * back, h, Math.cos(yaw) * back);
    camera.up.set(-Math.sin(yaw), 0, -Math.cos(yaw));
    camera.lookAt(0, 0, 0);
    camera.updateMatrixWorld();
    renderer.render(scene, camera);
    placePins(t, 4.3, PORTRAIT ? 70 : 46);
    document.getElementById('haze').style.opacity = String(0.55 * (1 - smooth(0, 2.2, t)));
  };
} else {
  // ---------------------------------------------------------------- drone photo
  const [photo, buf] = await Promise.all([tex('/build/real_sr.png'), fetch('/build/real_depth_grid.bin').then((r) => r.arrayBuffer())]);
  photo.wrapS = photo.wrapT = THREE.ClampToEdgeWrapping;
  const GW = 866, GH = 504, depth = new Float32Array(buf);
  const VFOV = 50, ASPECT = 3464 / 2016;
  const tv = Math.tan(THREE.MathUtils.degToRad(VFOV / 2)), th = tv * ASPECT;
  const ZN = 1, ZF = 45;                          // nearest ground / far sea+mountains (relative units)
  const zOf = (d) => 1 / (d * (1 / ZN - 1 / ZF) + 1 / ZF);
  const sampleD = (u, v) => {
    const x = Math.min(GW - 1, Math.max(0, Math.round(u * (GW - 1)))), y = Math.min(GH - 1, Math.max(0, Math.round(v * (GH - 1))));
    return depth[y * GW + x];
  };
  const unproject = (u, v, z) => new THREE.Vector3((2 * u - 1) * th * z, (1 - 2 * v) * tv * z, -z);
  // grid incl. a 10% skirt beyond the photo edges (edge pixels stretched) so small moves never show a border
  const SK = 0.1, NX = Math.round(GW * (1 + 2 * SK) / 1.5), NY = Math.round(GH * (1 + 2 * SK) / 1.5);
  const pos = new Float32Array((NX + 1) * (NY + 1) * 3), uv = new Float32Array((NX + 1) * (NY + 1) * 2);
  for (let j = 0; j <= NY; j++) for (let i = 0; i <= NX; i++) {
    const u = -SK + (1 + 2 * SK) * i / NX, v = -SK + (1 + 2 * SK) * j / NY;
    const cu = Math.min(1, Math.max(0, u)), cv = Math.min(1, Math.max(0, v));
    const p = unproject(u, v, zOf(sampleD(cu, cv)));
    const k = j * (NX + 1) + i;
    pos.set([p.x, p.y, p.z], k * 3); uv.set([cu, 1 - cv], k * 2);
  }
  const idx = [];
  for (let j = 0; j < NY; j++) for (let i = 0; i < NX; i++) {
    const a = j * (NX + 1) + i, b = a + 1, c = a + NX + 1, d = c + 1;
    idx.push(a, c, b, b, c, d);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  geo.setIndex(idx);
  scene.add(new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ map: photo })));

  camera = new THREE.PerspectiveCamera(VFOV * (PORTRAIT ? 0.86 : 0.78), W / H, 0.01, 500);
  // aim points (photo pixel coords -> 3D)
  const at = (u, v) => unproject(u, v, zOf(sampleD(u, v)));
  const startAim = PORTRAIT ? at(0.54, 0.56) : at(0.5, 0.42);
  const endAim = PORTRAIT ? at(0.5, 0.66) : at(0.5, 0.6);
  addPin('하늬바람펜션', at(0.47, 0.79), true, 0);
  update = (t) => {
    const u = easeIO(Math.min(1, t / DURATION));
    // slow push-in with a sideways drift: the near trees/houses slide against the sea -> real parallax
    const x = THREE.MathUtils.lerp(-0.07, 0.07, u), y = THREE.MathUtils.lerp(0.0, -0.06, u), z = THREE.MathUtils.lerp(0.04, -0.26, u);
    // tiny drone micro-movement
    const sx = Math.sin(t * 1.7) * 0.0012 + Math.sin(t * 3.1 + 1) * 0.0006, sy = Math.sin(t * 1.3 + 2) * 0.001;
    camera.position.set(x + sx, y + sy, z);
    camera.lookAt(new THREE.Vector3().lerpVectors(startAim, endAim, u));
    camera.updateMatrixWorld();
    renderer.render(scene, camera);
    placePins(t, 6.5, PORTRAIT ? 80 : 54);
    const ko = smooth(8.4, 9.6, t);
    const outro = document.getElementById('outro');
    outro.style.opacity = String(ko); outro.style.transform = `translateY(${(1 - ko) * 24}px)`;
  };
}

const intro = document.getElementById('intro');
window.DURATION = DURATION;
window.setTime = (t) => {
  update(t);
  if (SHOT === 'A') { const k = smooth(0.4, 1.3, t) * (1 - smooth(3.4, 4.2, t)); intro.style.opacity = String(k); }
};
await document.fonts.ready;
window.setTime(+params.get('t') || 0);
window.READY = true;
if (params.has('play')) { const t0 = performance.now(); const L = () => { window.setTime(((performance.now() - t0) / 1000) % DURATION); requestAnimationFrame(L); }; L(); }
