import { type MaskCategory } from './session.js';
import { type StructuredOptions } from './tool-calls.js';
/** Upper bounds in UTF-16 code units; exceeding one fails instead of returning partial output. */
export declare const JSON_LIMITS: {
    readonly input: 524288;
    readonly restoreInput: 1048576;
    readonly restored: 2097152;
};
export interface ShieldJsonResult {
    /** Masked serialized JSON. Keys, number lexemes and whitespace are unchanged. */
    json: string;
    /** Unique detected values per category, not occurrences. */
    counts: Partial<Record<MaskCategory, number>>;
    /** Serialized JSON in, serialized JSON out: placeholders in string values are replaced and re-escaped; keys stay untouched. */
    restore(json: string): string;
    /** Plain text containing placeholders, such as a model reply. Returns originals to the caller. */
    restoreText(text: string): string;
    /** Ends this session; it does not securely erase JavaScript strings or caller-owned inputs. */
    clear(): void;
}
/**
 * Masks the string values of serialized JSON text without a parse/stringify round trip.
 * Keys are not masked by contract. Invalid JSON and exceeded limits are refused, never passed through.
 */
export declare function shieldJson(raw: string, options?: StructuredOptions): ShieldJsonResult;
