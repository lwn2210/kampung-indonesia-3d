# kampung-indonesia-3d

Satu kampung Indonesia lengkap sebagai **library 3D** — low-poly, siap pakai untuk game / Three.js / Blender.

Isinya: rumah joglo, rumah panggung, rumah kampung, warung, masjid berkubah, saung, sumur, gapura, 4 petak sawah, kolam, pohon kelapa, dan **12 warga** (petani bercaping di sawah, ibu-ibu berhijab, bapak-bapak berpeci, anak kecil).

Modelnya satu file `.glb` (glTF Binary), skala meter, Y-up, lahan ±70 × 70 m. Di library ini modelnya di-embed sebagai base64, jadi tidak ada file binary terpisah yang perlu di-hosting.

## Pakai di Three.js

```js
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { loadKampung } from "kampung-indonesia-3d";

const kampung = await loadKampung(GLTFLoader);
scene.add(kampung);
```

## Pakai langsung dari CDN (tanpa install)

```js
import { GLTFLoader } from "https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/loaders/GLTFLoader.js";
import { loadKampung } from "https://cdn.jsdelivr.net/gh/lwn2210/kampung-indonesia-3d@main/src/index.js";

const kampung = await loadKampung(GLTFLoader);
scene.add(kampung);
```

## API

- `loadKampung(GLTFLoader)` → `Promise<THREE.Group>` — cara paling gampang.
- `kampungGLBArrayBuffer()` → `ArrayBuffer` isi file `.glb`-nya, untuk loader lain.
- `kampungGLBObjectURL()` → Blob URL `.glb`, untuk loader yang minta URL.
- `KAMPUNG_GLB_BASE64` → string base64 modelnya.
- `KAMPUNG_META` → metadata: ukuran, isi, jumlah warga.

## Pakai di Blender / Unity / Godot

Ambil `.glb`-nya dari `kampungGLBArrayBuffer()` lalu simpan sebagai `kampung-indonesia-3d.glb`, atau generate ulang dari source-nya:

```bash
pip install trimesh
python3 tools/build_kampung.py
```

Script di `tools/build_kampung.py` adalah generator prosedural kampungnya — ubah warna, posisi rumah, atau jumlah warga di sana, lalu jalankan lagi untuk membuat `.glb` baru.

## Lisensi

MIT
