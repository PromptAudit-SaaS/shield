import { type Detector } from './engine.js';
import { type ShieldOptions } from './session.js';
/** Legacy detector-array calls remain unchanged; options enable custom terms. */
export declare function shield(text: string, options?: readonly Detector[] | ShieldOptions): import("./engine.js").ShieldResult;
