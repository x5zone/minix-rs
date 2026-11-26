# Step 14 — 全篇 review

> Gate（complete 自动执行）：`python3 tools/final-view-check.py <doc> --reports <dir>`。
> 六份整篇视角报告只查衔接，不重审冻结章；`SCOPE: SEAM-ONLY` 缺一即无效。
> 完成时逐项填「结论：/证据：/位置：」；空项不得 PASS。证据填实际命令与输出摘要；
> `complete --replay` 会重跑以 python3/bash/cargo/rg/git/./ 开头的证据命令。

- [ ] S14-1 六份整篇报告齐全，`DOC-SHA256` 等于当前正文 | 结论： | 证据： | 位置：
- [ ] S14-2 六份均写 `SCOPE: SEAM-ONLY`，未重审冻结章 | 结论： | 证据： | 位置：
- [ ] S14-3 衔接发现只落相邻章/术语表/主线声明 | 结论： | 证据： | 位置：
- [ ] S14-4 `HARD-REJECTIONS: 0` 且无未批准 defer | 结论： | 证据： | 位置：
