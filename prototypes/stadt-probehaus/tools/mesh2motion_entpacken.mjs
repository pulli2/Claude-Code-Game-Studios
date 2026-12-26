// Godot kann die gepackten Dateien von Mesh2Motion (EXT_meshopt_compression) nicht lesen. Dieses Skript schreibt sie ungepackt neu.
// npm i @gltf-transform/core @gltf-transform/extensions @gltf-transform/functions meshoptimizer
// node mesh2motion_entpacken.mjs <zielordner> <datei.glb> …
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { dequantize } from '@gltf-transform/functions';
import { MeshoptDecoder } from 'meshoptimizer';
import path from 'node:path';

await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder });
const [ziel, ...dateien] = process.argv.slice(2);
for (const d of dateien) {
  const doc = await io.read(d);
  await doc.transform(dequantize());
  for (const e of doc.getRoot().listExtensionsUsed()) if (/meshopt|quantization/.test(e.extensionName)) e.dispose();
  for (const a of doc.getRoot().listAccessors()) { // Drehungen liegen als 16-Bit-Werte vor
    if (a.getComponentType() === 5126 || a.getType() === 'SCALAR' || !a.getNormalized()) continue;
    const f = new Float32Array(a.getCount() * a.getElementSize()), e = [];
    for (let i = 0; i < a.getCount(); i++) f.set(a.getElement(i, e), i * a.getElementSize());
    a.setNormalized(false).setArray(f);
  }
  await io.write(path.join(ziel, path.basename(d)), doc);
  console.log(path.basename(d));
}
