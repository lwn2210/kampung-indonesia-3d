// Contoh paling dasar: muat kampung ke scene Three.js yang sudah ada.
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { loadKampung } from "../src/index.js";

export async function addKampungToScene(scene) {
  const kampung = await loadKampung(GLTFLoader);
  scene.add(kampung);
  return kampung;
}
