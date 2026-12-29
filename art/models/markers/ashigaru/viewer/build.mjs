// Run with Node 22+ after exporting the GLB. This file does not contact a server.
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
const source = process.argv[2] || join(root, 'public/assets/models/markers/ashigaru.glb');
const dest = process.argv[3] || resolve(here, '../inspect.html');
const glb = readFileSync(source);
if (glb.toString('ascii', 0, 4) !== 'glTF' || glb.readUInt32LE(4) !== 2 || glb.readUInt32LE(8) !== glb.length) {
  throw new Error('Expected a complete binary glTF 2.0 file');
}
const manifest = JSON.parse(glb.toString('utf8', 20, 20 + glb.readUInt32LE(12)));
for (const { uri } of [...manifest.buffers, ...(manifest.images || [])]) {
  if (uri && !uri.startsWith('data:')) throw new Error('Input GLB must be self-contained');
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
  .replace('/* EMBEDDED_GLB */', () => glb.toString('base64'))
  .replace('/* VIEWER */', () => output[0].code.replace(/<\/script/gi, '<\\/script'));
writeFileSync(dest, html);
console.log('Written', dest, (Buffer.byteLength(html) / 1048576).toFixed(1) + ' MiB');
