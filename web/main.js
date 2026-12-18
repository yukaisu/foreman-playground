// 畫面：讀 repo 根目錄的 todo.json，照 app.js 排好畫出來。
import { countLine, sortItems } from "./app.js";

async function load() {
  const res = await fetch("../todo.json");
  if (!res.ok) return [];
  return res.json();
}

const items = sortItems(await load());
document.getElementById("count").textContent = countLine(items);
const list = document.getElementById("list");
for (const item of items) {
  const li = document.createElement("li");
  li.textContent = item.text;
  if (item.done) li.className = "done";
  list.append(li);
}
