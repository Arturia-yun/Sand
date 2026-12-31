import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const one = q => document.querySelector(q);
const all = q => [...document.querySelectorAll(q)];
const V = THREE.Vector3;
const status = one('#status');
const deck = .076;
const notes = {
  hero: '含底座高约 4.79 米　·　金扇长约 2.2 米',
  fan: '四幅绢拼接成扇面，以三道黑皮带固定。',
  pivot: '十根黑漆竹骨在扇轴处叠合，以黑皮束紧。',
  gold: '贴金绢面　·　转动模型观察折痕与搭接缝',
  rear: '背面的绢套包住中间八根扇骨。',
  table: '沙盘俯视　·　拖动旋转',
  base: '德川三叶葵纹　·　黑漆金边棋座',
};

function named(root, name) {
  let found;
  root.traverse(o => { if (!found && (o.userData.name === name || o.name === name)) found = o; });
  if (!found) throw new Error('Missing model node ' + name);
  return found;
}

async function start() {
  const canvas = one('#stage');
  if (!canvas.getContext('webgl2', { antialias: true, alpha: true })) {
    status.textContent = '此浏览器未能启用 WebGL 2。请启用硬件加速后重新打开。';
    return;
  }
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
  renderer.toneMapping = THREE.NeutralToneMapping;
  renderer.toneMappingExposure = .95;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFShadowMap;
  renderer.shadowMap.autoUpdate = false;
  const scene = new THREE.Scene();
  const camera = new THREE.OrthographicCamera(-1, 1, 1, -1, .01, 64);
  camera.position.set(0, 1.5, 9);
  const controls = new OrbitControls(camera, canvas);
  controls.minZoom = .05;
  controls.maxZoom = 12;
  controls.maxPolarAngle = Math.PI * .64;
  controls.rotateSpeed = .68;
  controls.zoomSpeed = 1.15;
  controls.zoomToCursor = true;

  const room = new RoomEnvironment();
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(room, .04).texture;
  scene.environmentIntensity = .59;
  scene.environmentRotation.y = .72;
  pmrem.dispose();
  room.dispose();
  const key = new THREE.DirectionalLight(0xfff4e4, 2.01);
  key.position.set(-1.68, 5.55, 4.23);
  key.target.position.set(1.02, 2.64, 0);
  key.castShadow = true;
  key.shadow.mapSize.set(2048, 2048);
  Object.assign(key.shadow.camera, { left: -3.1, right: 3.1, top: 3.12, bottom: -3.12, near: .35, far: 13 });
  key.shadow.camera.updateProjectionMatrix();
  key.shadow.normalBias = .003;
  key.shadow.bias = -.000095;
  key.shadow.radius = 3;
  const edge = new THREE.DirectionalLight(0xe1ecff, 1.7);
  edge.position.set(1, 3, -4);
  const fill = new THREE.DirectionalLight(0xe7effc, .56);
  fill.position.set(4, 2.8, 4);
  scene.add(key, key.target, edge, fill);

  // A contact shadow is confined to the viewer and never part of the model.
  const disk = document.createElement('canvas');
  disk.width = disk.height = 256;
  const ctx = disk.getContext('2d');
  const gradient = ctx.createRadialGradient(128, 128, 0, 128, 128, 128);
  for (const [r, alpha] of [[0,.65],[.57,.62],[.637,.48],[.67,.22],[.73,.085],[.85,.025],[1,0]]) {
    gradient.addColorStop(r,'rgba(30,24,16,'+alpha+')');
  }
  ctx.fillStyle = gradient;
  ctx.fillRect(0, 0, 256, 256);
  const contact = new THREE.Mesh(new THREE.PlaneGeometry(2.14,2.14), new THREE.MeshBasicMaterial({
    map: new THREE.CanvasTexture(disk), transparent: true, depthWrite: false,
  }));
  contact.rotation.x = -Math.PI/2;
  contact.position.set(.015,-.0005,-.012);
  scene.add(contact);

  const loader = new GLTFLoader();
  const levelButtons = all('[data-model]');
  const viewButtons = all('[data-view]');
  const toggle = one('#toggle-silk');
  const baseToggle = one('#toggle-base');
  const reset = one('#reset');
  const note = one('#view-note');

  async function loadLevel(button) {
    const encoded = one('#' + button.dataset.model);
    const data = encoded.textContent.trim();
    let bytes;
    if (Uint8Array.fromBase64) bytes = Uint8Array.fromBase64(data);
    else {
      const raw = atob(data);
      bytes = new Uint8Array(raw.length);
      for (let i = 0; i < raw.length; ++i) bytes[i] = raw.charCodeAt(i);
    }
    const { scene: root } = await loader.parseAsync(bytes.buffer, '');
    encoded.remove();
    root.updateMatrixWorld(true);
    root.visible = false;
    scene.add(root);
    const silk = named(root,'Silk');
    const plinth = named(root,'Plinth');
    const meshes = [], body = [], head = [], base = [];
    let triangles = 0;
    for (const part of ['Standard','Frame','Silk','Mounts','Plinth']) {
      named(root,part).traverse(mesh => {
        if (!mesh.isMesh) return;
        mesh.castShadow = mesh.receiveShadow = true;
        meshes.push(mesh);
        if (part === 'Plinth') base.push(mesh);
        else {
          body.push(mesh);
          if (part !== 'Standard') head.push(mesh);
        }
        triangles += (mesh.geometry.index || mesh.geometry.attributes.position).count/3;
      });
    }
    button.title = button.textContent + ' · ' + triangles.toLocaleString('zh-CN') + ' 个三角面';
    const bounds = new THREE.Box3().setFromObject(root, true);
    return { root, silk, plinth, meshes, body, head, base, button, bounds, framing: new Map() };
  }
  const models = await Promise.all(levelButtons.map(loadLevel));
  let active, view = 'hero', showSilk = true, showBase = true, tween, raf;
  const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
  const redraw = () => { if (!raf) raf = requestAnimationFrame(draw); };
  function refreshShadows() {
    renderer.shadowMap.needsUpdate = true;
    redraw();
  }
  function setLevel(model) {
    active = model;
    for (const m of models) {
      m.root.visible = m === active;
      m.button.setAttribute('aria-pressed', String(m === active));
    }
    refreshShadows();
  }
  function updateNote() {
    if (!view) note.textContent = '';
    else if (view === 'base') note.textContent = notes.base;
    else if (!showSilk) note.textContent = '揭去绢面　·　查看扇骨和固定结构';
    else if (view === 'hero' && !showBase) note.textContent = '杆高约 4.72 米　·　金扇长约 2.2 米';
    else note.textContent = notes[view];
  }
  function setBase(visible) {
    if (showBase === visible) return;
    showBase = visible;
    baseToggle.setAttribute('aria-pressed', String(visible));
    for (const m of models) {
      m.plinth.visible = visible;
      m.root.position.y = visible ? 0 : -deck;
      m.root.updateMatrixWorld(true);
    }
    contact.scale.setScalar(visible ? 1 : .044);
    contact.position.set(visible ? .015 : .003, -.0005, visible ? -.012 : -.002);
    contact.material.opacity = visible ? 1 : .66;
    if (!view) {
      // Keep a manually chosen detail under the cursor while moving the staff.
      camera.position.y += visible ? deck : -deck;
      controls.target.y += visible ? deck : -deck;
      controls.update();
    }
    updateNote();
    refreshShadows();
  }
  function setSilk(visible) {
    showSilk = visible;
    for (const model of models) model.silk.visible = visible;
    toggle.setAttribute('aria-pressed', String(visible));
    updateNote();
    refreshShadows();
  }

  function project(id, yaw, alt) {
    const key = id + (showBase ? '-mounted' : '-free');
    if (active.framing.has(key)) return active.framing.get(key);
    const direction = new V().setFromSphericalCoords(1, Math.PI / 2 - alt, yaw);
    const right = new V(Math.cos(yaw), 0, -Math.sin(yaw));
    const up = direction.clone().cross(right);
    let minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity;
    const group = id === 'base' ? active.base : id === 'fan' || id === 'rear' ? active.head :
      showBase ? active.meshes : active.body;
    const p = new V();
    for (const mesh of group) {
      const attr = mesh.geometry.attributes.position;
      for (let i = 0; i < attr.count; ++i) {
        p.fromBufferAttribute(attr, i).applyMatrix4(mesh.matrixWorld);
        const x = p.dot(right), y = p.dot(up);
        minX = Math.min(minX, x); maxX = Math.max(maxX, x);
        minY = Math.min(minY, y); maxY = Math.max(maxY, y);
      }
    }
    const result = {
      width: maxX - minX, height: maxY - minY, up,
      target: right.clone().multiplyScalar((minX + maxX) / 2).addScaledVector(up, (minY + maxY) / 2)
        .addScaledVector(direction, id === 'base' ? deck * direction.y : active.bounds.getCenter(new V()).dot(direction)),
    };
    active.framing.set(key, result);
    return result;
  }
  function fit(id) {
    const angles = { hero:[12,12], fan:[8,3], pivot:[-42,11], gold:[17,15], rear:[157,6], table:[36,54], base:[13,31] };
    const [yaw, alt] = angles[id].map(THREE.MathUtils.degToRad);
    let geometry = project(id, yaw, alt);
    const lift = showBase ? deck : 0;
    if (id === 'pivot') geometry = { ...geometry, width:.53, height:.42, target:new V(.166,2.505 + lift,.011) };
    if (id === 'gold') geometry = { ...geometry, width:1.34, height:.94, target:new V(1.228,3.709 + lift,.021) };
    if (id === 'base') geometry = { ...geometry, width:1.55, height:.975, target:new V(0,.104,0) };
    const w = canvas.clientWidth, h = canvas.clientHeight;
    const gap = h < 500 ? 6 : 16;
    const bottom = Math.max(14, h - one('footer').getBoundingClientRect().top + gap);
    let top = h * .028 + gap;
    for (const q of ['header', 'aside']) {
      const r = one(q).getBoundingClientRect();
      const ppu = Math.min(.9 * w / geometry.width, Math.max(.25 * h, h - top - bottom) / geometry.height);
      const extent = ppu * geometry.width / 2;
      if (w / 2 + extent > r.left - gap && w / 2 - extent < r.right + gap) top = Math.max(top, r.bottom + gap);
    }
    const zoom = Math.min(.90 * w / geometry.width, Math.max(.25 * h, h - top - bottom) / geometry.height) / h;
    // Keep the fan edge clear of the top corners in the narrow portrait close-up.
    const shift = id === 'base' ? Math.min((top - bottom)/2, 1.76 * h * zoom - h/2) : (top - bottom)/2;
    const target = geometry.target.clone().addScaledVector(geometry.up, shift / (h * zoom));
    return { yaw, alt, target, zoom };
  }
  function pose(yaw, alt, target, zoom) {
    camera.position.setFromSphericalCoords(9, Math.PI / 2 - alt, yaw).add(target);
    camera.zoom = zoom;
    camera.updateProjectionMatrix();
    controls.target.copy(target);
    controls.update();
  }
  function select(id) {
    view = id;
    document.body.classList.toggle('detail', id === 'gold');
    document.body.classList.toggle('base-view', id === 'base');
    for (const button of viewButtons) button.setAttribute('aria-pressed', String(id === button.dataset.view));
    updateNote();
  }
  function choose(id, animate = true) {
    if (id === 'gold' && !showSilk) setSilk(true);
    if (id === 'base' && !showBase) setBase(true);
    select(id);
    const end = fit(id);
    if (!animate || reducedMotion.matches) {
      tween = null;
      pose(end.yaw, end.alt, end.target, end.zoom);
    } else {
      const yaw = controls.getAzimuthalAngle();
      const delta = end.yaw - yaw;
      tween = { start: performance.now(), end, yaw, delta: Math.atan2(Math.sin(delta), Math.cos(delta)),
        alt: Math.PI / 2 - controls.getPolarAngle(), target: controls.target.clone(), zoom: camera.zoom };
    }
    redraw();
  }
  function draw(time) {
    if (tween) {
      const { start, end, yaw, delta, alt, target, zoom } = tween;
      const progress = THREE.MathUtils.clamp((time - start) / 420, 0, 1);
      const k = THREE.MathUtils.smoothstep(progress, 0, 1);
      pose(yaw + k * delta, THREE.MathUtils.lerp(alt, end.alt, k),
        target.clone().lerp(end.target, k), zoom * Math.pow(end.zoom / zoom, k));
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
    camera.left = -w / (2 * h); camera.right = -camera.left;
    camera.top = .5; camera.bottom = -.5;
    camera.updateProjectionMatrix();
    if (view) choose(view, false);
    else redraw();
  }
  setLevel(models[0]);
  for (const model of models) model.button.onclick = () => setLevel(model);
  for (const button of viewButtons) button.onclick = () => choose(button.dataset.view);
  toggle.onclick = () => {
    setSilk(!showSilk);
    if (!showSilk && view === 'gold') choose('fan');
  };
  baseToggle.onclick = () => {
    setBase(!showBase);
    if (view) choose(view === 'base' && !showBase ? 'hero' : view, false);
  };
  reset.onclick = () => {
    setBase(true);
    setSilk(true);
    setLevel(models[0]);
    choose('hero');
  };
  for (const button of [...viewButtons, ...levelButtons, toggle, baseToggle, reset]) button.disabled = false;
  controls.addEventListener('start', () => { tween = null; select(null); });
  controls.addEventListener('change', redraw);
  window.addEventListener('keydown', event => {
    if (event.altKey || event.metaKey || event.ctrlKey || event.repeat) return;
    const k = event.key.toLowerCase();
    if (k === 'r') reset.click();
    if (k === 'm') setLevel(models.find(m => m !== active));
    if (k === 'f') toggle.click();
    if (k === 'b') baseToggle.click();
    if (/^[1-7]$/.test(k)) viewButtons[Number(k) - 1].click();
  });
  const observer = new ResizeObserver(resize);
  observer.observe(canvas);
  canvas.addEventListener('webglcontextrestored', refreshShadows);
  resize();
}
start().catch(error => {
  console.error(error);
  status.hidden = false;
  status.textContent = '金扇载入失败。请确认文件完整，并在支持 WebGL 2 的浏览器中重新打开。';
});
