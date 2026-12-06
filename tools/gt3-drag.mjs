// The drag strip's quarter mile (tools/drag-launch-test.mjs) with the GT3 test specs of tools/gt3-audru.mjs added
import { CARS } from '../src/cars/specs.js';
import { TEST } from './gt3-audru.mjs';
Object.assign(CARS, TEST);
await import('./drag-launch-test.mjs');
