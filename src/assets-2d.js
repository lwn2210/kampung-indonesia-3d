// 2D kampung assets: flat SVG sprites in assets/2d/, usable in web, Godot, Unity UI or as game sprites.
export const ASSETS_2D = [
  "anak-sekolah",
  "angkot",
  "angkringan",
  "ayam",
  "balai-desa",
  "bapak-peci",
  "bebek",
  "becak",
  "bendera",
  "gapura",
  "gerobak-bakso",
  "ibu-hijab",
  "kambing",
  "kerbau",
  "masjid",
  "motor",
  "pasar-lapak",
  "petani",
  "pohon-beringin",
  "pohon-kelapa",
  "pos-ronda",
  "rumah-joglo",
  "rumah-kampung",
  "rumah-panggung",
  "sawah",
  "sekolah",
  "sungai",
  "umbul-umbul",
  "warung"
];

/** CDN / repo-relative path for a 2D asset, e.g. asset2DPath('masjid') -> 'assets/2d/masjid.svg' */
export function asset2DPath(name) {
  if (!ASSETS_2D.includes(name)) throw new RangeError(`unknown 2D asset: ${name}`);
  return `assets/2d/${name}.svg`;
}
