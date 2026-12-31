import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const get = selector => document.querySelector(selector);
const all = selector => [...document.querySelectorAll(selector)];
const V = THREE.Vector3;
const canvas = get('#stage');
const status = get('#status');
const mount = get('#mount');
const views = all('[data-view]');
const reset = get('#reset');
const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
const angles = { hero: [8, 1.1], crown: [-12, -7.7], inside: [11, -56], top: [0, 89.65], base: [0, 27] };
const focusDistance = 11.6;

function studio(renderer, scene) {
  renderer.toneMapping = THREE.NeutralToneMapping;
  renderer.toneMappingExposure = .77;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFShadowMap;
  renderer.shadowMap.autoUpdate = false;
  const room = new RoomEnvironment();
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(room, .036).texture;
  scene.environmentRotation.y = .82;
  scene.environmentIntensity = .74;
  pmrem.dispose();
  room.dispose();

  const key = new THREE.DirectionalLight(0xfff4df, 1.96);
  key.position.set(-3.2, 6.3, 4.6);
  key.target.position.set(0, 1.9, 0);
  key.castShadow = true;
  key.shadow.mapSize.set(2048, 2048);
  Object.assign(key.shadow.camera, { left: -1.65, right: 1.65, top: 2.95, bottom: -2.25, near: .4, far: 12 });
  key.shadow.camera.updateProjectionMatrix();
  key.shadow.normalBias = .0014;
  key.shadow.bias = -.00009;
  key.shadow.radius = 3;
  const edge = new THREE.DirectionalLight(0xe6efff, 2.2);
  edge.position.set(2, 3.5, -4);
  const fill = new THREE.DirectionalLight(0xfff4e6, .67);
  fill.position.set(4, -2.5, 3.5);
  scene.add(key, key.target, edge, fill);

  // At ground level only the plinth's contact and a diffuse shadow are visible.
  const disk = document.createElement('canvas');
  disk.width = disk.height = 512;
  const ctx = disk.getContext('2d');
  const gradient = ctx.createRadialGradient(256, 256, 0, 256, 256, 256);
  for (const [r, a] of [[0, .66], [.48, .58], [.51, .35], [.55, .19], [.63, .095], [.82, .023], [1, 0]]) {
    gradient.addColorStop(r, 'rgba(38,31,20,' + a + ')');
  }
  ctx.fillStyle = gradient;
  ctx.fillRect(0, 0, 512, 512);
  const contact = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({
    map: new THREE.CanvasTexture(disk), transparent: true, depthWrite: false,
  }));
  contact.rotation.x = -Math.PI / 2;
  scene.add(contact);
  return contact;
}

async function model(button) {
  const element = get('#' + button.dataset.model);
  const data = element.textContent.trim();
  let bytes;
  if (Uint8Array.fromBase64) bytes = Uint8Array.fromBase64(data);
  else {
    const raw = atob(data);
    bytes = new Uint8Array(raw.length);
    for (let i = 0; i < raw.length; i++) bytes[i] = raw.charCodeAt(i);
  }
  const { scene: root } = await new GLTFLoader().parseAsync(bytes.buffer, '');
  element.remove();
  root.updateMatrixWorld(true);
  const plinth = root.getObjectByName('Plinth');
  const standard = root.getObjectByName('Standard');
  if (!plinth || !standard) throw new Error('Expected Plinth and Standard');
  let triangles = 0;
  root.traverse(o => {
    if (o.isMesh) {
      o.castShadow = o.receiveShadow = true;
      triangles += (o.geometry.index || o.geometry.attributes.position).count / 3;
    }
  });
  button.title = button.textContent + ' · ' + triangles.toLocaleString('zh-CN') + ' 个三角面 (M)';
  const box = new THREE.Box3().setFromObject(plinth, true);
  return { root, button, plinth, standard, box, framing: new Map() };
}

// Measure the projected silhouette rather than a rectangular bounding box. Keeping
// the pivot on the pole avoids swinging the whole object sideways when rotating.
function silhouette(active, view) {
  const tag = view + '/' + active.plinth.visible;
  if (active.framing.has(tag)) return active.framing.get(tag);
  const [yaw, alt] = angles[view].map(THREE.MathUtils.degToRad);
  const direction = new V().setFromSphericalCoords(1, Math.PI / 2 - alt, yaw);
  const right = new V(Math.cos(yaw), 0, -Math.sin(yaw));
  const up = direction.clone().cross(right);
  const p = new V();
  let extent = 0, min = Infinity, max = -Infinity;
  const visible = [];
  const group = view === 'base' ? active.plinth : view === 'hero' ? active.root : active.standard;
  group.traverseVisible(o => {
    if (!o.isMesh) return;
    const position = o.geometry.attributes.position;
    for (let i = 0; i < position.count; ++i) {
      p.fromBufferAttribute(position, i).applyMatrix4(o.matrixWorld);
      if (group === active.standard && p.y < (view === 'crown' ? 3.151 : 3.38)) continue;
      const y = p.dot(up);
      visible.push(Math.abs(p.dot(right)), y, p.dot(direction));
      min = Math.min(min, y);
      max = Math.max(max, y);
    }
  });
  // Perspective reveals the under-frame at the top and the inlay at the foot.
  // Refine the focus with projected vertex positions rather than the box corners.
  const target = new V(0, (min + max) / (2 * up.y), 0);
  for (let pass = 0; pass < 3; ++pass) {
    extent = 0; min = Infinity; max = -Infinity;
    for (let i = 0; i < visible.length; i += 3) {
      const k = focusDistance / (focusDistance - visible[i + 2] + target.y * direction.y);
      const y = (visible[i + 1] - target.y * up.y) * k;
      extent = Math.max(extent, visible[i] * k);
      min = Math.min(min, y);
      max = Math.max(max, y);
    }
    if (view === 'base') max += .075;
    target.y += (min + max) / (2 * up.y);
  }
  const result = { width: extent * 2, height: max - min, target, alt, yaw, distance: focusDistance };
  active.framing.set(tag, result);
  return result;
}

async function start() {
  if (!canvas.getContext('webgl2', { antialias: true, alpha: true })) {
    status.textContent = '浏览器未能启用 WebGL 2。请开启硬件加速并重新打开。';
    return;
  }
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
  const scene = new THREE.Scene();
  const contact = studio(renderer, scene);
  const fov = THREE.MathUtils.radToDeg(2 * Math.atan(.5 / focusDistance));
  const camera = new THREE.PerspectiveCamera(fov, 1, .025, 96);
  camera.position.set(0, 1.5, 9);
  const controls = new OrbitControls(camera, canvas);
  controls.minDistance = .42;
  controls.maxDistance = 48;
  controls.rotateSpeed = .69;
  controls.zoomSpeed = 1.15;
  controls.zoomToCursor = true;

  const models = await Promise.all(all('[data-model]').map(model));
  for (const item of models) scene.add(item.root);
  let active, view = 'hero', mounted = true, tween, raf;
  const redraw = () => { if (!raf) raf = requestAnimationFrame(draw); };

  function display(next, visible) {
    active = next;
    mounted = visible;
    for (const item of models) {
      item.root.visible = item === active;
      item.plinth.visible = mounted;
      item.button.setAttribute('aria-pressed', String(item === active));
    }
    mount.setAttribute('aria-pressed', String(mounted));
    const radius = active.box.getSize(new V());
    const center = active.box.getCenter(new V());
    contact.position.set(center.x, active.box.min.y - .001, center.z);
    contact.scale.set(1.97 * radius.x, 1.97 * radius.z, 1);
    contact.visible = mounted;
    renderer.shadowMap.needsUpdate = true;
    redraw();
  }

  // Reserve the controls' actual screen footprints, including phone safe areas.
  // Shift the projection window, not the target, to leave the orbit axis centered.
  function fit(id) {
    const shape = silhouette(active, id);
    const w = canvas.clientWidth, h = canvas.clientHeight;
    const gap = h < 480 ? 9 : 18;
    const bottom = h - get('footer').getBoundingClientRect().top + gap;
    let top = Math.max(gap, .045 * h);
    const pixels = () => Math.min(.91 * w / shape.width, Math.max(.23 * h, h - top - bottom) / shape.height);
    for (const element of [get('header'), get('aside')]) {
      const r = element.getBoundingClientRect();
      const half = pixels() * shape.width / 2;
      if (w / 2 + half > r.left - gap && w / 2 - half < r.right + gap) top = Math.max(top, r.bottom + gap);
    }
    return { ...shape, zoom: pixels() / h, offset: (bottom - top) / 2 };
  }

  function pose({ yaw, alt, target, zoom, offset, distance }) {
    const w = canvas.clientWidth, h = canvas.clientHeight;
    camera.position.setFromSphericalCoords(distance, Math.PI / 2 - alt, yaw).add(target);
    camera.zoom = zoom;
    camera.setViewOffset(w, h, 0, offset, w, h);
    controls.target.copy(target);
    controls.update();
  }
  function select(id) {
    view = id;
    for (const b of views) b.setAttribute('aria-pressed', String(id === b.dataset.view));
  }
  function choose(id, animate = true) {
    if (id === 'base' && !mounted) display(active, true);
    select(id);
    const end = fit(id);
    if (!animate || reducedMotion.matches) {
      tween = null;
      pose(end);
    } else {
      const yaw = controls.getAzimuthalAngle();
      const delta = end.yaw - yaw;
      tween = { start: performance.now(), end, yaw, delta: Math.atan2(Math.sin(delta), Math.cos(delta)),
        alt: Math.PI / 2 - controls.getPolarAngle(), target: controls.target.clone(),
        distance: controls.getDistance(), zoom: camera.zoom, offset: camera.view.offsetY };
    }
    redraw();
  }
  function draw(time) {
    if (tween) {
      const { start, end, yaw, delta, alt, target, zoom, offset } = tween;
      const progress = THREE.MathUtils.clamp((time - start) / 420, 0, 1);
      const k = THREE.MathUtils.smoothstep(progress, 0, 1);
      pose({ yaw: yaw + k * delta, alt: THREE.MathUtils.lerp(alt, end.alt, k),
        target: target.clone().lerp(end.target, k), zoom: zoom * Math.pow(end.zoom / zoom, k),
        distance: THREE.MathUtils.lerp(tween.distance, end.distance, k),
        offset: THREE.MathUtils.lerp(offset, end.offset, k) });
      if (progress === 1) tween = null;
    }
    renderer.render(scene, camera);
    raf = null;
    status.hidden = true;
    if (tween) redraw();
  }
  function resize() {
    const w = canvas.clientWidth, h = canvas.clientHeight;
    if (!w || !h) return;
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    if (view) choose(view, false);
    else {
      camera.setViewOffset(w, h, 0, camera.view.offsetY, w, h);
      redraw();
    }
  }

  display(models[0], true);
  for (const item of models) item.button.onclick = () => display(item, mounted);
  for (const button of views) button.onclick = () => choose(button.dataset.view);
  mount.onclick = () => {
    display(active, !mounted);
    if (!mounted && view === 'base') choose('hero');
    else if (view === 'hero') choose('hero', false);
  };
  reset.onclick = () => {
    display(models[0], true);
    choose('hero');
  };
  for (const b of all('button')) b.disabled = false;
  controls.addEventListener('start', () => { tween = null; select(null); });
  controls.addEventListener('change', redraw);
  window.addEventListener('keydown', event => {
    if (event.altKey || event.metaKey || event.ctrlKey || event.repeat) return;
    const key = event.key.toLowerCase();
    if (key === 'r') reset.click();
    if (key === 'b') mount.click();
    if (key === 'm') models.find(m => m !== active).button.click();
    if (/^[1-5]$/.test(key)) views[Number(key) - 1].click();
  });
  canvas.addEventListener('webglcontextrestored', () => { renderer.shadowMap.needsUpdate = true; redraw(); });
  const observer = new ResizeObserver(resize);
  observer.observe(canvas);
  resize();
}

start().catch(error => {
  console.error(error);
  status.hidden = false;
  status.textContent = '马印载入失败。请确认文件完整，并在支持 WebGL 2 的浏览器中重新打开。';
});
