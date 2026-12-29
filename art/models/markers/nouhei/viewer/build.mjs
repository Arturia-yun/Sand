// Run with Node 22+ after exporting both GLBs. Uses local three and rolldown.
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
const models = join(root, 'public/assets/models/markers');
const [full = join(models, 'nouhei.glb'), map = join(models, 'nouhei-map.glb'),
  dest = resolve(here, '../inspect.html')] = process.argv.slice(2);
function encode(source) {
  const glb = readFileSync(source);
  if (glb.toString('ascii', 0, 4) !== 'glTF' || glb.readUInt32LE(4) !== 2 || glb.readUInt32LE(8) !== glb.length) {
    throw new Error(source + ' must be a complete binary glTF 2.0 file');
  }
  const manifest = JSON.parse(glb.toString('utf8', 20, 20 + glb.readUInt32LE(12)));
  for (const { uri } of [...manifest.buffers, ...(manifest.images || [])]) {
    if (uri && !uri.startsWith('data:')) throw new Error(source + ' must be self-contained');
  }
  for (const name of ['Nouhei','Takeyari','Plinth']) {
    if (!manifest.nodes.some(n => n.name === name)) throw new Error(source + ' is missing node ' + name);
  }
  return glb.toString('base64');
}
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
  .replace('/* FULL_GLB */', () => encode(full))
  .replace('/* MAP_GLB */', () => encode(map))
  .replace('/* VIEWER */', () => output[0].code.replace(/<\/script/gi, '<\\/script'));
writeFileSync(dest, html);
console.log('Written', dest, (Buffer.byteLength(html) / 1048576).toFixed(1) + ' MiB');
