import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const one = q => document.querySelector(q);
const all = q => [...document.querySelectorAll(q)];
const V = THREE.Vector3;
const status = one('#status');
const notes = {
  hero: '上杉家本阵军旗　·　单人步行持旗为情景复原',
  flag: '白麻地墨书「毘」　·　旗幅高 230 厘米，宽 112 厘米',
  figures: '右脚落地，左脚蹬起，双手一高一低扶竿。',
  armour: '黑漆锻造肌理与缝线包边　·　悬挂袖甲、筱笼手与锁甲',
  rear: '四层护颈　·　八间草摺　·　腰间佩刀',
  table: '沙盘俯视　·　拖动可调整方向',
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
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.04;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFShadowMap;
  renderer.shadowMap.autoUpdate = false;
  const scene = new THREE.Scene();
  const camera = new THREE.OrthographicCamera(-1, 1, 1, -1, .01, 64);
  camera.position.set(0, 1.5, 9);
  const controls = new OrbitControls(camera, canvas);
  controls.minZoom = .05;
  controls.maxZoom = 24;
  controls.maxPolarAngle = Math.PI * .64;
  controls.rotateSpeed = .68;
  controls.zoomSpeed = 1.15;
  controls.zoomToCursor = true;

  const room = new RoomEnvironment();
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(room, .04).texture;
  scene.environmentIntensity = .83;
  pmrem.dispose();
  room.dispose();
  const key = new THREE.DirectionalLight(0xfff0dc, 2.25);
  key.position.set(-3.2, 6, 4.5);
  key.target.position.set(0, 1.4, 0);
  key.castShadow = true;
  key.shadow.mapSize.set(2048, 2048);
  Object.assign(key.shadow.camera, { left: -3.1, right: 3.1, top: 3.12, bottom: -3.12, near: .35, far: 13 });
  key.shadow.camera.updateProjectionMatrix();
  key.shadow.normalBias = .0017;
  key.shadow.bias = -.000095;
  key.shadow.radius = 3;
  const edge = new THREE.DirectionalLight(0xe1ecff, 1.7);
  edge.position.set(1, 3, -4);
  const fill = new THREE.DirectionalLight(0xe7effc, .94);
  fill.position.set(4, 2.8, 4);
  scene.add(key, key.target, edge, fill);

  // Feather the projected shadow so that the long mast shadow stays near the plinth.
  const shadow = new THREE.ShadowMaterial({ color: 0x333237, opacity: .17 });
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(16, 16), shadow);
  shadow.onBeforeCompile = shader => {
    shader.vertexShader = 'varying vec2 deckPos;\n' + shader.vertexShader.replace(
      '#include <begin_vertex>', '#include <begin_vertex>\ndeckPos = position.xy;');
    shader.fragmentShader = 'varying vec2 deckPos;\n' + shader.fragmentShader.replace(
      '#include <tonemapping_fragment>',
      'gl_FragColor.a *= 1.0 - smoothstep(0.45, 1.68, length(deckPos));\n#include <tonemapping_fragment>');
  };
  floor.rotation.x = -Math.PI / 2;
  floor.receiveShadow = true;
  scene.add(floor);
  const disk = document.createElement('canvas');
  disk.width = disk.height = 512;
  const ctx = disk.getContext('2d');
  const shade = ctx.createRadialGradient(256, 256, 0, 256, 256, 256);
  for (const [r, a] of [[0, .56], [.57, .47], [.65, .26], [.73, .11], [.85, .035], [1, 0]]) {
    shade.addColorStop(r, 'rgba(29,24,16,' + a + ')');
  }
  ctx.fillStyle = shade;
  ctx.fillRect(0, 0, 512, 512);
  const contact = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({
    map: new THREE.CanvasTexture(disk), transparent: true, depthWrite: false,
  }));
  contact.rotation.x = -Math.PI / 2;
  scene.add(contact);

  const loader = new GLTFLoader();
  const levelButtons = all('[data-model]');
  const viewButtons = all('[data-view]');
  const toggle = one('#toggle-flag');
  const mount = one('#mount');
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
    const base = named(root, 'Plinth');
    const rig = named(root, 'Banner');
    const marchers = named(root, 'Bearer');
    const flags = [];
    const meshes = [];
    const figures = [];
    const inclusive = [base, marchers];
    let triangles = 0;
    root.traverse(o => {
      if (!o.isMesh) return;
      o.castShadow = o.receiveShadow = true;
      if (rig === o || rig.getObjectById(o.id)) flags.push(o);
      meshes.push(o);
      for (let n = o; n; n = n.parent) if (inclusive.includes(n)) {
        figures.push(o);
        break;
      }
      triangles += (o.geometry.index || o.geometry.attributes.position).count / 3;
    });
    if (!flags.length || !flags.every(o => rig === o || rig.getObjectById(o.id)) || !figures.length) {
      throw new Error('Missing flag fabric or marchers');
    }
    button.title = button.textContent + ' · ' + triangles.toLocaleString('zh-CN') + ' 个三角面';
    const bounds = new THREE.Box3().setFromObject(base, true);
    return { root, base, meshes, flags, figures, button, bounds, framing: new Map() };
  }
  const models = await Promise.all(levelButtons.map(loadLevel));
  let active, view = 'hero', showFlag = true, showMount = true, tween, raf;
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
    const origin = active.bounds.getCenter(new V());
    const size = active.bounds.getSize(new V());
    floor.position.set(origin.x, showMount ? active.bounds.min.y - .002 : .074, origin.z);
    contact.position.set(origin.x, showMount ? active.bounds.min.y - .0018 : .0742, origin.z);
    contact.scale.set(1.58 * size.x, 1.58 * size.z, 1);
    refreshShadows();
  }
  function setMount(visible) {
    showMount = visible;
    for (const model of models) model.base.visible = visible;
    mount.setAttribute('aria-pressed', String(visible));
    contact.visible = visible;
    setLevel(active);
  }
  function setFlag(visible) {
    showFlag = visible;
    for (const model of models) for (const mesh of model.flags) mesh.visible = visible;
    toggle.setAttribute('aria-pressed', String(visible));
    refreshShadows();
  }

  function project(id, yaw, alt) {
    const key = id + '/' + showFlag + '/' + showMount;
    if (active.framing.has(key)) return active.framing.get(key);
    const direction = new V().setFromSphericalCoords(1, Math.PI / 2 - alt, yaw);
    const right = new V(Math.cos(yaw), 0, -Math.sin(yaw));
    const up = direction.clone().cross(right);
    let minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity;
    const group = id === 'flag' ? active.flags : id === 'figures' ? active.figures : active.meshes;
    const p = new V();
    for (const mesh of group) {
      if (!mesh.visible && id !== 'flag') continue;
      if (!showMount && (mesh === active.base || active.base.getObjectById(mesh.id))) continue;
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
        .addScaledVector(direction, active.bounds.getCenter(new V()).dot(direction)),
    };
    active.framing.set(key, result);
    return result;
  }
  function fit(id) {
    const angles = { hero: [24, 8], flag: [38, 4], figures: [22, 7], armour: [27, 5], rear: [147, 9], table: [21, 54] };
    const [yaw, alt] = angles[id].map(THREE.MathUtils.degToRad);
    let geometry = project(id === 'rear' ? 'figures' : id, yaw, alt);
    if (id === 'armour') geometry = { ...geometry, width: 1.11, height: .92, target: new V(-.056, 1.305, .15) };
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
    const target = geometry.target.clone().addScaledVector(geometry.up, (top - bottom) / (2 * h * zoom));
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
    for (const button of viewButtons) button.setAttribute('aria-pressed', String(id === button.dataset.view));
    if (note) note.textContent = id ? notes[id] : '';
  }
  function choose(id, animate = true) {
    if (id === 'flag' && !showFlag) setFlag(true);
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
    setFlag(!showFlag);
    if (view === 'flag' && !showFlag) choose('hero');
  };
  mount.onclick = () => setMount(!showMount);
  reset.onclick = () => {
    setMount(true);
    setFlag(true);
    setLevel(models[0]);
    choose('hero');
  };
  for (const button of [...viewButtons, ...levelButtons, mount, toggle, reset]) button.disabled = false;
  controls.addEventListener('start', () => { tween = null; select(null); });
  controls.addEventListener('change', redraw);
  window.addEventListener('keydown', event => {
    if (event.altKey || event.metaKey || event.ctrlKey || event.repeat) return;
    const k = event.key.toLowerCase();
    if (k === 'r') reset.click();
    if (k === 'm') setLevel(models.find(m => m !== active));
    if (k === 'f') toggle.click();
    if (k === 'b') mount.click();
    if (/^[1-6]$/.test(k)) viewButtons[Number(k) - 1].click();
  });
  const observer = new ResizeObserver(resize);
  observer.observe(canvas);
  canvas.addEventListener('webglcontextrestored', refreshShadows);
  resize();
}
start().catch(error => {
  console.error(error);
  status.hidden = false;
  status.textContent = '三维棋子载入失败。请确认文件完整，并在支持 WebGL 2 的浏览器中重新打开。';
});
