// Shrinks the exported models. Usage: node studio/compress.mjs episodes/<name>/build/web/m
import fs from 'fs';
import {NodeIO} from '@gltf-transform/core';
import {ALL_EXTENSIONS, EXTMeshoptCompression} from '@gltf-transform/extensions';
import {dedup, reorder, quantize} from '@gltf-transform/functions';
import {MeshoptEncoder, MeshoptDecoder} from 'meshoptimizer';

await MeshoptEncoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder});
const dir = process.argv[2];
for (const f of fs.readdirSync(dir).filter(f => f.endsWith('.glb'))) {
  const doc = await io.read(`${dir}/${f}`);
  if (doc.getRoot().listExtensionsUsed().some(e => e.extensionName === 'EXT_meshopt_compression')) continue; // already small
  // 16-bit positions: 14 bits visibly damages small details in wide scenes
  await doc.transform(dedup(), reorder({encoder: MeshoptEncoder}), quantize({quantizePosition: 16, quantizeNormal: 12, quantizeColor: 12, quantizeTexcoord: 14}));
  doc.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({method: EXTMeshoptCompression.EncoderMethod.QUANTIZE});
  await io.write(`${dir}/${f}`, doc);
  console.log('SMALL', f, (fs.statSync(`${dir}/${f}`).size / 1e6).toFixed(1) + ' MB');
}
