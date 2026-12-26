// Weltmodell verkleinern (Meshopt), Namen und Knoten bleiben erhalten. Aufruf: node pack.mjs in.glb out.glb
import {NodeIO} from '@gltf-transform/core'; import {ALL_EXTENSIONS,EXTMeshoptCompression} from '@gltf-transform/extensions'; import {weld,quantize,reorder,prune} from '@gltf-transform/functions'; import {MeshoptEncoder} from 'meshoptimizer';
await MeshoptEncoder.ready; const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.encoder':MeshoptEncoder}); const d=await io.read(process.argv[2]);
for(const n of d.getRoot().listNodes()){ const m=n.getMesh(); if(!m) continue; const c=d.createNode(n.getName()+'_m').setMesh(m); n.setMesh(null); n.addChild(c); } // Drehpunkte bleiben unberührt
d.setLogger({debug(){},info(){},warn(){},error:console.error});
await d.transform(weld(),reorder({encoder:MeshoptEncoder}),quantize({quantizePosition:16,quantizeNormal:10,quantizeTexcoord:16,quantizationVolume:'mesh'})); d.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({method:EXTMeshoptCompression.EncoderMethod.QUANTIZE}); await io.write(process.argv[3],d);
