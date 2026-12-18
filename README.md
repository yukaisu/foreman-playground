# foreman-playground

給 foreman（開發流程控制程式）練習用的小專案：一支記待辦的小指令、一頁列出待辦的小網頁、兩種測試、GitHub 自動檢查。
這個 repo 弄壞沒關係，裡面的改動大多是 AI 照 foreman 的步驟表做的。

## 用法

```
python3 -m todo add "買牛奶"      # 加一筆，印出編號
python3 -m todo list              # 列出全部
python3 -m todo done 1            # 把第 1 筆標成做完
python3 -m todo export 待辦.csv           # 全部存成 CSV（Excel 打得開）
python3 -m todo export 待辦.csv --undone  # 只存還沒做完的
python3 -m todo import 名單.csv           # 把 CSV 裡的每一列加成一筆新待辦
```

匯出的檔有三欄：編號、內容、做完了（「是」或「否」），用 UTF-8 加 BOM 存，Excel 和 Google 試算表打開中文不會亂碼。檔名已經有檔會直接蓋過去。

匯入的規則：
- 第一行一律當標題，不會加成待辦。檔沒有標題行的話，第一筆會被當成標題跳過。
- 待辦內容抓標題叫「內容」的那一欄；沒有這欄就拿第一欄。內容空白的列跳過。
- 「做完了」欄是「是」就算做完；其他字、空白，或沒有這欄，都算沒做完。
- 檔裡的「編號」不採用，一律接在現有最後一號後面。
- 一律加成新的，不檢查重複：同一個檔匯兩次會多出兩份。
- UTF-8 和 Big5 存的檔都讀得懂。從 Excel 存檔時，請另存成「CSV UTF-8」最保險。

待辦存在 repo 根目錄的 `todo.json`（不進版控）。網頁 `web/index.html` 讀同一份檔：在 repo 根目錄跑
`python3 -m http.server 8000`，打開 `http://127.0.0.1:8000/web/`。

## 測試

```
bash scripts/check.sh
```

跑兩種測試：`py`（`tests/` 底下的 unittest）與 `web`（`web/*.test.mjs`，用 node 內建的測試）。
