// Where a car's garage picture is: public/cars/<id>.webp, the small one in s/. In Finland's and Latvia's cities the same picture with that country's
// plate on it, fi/ and lv/ (tools/car-shots/plates.py). The buses' own pictures have their city's plate already.
import { CITY, countryOf } from '../city.js';

const BASE = import.meta.env.BASE_URL, HERE = countryOf(CITY), NO_PLATE = new Set(['f40']);       // (none at the F40's front)
export const picOf = (id, big) => `${BASE}cars/${HERE === 'ee' || id.startsWith('bus') || NO_PLATE.has(id) ? '' : `${HERE}/`}${big ? '' : 's/'}${id}.webp`;
