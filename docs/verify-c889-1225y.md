# `done` 怎麼用、打錯編號會怎樣

- `python3 -m todo done 1` 把第 1 筆標成做完，印 `第 1 筆做完了`；編號就是 `python3 -m todo list` 每行最前面的數字，標完再列一次，那一筆會變成 `[x]`。
- 編號不存在時，像沒有第 9 筆卻打 `python3 -m todo done 9`，會印 `沒有第 9 筆`，待辦不會被改到。
- 編號不是數字（像 `python3 -m todo done abc`）或沒給編號（只打 `python3 -m todo done`）時，會印出整份用法，開頭是 `用法：`，待辦也不會被改到。
