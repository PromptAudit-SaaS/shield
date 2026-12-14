# Local integration examples

These are community-maintained examples, not official framework integrations. They use the MIT Shield library only. No platform account, licence, audit module or hosted masking endpoint is involved.

## LangChain: keep originals outside the runnable

The example uses published `@promptaudit/shield@0.2.0` and `@langchain/core@1.5.4`. Copy the three files in this folder into a separate review project; install dependencies there, not in the Shield runtime package:

```sh
npm install @promptaudit/shield@0.2.0 @langchain/core@1.5.4
node langchain-local.mjs
node --test langchain-local.test.mjs
```

Expected fictional output:

```text
Reminder: Email jane.miller@example.invalid
```

The runnable receives `Email [EMAIL_1]`, not the fictional email. Restoration happens after the runnable returns, in the caller's process. Four regression tests exercise masked downstream input, parallel-call isolation, downstream failure and output validation/unknown tokens. The example itself opens no network connection and uses no API key or real model.

### Connect your own text pipeline

Pass an existing `Runnable<string, string>` as `draftText` to `draftLocally`. Convert model message objects to plain text **inside that downstream pipeline**. Do not pass original prompts, keys, memory, retrieved documents or sensitive metadata through runnable configuration, callbacks or tracing. Only the explicit prompt is masked; other fields are outside this example's coverage.

Keep the outer preparation and restoration outside LangChain tracing, model memory and model tools. Traces downstream may still contain undetected values; disable external tracing where your workflow requires it. Never trace or log the original, mapping or restored response. Review masked output before a real model call. The caller chooses any provider, credentials, timeout and cancellation behaviour; they are not implemented or validated by this local demonstration.

This is a non-streaming text example, not a full LangChain adapter. It does not cover agents, retrieval, tool arguments, structured output, LlamaIndex, Ollama APIs or all framework versions. It does not claim protection from a compromised process or secure JavaScript memory erasure. Pattern matching can miss sensitive content. Restored text contains originals and must go only to authorised recipients.

API reference: [LangChain RunnableLambda](https://reference.langchain.com/javascript/langchain-core/runnables/RunnableLambda). For supported Shield functions and detection limits, see the [main README](../README.md).

## Contribute a reproducible integration

Bring a minimal example with fictional values, pinned framework/runtime versions, observed downstream input and explicit untested paths. Do not submit real credentials or customer data. See [CONTRIBUTING.md](../CONTRIBUTING.md) and [SECURITY.md](../SECURITY.md).

## From local tooling to organisational requirements

The [separate PromptAudit platform](../README.md#open-source-and-the-promptaudit-platform) can be evaluated for supported browser workflows, encrypted document exchange and captured AI-use evidence. No platform subscription is needed for these examples; no package input or mapping is sent to PromptAudit.