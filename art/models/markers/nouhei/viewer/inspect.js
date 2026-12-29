import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const el = q => document.querySelector(q);
const status = el('#status');
const parts = [...document.querySelectorAll('[data-part]')];
const levels = [...document.querySelectorAll('[data-model]')];
const presets = [...document.querySelectorAll('[data-view]')];
const V = THREE.Vector3;

async function start() {
  const canvas = el('#stage');
  if (!canvas.getContext('webgl2', { antialias: true, alpha: true })) {
    status.textContent = '浏览器未能启用 WebGL 2。请在支持硬件加速的浏览器中打开查看器。';
    return;
  }
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.08;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFShadowMap;
  renderer.shadowMap.autoUpdate = false;
  renderer.shadowMap.needsUpdate = true;
  const scene = new THREE.Scene();
  const camera = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.01, 50);
  camera.position.set(0, 1, 8);
  const controls = new OrbitControls(camera, canvas);
  controls.zoomToCursor = true;
  controls.minZoom = 0.07;
  controls.maxZoom = 12;
  controls.maxPolarAngle = Math.PI * 0.67;
  controls.rotateSpeed = 0.66;
  controls.zoomSpeed = 1.25;

  // Softbox reflections give the lacquer and brushed trim different silhouettes.
  const env = new RoomEnvironment();
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(env, 0.045).texture;
  scene.environmentIntensity = .56;
  pmrem.dispose();
  env.dispose();
  const key = new THREE.DirectionalLight(0xfff2df, 2.15);
  key.position.set(-3.2, 6, 4.5);
  key.target.position.set(0, 1, 0);
  key.castShadow = true;
  key.shadow.mapSize.set(2048, 2048);
  Object.assign(key.shadow.camera, { left: -2.65, right: 2.65, top: 2.3, bottom: -2.3, near: 2, far: 13 });
  key.shadow.camera.updateProjectionMatrix();
  key.shadow.normalBias = .0014;
  key.shadow.bias = -.000065;
  key.shadow.radius = 3;
  const edge = new THREE.DirectionalLight(0xe4efff, 1.7);
  edge.position.set(1, 2, -4);
  const fill = new THREE.DirectionalLight(0xeaf1fa, .8);
  fill.position.set(4, .3, 4);
  scene.add(key, key.target, edge, fill);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(30,30),
    new THREE.ShadowMaterial({ color:0x353533, opacity:.042 }));
  floor.rotation.x = -Math.PI / 2;
  floor.receiveShadow = true;
  scene.add(floor);

  const disk = document.createElement('canvas');
  disk.width = disk.height = 512;
  const ctx = disk.getContext('2d');
  const gradient = ctx.createRadialGradient(256,256,0,256,256,256);
  for (const [r, a] of [[0,.68],[.57,.56],[.65,.26],[.71,.1],[.8,.045],[1,0]]) {
    gradient.addColorStop(r, 'rgba(22,18,11,' + a + ')');
  }
  ctx.fillStyle = gradient;
  ctx.fillRect(0,0,512,512);
  const contact = new THREE.Mesh(new THREE.PlaneGeometry(1.59,1.59),
    new THREE.MeshBasicMaterial({map:new THREE.CanvasTexture(disk), transparent:true, depthWrite:false}));
  contact.rotation.x = -Math.PI / 2;
  contact.position.y = -.0002;
  scene.add(contact);

  const loader = new GLTFLoader();
  const anisotropy = Math.min(8,renderer.capabilities.getMaxAnisotropy());
  async function loadLevel(button) {
    const id = button.dataset.model;
    const encoded = el('#' + id);
    const bytes = Uint8Array.fromBase64 ? Uint8Array.fromBase64(encoded.textContent)
      : Uint8Array.from(atob(encoded.textContent), ch => ch.charCodeAt(0));
    encoded.remove();
    const { scene:root } = await loader.parseAsync(bytes.buffer, '');
    scene.add(root);
    root.updateMatrixWorld(true);
    let triangles = 0;
    root.traverse(o => {
      if (!o.isMesh) return;
      o.castShadow = o.receiveShadow = true;
      for (const tex of [o.material.map,o.material.normalMap,o.material.roughnessMap]) {
        if (tex) tex.anisotropy = anisotropy;
      }
      triangles += (o.geometry.index || o.geometry.attributes.position).count / 3;
    });
    button.title = button.textContent + ' · ' + triangles.toLocaleString('zh-CN') + ' 个三角面 (M)';
    const base = root.getObjectByName('Plinth');
    base.traverse(o => {
      if (o.isMesh && o.material.name === 'Ink') {
        o.material.envMapIntensity = .12;
        o.material.roughness = .72;
        o.material.color.setRGB(.6,.60,.62);
      }
    });
    const feet = new THREE.Box3().setFromObject(root.getObjectByName('Nouhei'), true).min.y;
    return { root, feet, button };
  }
  const models = await Promise.all(levels.map(loadLevel));

  let active, view = 'hero', tween = null, raf = null;
  const update = () => { if (!raf) raf = requestAnimationFrame(draw); };
  function refreshShadows() {
    contact.visible = active.root.getObjectByName('Plinth').visible;
    floor.position.y = (contact.visible ? 0 : active.feet) - .001;
    renderer.shadowMap.needsUpdate = true;
    update();
  }
  // Both versions share the same coordinates. Keep the user's exact pose,
  // zoom and part visibility when switching between their silhouettes.
  function setLevel(level) {
    active = level;
    for (const model of models) {
      model.root.visible = model === active;
      model.button.setAttribute('aria-pressed', String(model === active));
    }
    refreshShadows();
  }
  function setPart(button, visible) {
    for (const model of models) model.root.getObjectByName(button.dataset.part).visible = visible;
    button.setAttribute('aria-pressed', String(visible));
  }
  for (const model of models) {
    model.button.disabled = false;
    model.button.onclick = () => setLevel(model);
  }
  setLevel(models[0]);
  for (const button of parts) {
    button.disabled = false;
    button.onclick = () => {
      setPart(button, button.getAttribute('aria-pressed') !== 'true');
      refreshShadows();
      if (view && !['face','armor','folds','drape'].includes(view)) choose(view);
    };
  }

  // Fit the actual projected vertices. An axis-aligned box wastes most of the
  // screen for a long, diagonal spear viewed end-on, especially on a phone.
  function fit(id) {
    const w = canvas.clientWidth, h = canvas.clientHeight;
    const narrow = w / h < .88;
    const angles = { hero:[narrow ? 10 : -8,8], side:[-90,5], back:[158,9], table:[-14,42],
      face:[12,3], armor:[-33,11], folds:[-18,7], drape:[127,-12] };
    const [yaw, altitude] = angles[id].map(THREE.MathUtils.degToRad);
    const direction = new V().setFromSphericalCoords(1, Math.PI/2-altitude, yaw);
    const right = new V(Math.cos(yaw),0,-Math.sin(yaw));
    const up = direction.clone().cross(right);
    const target = new V(0,1.08,0);
    let spanX = .30, spanY = .38;
    if (id === 'face') target.set(.016,1.49,.152);
    else if (id === 'armor') {
      target.set(-.092,1.119,.125);
      spanX = .605; spanY = .49;
    } else if (id === 'folds') {
      target.set(-.008,.551,.12);
      spanX = .75; spanY = .48;
    } else if (id === 'drape') {
      target.set(.018,.695,.070);
      spanX = .66; spanY = .525;
    }
    else {
      const p = new V();
      let l = Infinity, r = -Infinity, t = -Infinity, b = Infinity;
      active.root.traverseVisible(o => {
        if (!o.isMesh) return;
        const attr = o.geometry.attributes.position;
        for (let i=0; i<attr.count; ++i) {
          p.fromBufferAttribute(attr, i).applyMatrix4(o.matrixWorld).sub(target);
          const x = p.dot(right), y = p.dot(up);
          l = Math.min(l,x); r = Math.max(r,x); t = Math.max(t,y); b = Math.min(b,y);
        }
      });
      spanX = r-l; spanY = t-b;
      target.addScaledVector(right,(r+l)/2).addScaledVector(up,(t+b)/2);
    }
    const gap = h <= 500 ? 8 : 15;
    const bottom = h - el('footer').getBoundingClientRect().top + gap;
    // Keep the tip clear of the controls even when a phone rotates to landscape.
    let top = h*.055;
    const pixelsPerUnit = () => Math.min(.91*w/spanX, Math.max(.35*h,h-top-bottom)/spanY);
    const left = (w - pixelsPerUnit()*spanX)/2;
    const header = el('header').getBoundingClientRect(), tools = el('aside').getBoundingClientRect();
    if (left < header.right + gap) top = Math.max(top, header.bottom + gap);
    if (w - left > tools.left - gap) top = Math.max(top, tools.bottom + gap);
    const zoom = pixelsPerUnit()/h;
    target.addScaledVector(up,(top-bottom)/(2*h*zoom));
    return { yaw, altitude, target, zoom };
  }
  function pose(yaw, altitude, target, zoom) {
    camera.position.setFromSphericalCoords(8,Math.PI/2-altitude,yaw).add(target);
    camera.zoom = zoom;
    camera.updateProjectionMatrix();
    controls.target.copy(target);
    controls.update();
  }
  function select(id) {
    view = id;
    for (const button of presets) button.setAttribute('aria-pressed', String(button.dataset.view === id));
  }
  function choose(id, animate = true) {
    select(id);
    const end = fit(id);
    if (!animate || matchMedia('(prefers-reduced-motion: reduce)').matches) {
      tween = null;
      pose(end.yaw, end.altitude, end.target, end.zoom);
    } else {
      const yaw = controls.getAzimuthalAngle();
      const delta = end.yaw - yaw;
      tween = {start:performance.now(), end, yaw, delta:Math.atan2(Math.sin(delta),Math.cos(delta)),
        altitude:Math.PI/2-controls.getPolarAngle(), target:controls.target.clone(), zoom:camera.zoom};
    }
    update();
  }
  function draw(time) {
    if (tween) {
      const {start, end, yaw, delta, altitude, target, zoom} = tween;
      const progress = THREE.MathUtils.clamp((time-start)/400,0,1);
      const k = THREE.MathUtils.smoothstep(progress,0,1);
      pose(yaw + k*delta, THREE.MathUtils.lerp(altitude,end.altitude,k),
        target.clone().lerp(end.target,k), zoom * Math.pow(end.zoom/zoom,k));
      if (progress === 1) tween = null;
    }
    renderer.render(scene,camera);
    raf = null;
    if (tween) update();
    status.hidden = true;
  }
  function resize() {
    const w = canvas.clientWidth, h = canvas.clientHeight;
    if (!w || !h) return;
    renderer.setPixelRatio(Math.min(Math.max(1.35, window.devicePixelRatio || 1),2));
    renderer.setSize(w,h,false);
    camera.left = -w/(2*h); camera.right = -camera.left;
    camera.top = .5; camera.bottom = -.5;
    camera.updateProjectionMatrix();
    if (view) choose(view,false);
    else update();
  }
  controls.addEventListener('start', () => { tween = null; select(null); });
  controls.addEventListener('change', update);
  for (const button of presets) {
    button.disabled = false;
    button.onclick = () => choose(button.dataset.view);
  }
  const reset = el('#reset');
  reset.disabled = false;
  reset.onclick = () => {
    for (const button of parts) setPart(button,true);
    setLevel(models[0]);
    choose('hero');
  };
  window.addEventListener('keydown', event => {
    if (event.altKey || event.metaKey || event.ctrlKey) return;
    if (event.key.toLowerCase() === 'r') reset.click();
    if (event.key.toLowerCase() === 'm' && !event.repeat) setLevel(models.find(m => m !== active));
    if (/^[1-8]$/.test(event.key)) presets[Number(event.key)-1]?.click();
  });
  window.addEventListener('resize', resize);
  canvas.addEventListener('webglcontextrestored', () => { renderer.shadowMap.needsUpdate = true; update(); });
  resize();
}
start().catch(error => {
  console.error(error);
  status.textContent = '无法载入兵模。请确认文件完整，并在支持 WebGL 2 的浏览器中重新打开。';
});
