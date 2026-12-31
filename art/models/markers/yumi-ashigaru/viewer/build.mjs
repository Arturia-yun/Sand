// Run after exporting both models. Optional arguments: detailed.glb map.glb output.html
import { readFileSync, writeFileSync } from 'node:fs';
import { dirname, resolve, join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { createRequire } from 'node:module';

const here = dirname(fileURLToPath(import.meta.url));
const root = resolve(here, '../../../../..');
const search = [here, join(root, 'build/castle-publish')];
const find = pkg => createRequire(import.meta.url).resolve(pkg, { paths: search });
const { rolldown } = await import(pathToFileURL(find('rolldown')));
const three = resolve(dirname(find('three')), '..');
const assets = join(root, 'public/assets/models/markers');
const dest = process.argv[4] || resolve(here, '../inspect.html');
function embed(source) {
  const glb = readFileSync(source);
  if (glb.toString('ascii', 0, 4) !== 'glTF' || glb.readUInt32LE(4) !== 2 || glb.readUInt32LE(8) !== glb.length) {
    throw new Error('Expected a complete binary glTF 2.0 file in ' + source);
  }
  const manifest = JSON.parse(glb.toString('utf8', 20, 20 + glb.readUInt32LE(12)));
  for (const { uri } of [...manifest.buffers, ...(manifest.images || [])]) {
    if (uri && !uri.startsWith('data:')) throw new Error('Input GLB must be self-contained in ' + source);
  }
  return glb.toString('base64').match(/.{1,32}/g).join(String.fromCharCode(10));
}
const full = embed(process.argv[2] || join(assets, 'yumi-ashigaru.glb'));
const map = embed(process.argv[3] || join(assets, 'yumi-ashigaru-map.glb'));
const bundle = await rolldown({
  input: join(here, 'inspect.js'),
  resolve: { alias: { 'three/addons': join(three, 'examples/jsm'), 'three': join(three, 'build/three.module.js') } },
});
const { output } = await bundle.generate({ format: 'iife', minify: true });
await bundle.close();
if (output.length !== 1 || output[0].imports.length) throw new Error('Bundle is not self-contained');
const license = readFileSync(join(three, 'LICENSE'), 'utf8');
const html = readFileSync(join(here, 'template.html'), 'utf8')
  .replace('<!-- THREE_LICENSE -->', () => '<!-- three.js\n' + license + '-->')
  .replace('/* FULL_GLB */', () => full)
  .replace('/* MAP_GLB */', () => map)
  .replace('/* VIEWER */', () => output[0].code.replace(/<\/script/gi, '<\\/script'));
writeFileSync(dest, html);
console.log('Written', dest, (Buffer.byteLength(html) / 1048576).toFixed(1) + ' MiB');
