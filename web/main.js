// 畫面：讀 repo 根目錄的 todo.json，照 app.js 排好畫出來。
import { countLine, emptyNote, sortItems, visibleItems } from "./app.js";

async function load() {
  const res = await fetch("../todo.json");
  if (!res.ok) return [];
  return res.json();
}

const items = sortItems(await load());
// 數字照全部算，不管有沒有勾；所以只在載入時算一次，不放進 render()。
document.getElementById("count").textContent = countLine(items);
const list = document.getElementById("list");
const toggle = document.getElementById("only-left");

/** 照勾選框目前的狀態重畫清單。 */
function render() {
  list.replaceChildren();
  for (const item of visibleItems(items, toggle.checked)) {
    const li = document.createElement("li");
    li.textContent = item.text;
    if (item.done) li.className = "done";
    list.append(li);
  }
  const note = emptyNote(items, toggle.checked);
  if (note) {
    const li = document.createElement("li");
    li.className = "empty";
    li.textContent = note;
    list.append(li);
  }
}

toggle.addEventListener("change", render);
render();
