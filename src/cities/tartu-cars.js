// The cars that stand at Tartu's hand-made places: the letters their keys begin with and each place's own list, in the order
// they are dealt in (src/world/parked.js reads them; a page has its own city's alone, src/start.js).
import { VANAMOISA_CARS } from '../world/tartu/vanamoisacars.js';
import { AKSI_CARS } from '../world/aksi.js';
import { SIRELI_CARS } from '../world/sireli.js';
import { COOP_CARS } from '../world/coop.js';
import { PEPLERI_CARS } from '../world/pepleri.js';
import { JAAAEG_CARS } from '../world/jaaaeg.js';
import { ARHITEKTI_CARS } from '../world/arhitekti.js';
import { ELVA_CARS } from '../world/elva.js';
import { VANEMUISE_CARS } from '../world/vanemuise.js';
import { KORVE_CARS } from '../world/korvekula.js';
import { KORVE2_CARS } from '../world/korvekula2.js';
import { RIIA_CARS } from '../world/riia.js';
import { TEATRI_CARS } from '../world/teatripark.js';
import { KORVE3_CARS } from '../world/korvekula3.js';
import { KORVE4_CARS } from '../world/korvekula4.js';
import { HARIDUSE10_CARS } from '../world/hariduse10.js';
import { NOELA_CARS } from '../world/noela.js';
import { RAADI_CARS } from '../world/raadi.js';
import { RAADI2_CARS } from '../world/raadi2.js';
import { LOUNA_CARS } from '../world/lounakeskus.js';
import { TURU_CARS } from '../world/turu.js';
import { TURU2_CARS } from '../world/turu2.js';
import { TURU4_CARS } from '../world/turu4.js';
import { ULIKOOLI_CARS } from '../world/ulikooli.js';
import { RIIA2_CARS } from '../world/riia2.js';
import { KALURI_CARS } from '../world/kaluri.js';
import { LENNUJAAM_CARS } from '../world/lennujaam.js';
import { ERM_CARS } from '../world/erm.js';
import { AOVERE_CARS } from '../world/aovere.js';
import { AOVERE3_CARS } from '../world/aovere3.js';
import { AOVERE2_CARS } from '../world/aovere2.js';
import { REHETARE_CARS } from '../world/rehetare.js';
import { RATTASEPA_CARS } from '../world/rattasepa.js';
import { VAKSALI_CARS } from '../world/vaksali.js';
import { LENNUAKADEEMIA_CARS } from '../world/lennuakadeemia.js';
import { ULENURME_KONSUM_CARS } from '../world/ulenurmekonsum.js';
import { POOTSMANI12_CARS } from '../world/pootsmani12.js';
import { KVISSENTALI_CARS } from '../world/kvissentalitee.js';
import { TERMINAL_CARS } from '../world/karknaterminal.js';
import { RONGU_CARS } from '../world/rongu/cars.js';
export { uueturuParked } from '../race/uueturu.js';

export const CAR_LISTS = [
  ['a', AKSI_CARS],
  ['s', SIRELI_CARS],
  ['c', COOP_CARS],
  ['p', PEPLERI_CARS],
  ['j', JAAAEG_CARS],
  ['ar', ARHITEKTI_CARS],
  ['el', ELVA_CARS],
  ['vm', VANEMUISE_CARS],
  ['kv', KORVE_CARS],
  ['kw', KORVE2_CARS],
  ['ri', RIIA_CARS],
  ['tp', TEATRI_CARS],
  ['kx', KORVE3_CARS],
  ['ky', KORVE4_CARS],
  ['kz', HARIDUSE10_CARS],
  ['no', NOELA_CARS],
  ['rd', RAADI_CARS],
  ['re', RAADI2_CARS],
  ['lk', LOUNA_CARS],
  ['tu', TURU_CARS],
  ['tv', TURU2_CARS],
  ['tz', TURU4_CARS],
  ['uk', ULIKOOLI_CARS],
  ['r2', RIIA2_CARS],
  ['ka', KALURI_CARS],
  ['lj', LENNUJAAM_CARS],
  ['em', ERM_CARS],
  ['ao', AOVERE_CARS],
  ['ak', AOVERE3_CARS],
  ['aj', AOVERE2_CARS],
  ['rt', REHETARE_CARS],
  ['rs', RATTASEPA_CARS],
  ['vk', VAKSALI_CARS],
  ['la', LENNUAKADEEMIA_CARS],
  ['uk', ULENURME_KONSUM_CARS],
  ['pt', POOTSMANI12_CARS],
  ['rg', RONGU_CARS],
  ['kt', KVISSENTALI_CARS],
  ['te', TERMINAL_CARS],
  ['vn', VANAMOISA_CARS],
];
