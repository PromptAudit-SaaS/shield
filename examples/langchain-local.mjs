import { shield, unshield } from '@promptaudit/shield';
import { RunnableLambda } from '@langchain/core/runnables';
import { pathToFileURL } from 'node:url';

// Keep this outer function outside LangChain tracing: it receives originals.
// The downstream Runnable receives only the pattern-masked string.
export async function draftLocally(original, draftText) {
  const { masked, map } = shield(original);
  try {
    const reply = await draftText.invoke(masked);
    if (typeof reply !== 'string') throw new TypeError('A plain text reply is required');
    return unshield(reply, map);
  } finally {
    map.clear(); // Logical release, not guaranteed secure memory erasure.
  }
}

// Real LangChain runnable, fictional local response, no model/network call.
export const fictionalDraft = RunnableLambda.from(async (masked) =>
  `Reminder: ${masked}`,
);

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const result = await draftLocally('Email jane.miller@example.invalid', fictionalDraft);
  console.log(result); // Fictional demo only. Do not log real restored text.
}