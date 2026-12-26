# 一件待辦都沒有時 `list` 會印什麼

- 打 `python3 -m todo list`，只會印 `沒有待辦` 這一行，不印總數那行；這是正常的，不是壞掉。
- 加上 `--undone`（`python3 -m todo list --undone`）也一樣，只印 `沒有待辦`。
- 待辦全做完不算一件都沒有：這時打 `python3 -m todo list --undone`，印的是總數，像 `共 1 件，還有 0 件沒做完`。
