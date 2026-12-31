import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const el = q => document.querySelector(q);
const status = el('#status');
const plinth = el('#plinth');
const variants = [...document.querySelectorAll('[data-model]')];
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
  renderer.toneMappingExposure = 1.02;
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
  scene.environmentIntensity = .46;
  pmrem.dispose();
  env.dispose();
  const key = new THREE.DirectionalLight(0xfff2df, 2.06);
  key.position.set(3.5, 5.2, 4.7);
  key.target.position.set(0, 1.2, 0);
  key.castShadow = true;
  key.shadow.mapSize.set(2048, 2048);
  Object.assign(key.shadow.camera, { left: -1.65, right: 1.65, top: 1.6, bottom: -1.6, near: 2, far: 13 });
  key.shadow.camera.updateProjectionMatrix();
  key.shadow.normalBias = .0014;
  key.shadow.bias = -.000065;
  key.shadow.radius = 3;
  const edge = new THREE.DirectionalLight(0xe4efff, 1.7);
  edge.position.set(-2, 2, -4);
  const fill = new THREE.DirectionalLight(0xeaf1fa, .81);
  fill.position.set(-3, .9, 4);
  scene.add(key, key.target, edge, fill);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(16,16),
    new THREE.ShadowMaterial({ color:0x353533, opacity:.058 }));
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
  async function load(button) {
    const id = button.dataset.model;
    const encoded = el('#' + id);
    const bytes = Uint8Array.fromBase64 ? Uint8Array.fromBase64(encoded.textContent)
      : Uint8Array.from(atob(encoded.textContent), ch => ch.charCodeAt(0));
    encoded.remove();
    const { scene:root } = await loader.parseAsync(bytes.buffer, '');
    scene.add(root);
    root.updateMatrixWorld(true);
    const base = root.getObjectByName('Plinth');
    const ground = new THREE.Box3();
    let triangles = 0;
    root.traverse(o => {
      if (!o.isMesh) return;
      o.castShadow = o.receiveShadow = true;
      triangles += (o.geometry.index || o.geometry.attributes.position).count / 3;
      if (!base?.getObjectById(o.id)) ground.expandByObject(o, true);
      else if (o.material.name === 'Ink') {
        o.material.envMapIntensity = .12;
        o.material.roughness = .84;
      }
    });
    button.title = button.textContent + '版 · ' + triangles.toLocaleString('zh-CN') + ' 个三角面 (M)';
    return { id, root, button, base, sole:ground.min.y };
  }
  const models = await Promise.all(variants.map(load));

  const knownView = id => presets.some(b => b.dataset.view === id);
  const initial = location.hash.slice(1);
  let view = knownView(initial) ? initial : 'hero', tween = null, raf = null;
  const update = () => { if (!raf) raf = requestAnimationFrame(draw); };
  let current, showBase = true;
  function setBase(visible) {
    showBase = visible;
    const { base, sole } = current;
    if (base) base.visible = visible;
    plinth.disabled = !base;
    plinth.setAttribute('aria-pressed', String(Boolean(base?.visible)));
    contact.visible = Boolean(base?.visible);
    floor.position.y = (base?.visible ? 0 : sole) - .001;
    renderer.shadowMap.needsUpdate = true;
    update();
  }
  // Both exports share the exact same origin. Preserve the camera when comparing.
  function switchModel(selected) {
    current = selected;
    for (const m of models) {
      m.root.visible = m === current;
      m.button.setAttribute('aria-pressed', String(m.root.visible));
    }
    setBase(showBase);
  }
  for (const m of models) {
    m.button.disabled = false;
    m.button.onclick = () => switchModel(m);
  }
  plinth.onclick = () => setBase(!showBase);
  switchModel(models[0]);

  // Fit the silhouette in screen space so the long upper limb stays in frame.
  function fit(id) {
    const w = canvas.clientWidth, h = canvas.clientHeight;
    const narrow = w / h < .96;
    const angles = { hero:[13,6], draw:[narrow ? 32 : 22,4], back:[156,11], table:[16,49], face:[narrow ? 42 : 53,0], shin:[narrow ? 37 : 10,9], trousers:[8,7], neck:[139,4] };
    const [yaw, altitude] = angles[id].map(THREE.MathUtils.degToRad);
    const direction = new V().setFromSphericalCoords(1, Math.PI/2-altitude, yaw);
    const right = new V(Math.cos(yaw),0,-Math.sin(yaw));
    const up = direction.clone().cross(right);
    const target = new V(0,1.08,0);
    let spanX = narrow ? .49 : .77, spanY = .46;
    if (id === 'face') target.set(.018,1.489,.079);
    else if (id === 'trousers') {
      target.set(.005,.563,.006); spanX=.928; spanY=.64;
    } else if (id === 'neck') {
      target.set(-.006,1.456,.066); spanX=.396; spanY=.358;
    } else if (id === 'shin') {
      // Portrait orientation isolates the left shin to retain useful scale.
      if (narrow) target.set(.291,.292,.021);
      else target.set(.008,.308,.004);
      spanX = narrow ? .36 : .91;
      spanY = .565;
    }
    else {
      const p = new V();
      let l = Infinity, r = -Infinity, t = -Infinity, b = Infinity;
      current.root.traverseVisible(o => {
        if (!o.isMesh) return;
        const attr = o.geometry.attributes.position;
        for (let i=0; i<attr.count; ++i) {
          p.fromBufferAttribute(attr, i).applyMatrix4(o.matrixWorld);
          if (id === 'draw' && (p.y < .98 || p.y > 1.79)) continue;
          p.sub(target);
          const x = p.dot(right), y = p.dot(up);
          l = Math.min(l,x); r = Math.max(r,x); t = Math.max(t,y); b = Math.min(b,y);
        }
      });
      spanX = r-l; spanY = t-b;
      target.addScaledVector(right,(r+l)/2).addScaledVector(up,(t+b)/2);
    }
    const bottom = h - el('footer').getBoundingClientRect().top + (h<500 ? 8 : 18);
    const top = (narrow || w<730 || ['draw','shin','trousers','neck'].includes(id)) ? el('header').getBoundingClientRect().bottom + 12 : h*.055;
    const zoom = Math.min(.91*w/spanX, Math.max(.42*h,h-top-bottom)/spanY)/h;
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
    if (id) document.body.classList.toggle('closeup', ['face','draw','shin','trousers','neck'].includes(id));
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
  reset.onclick = () => { setBase(true); choose('hero'); };
  window.addEventListener('keydown', event => {
    if (event.altKey || event.metaKey || event.ctrlKey || event.repeat) return;
    const key = event.key.toLowerCase();
    if (key === 'r') reset.click();
    if (key === 'b') plinth.click();
    if (key === 'm') switchModel(current === models[0] ? models[1] : models[0]);
    if (/^[1-8]$/.test(event.key)) presets[Number(event.key)-1].click();
  });
  window.addEventListener('hashchange', () => {
    const id = location.hash.slice(1);
    if (knownView(id)) choose(id);
  });
  window.addEventListener('resize', resize);
  canvas.addEventListener('webglcontextrestored', () => { renderer.shadowMap.needsUpdate = true; update(); });
  resize();
}
start().catch(error => {
  console.error(error);
  status.textContent = '无法载入兵模。请确认文件完整，并在支持 WebGL 2 的浏览器中重新打开。';
});
