// 網頁的邏輯：純函式，不碰畫面，測試在 app.test.mjs。

/** 排列：沒做完的在前，同一組照編號。回新陣列，不改原本的。 */
export function sortItems(items) {
  return [...items].sort((a, b) => Number(a.done) - Number(b.done) || a.id - b.id);
}

/** 「還有 N 件沒做完，共 M 件」；沒有待辦時回「沒有待辦」。 */
export function countLine(items) {
  if (items.length === 0) return "沒有待辦";
  const left = items.filter((i) => !i.done).length;
  return `還有 ${left} 件沒做完，共 ${items.length} 件`;
}

/** 清單要列哪些：勾了「只看沒做完的」就只留沒做完的，沒勾就全部。回新陣列，不改原本的。 */
export function visibleItems(items, onlyLeft) {
  return onlyLeft ? items.filter((i) => !i.done) : [...items];
}

/** 搜尋：只留下標題含 query 的（前後空白不算、英文不分大小寫）；query 是空的就全部。回新陣列，不改原本的。 */
export function searchItems(items, query) {
  const q = query.trim().toLowerCase();
  if (q === "") return [...items];
  return items.filter((i) => i.text.toLowerCase().includes(q));
}

/** 「找到 N 筆」：items 是真的要列出來的那份；框是空的（或只有空白）時回空字串。 */
export function foundLine(items, query) {
  if (query.trim() === "") return "";
  return `找到 ${items.length} 筆`;
}

/** tally-9 那塊的兩行：沒做完幾件、做完了幾件。字要跟 todo/cli.py 的 tally_lines 一樣（tally-7 印的那兩行）。 */
export function tallyLines(items) {
  const undone = items.filter((i) => !i.done).length;
  return [`沒做完：${undone} 件`, `做完了：${items.length - undone} 件`];
}
