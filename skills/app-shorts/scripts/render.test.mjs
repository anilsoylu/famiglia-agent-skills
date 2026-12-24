import assert from 'node:assert/strict';
import test from 'node:test';
import { chunks, parseArgs, pending, sameFiles } from './render.mjs';

test('chunks cover every frame once', () => {
  const c = chunks(5, 30);
  assert.deepEqual(c.map(x => [x.from, x.to]), [[0, 60], [60, 120], [120, 150]]);
});

test('a changed source reshoots everything, an unchanged one only what is missing', () => {
  const c = chunks(6, 30), exists = x => x.i !== 1;
  assert.equal(pending(c, { fps: 30, sameSource: false, exists }).length, 3);
  assert.deepEqual(pending(c, { fps: 30, sameSource: true, exists }).map(x => x.i), [1]);
});

test('--redo reshoots only the chunks it touches', () => {
  const c = chunks(10, 30), exists = () => true;
  assert.deepEqual(pending(c, { fps: 30, redo: '4-6.5', exists }).map(x => x.i), [2, 3]);
  assert.throws(() => pending(c, { fps: 30, redo: '6-4', exists }), /--redo/);
});

test('a changed, new or deleted page file counts as a new source, anything else in the folder does not', () => {
  const disk = { a: '1', b: '2', 'film.mp4': '9' }, hashOf = f => disk[f] ?? null;
  assert.equal(sameFiles({ a: '1', b: '2' }, { a: '1' }, hashOf), true);
  assert.equal(sameFiles({ a: '0' }, { a: '1' }, hashOf), false);
  assert.equal(sameFiles({ a: '1' }, { a: '1', b: '2' }, hashOf), false);
  assert.equal(sameFiles({ a: '1', gone: '3' }, { a: '1' }, hashOf), false);
});

test('bad options are refused', () => {
  assert.throws(() => parseArgs(['slides', 'p.html', '--size', 'big']), /--size/);
  assert.throws(() => parseArgs(['slides', 'p.html', '--out']), /expected/);
});
