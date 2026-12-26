// What the look of Tartu, Tallinn, Pärnu and Rapla takes for what they got later (EE_MORE in src/city.js), put after each city's own line (LOOK_OPTS in src/main.js), so their skies, haze
// and colours stay as they are (Martin, 24 Dec 2026: "sky color remains the same in estonia"). The names are the sliders' (`?tune=1`).
import { PARNU, RAPLA } from '../../city.js';

// (the windows that mirror the street, as Tartu's and Tallinn's have since 16 Dec 2026: "30")
export const LOOK_MORE = PARNU || RAPLA ? ',glass:1,glasso:0.1' : '';
