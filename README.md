# kampung-indonesia-3d

Satu kampung Indonesia lengkap sebagai **library 3D** — low-poly, siap pakai untuk game / Three.js / Blender.

Isinya: rumah joglo, rumah panggung, 7 rumah kampung, warung, masjid berkubah, **balai desa** dengan tiang bendera merah putih, **pasar kecil** 3 lapak, gerobak bakso, pos ronda, lapangan bola dengan pohon beringin, kebun sayur, kandang kambing, kerbau di sawah, orang-orangan sawah, sungai dengan jembatan, bebek, motor, sepeda, pickup, umbul-umbul, saung, sumur, gapura, 4 petak sawah, kolam, pohon kelapa, **sekolah dasar, puskesmas, rumah gadang, bengkel tambal ban, angkringan, taman bermain, angkot, becak, perahu, traktor, tiang listrik, tower air, bedug, sapi, kuda, lampion perempatan,** **pom mini, konter pulsa, laundry kiloan, halte bus, tenda hajatan,** dan **41 warga** (petani bercaping, pedagang pasar, guru, perawat, tukang bengkel, pemancing, ibu-ibu berhijab, bapak-bapak berpeci, anak sekolah, anak main bola).

Modelnya satu file `.glb` (glTF Binary), skala meter, Y-up, lahan ±70 × 70 m. Di library ini modelnya di-embed sebagai base64, jadi tidak ada file binary terpisah yang perlu di-hosting.

## Pakai di Three.js

```js
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { loadKampung } from "kampung-indonesia-3d";

const kampung = await loadKampung(GLTFLoader);
scene.add(kampung);
```

## Pakai langsung dari CDN (tanpa install)

Di browser polos, tambahkan import map dulu — `GLTFLoader.js` meng-import bare specifier `"three"`, jadi tanpa pemetaan ini contohnya gagal resolve:

```html
<script type="importmap">
{
  "imports": {
    "three": "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js",
    "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"
  }
}
</script>
<script type="module">
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { loadKampung } from "https://cdn.jsdelivr.net/gh/lwn2210/kampung-indonesia-3d@main/src/index.js";

const kampung = await loadKampung(GLTFLoader);
scene.add(kampung);
</script>
```

Demo lengkap yang bisa langsung dibuka ada di [`examples/demo.html`](examples/demo.html).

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

## Aset 2D

Di `assets/2d/` ada **29 sprite SVG** flat: rumah joglo, rumah panggung, masjid, balai desa, sekolah, warung, lapak pasar, gerobak bakso, angkringan, pohon kelapa, beringin, sawah, sungai, gapura, pos ronda, motor, angkot, becak, petani, ibu berhijab, anak sekolah, bapak berpeci, kambing, ayam, kerbau, bebek, bendera, dan umbul-umbul.

```js
import { ASSETS_2D, asset2DPath } from "kampung-indonesia-3d/2d";
// ASSETS_2D = ["angkringan", "angkot", ...]
// asset2DPath("masjid") -> "assets/2d/masjid.svg"
```

Atau langsung dari CDN: `https://cdn.jsdelivr.net/gh/lwn2210/kampung-indonesia-3d@main/assets/2d/masjid.svg`

Scene 2D utuhnya ada di `assets/kampung-2d-scene.svg` — panorama kampung yang disusun dari sprite-sprite di atas.
