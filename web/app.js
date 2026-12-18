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

/** 要列出的待辦：onlyLeft 為真時只留沒做完的，順序不變；回新陣列。 */
export function visibleItems(items, onlyLeft) {
  return onlyLeft ? items.filter((i) => !i.done) : [...items];
}

/** 清單空著時要顯示的一行字：勾起來、有待辦、但全部做完時回「都做完了」，其他回空字串。 */
export function emptyNote(items, onlyLeft) {
  return onlyLeft && items.length > 0 && items.every((i) => i.done) ? "都做完了" : "";
}
