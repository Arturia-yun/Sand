// Node.js 22+. The output embeds both GLBs and the local three.js bundle.
import { readFileSync, writeFileSync } from 'node:fs';
import { dirname, resolve, join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { createRequire } from 'node:module';

const here = dirname(fileURLToPath(import.meta.url));
const root = resolve(here, '../../../../..');
const models = join(root, 'public/assets/models/markers');
const [full = join(models, 'tokugawa-kinsen.glb'),
  map = join(models, 'tokugawa-kinsen-map.glb'),
  dest = resolve(here, '../inspect.html')] = process.argv.slice(2);
const find = pkg => createRequire(import.meta.url).resolve(pkg, {
  paths: [here, join(root, 'build/castle-publish')],
});
const { rolldown } = await import(pathToFileURL(find('rolldown')));
const three = resolve(dirname(find('three')), '..');

function encode(path) {
  const glb = readFileSync(path);
  if (glb.length < 24 || glb.toString('ascii', 0, 4) !== 'glTF' ||
      glb.readUInt32LE(4) !== 2 || glb.readUInt32LE(8) !== glb.length ||
      glb.toString('ascii', 16, 20) !== 'JSON') {
    throw new Error(path + ' must be a complete GLB 2.0 file');
  }
  const manifest = JSON.parse(glb.toString('utf8', 20, 20 + glb.readUInt32LE(12)));
  for (const { uri } of [...manifest.buffers, ...(manifest.images || [])]) {
    if (uri && !uri.startsWith('data:')) throw new Error(path + ' has a remote dependency');
  }
  const named = new Map(manifest.nodes.map(n => [n.name, n]));
  for (const name of ['Standard', 'Frame', 'Silk', 'Mounts', 'Plinth']) {
    if (!named.has(name)) throw new Error(path + ' is missing ' + name);
  }
  const fabric = manifest.materials.findIndex(m => m.name === 'Gilded silk' &&
    m.pbrMetallicRoughness?.baseColorTexture);
  const fan = manifest.meshes[named.get('Silk').mesh];
  if (!fan.primitives.some(p => p.material === fabric && p.attributes.TEXCOORD_0 !== undefined)) {
    throw new Error(path + ' must have a UV-mapped fan');
  }
  return glb.toString('base64');
}

const bundle = await rolldown({ input: join(here, 'inspect.js'), resolve: { alias: {
  'three/addons': join(three, 'examples/jsm'), 'three': join(three, 'build/three.module.js'),
} } });
const { output } = await bundle.generate({ format: 'iife', minify: true });
await bundle.close();
if (output.length !== 1 || output[0].imports.length) throw new Error('Viewer bundle is not self-contained');
const license = readFileSync(join(three, 'LICENSE'), 'utf8');
const html = readFileSync(join(here, 'template.html'), 'utf8')
  .replace('<!-- THREE_LICENSE -->', () => '<!-- three.js\n' + license + '-->')
  .replace('/* FULL_GLB */', () => encode(full))
  .replace('/* MAP_GLB */', () => encode(map))
  .replace('/* VIEWER */', () => output[0].code.replace(/<\/script/gi, '<\\/script'));
writeFileSync(dest, html);
console.log('Written', dest, (Buffer.byteLength(html) / 1048576).toFixed(1) + ' MiB');
