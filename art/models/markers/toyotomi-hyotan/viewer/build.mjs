// Usage: node viewer/build.mjs [full.glb map.glb inspect.html]
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const root = resolve(here, '../../../../..');
const models = resolve(root, 'public/assets/models/markers');
const [full = join(models, 'toyotomi-hyotan.glb'),
       map = join(models, 'toyotomi-hyotan-map.glb'),
       out = resolve(here, '../inspect.html')] = process.argv.slice(2);
const find = pkg => createRequire(import.meta.url).resolve(pkg, {
  paths: [here, join(root, 'build/castle-publish')],
});
const { rolldown } = await import(pathToFileURL(find('rolldown')));
const three = resolve(dirname(find('three')), '..');
const bundle = await rolldown({
  input: join(here, 'inspect.js'),
  resolve: { alias: {
    'three/addons': join(three, 'examples/jsm'),
    'three': join(three, 'build/three.module.js'),
  } },
});
const { output } = await bundle.generate({ format: 'iife', minify: true });
await bundle.close();
if (output.length !== 1 || output[0].imports.length) throw new Error('Viewer has external imports');

function encode(file) {
  const glb = readFileSync(file);
  if (glb.length < 28 || glb.toString('ascii', 0, 4) !== 'glTF' || glb.readUInt32LE(4) !== 2 ||
      glb.readUInt32LE(8) !== glb.length || glb.toString('ascii', 16, 20) !== 'JSON') {
    throw new Error(file + ' must be a complete GLB 2.0 file');
  }
  const doc = JSON.parse(glb.toString('utf8', 20, 20 + glb.readUInt32LE(12)));
  if (!doc.meshes?.length) throw new Error(file + ' contains no geometry');
  for (const { uri } of [...doc.buffers, ...(doc.images || [])]) {
    if (uri && !uri.startsWith('data:')) throw new Error(file + ' has an external dependency');
  }
  return glb.toString('base64');
}

const crest = readFileSync(join(root, 'art/kamon/src/kinki/toyotomi-goshichi-kiri.svg'), 'utf8')
  .replace('fill="#000"', 'fill="currentColor" aria-hidden="true"');
const preview = ['hero-preview.jpg', 'hero.png'].map(s => resolve(here, '../renders', s)).find(existsSync);
const poster = preview && 'data:image/' + (preview.endsWith('jpg') ? 'jpeg' : 'png') +
  ';base64,' + readFileSync(preview).toString('base64');
const license = readFileSync(join(three, 'LICENSE'), 'utf8');
const html = readFileSync(join(here, 'template.html'), 'utf8')
  .replace('<!-- THREE_LICENSE -->', () => '<!-- three.js\n' + license + '-->')
  .replace('<!-- CREST -->', () => crest)
  .replace('<!-- POSTER -->', () => poster ? '<img src="' + poster + '" alt="金瓢箪马印整体效果">' : '')
  .replace('/* FULL_GLB */', () => encode(full))
  .replace('/* MAP_GLB */', () => encode(map))
  .replace('/* VIEWER */', () => output[0].code.replace(/<\/script/gi, '<\\/script'));
writeFileSync(out, html);
console.log('Written', out, (Buffer.byteLength(html) / 1048576).toFixed(1), 'MiB');
