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
