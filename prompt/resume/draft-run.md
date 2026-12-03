# 草稿账本试跑（可选，先用便宜模型把整篇跑一遍）

只在你要求「先用免费/便宜模型预跑」时用。草稿账本里的一切要求与正式账本相同
（首条消息逐字、读回执、报告出处、修复提交、门），只有两处不同：
**不限模型档位**；它的「收敛」**不是完成证据**（作者终审 pass 被拒）。

```bash
# 1. 新账本目录，标记为草稿（有历史的目录会被拒）
python3 -m tools.wf --ledger rewrite-notes/meta/wf/ledger-draft-<篇目> draft-init \
  --note "先用免费模型预跑 <篇目>"

# 2. 之后每条命令都带同一个 --ledger
python3 -m tools.wf --ledger rewrite-notes/meta/wf/ledger-draft-<篇目> next --doc <doc> --json
#    …按 next 给的 action 执行，与正式账本完全一样…

# 3. 草稿账本里跑完（该修的已修、已提交）之后，正式账本从「首次」跑一遍
python3 -m tools.wf next --doc <doc> --json
```

草稿轮的事件即使被并进正式账本，读取时也会整体剔除，不会让正式账本「假收敛」。
