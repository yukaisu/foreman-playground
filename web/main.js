// 畫面：讀 repo 根目錄的 todo.json，照 app.js 排好、篩好畫出來。
import { countLine, sortItems, visibleItems } from "./app.js";

async function load() {
  const res = await fetch("../todo.json");
  if (!res.ok) return [];
  return res.json();
}

const items = sortItems(await load());
document.getElementById("count").textContent = countLine(items);
const box = document.getElementById("only-left");
box.checked = false; // 每次打開都是沒勾、列全部
const list = document.getElementById("list");

function render() {
  list.replaceChildren();
  for (const item of visibleItems(items, box.checked)) {
    const li = document.createElement("li");
    li.textContent = item.text;
    if (item.done) li.className = "done";
    list.append(li);
  }
}

box.addEventListener("change", render);
render();
