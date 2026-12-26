// 畫面：讀 repo 根目錄的 todo.json，照 app.js 排好、篩好畫出來。
import { countLine, foundLine, searchItems, sortItems, tallyLines, visibleItems } from "./app.js";

async function load() {
  const res = await fetch("../todo.json");
  if (!res.ok) return [];
  return res.json();
}

const items = sortItems(await load());
document.getElementById("count").textContent = countLine(items);
const [undoneLine, doneLine] = tallyLines(items); // 算的是全部待辦，搜尋、打勾時不變
document.getElementById("tally-lines").replaceChildren(undoneLine, document.createElement("br"), doneLine);
document.getElementById("tally-52-lines").replaceChildren(undoneLine, document.createElement("br"), doneLine);
const box = document.getElementById("only-left");
box.checked = false; // 每次打開都是沒勾、列全部
const search = document.getElementById("search");
search.value = ""; // 每次打開搜尋框都是空的
const found = document.getElementById("found");
const list = document.getElementById("list");

function render() {
  const shown = searchItems(visibleItems(items, box.checked), search.value);
  found.textContent = foundLine(shown, search.value);
  found.hidden = found.textContent === "";
  list.replaceChildren();
  for (const item of shown) {
    const li = document.createElement("li");
    li.textContent = item.text;
    if (item.done) li.className = "done";
    list.append(li);
  }
}

box.addEventListener("change", render);
search.addEventListener("input", render);
render();
