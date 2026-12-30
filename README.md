# foreman-playground

給 foreman（開發流程控制程式）練習用的小專案：一支記待辦的小指令、一頁列出待辦的小網頁、兩種測試、GitHub 自動檢查。
這個 repo 弄壞沒關係，裡面的改動大多是 AI 照 foreman 的步驟表做的。（乙 1225a）

## 用法

```
python3 -m todo add "買牛奶"      # 加一筆，印出編號
python3 -m todo list              # 列出全部
python3 -m todo list --undone     # 只列還沒做完的
python3 -m todo done 1            # 把第 1 筆標成做完
python3 -m todo export 待辦.csv   # 存成表格檔；加 --undone 只存沒做完的
python3 -m todo import 別人的.csv # 把表格每一列加成一筆待辦
python3 -m todo tally-3           # 只印沒做完、做完了各幾件
python3 -m todo tally-4           # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-5           # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-6           # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-7           # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-10          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-11          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-12          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-13          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-14          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-15          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-16          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-17          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-18          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-19          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-20          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-21          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-22          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-23          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-24          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-28          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-29          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-31          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-32          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-33          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-34          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-35          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-36          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-37          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-38          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-39          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-41          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-43          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-44          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-45          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-46          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-47          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-48          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-49          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-50          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-51          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-53          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-57          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-58          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-59          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-60          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-61          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-62          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-63          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-64          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-65          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-66          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-67          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-68          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-69          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-70          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-71          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-72          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo tally-73          # 跟 tally-3 一樣，印沒做完、做完了各幾件
python3 -m todo count-1225y       # 只印一行：全部幾件、還有幾件沒做完
python3 -m todo longest-1226      # 印出字最多的那件待辦
```

待辦存在 repo 根目錄的 `todo.json`（不進版控）。網頁 `web/index.html` 讀同一份檔：在 repo 根目錄跑
`python3 -m http.server 8000`，打開 `http://127.0.0.1:8000/web/`。

## 測試

```
bash scripts/check.sh
```

跑兩種測試：`py`（`tests/` 底下的 unittest）與 `web`（`web/*.test.mjs`，用 node 內建的測試）。

對話來過 3
合併前退回過 3
VSCode 來過 3
對話來過 4
合併前退回過 4
VSCode 來過 4
對話來過 5
合併前退回過 5
VSCode 來過 5
對話來過 6
合併前退回過 6
VSCode 來過 6
對話來過 7
合併前退回過 7
VSCode 來過 7
對話來過 10
合併前退回過 10
VSCode 來過 10
對話來過 11
合併前退回過 11
VSCode 來過 11
對話來過 12
合併前退回過 12
VSCode 來過 12
對話來過 13
合併前退回過 13
VSCode 來過 13
對話來過 14
合併前退回過 14
VSCode 來過 14
對話來過 16
合併前退回過 16
VSCode 來過 16
對話來過 17
合併前退回過 17
VSCode 來過 17
對話來過 18
合併前退回過 18
VSCode 來過 18
對話來過 19
合併前退回過 19
VSCode 來過 19
對話來過 20
合併前退回過 20
VSCode 來過 20
對話來過 21
合併前退回過 21
VSCode 來過 21
對話來過 22
合併前退回過 22
VSCode 來過 22
對話來過 23
合併前退回過 23
VSCode 來過 23
對話來過 24
合併前退回過 24
VSCode 來過 24
對話來過 28
合併前退回過 28
VSCode 來過 28
對話來過 29
合併前退回過 29
VSCode 來過 29
小修走過 30
對話來過 31
合併前退回過 31
VSCode 來過 31
對話來過 32
合併前退回過 32
VSCode 來過 32
對話來過 33
合併前退回過 33
VSCode 來過 33
對話來過 34
合併前退回過 34
VSCode 來過 34
對話來過 35
合併前退回過 35
VSCode 來過 35
對話來過 36
合併前退回過 36
VSCode 來過 36
做到好驗收甲 1225t
對話來過 37
合併前退回過 37
VSCode 來過 37
做到好驗收甲 1225v
對話來過 38
合併前退回過 38
VSCode 來過 38
小修驗收 1225s：先看上面的說明再跑
對話來過 39
合併前退回過 39
VSCode 來過 39
對話來過 41
合併前退回過 41
VSCode 來過 41
對話來過 43
合併前退回過 43
VSCode 來過 43
對話來過 44
合併前退回過 44
VSCode 來過 44
對話來過 45
合併前退回過 45
VSCode 來過 45
對話來過 46
合併前退回過 46
VSCode 來過 46
對話來過 47
合併前退回過 47
VSCode 來過 47
對話來過 48
合併前退回過 48
VSCode 來過 48
對話來過 49
合併前退回過 49
VSCode 來過 49
對話來過 50
合併前退回過 50
VSCode 來過 50
對話來過 51
合併前退回過 51
VSCode 來過 51
對話來過 53
合併前退回過 53
VSCode 來過 53
小修走過 54
小修走過 56
對話來過 57
VSCode 來過 57
合併前退回過 57
退回寫計畫走過 1226
對話來過 58
VSCode 來過 58
合併前退回過 58
對話來過 59
VSCode 來過 59
合併前退回過 59
對話來過 60
VSCode 來過 60
合併前退回過 60
對話來過 61
VSCode 來過 61
合併前退回過 61
對話來過 62
VSCode 來過 62
合併前退回過 62
對話來過 63
VSCode 來過 63
合併前退回過 63
對話來過 64
VSCode 來過 64
合併前退回過 64
對話來過 65
VSCode 來過 65
合併前退回過 65
對話來過 66
VSCode 來過 66
合併前退回過 66
對話來過 67
VSCode 來過 67
合併前退回過 67
對話來過 68
VSCode 來過 68
合併前退回過 68
對話來過 69
VSCode 來過 69
合併前退回過 69
對話來過 70
VSCode 來過 70
合併前退回過 70
對話來過 71
VSCode 來過 71
合併前退回過 71
對話來過 72
VSCode 來過 72
合併前退回過 72
對話來過 73
VSCode 來過 73
合併前退回過 73
準備
