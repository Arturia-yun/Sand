import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const one = selector => document.querySelector(selector);
const all = selector => [...document.querySelectorAll(selector)];
const V = THREE.Vector3;
const { clamp, lerp, smoothstep, degToRad } = THREE.MathUtils;
const status = one('#status');
const canvas = one('#stage');
const levels = all('[data-model]');
const views = all('[data-view]');
const reset = one('#reset');
const theme = one('#theme');
const reduced = matchMedia('(prefers-reduced-motion:reduce)');

theme.onclick = () => {
  const light = document.body.classList.toggle('light');
  theme.setAttribute('aria-pressed', String(light));
  one('meta[name=theme-color]').content = light ? '#e4decf' : '#10191f';
};
function fallback(message) {
  const poster = one('#poster');
  poster.hidden = false;
  document.body.classList.add('static');
  status.hidden = false;
  status.textContent = message + (poster.firstElementChild ? '　当前显示静态预览。' : '');
}

// Luminous panels reflected in the foil and lacquer. This small HDR panorama is
// generated locally so dragging the model never requires a texture download.
function studio() {
  const width = 512, height = 256;
  const texels = new Uint16Array(width * height * 4);
  const panels = [ // azimuth, elevation, half-width, half-height, falloff, RGB radiance
    [-53, 31, 23, 30, 11, 5.9, 5.45, 4.8],
    [-99, 10,  6, 38,  3, 8.1, 8.19, 8.3],
    [ 60, 17, 10, 40,  6, 3.5, 3.9, 4.2],
    [123, 27, 23, 53,  8, 7.2, 7.1, 6.9],
    [171, 18, 14, 35,  5, 2.6, 2.3, 2.1],
    [-13, 67, 63, 12,  6, 4.2, 4.1, 3.9],
    [  4,-38, 67,  8,  6, 1.2, 1.1,  .9],
  ];
  let offset = 0;
  for (let i = 0; i < height; i++) {
    const elevation = (i + .5) * 180 / height - 90;
    const sky = .088 + .38 * smoothstep(elevation, -2, 80) + .22 * smoothstep(-elevation, 8, 65);
    for (let j = 0; j < width; j++) {
      const azimuth = 270 - (j + .5) * 360 / width;
      let r = sky, g = sky, b = sky * 1.06;
      for (const [x,y,w,h,blur,pr,pg,pb] of panels) {
        const dx = Math.abs((azimuth - x + 540) % 360 - 180);
        const d = Math.max(dx - w, Math.abs(elevation - y) - h);
        if (d > blur) continue;
        const t = 1 - smoothstep(d, -blur, blur);
        r += pr * t; g += pg * t; b += pb * t;
      }
      texels[offset++] = THREE.DataUtils.toHalfFloat(r);
      texels[offset++] = THREE.DataUtils.toHalfFloat(g);
      texels[offset++] = THREE.DataUtils.toHalfFloat(b);
      texels[offset++] = 0x3c00;
    }
  }
  const texture = new THREE.DataTexture(texels, width, height, THREE.RGBAFormat, THREE.HalfFloatType);
  texture.mapping = THREE.EquirectangularReflectionMapping;
  texture.minFilter = texture.magFilter = THREE.LinearFilter;
  texture.needsUpdate = true;
  return texture;
}

function illuminate(scene, model) {
  const scale = model.height;
  scene.environment = studio();
  scene.environmentIntensity = .60;
  const key = new THREE.DirectionalLight(0xfff1d9, 1.78);
  key.target.position.copy(model.center);
  key.position.copy(key.target.position).addScaledVector(new V(-.84, 1.18, 1.08), scale);
  key.castShadow = true;
  key.shadow.mapSize.set(2048, 2048);
  Object.assign(key.shadow.camera, { left: -.32 * scale, right: .32 * scale,
    bottom: -.59 * scale, top: .59 * scale, near:.4 * scale, far:3 * scale });
  key.shadow.camera.updateProjectionMatrix();
  key.shadow.normalBias = .00038 * scale;
  key.shadow.bias = -.000055;
  key.shadow.radius = 2.4;
  const rim = new THREE.DirectionalLight(0xd5e7ff, 1.39);
  rim.position.set(1.95, 2.48, -2.12);
  const fill = new THREE.DirectionalLight(0xfff8ee, .62);
  fill.position.set(2, .7, 3);
  scene.add(key, key.target, rim, fill);

  // The contact shadow belongs to this gallery only. No ground is exported.
  const plate = document.createElement('canvas');
  plate.width = plate.height = 512;
  const ctx = plate.getContext('2d');
  const falloff = ctx.createRadialGradient(256, 256, 0, 256, 256, 256);
  for (const [r,a] of [[0,.74], [.47,.66], [.5,.48], [.54,.28], [.65,.115], [.84,.026], [1,0]]) {
    falloff.addColorStop(r, 'rgba(7,9,11,' + a + ')');
  }
  ctx.fillStyle = falloff;
  ctx.fillRect(0, 0, 512, 512);
  const baseBounds = model.parts.Plinth.bounds;
  const size = baseBounds.getSize(new V());
  const contact = new THREE.Mesh(new THREE.PlaneGeometry(size.x * 2, size.z * 2),
    new THREE.MeshBasicMaterial({ map:new THREE.CanvasTexture(plate), transparent:true, depthWrite:false }));
  contact.rotation.x = -Math.PI / 2;
  baseBounds.getCenter(contact.position);
  contact.position.y = baseBounds.min.y - scale * .0003;
  scene.add(contact);
}

async function loadLevel(button) {
  const tag = one('#' + button.dataset.model);
  const b64 = tag.textContent.trim();
  let bytes;
  if (Uint8Array.fromBase64) bytes = Uint8Array.fromBase64(b64);
  else {
    const ascii = atob(b64);
    bytes = new Uint8Array(ascii.length);
    for (let i = 0; i < ascii.length; ++i) bytes[i] = ascii.charCodeAt(i);
  }
  const { scene: root } = await new GLTFLoader().parseAsync(bytes.buffer, '');
  tag.remove();
  root.updateMatrixWorld(true);
  const parts = {}, meshes = [];
  let triangles = 0;
  for (const name of ['Gourd', 'Ribbons', 'Staff', 'Plinth']) {
    const node = root.getObjectByName(name);
    if (!node) throw new Error('Missing part ' + name);
    const part = parts[name] = { meshes:[], bounds:new THREE.Box3().setFromObject(node, true) };
    node.traverse(m => {
      if (!m.isMesh) return;
      m.castShadow = m.receiveShadow = true;
      m.geometry.computeBoundingSphere();
      meshes.push(m);
      part.meshes.push(m);
      triangles += (m.geometry.index || m.geometry.attributes.position).count / 3;
    });
  }
  const bounds = new THREE.Box3();
  for (const part of Object.values(parts)) bounds.union(part.bounds);
  button.title = button.textContent + ' · ' + triangles.toLocaleString('zh-CN') + ' 个三角面 (M)';
  return { root, parts, meshes, button, height:bounds.getSize(new V()).y, center:bounds.getCenter(new V()), frames:new Map() };
}

// Measure actual vertices in camera space to fit slender silhouettes and
// circular bases without the extra padding of a rotated bounding box.
function measure(model, id) {
  if (model.frames.has(id)) return model.frames.get(id);
  const [yaw, alt] = {
    whole:[-9, 10], head:[14, 5], base:[-9, 23], above:[36, 58],
  }[id].map(degToRad);
  const dir = new V().setFromSphericalCoords(1, Math.PI / 2 - alt, yaw);
  const right = new V(Math.cos(yaw), 0, -Math.sin(yaw));
  const up = dir.clone().cross(right);
  let objects = model.meshes;
  if (id === 'head') objects = [...model.parts.Gourd.meshes, ...model.parts.Ribbons.meshes];
  if (id === 'base') objects = model.parts.Plinth.meshes;
  const p = new V();
  const bounds = new THREE.Box3();
  for (const mesh of objects) {
    const attr = mesh.geometry.attributes.position;
    for (let i = 0; i < attr.count; ++i) {
      p.fromBufferAttribute(attr, i).applyMatrix4(mesh.matrixWorld);
      bounds.expandByPoint(p.set(p.dot(right), p.dot(up), p.dot(dir)));
    }
  }
  const c = bounds.getCenter(new V());
  const target = right.multiplyScalar(c.x).addScaledVector(up, c.y).addScaledVector(dir, c.z);
  const frame = { yaw, alt, target, size:bounds.getSize(new V()) };
  model.frames.set(id, frame);
  return frame;
}

function fit(model, id) {
  const { yaw, alt, target, size } = measure(model, id);
  const w = canvas.clientWidth, h = canvas.clientHeight;
  const gap = h < 550 ? 10 : clamp(h * .029, 16, 38);
  const bottom = h - one('nav').getBoundingClientRect().top + gap;
  let top = gap * 1.6;
  const padding = id === 'base' ? (w < h ? .93 : .81) : .91;
  const fitScale = () => Math.min(w * padding / size.x, Math.max(h * .28, h - top - bottom) / size.y);
  for (const label of [one('header'), one('aside')]) {
    const rect = label.getBoundingClientRect();
    const dx = size.x * fitScale() / 2 + gap;
    if (w/2 - dx < rect.right && w/2 + dx > rect.left) top = Math.max(top, rect.bottom + gap);
  }
  const pixels = fitScale();
  let shift = (bottom - top) / 2;
  if (id === 'base' && w < h) {
    // On tall screens keep the cropped streamers clear of the toolbar.
    const up = new V(-Math.sin(yaw) * Math.sin(alt), Math.cos(alt), -Math.cos(yaw) * Math.sin(alt));
    let first = Infinity;
    const p = new V();
    for (const mesh of model.parts.Ribbons.meshes) {
      const attr = mesh.geometry.attributes.position;
      for (let i = 0; i < attr.count; ++i) {
        p.fromBufferAttribute(attr, i).applyMatrix4(mesh.matrixWorld).sub(target);
        first = Math.min(first, p.dot(up));
      }
    }
    const upperLimit = h / 2 - top - size.y * pixels / 2;
    shift = Math.max(shift, Math.min(upperLimit, h / 2 + gap - first * pixels));
  }
  return { yaw, alt, target, zoom:pixels / h, shift };
}

async function start() {
  const options = { alpha:true, antialias:true };
  const context = canvas.getContext('webgl2', options);
  if (!context) return fallback('请启用硬件加速，并使用支持 WebGL 2 的浏览器。');
  const renderer = new THREE.WebGLRenderer({ canvas, context, ...options });
  renderer.toneMapping = THREE.NeutralToneMapping;
  renderer.toneMappingExposure = .97;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFShadowMap;
  renderer.shadowMap.autoUpdate = false;
  const models = await Promise.all(levels.map(loadLevel));
  const scene = new THREE.Scene();
  for (const m of models) scene.add(m.root);
  const scale = models[0].height;
  illuminate(scene, models[0]);
  const camera = new THREE.OrthographicCamera(-1, 1, .5, -.5, .01, scale * 10);
  camera.position.set(0, scale / 2, scale * 3);
  const controls = new OrbitControls(camera, canvas);
  controls.rotateSpeed = .66;
  controls.zoomSpeed = 1.25;
  controls.zoomToCursor = true;
  controls.minZoom = .11 / scale;
  controls.maxZoom = 48 / scale;
  controls.maxPolarAngle = Math.PI * .68;
  let active, view = 'whole', tween, raf, shift = 0;
  function redraw() {
    if (!raf) raf = requestAnimationFrame(draw);
  }
  function markView(id) {
    view = id;
    for (const b of views) b.setAttribute('aria-pressed', String(id === b.dataset.view));
  }
  function setLevel(model) {
    active = model;
    for (const m of models) {
      m.root.visible = m === model;
      m.button.setAttribute('aria-pressed', String(m === model));
    }
    renderer.shadowMap.needsUpdate = true;
    redraw();
  }
  function pose(yaw, alt, target, zoom, offset) {
    const w = canvas.clientWidth, h = canvas.clientHeight;
    camera.position.setFromSphericalCoords(scale * 3, Math.PI / 2 - alt, yaw).add(target);
    camera.zoom = zoom;
    shift = offset;
    camera.setViewOffset(w, h, 0, shift, w, h);
    controls.target.copy(target);
    controls.update();
  }
  function choose(id, animate = true) {
    markView(id);
    const end = fit(active, id);
    if (!animate || reduced.matches) {
      tween = null;
      pose(end.yaw, end.alt, end.target, end.zoom, end.shift);
    } else {
      const yaw = controls.getAzimuthalAngle(), delta = end.yaw - yaw;
      tween = { start:performance.now(), end, yaw, delta:Math.atan2(Math.sin(delta), Math.cos(delta)),
        alt:Math.PI/2 - controls.getPolarAngle(), target:controls.target.clone(), zoom:camera.zoom, shift };
    }
    redraw();
  }
  function draw(now) {
    if (tween) {
      const {start, end, yaw, delta, alt, target, zoom, shift:fromShift} = tween;
      const k = smoothstep(now - start, 0, 450);
      pose(yaw + k * delta, lerp(alt, end.alt, k), target.clone().lerp(end.target, k),
        zoom * Math.pow(end.zoom / zoom, k), lerp(fromShift, end.shift, k));
      if (k === 1) tween = null;
    }
    renderer.render(scene, camera);
    status.hidden = true;
    raf = null;
    if (tween) redraw();
  }
  function resize() {
    const w = canvas.clientWidth, h = canvas.clientHeight;
    if (!w || !h) return;
    renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 2, Math.sqrt(6e6 / (w * h))));
    renderer.setSize(w, h, false);
    camera.left = -w / (2*h);
    camera.right = -camera.left;
    if (view) choose(view, false);
    else {
      camera.setViewOffset(w, h, 0, shift, w, h);
      redraw();
    }
  }
  setLevel(models[0]);
  for (const m of models) m.button.onclick = () => setLevel(m);
  for (const b of views) b.onclick = () => choose(b.dataset.view);
  reset.onclick = () => { setLevel(models[0]); choose('whole'); };
  for (const b of [...views, ...levels, reset]) b.disabled = false;
  controls.addEventListener('change', redraw);
  controls.addEventListener('start', () => { tween = null; markView(null); });
  canvas.addEventListener('dblclick', e => {
    const pointer = new THREE.Vector2(2 * e.clientX / canvas.clientWidth - 1, 1 - 2 * e.clientY / canvas.clientHeight);
    const ray = new THREE.Raycaster();
    ray.setFromCamera(pointer, camera);
    const hit = ray.intersectObjects(active.meshes, false)[0]?.object;
    if (active.parts.Plinth.meshes.includes(hit)) choose('base');
    else if (active.parts.Gourd.meshes.includes(hit) || active.parts.Ribbons.meshes.includes(hit)) choose('head');
    else choose('whole');
  });
  window.addEventListener('keydown', e => {
    if (e.ctrlKey || e.altKey || e.metaKey || e.repeat) return;
    const k = e.key.toLowerCase();
    if (k === 'r') reset.click();
    if (k === 'l') theme.click();
    if (k === 'm') setLevel(models.find(m => m !== active));
    if (/^[1-4]$/.test(k)) views[Number(k)-1].click();
  });
  canvas.addEventListener('webglcontextlost', event => {
    event.preventDefault();
    status.textContent = '正在恢复三维视图…';
    status.hidden = false;
  });
  canvas.addEventListener('webglcontextrestored', () => {
    renderer.shadowMap.needsUpdate = true;
    redraw();
  });
  const observer = new ResizeObserver(resize);
  for (const element of [canvas, one('header'), one('aside'), one('nav')]) observer.observe(element);
  resize();
}
start().catch(error => {
  console.error(error);
  fallback('未能载入三维模型。请确认文件完整并重新打开。');
});
