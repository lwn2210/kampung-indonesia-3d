// kampung-indonesia-3d
// A low-poly Indonesian village (kampung) as a self-contained 3D library asset.
// The .glb model is embedded as base64, so there is no binary file to host.
import { KAMPUNG_GLB_BASE64 } from "./kampung-glb.js";

export { KAMPUNG_GLB_BASE64 };

export const KAMPUNG_META = {
  name: "Kampung Indonesia 3D",
  format: "glTF Binary (.glb)",
  units: "metres",
  upAxis: "Y",
  groundSizeMetres: [70, 70],
  villagers: 41,
  contents: [
    "rumah joglo",
    "rumah panggung",
    "rumah kampung",
    "warung",
    "masjid",
    "saung",
    "sumur",
    "gapura",
    "sawah",
    "kolam",
    "pohon kelapa",
    "balai desa",
    "pasar",
    "gerobak bakso",
    "pos ronda",
    "lapangan",
    "pohon beringin",
    "kebun sayur",
    "kandang kambing",
    "kerbau",
    "sungai",
    "jembatan",
    "bebek",
    "motor",
    "sepeda",
    "pickup",
    "umbul-umbul",
    "sekolah dasar",
    "puskesmas",
    "rumah gadang",
    "bengkel",
    "angkringan",
    "taman bermain",
    "angkot",
    "becak",
    "perahu",
    "traktor",
    "tiang listrik",
    "tower air",
    "bedug",
    "sapi",
    "kuda",
    "lampion",
    "pom mini",
    "konter pulsa",
    "laundry",
    "halte",
    "tenda hajatan",
    "warga",
  ],
};

/** Decode the embedded model into an ArrayBuffer. */
export function kampungGLBArrayBuffer() {
  const binary = atob(KAMPUNG_GLB_BASE64);
  const bytes = new Uint8Array(binary.length);
  for (let i = 0; i < binary.length; i++) bytes[i] = binary.charCodeAt(i);
  return bytes.buffer;
}

/** A Blob URL you can hand to any glTF loader. Remember to revoke it when done. */
export function kampungGLBObjectURL() {
  const blob = new Blob([kampungGLBArrayBuffer()], { type: "model/gltf-binary" });
  return URL.createObjectURL(blob);
}

/**
 * Load the village with Three.js.
 * Pass your own GLTFLoader class (from three/examples/jsm/loaders/GLTFLoader.js)
 * so this library does not force a Three.js version on you.
 *
 *   import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
 *   import { loadKampung } from "kampung-indonesia-3d";
 *   const kampung = await loadKampung(GLTFLoader);
 *   scene.add(kampung);
 */
export async function loadKampung(GLTFLoader) {
  if (typeof GLTFLoader !== "function") {
    throw new TypeError("loadKampung(GLTFLoader): pass the GLTFLoader class from three.js");
  }
  const loader = new GLTFLoader();
  const gltf = await loader.parseAsync(kampungGLBArrayBuffer(), "");
  return gltf.scene;
}

export default loadKampung;

export { ASSETS_2D, asset2DPath } from "./assets-2d.js";
