# process — Workflow v4 的 14 步流程
> **强制默认**：本文件未标 MUST 的条目为 SHOULD。MUST 条目见 `must-items.tsv` 的 `item_id` 与 `<!-- must: ... -->` 标记；只有 MUST 失败与 P0 计入 `HARD-REJECTIONS`。
<!-- must: D-SCOPE -->

> L1 任务包。按需加载；L0 常驻五条不在此重复。

## 真值优先序

Minix3 C 行为 > 设计契约 > Rust 实现 > 文档 > AI 分析。任何偏离都要说明偏离了什么、为什么。

## 14 步（单篇）

| 步 | 名称 | 产物 | 收敛判据 | 轮次性质 |
|---|---|---|---|---|
| 1 | 划定知识范围 | `meta/scope/<stage>/<doc>.md` | 覆盖主线所需，无遗漏无越界 | 有限 |
| 2 | C 源码事实（fact） | `meta/fact/<stage>/<doc>.md` | 正确（与 C 源一致），不要求文风 | 有限 |
| 3 | Ch1&&Ch2 大纲 | `meta/outline/<stage>/<doc>-ch12.md` | 结构合理（含本质与教学要点） | 有限 |
| 4 | Ch1&&Ch2 正文 | 正式文档 Ch1–Ch2 | 正确 + 可读 | 有限 |
| 5 | Rust 代码撰写 | `os/` 代码 | 与第 6 步同段 | 重点投入 |
| 6 | Rust 代码 + 测试收敛 | `os/` 代码与测试 | 良好设计（CE-01..08 + design-review SOUND） | 重点投入 |
| 7 | Ch3&&Ch4 大纲 | `meta/outline/<stage>/<doc>-ch34.md` | 结构合理 | 有限 |
| 8 | Ch3&&Ch4 正文 | 正式文档 Ch3–Ch4 | 正确（对代码）+ 可读 | 有限 |
| 9 | Ch5 大纲 | `meta/outline/<stage>/<doc>-ch5.md` | 结构合理 | 有限 |
| 10 | Ch5 正文 | 正式文档 Ch5 | 测试真实存在 + 真验证机制 + 可读 | 有限 |
| 11 | Ch6 大纲 | `meta/outline/<stage>/<doc>-ch6.md` | 结构合理 | 有限 |
| 12 | Ch6 正文 | 正式文档 Ch6 | 正确（命令可复现）+ 可读 | 有限 |
| 13 | Ch7 参见 | 正式文档 Ch7 | 一致 + 完整，无大纲 | 一次性 |
| 14 | 全篇 review | 六份整篇视角报告（DOC-SHA256 + SCOPE: SEAM-ONLY）+ 可选相邻章衔接报告 | 只查衔接，不重审冻结章 | 一次性 |

### 文本数据库行（unit）

| unit | 含 step | 内容 |
|---|---|---|
| `scope` | 1 | 知识范围 |
| `fact` | 2 | C 源码事实 |
| `ch12` | 3–4 | **Ch1&&Ch2 一行**：共同大纲 + 正文 |
| `code` | 5–6 | Rust 代码 + 测试 |
| `ch34` | 7–8 | **Ch3&&Ch4 一行**：共同大纲 + 正文 |
| `ch5` | 9–10 | Ch5 一行 |
| `ch6` | 11–12 | Ch6 一行 |
| `ch7` | 13 | Ch7 参见 |
| `full` | 14 | 全篇 review |

step 是行内子步；冻结/失效按 step，文本数据库记账按 unit。Ch1&&Ch2 共用同一批 fact
与 C 源，打包处理；Ch3&&Ch4、Ch5、Ch6 各自一行。

## 冻结与回改

- 上游冻结后不再改动；下游只拿上游摘要 + 本章，不读上游全文。
- **唯一上游回改出口（封闭列表）**：下游发现上游明显错误矛盾，或对主线的重大遗漏。
  回改必须指名、留痕、只定向重做受影响的下游步骤；不得「顺手改一下」。
- 明显错误 = 可被证据直接证伪（与 C 源冲突、自相矛盾）；重大遗漏 = 缺主线上的东西
  导致下游无法成立。非主线细节允许直接读 C 源码，不构成回改理由。
- **fact 是 cache，不是围墙**：主线知识必须命中 fact；未命中先补 fact。非主线细节允许
  直接读 C 源码。
- **旧 draft 与 `meta/design/` 快照只作思路参考**，不作结构契约；新大纲必须重新撰写、
  重新 review、重新收敛。
- 大纲阶段可读全部 fact（fact 是上游产物，不是章正文）；章级正文 review 只拿上游摘要 +
  本章，不读上游全文。第 14 步读全篇，但只查衔接，不逐行重审冻结章。

## 顺序

- 严格按 stage 编号、再按篇编号推进；一篇未完成不开下一篇。
- **第 1 步可省**：若本篇 scope 已存在并审定，用该文件作 artifact 直接冻结 step 1，
  不必重跑 rerank。没有 `doc_rerank_*` 的 stage，在 scope 的「rerank 来源」写
  「无（理由）」。
- D00（stage 概览）在该 stage 收尾时才写；`--d00` 是作者的显式声明，`workflow-run` 不自动
  判定 stage 是否收尾。D00 的审查可引用前面所有篇的结论。
- 代码冻结：第 6 步完成后 `freeze-code` 记录文件指纹；写 Ch3–Ch6 期间不得改代码。
  `start` 在第 7 步起比对指纹，代码变了就拒绝；改代码只作废 `doc_code_ref` 命中的步骤。

## 零欠账（R-3）

- 不允许新增 defer / TODO。`finding.status=deferred-unapproved` 不得使步骤 frozen。
- 唯一例外是作者亲笔 `defer-approved`：必须带 decision / until / consequence 三要素，
  且到期未完成自动回到阻断项。
- 每步 `complete` 检查该步是否新增未批准延期；有则拒绝冻结。

## 轮次

- 第 5–6 步不设数值上限，但设停止判据：任一轮零新增有效结论即停并报告。
- 其余步骤有限轮次；每轮必须事前声明 `expected_new_info`，并登记至少一条机器可读代理
  （新根因 ID / 新 `[symbol](path)` / 推翻已采纳决策），完成后记 `new_info_hit`。
- `new_info_hit=no`：停止继续循环，`doc_step.status=stopped`；下一步不得 start，
  只能 `--reopen --reason` 重新开始。不再写成 frozen。
- `doc_step` 是轮次状态的唯一源；`review-cost.py round-cost` 只记成本与代理量，不判定状态。
- 三条代理量（新根因 ID / 新 `[symbol](path)` / 推翻已采纳决策）由主对话判定；工具记录类型
  与命中，不自动提取。`new_info_hit=yes/partial` 必须给 `--new-info-evidence`，文件内
  至少命中一条已登记代理量；只填 `yes` 不再能冻结。

## 出版与作者阅读

- DP/CP 出版门在准备 CONVERGED 时跑（`triggers/publication.md` 与
  `doc-publication-check.py`/`code-publication-check.py`）；14 步冻结不代替出版验收。
- 作者阅读是**最终终态**，只允许在「14 步全部完成（frozen / completed-waived）、
  **全严重级 open=0**、无未批准 defer、
  各语义步有真实 dispatch-result 报告 + me-agent 预审 PROCEED、并按 unit 追认完成」之后发生。
  登记前必须先过 `python3 tools/workflow-run.py author-read-eligibility --doc ... --stage ... --author-evidence <gpg:<commit>|session:<message-id>>`
  （me-agent 只读自查用 `--delegated`）；
  任何一步未达成都拒绝登记 PASS 或 VETO（`cmd_author_read` 机械拦）。
  **禁止在中间步骤要求作者阅读或对半成品求 author-pass**——中途的读者验证由 beginner-me / 编辑 / 学生等
  派发报告承担；作者只在成品可信、流程收敛后读一次。
  `workflow-run author-read --result pass|veto|not-read --author-evidence <gpg:<commit>|session:<message-id>> --note <读者记录>` 写 `review_event`；
  `VETO` 追加 open P0，阻断出版，但不改写已完成的 step 14。
- 作者阅读期间的文句润色不触发 `invalidate`；作者声明为实质变更时才失效。

## 设计决策留存

- Ch3 的设计备选与否决理由记 `decision`：`source=designer`、`status=proposed`，
  带证据锚点；作者裁决后改 `source=author`、`status=active`。
- 设计决策不是正文的流水账；正文只讲取舍，证据留在锚点。

## 派发（R-2）

- 读源码、读章节、核对事实、找反例、符号追踪 → subagent。
- 单章可读性、单函数设计、单段诊断 → subagent。
- 跨章一致性、术语统一、衔接审查 → 专职 subagent。
- P0/P1 定级、冲突消解、DoD 判定、**修复**、正文撰写 → 主对话。
- 派发输入包四项必填：本任务在全篇中的位置、前一单元结论、相关术语表、已裁决事项清单。
  缺任一项视为无效派发。回报每条 ≤100 字，字段 `id/location/severity/rule/evidence/one_line_fix`。

## 证据

- 没有命令与输出的「已完成」一律作废。
- **门禁没有豁免开关。**（唯一例外是两条「已知存量基线」，它们不是跳过检查，而是显式登记的历史欠账：`doc-style-lint` 的 style-baseline/*.allow——每个 .allow 必须有 defer-approved finding 与四要素；`skip-audit --baseline`——需作者令牌写入、只压历史项不压新增。除此之外不存在任何「带署名/理由即可跳过」的参数。） 机械门在 `complete` 时无条件执行；不存在任何
  「带署名/理由即可跳过」的参数。作者的授权边界是「代签 = 承认 AI 已完成的工作」，
  不是「跳过工作」。无人值守时的合法路径是代签（`ratify --delegated` →
  `completed-waived` + 追认队列 → 作者逐条复核），它保留全部机械门，只改变「谁验收」。
- 机械门：`--self-test` 或夹具重放；事实断言带 `[symbol](path)`；行号只允许工具派生。
