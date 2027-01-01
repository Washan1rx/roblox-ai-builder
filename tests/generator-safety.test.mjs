import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';

const city = await readFile(new URL('../roblox-ai-builder.mjs', import.meta.url), 'utf8');
const hypercar = await readFile(new URL('../hypercar-builder.mjs', import.meta.url), 'utf8');

test('city generation requires an explicit YES confirmation', () => {
  assert.match(city, /answer\.trim\(\) !== 'YES'/);
  assert.match(city, /Nothing was sent to Roblox Studio/);
});

test('hypercar generation requires an explicit YES confirmation', () => {
  assert.match(hypercar, /confirmation!=='YES'/);
  assert.match(hypercar, /Nothing was sent to Roblox Studio/);
});

test('both generators select a specific Studio session when multiple are connected', () => {
  assert.match(city, /Enter the exact Studio ID to use/);
  assert.match(hypercar, /Enter the exact Studio ID to use/);
  assert.match(city, /studio_id: selectedStudio\.id/);
  assert.match(hypercar, /studio_id:selectedStudio\.id/);
});

test('hypercar replacement warning names the models it may replace', () => {
  assert.match(hypercar, /LOS_SANTOS_HYPERCAR and LOS_SANTOS_SUPERCAR/);
});
