# outline-review — 大纲审查 L1 任务包
> **强制默认**：本文件未标 MUST 的条目为 SHOULD。MUST 条目见 `must-items.tsv` 的 `item_id` 与 `<!-- must: ... -->` 标记；只有 MUST 失败与 P0 计入 `HARD-REJECTIONS`。

> 按需加载。适用：`meta/outline/<stage>/*.md` 的撰写与审查。

## 五字段

每节必须有：讲什么、学会什么、代码锚点（`[symbol](path)`；Ch1 可写「无」）、教学要点。
全篇顶部必须有「本质 / 大纲原则」。模板见 `outline-template.md`；缺字段由
`tools/outline-contract-check.py` 拦截。

## 三视角 3/3

- `instructional-outline`：概念依赖图、节序、章末掌握物、工作记忆负荷、悬空/幽灵概念、
  三架构对照的语义同一。
- `editor-outline`：节的范围/重复/越界、「不是参考手册」的结构信号、教学要点可执行性。
- `reader-b`：盲重建 + 节序对比 + 大纲读者问句 + 越界清单；附加报告，不计入正文 6/6。

通过条件：三份报告都 `STRUCTURE-VERDICT: SOUND`（reader-b 为 `VERDICT: PASS`）、
`HARD-REJECTIONS: 0`、`INPUT-SHA256` 等于大纲 sha。任一份不满足即不冻结；
大纲改后 sha 变，三份全部重跑。

## min-content

- 每条发现必须带节号（`ChN.M` / `§N.M`）+ 违反的结构原则 + 一句修法。
- 没有节号的总体评价（「结构合理」「层次清晰」「建议优化」）视为空话，整份报告无效。
- 判 SOUND 也必须给一条「检查过的最强结构风险 + 为什么仍成立」，至少带一个节号。

## 输入边界

- 只读本章大纲、全部 fact、本篇主线声明；禁读正文、代码、其他章大纲。
- reader-b 的盲重建阶段只读「全篇本质 + 章知识点清单」，不给节序。
- 重建与大纲一致时，必须写明实际检验的依赖边（`ChN.M → ChN.M`）；
  写不出依赖边则报告无效。

## 冻结

大纲收敛后冻结；正文据以撰写；大纲未收敛不得写正文（R-14）。
正文阶段发现「对主线的重大遗漏」才允许定向回改大纲，必须指名并留痕。
