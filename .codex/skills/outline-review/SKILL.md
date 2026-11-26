---
name: outline-review
description: 大纲审查入口。检查大纲五字段（讲什么/学会什么/代码锚点/教学要点/本质）与三视角 gate（instructional-outline + editor-outline + reader-b 3/3）。用户说「大纲 review」「大纲收敛」「检查组织结构」时使用。
---
# outline-review

## 加载

- `python3 tools/rule-inject.py --layer all --task outline-review --trigger chapter-contract`。
- 模板：`prompt/review-rules/outline-template.md`；brief：`prompt/briefs/instructional-outline.md`、
  `editor-outline.md`、`reader-b.md`。

## 输入边界

- 只读本章大纲、全部 fact、本篇主线声明；禁读正文、代码、其他章大纲。
- reader-b 盲重建阶段只给「全篇本质 + 章知识点清单」，不给节序。

## 判据

- 五字段齐全；代码锚点是 `[symbol](path)`（Ch1 可写「无」）。
- 三份报告都 `STRUCTURE-VERDICT: SOUND`（reader-b 为 `VERDICT: PASS`）、
  `HARD-REJECTIONS: 0`、`INPUT-SHA256` 等于大纲 sha。
- 每条发现带节号 + 违反的结构原则 + 一句修法；没有节号的总体评价视为空话。
- 判 SOUND 也要给一条最强结构风险 + 为什么仍成立。
- reader-b 重建与大纲一致时，必须写明实际检验的依赖边；
  写不出依赖边则报告无效。该标记只是方法自检，不承担判据。

## 工具

- 五字段：`python3 tools/outline-contract-check.py <outline>`
- brief schema：`python3 tools/chapter-brief-check.py prompt/briefs`
- 架构对照语义同一：instructional 大纲版的必判项。

## 冻结

大纲收敛后冻结；正文据以撰写；大纲未收敛不得写正文（R-14）。
