import test from 'node:test';
import assert from 'node:assert/strict';
import { kampungGLBArrayBuffer, kampungGLBObjectURL, loadKampung } from '../src/index.js';

test('embedded GLB has complete JSON/BIN chunks and in-bounds buffer views', () => {
  const bytes = Buffer.from(kampungGLBArrayBuffer());
  assert.equal(bytes.toString('ascii', 0, 4), 'glTF');
  assert.equal(bytes.readUInt32LE(4), 2);
  assert.equal(bytes.readUInt32LE(8), bytes.length);
  assert.equal(bytes.readUInt32LE(16), 0x4e4f534a);
  const jsonEnd = 20 + bytes.readUInt32LE(12);
  const doc = JSON.parse(bytes.subarray(20, jsonEnd));
  assert.equal(doc.asset.version, '2.0');
  assert.equal(bytes.readUInt32LE(jsonEnd + 4), 0x004e4942);
  const binLength = bytes.readUInt32LE(jsonEnd);
  assert.equal(jsonEnd + 8 + binLength, bytes.length);
  assert(doc.nodes.length && doc.meshes.length && doc.scenes.length);
  for (const buffer of doc.buffers) {
    assert.equal(buffer.uri, undefined);
    assert(buffer.byteLength <= binLength);
  }
  for (const view of doc.bufferViews) {
    assert.equal(view.buffer, 0);
    assert((view.byteOffset || 0) + view.byteLength <= doc.buffers[0].byteLength);
  }
  for (const accessor of doc.accessors) assert(doc.bufferViews[accessor.bufferView]);
});

test('Blob URL serves the exact embedded GLB', async () => {
  const url = kampungGLBObjectURL();
  try {
    const response = await fetch(url);
    assert.equal(response.status, 200);
    assert.equal(response.headers.get('content-type'), 'model/gltf-binary');
    assert.deepEqual(Buffer.from(await response.arrayBuffer()), Buffer.from(kampungGLBArrayBuffer()));
  } finally { URL.revokeObjectURL(url); }
});

test('decoding yields independent buffers', () => {
  const first = new Uint8Array(kampungGLBArrayBuffer());
  first[0] = 0;
  assert.equal(new Uint8Array(kampungGLBArrayBuffer())[0], 0x67);
});

test('missing loader produces the documented TypeError', async () => {
  await assert.rejects(loadKampung(null), {name:'TypeError', message:/pass the GLTFLoader class/});
});
