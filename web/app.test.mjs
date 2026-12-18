import { test } from "node:test";
import assert from "node:assert/strict";
import { countLine, sortItems, visibleItems } from "./app.js";

const items = [
  { id: 1, text: "買牛奶", done: true },
  { id: 2, text: "繳電費", done: false },
  { id: 3, text: "回信", done: false },
];

test("沒做完的排前面", () => {
  assert.deepEqual(sortItems(items).map((i) => i.id), [2, 3, 1]);
});

test("排列不改原本的陣列", () => {
  sortItems(items);
  assert.deepEqual(items.map((i) => i.id), [1, 2, 3]);
});

test("數字那行", () => {
  assert.equal(countLine(items), "還有 2 件沒做完，共 3 件");
  assert.equal(countLine([]), "沒有待辦");
});

test("只看沒做完的：勾起來只剩沒做完的", () => {
  assert.deepEqual(visibleItems(sortItems(items), true).map((i) => i.id), [2, 3]);
});

test("只看沒做完的：沒勾時照舊列全部", () => {
  const shown = visibleItems(sortItems(items), false).map((i) => i.id);
  assert.deepEqual(shown, [2, 3, 1]);
  assert.deepEqual(shown, sortItems(items).map((i) => i.id));
});

test("只看沒做完的：全部做完時是空的", () => {
  const allDone = items.map((i) => ({ ...i, done: true }));
  assert.deepEqual(visibleItems(sortItems(allDone), true), []);
});

test("只看沒做完的：不改原本的陣列", () => {
  visibleItems(items, true);
  assert.equal(items.length, 3);
  assert.deepEqual(items.map((i) => i.id), [1, 2, 3]);
});
