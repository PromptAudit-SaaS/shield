/** Public MIT API; no platform imports, network requests or persistence. */
export * from './engine.js';
export { shield } from './facade.js';
export { shieldMessages } from './messages.js';
export type { ChatMessageLike, ShieldMessagesResult, MaskedMessage, MaskedContent, MaskedPart } from './messages.js';
export { createUnshieldStream } from './stream.js';
export type { UnshieldStreamOptions } from './stream.js';
export { createUnshieldSseStream } from './sse.js';
export type { SseUnshieldOptions } from './sse.js';
export { CustomTermMatcher } from './custom-terms.js';
export { shieldStructured, shieldToolCalls } from './tool-calls.js';
export { shieldJson, JSON_LIMITS } from './json.js';
export type { ShieldJsonResult } from './json.js';
export { wrapOpenAI, wrapAnthropic } from './clients.js';
export type { ShieldOptions, MaskCategory } from './session.js';
export type { StructuredOptions } from './tool-calls.js';
export type { ClientOptions, RequestOptions, TextStream, OpenAITextResponse, OpenAITextChunk, AnthropicTextResponse, AnthropicTextEvent } from './clients.js';
