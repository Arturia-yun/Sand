import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const el = q => document.querySelector(q);
const status = el('#status');
const parts = [...document.querySelectorAll('[data-part]')];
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
  controls.maxZoom = 17;
  controls.maxPolarAngle = Math.PI * .85;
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

  const encoded = el('#model');
  const bytes = Uint8Array.fromBase64 ? Uint8Array.fromBase64(encoded.textContent)
    : Uint8Array.from(atob(encoded.textContent), ch => ch.charCodeAt(0));
  encoded.remove();
  const loader = new GLTFLoader();
  const { scene:model } = await loader.parseAsync(bytes.buffer, '');
  scene.add(model);
  model.updateMatrixWorld(true);
  model.traverse(o => { if (o.isMesh) o.castShadow = o.receiveShadow = true; });
  const flag = model.getObjectByName('Sashimono');
  const base = model.getObjectByName('Plinth');
  base?.traverse(o => {
    if (o.isMesh && o.material.name==='Ink') {
      o.material.envMapIntensity = .12;
      o.material.roughness = .84;
    }
  });
  const components = { Sashimono:flag, Plinth:base, Yari:model.getObjectByName('Yari') };
  const ground = new THREE.Box3();
  model.traverse(o => { if (o.isMesh && !base?.getObjectById(o.id)) ground.expandByObject(o, true); });

  const initial = location.hash.slice(1);
  let view = presets.some(b => b.dataset.view === initial) ? initial : 'hero', tween = null, raf = null;
  const update = () => { if (!raf) raf = requestAnimationFrame(draw); };
  function setPart(button, visible) {
    const object = components[button.dataset.part];
    if (!object) return;
    object.visible = visible;
    button.setAttribute('aria-pressed', String(visible));
    contact.visible = Boolean(base?.visible);
    floor.position.y = (base?.visible ? 0 : ground.min.y) - .001;
    renderer.shadowMap.needsUpdate = true;
    update();
  }
  for (const button of parts) {
    const object = components[button.dataset.part];
    button.disabled = !object;
    setPart(button, true);
    button.onclick = () => setPart(button, !object.visible);
  }

  // Fit the actual projected vertices. An axis-aligned box wastes most of the
  // screen for a long, diagonal spear viewed end-on, especially on a phone.
  function fit(id) {
    const w = canvas.clientWidth, h = canvas.clientHeight;
    const narrow = w / h < .88;
    const angles = { hero:[narrow ? 5 : -16,9], side:[-90,5], back:[166,9], table:[-16,49.64], face:[8,3], arm:[-56,14], left:[-46,43], right:[-48,16], elbow:[-105,16], trousers:[9,7] };
    const [yaw, altitude] = angles[id].map(THREE.MathUtils.degToRad);
    const direction = new V().setFromSphericalCoords(1, Math.PI/2-altitude, yaw);
    const right = new V(Math.cos(yaw),0,-Math.sin(yaw));
    const up = direction.clone().cross(right);
    const target = new V(0,1.08,0);
    let spanX = .54, spanY = .52;
    if (id === 'face') target.set(0,1.48,.154);
    else if (id === 'arm') {target.set(-.074,1.147,.19);spanX=1.025;spanY=.68;}
    else if (id === 'left') {target.set(.0401,1.1702,.5863);spanX=.215;spanY=.158;}
    else if (id === 'right') {target.set(-.2859,.9784,.08792);spanX=.23;spanY=.17;}
    else if (id === 'elbow') {target.set(-.285,1.1163,-.1388);spanX=.402;spanY=.293;}
    else if (id === 'trousers') {target.set(0,.614,.045);spanX=.918;spanY=.826;}
    else {
      const p = new V();
      let l = Infinity, r = -Infinity, t = -Infinity, b = Infinity;
      model.traverseVisible(o => {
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
    const bottom = h - el('footer').getBoundingClientRect().top + (h<500 ? 8 : 18);
    const top = (narrow || w<730 || id==='back' || ['left','right','elbow','trousers'].includes(id)) ? el('header').getBoundingClientRect().bottom + 12 : h*.055;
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
    if (id) document.body.toggleAttribute('data-inspect', ['left','right','face','elbow','arm','trousers'].includes(id));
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
  reset.onclick = () => { for (const button of parts) setPart(button,true); choose('hero'); };
  window.addEventListener('keydown', event => {
    if (event.altKey || event.metaKey || event.ctrlKey) return;
    if (event.key.toLowerCase() === 'r') reset.click();
    if (/^[1-9]$/.test(event.key)) presets[Number(event.key)-1]?.click();
    if (event.key === '0') el('[data-view=trousers]').click();
    if (event.key.toLowerCase() === 'g') el('[data-part="Yari"]').click();
  });
  window.addEventListener('hashchange', () => {
    const id = location.hash.slice(1);
    if (presets.some(button => button.dataset.view === id)) choose(id);
  });
  window.addEventListener('resize', resize);
  canvas.addEventListener('webglcontextrestored', () => { renderer.shadowMap.needsUpdate = true; update(); });
  resize();
}
start().catch(error => {
  console.error(error);
  status.textContent = '无法载入兵模。请确认文件完整，并在支持 WebGL 2 的浏览器中重新打开。';
});
