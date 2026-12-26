import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { countLine, foundLine, searchItems, sortItems, tallyLines, visibleItems } from "./app.js";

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

const searchList = [
  { id: 1, text: "繳電話費", done: true },
  { id: 2, text: "買牛奶", done: false },
  { id: 3, text: "電腦備份照片", done: false },
  { id: 4, text: "Call Bob", done: false },
];
const ids = (list) => list.map((i) => i.id);

test("搜尋：只留下含那幾個字的", () => {
  const sorted = sortItems(searchList);
  assert.deepEqual(ids(searchItems(sorted, "電")), [3, 1]);
  assert.deepEqual(searchItems(sorted, "洗車"), []);
});

test("搜尋：英文不分大小寫", () => {
  const sorted = sortItems(searchList);
  assert.deepEqual(ids(searchItems(sorted, "bob")), [4]);
  assert.deepEqual(ids(searchItems(sorted, "BOB")), [4]);
});

test("搜尋：前後空白不算", () => {
  const sorted = sortItems(searchList);
  assert.deepEqual(ids(searchItems(sorted, "  電 ")), ids(searchItems(sorted, "電")));
  assert.deepEqual(ids(searchItems(sorted, "")), [2, 3, 4, 1]);
  assert.deepEqual(ids(searchItems(sorted, "   ")), [2, 3, 4, 1]);
});

test("搜尋：跟只看沒做完的一起用", () => {
  const sorted = sortItems(searchList);
  assert.deepEqual(ids(searchItems(visibleItems(sorted, true), "電")), [3]);
});

test("搜尋：不改原本的陣列", () => {
  searchItems(searchList, "電");
  assert.equal(searchList.length, 4);
  assert.deepEqual(ids(searchList), [1, 2, 3, 4]);
  assert.notEqual(searchItems(searchList, ""), searchList);
});

test("搜尋：找到幾筆，框裡有字才寫", () => {
  const sorted = sortItems(searchList);
  assert.equal(foundLine(searchItems(sorted, "電"), "電"), "找到 2 筆");
  assert.equal(foundLine(searchItems(sorted, "洗車"), "洗車"), "找到 0 筆");
  assert.equal(foundLine(sorted, ""), "");
  assert.equal(foundLine(sorted, "  "), "");
});

test("搜尋：找到的筆數跟列出來的一樣", () => {
  const shown = searchItems(visibleItems(sortItems(searchList), true), "電");
  assert.equal(foundLine(shown, "電"), "找到 1 筆");
  assert.equal(shown.length, 1);
});

test("tally-9：有資料時分兩組算件數", () => {
  assert.deepEqual(tallyLines(items), ["沒做完：2 件", "做完了：1 件"]);
});

test("tally-9：沒有待辦時兩組都是 0 件", () => {
  assert.deepEqual(tallyLines([]), ["沒做完：0 件", "做完了：0 件"]);
});

test("頁尾：清單後面有小修走過 40", () => {
  const html = readFileSync(new URL("./index.html", import.meta.url), "utf8");
  const parts = html.split("小修走過 40");
  assert.equal(parts.length, 2, "這行字要剛好出現一次");
  assert.match(parts[0], /<ul id="list"><\/ul>\s*<p>$/, "要緊接在待辦清單後面，而且沒有藏起來");
  assert.equal(parts[1].replace(/<[^>]*>/g, "").trim(), "", "這行後面不能再有別的字");
});

/** 用假的 document 把 main.js 真的跑一次，回每個 id 對到的東西；index.html 裡沒有的 id 一樣回 null。 */
async function openPage(t, todos) {
  const html = readFileSync(new URL("./index.html", import.meta.url), "utf8");
  const make = () => ({
    children: [],
    on: {},
    replaceChildren(...kids) { this.children = kids; },
    append(...kids) { this.children.push(...kids); },
    addEventListener(name, fn) { this.on[name] = fn; },
  });
  const els = {};
  const { document, fetch } = globalThis;
  t.after(() => Object.assign(globalThis, { document, fetch }));
  globalThis.document = {
    getElementById: (id) => (html.includes(`id="${id}"`) ? (els[id] ??= make()) : null),
    createElement: make,
  };
  globalThis.fetch = async () => ({ ok: todos !== null, json: async () => todos });
  await import(`./main.js?${encodeURIComponent(t.name)}`); // 名字不同才會重跑一次
  return els;
}
const lines = (el) => el.children.filter((kid) => typeof kid === "string");

test("tally-52：緊接在 tally-9 那塊下面，外框用同一個樣式", () => {
  const html = readFileSync(new URL("./index.html", import.meta.url), "utf8");
  assert.equal(html.split("tally-52</h2>").length, 2, "標題要剛好出現一次");
  const blocks = [...html.matchAll(/<section[^>]*class="tally"[^>]*>\s*<h2[^>]*>([^<]*)<\/h2>[\s\S]*?<\/section>/g)];
  assert.deepEqual(blocks.slice(0, 2).map((b) => b[1]), ["tally-9", "tally-52"]);
  const between = html.slice(blocks[0].index + blocks[0][0].length, blocks[1].index);
  assert.equal(between.trim(), "", "兩塊中間不能有別的東西");
});

test("tally-52：打開網頁就填好兩行，搜尋、打勾時不變", async (t) => {
  const els = await openPage(t, items);
  const expected = ["沒做完：2 件", "做完了：1 件"];
  assert.deepEqual(lines(els["tally-lines"]), expected);
  assert.deepEqual(lines(els["tally-52-lines"]), expected);

  els.search.value = "牛奶";
  els.search.on.input();
  assert.equal(els.list.children.length, 1);
  assert.deepEqual(lines(els["tally-52-lines"]), expected);

  els.search.value = "";
  els["only-left"].checked = true;
  els["only-left"].on.change();
  assert.equal(els.list.children.length, 2);
  assert.deepEqual(lines(els["tally-52-lines"]), expected);
});

test("tally-52：沒有待辦時兩行都是 0 件", async (t) => {
  const els = await openPage(t, null);
  assert.deepEqual(lines(els["tally-52-lines"]), ["沒做完：0 件", "做完了：0 件"]);
});
