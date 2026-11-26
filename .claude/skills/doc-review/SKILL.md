---
name: doc-review
description: 文档审查入口（正式教程章 Ch1–Ch7）。用于审阅一章或一篇文档的可读性、结构、事实与锚点、文风；加载 L0 + doc-review + style + 六视角 brief。用户说「审阅这篇文档」「检查这一章」「文档 review」时使用。
---
# doc-review

## 加载

- `python3 tools/rule-inject.py --layer all --task doc-review --trigger chapter-contract`
- 另读 `prompt/review-rules/style.md`（文风宪法）与 `prompt/briefs/` 的六份章级 brief。
- 大纲审查走 `outline-review`，不要混用章级 TR 判据。

## 输入边界

- 章级 reviewer 只拿本章切片、本章契约、上一章一页回顾、scope 本章条目、本篇主线声明；
  不读整篇、源码、其他面板、历史评审。
- 整篇 review 只查衔接：跨章重复定义、术语漂移、章间过渡、指针落空、摘要↔原文不一致；
  不逐行重审冻结章。

## 工具

- 引文对账：`python3 tools/doc-citation-check.py <doc>`
- 符号漂移：`bash tools/doc-symbol-drift.sh <doc>`
- 关联代码：`bash tools/doc-code-map.sh --check <doc>`
- 锚点：`bash tools/anchor-resolve.sh --check <doc>`、`python3 tools/anchor-zero-check.py <doc>`
- 文风：`bash tools/doc-style-lint.sh <doc>`（SL-12 禁用词）
- 构件：`bash tools/doc-code-density-check.sh --components <doc>`
- rubric：`python3 tools/tutorial-rubric-check.py <doc>`
- 大纲合同：`python3 tools/outline-contract-check.py <outline>`
- 章节 brief：`python3 tools/chapter-brief-check.py prompt/briefs`

## 判据

- 结构按章型（见 `doc-review.md` 与 `triggers/chapter-contract.md`）；最小示例全删、
  失败对照仅 Ch3、小结逐章、术语行内。
- TR-0 章首段必须是散文；目录复述/跨章重复判红。
- 中文惯用法：SL-12 机械阻断 + editor brief 兜底；每条 HARD 必须给替代建议。
- 事实断言带 `[symbol](path)`；旧 `path:symbol` 兼容；行号只允许工具派生。
- 出版标准见 `triggers/publication.md`；机械通过不等于读者验收。

## 输出

每条发现：`id / location / severity / rule / evidence / one_line_fix`，≤100 字。
