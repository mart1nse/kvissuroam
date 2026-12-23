// The cars that stand at Tallinn's hand-made places: the letters their keys begin with and each place's own list, in the order
// they are dealt in (src/world/parked.js reads them; a page has its own city's alone, src/start.js).
import { LAIKE_CARS } from '../world/tln/laike.js';
import { FK_CARS } from '../world/tln/fkkart.js';
import { RK_CARS } from '../world/tln/roccakeskus.js';
import { KL_CARS } from '../world/tln/kopliliinid.js';
import { UK_CARS } from '../world/tln/ulemistekeskus.js';
import { KR_CARS } from '../world/tln/kristiinekeskus.js';
import { LP_CARS } from '../world/tln/linnahallpark.js';
import { PT_CARS } from '../world/tln/piritatee.js';
import { PK_CARS } from '../world/tln/pikakari.js';
import { KD_CARS } from '../world/tln/kadaka.js';
import { ES_CARS } from '../world/tln/estoniapst.js';
import { PS_CARS } from '../world/tln/peetriselver.js';
import { PE_CARS } from '../world/tln/peetrieast.js';
import { TAPA_CARS } from '../world/tapa/cars.js';
export { TLN_ROWS as CAR_ROWS } from '../world/tln/parkedtln.js';

export const CAR_LISTS = [
  ['lk', LAIKE_CARS],
  ['fk', FK_CARS],
  ['rk', RK_CARS],
  ['kl', KL_CARS],
  ['um', UK_CARS],
  ['kr', KR_CARS],
  ['lp', LP_CARS],
  ['pt', PT_CARS],
  ['pk', PK_CARS],
  ['kd', KD_CARS],
  ['ep', ES_CARS],
  ['ps', PS_CARS],
  ['pe', PE_CARS],
  ['ta', TAPA_CARS],
];
