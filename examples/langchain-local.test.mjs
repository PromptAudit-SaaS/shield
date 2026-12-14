import { test } from 'node:test';
import assert from 'node:assert/strict';
import { RunnableLambda } from '@langchain/core/runnables';
import { draftLocally } from './langchain-local.mjs';

test('the real runnable receives masked input and restoration stays outside it', async () => {
  const downstream = RunnableLambda.from(async (input) => {
    assert.equal(input, 'Email [EMAIL_1]');
    return `Send to ${input}`;
  });
  assert.equal(await draftLocally('Email jane.miller@example.invalid', downstream),
    'Send to Email jane.miller@example.invalid');
});

test('parallel calls do not share their original values', async () => {
  const downstream = RunnableLambda.from(async (input) => {
    assert.equal(input, 'Email [EMAIL_1]');
    return input;
  });
  assert.deepEqual(await Promise.all([
    draftLocally('Email first@example.invalid', downstream),
    draftLocally('Email second@example.invalid', downstream),
  ]), ['Email first@example.invalid', 'Email second@example.invalid']);
});

test('a downstream failure is not replaced with unmasked input', async () => {
  let calls = 0;
  const downstream = RunnableLambda.from(async (input) => {
    calls += 1;
    assert.equal(input, 'Email [EMAIL_1]');
    throw new Error('Fictional downstream failure');
  });
  await assert.rejects(draftLocally('Email jane.miller@example.invalid', downstream),
    /Fictional downstream failure/);
  assert.equal(calls, 1);
});

test('non-text output is refused and unknown placeholders are left untouched', async () => {
  await assert.rejects(draftLocally('Email jane.miller@example.invalid',
    RunnableLambda.from(async () => ({ content: '[EMAIL_1]' }))), /plain text reply/);
  assert.equal(await draftLocally('Email jane.miller@example.invalid',
    RunnableLambda.from(async () => '[EMAIL_1] [EMAIL_999]')),
  'jane.miller@example.invalid [EMAIL_999]');
});