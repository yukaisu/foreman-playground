import { test } from "node:test";
import assert from "node:assert/strict";
import { countLine, emptyNote, sortItems, visibleItems } from "./app.js";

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

test("勾起來只留沒做完的", () => {
  assert.deepEqual(visibleItems(sortItems(items), true).map((i) => i.id), [2, 3]);
});

test("沒勾時列全部，順序照舊", () => {
  assert.deepEqual(visibleItems(sortItems(items), false).map((i) => i.id), [2, 3, 1]);
  assert.deepEqual(items.map((i) => i.id), [1, 2, 3]);
});

test("勾起來但全部做完時顯示都做完了", () => {
  const allDone = [
    { id: 1, text: "買牛奶", done: true },
    { id: 2, text: "繳電費", done: true },
  ];
  assert.equal(emptyNote(allDone, true), "都做完了");
  assert.equal(emptyNote(allDone, false), "");
  assert.equal(emptyNote(items, true), "");
  assert.equal(emptyNote([], true), "");
});
