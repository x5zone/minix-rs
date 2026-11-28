# Workflow 重构执行台账

> **性质**：本次重构的执行记录，不是规则，不参与任何门禁判定。
> **输入**：`WORKFLOW-REFACTOR-PLAN.md`（主输入）、`WORKFLOW-REFACTOR-DIALOGUE.md`（最高真值源）、
> `WORKFLOW-REFACTOR-PENDING.md`、`WORKFLOW-REFACTOR-REVIEWS.md`、`WORKFLOW-REFACTOR-KICKOFF.md`。
> **真值优先序**：DIALOGUE > PLAN 第一部分 > PLAN 第二部分 > 旧 workflow。
> **分支**：`workflow-refactor-v4`（从 `rewrite` 切出；不自动 commit/push）。

## 范围修正（作者 2026-11-25）

> **范围注意（2026-11-26 夜间迭代补注）**：下述「D01 跑通 14 步不在本次范围」仅指
> 2026-11-25 的 workflow 重构收口那一轮，不约束后续把 D01 当实验场的真实使用
> （夜间 Phase B）。读到「不启动 workflow-run / 不写 doc_step」时，按该次重构的语境理解，
> 不要据此拒绝后续实验。本文件是过程材料，不是规则。

作者明确：本次要完成整个 workflow，但 **D01 跑通 14 步与轨迹记录不属于本次**；那是
workflow 完成后的后验数据，另行安排。因此：

- 本次执行 P0 → P1 → P2 → P3 → P5 → 三轮回归。
- P3 完成标志从 KICKOFF/PLAN 2.6.1 的「D01 走完 14 步」改为「14 步编排器在夹具上 dry-run 跑通」。
- 对 D01 只做只读工具读数（P2 的 rubric/style 校准），不启动 `workflow-run`，不写 `doc_step`。
- P4（按新流程重做 D01）不在本次范围。

## 阶段状态

| 阶段 | 状态 | 证据 |
|---|---|---|
| P0 归档 | 完成 | §P0 |
| P1 地基 | 完成 | §P1 |
| P2 工具链 | 完成 | §P2 |
| P3 流程 | 完成 | §P3 |
| P5 对账 | 完成 | §P5 |
| 三轮回归 | 收口 CONDITIONAL：机械门全绿；9 项作者裁决已落地（2026-11-28） | §R1–§R3 |

## P0 归档（完成）

### 移动清单（`git mv`，暂存重命名 69 项）

| 来源 | 归档位置 | 文件/链接数 |
|---|---|---|
| `prompt/review-rules/` | `prompt/_archive-v3/review-rules/` | 17 |
| `prompt/skill/` | `prompt/_archive-v3/skill/` | 19 |
| `prompt/README.md` | `prompt/_archive-v3/README.md` | 1 |
| `prompt/EXECUTE-D01-D06-CONVERGENCE.md` | `prompt/_archive-v3/` | 1 |
| `prompt/WORKFLOW-ADVICE-ARCHIVE.md` | `prompt/_archive-v3/` | 1 |
| `prompt/WORKFLOW-OPEN-ITEMS.md` | `prompt/_archive-v3/` | 1 |
| `.claude/rules/` 三份 | `prompt/_archive-v3/runtime/claude-rules/` | 3 |
| `.claude/skills/` 派生件 | `prompt/_archive-v3/runtime/claude-skills/` | 2 |
| `.codex/skills/` 派生件 | `prompt/_archive-v3/runtime/codex-skills/` | 11 |
| `.trae/skills/` 派生件 | `prompt/_archive-v3/runtime/trae-skills/` | 12 |
| `.agents/skills/review-loop` | `prompt/_archive-v3/runtime/agents-skills/review-loop/` | 1（链接） |

`.agents/skills/{code-excellence,full-review,style-bible,style-fix,test-audit,todo-fix}`
六个符号链接已重定向到 `../../prompt/_archive-v3/skill/cmds/<name>`，解析正常。

### 保留清单

- `prompt/me.md`（P2 修第 8 行悬空「§9」引用）。
- `prompt/review-panel-chapters/`（CI 169–170 直接调用；已加 `.legacy` 非 `.md` 标记，
  避免被 `chapter-brief-check.py` 当作 brief）。
- `prompt/resources/`（外部素材，只读）。
- `prompt/WORKFLOW-REFACTOR-{PLAN,DIALOGUE,PENDING,REVIEWS,KICKOFF}.md` 五份。
- `AGENTS.md`：顶部加过渡横幅；旧路由表在 P3 重写前声明不可用。

### 过渡补丁

- `AGENTS.md` 顶部新增「⛔ 过渡期导航（workflow-refactor-v4，P0–P3）」横幅，明确旧规则已入
  `prompt/_archive-v3/`，旧必读表不可用。
- `.github/workflows/rules-consistency.yml` 的 `gates` job 加临时守卫
  `if: ${{ github.ref_name != 'workflow-refactor-v4' }}`（第 63 行注释 `TEMPORARY`）。
  `publication-gates` 保留运行。合并前删除守卫并重放全门。

### 验收读数

- 归档计数：review-rules 17 / skill 19 / claude-rules 3 / claude-skills 2 /
  codex-skills 11 / trae-skills 12 / agents-skills 1。
- 暂存重命名：`git diff --cached --summary -M | grep -c rename` = **69**。
- `prompt/` 顶层：五份 `WORKFLOW-REFACTOR-*.md`、`_archive-v3/`、`me.md`、`resources/`、
  `review-panel-chapters/`。
- 六个 `.agents` 符号链接均解析到存在的 `SKILL.md`。
- `find prompt/_archive-v3 -xtype l` = 0（归档内无断链）。
- 仍读旧路径的运行时门：`check-review-rules.sh`、`generate-derived-skills.sh`、
  `lint-review-rules.sh`（已知，P3 重写；CI 已临时停用）。
- 旧路径文本残留（非运行时）：`AGENTS.md` 旧路由表（P3 重写）、
  `tools/{anchor-migrate,anchor-resolve,chapter-contract-check,doc-style-lint,outline-contract-check,review-units,tutorial-rubric-check}.{sh,py}`
  的注释/docstring、`.claude/settings.local.json`；均记录在案。

### 已知中间态

- 三个一致性门在分支上必红，已由 CI 守卫停用；P3 重写后恢复。
- `.claude/skills`、`.codex/skills`、`.trae/skills` 目录已空；P3 重新生成新技能。
- `.agents/skills` 保留六个指向归档的链接，供过渡期查旧内容；P3 指向新 `prompt/skill/`。
- `AGENTS.md` 旧路由表仍在，但顶部横幅明确不可用；P3 全量重写为路由器。

## P1 地基（完成）

### L0 与注入器

- `prompt/review-rules/L0.md`：五条（真值优先序 / 第一原则双域条款 / 执行模型 /
  锚点纪律 / fix-guard 动手前五件事）。实测 769 字符，粗估 328 token（≤600）。
- `tools/rule-inject.py`：`--layer L0|L1|L2|all`、`--task`、`--trigger`、`--manifest`、
  `--check`、`--self-test`；缺任务包/条件包时退出并指名缺失文件与加载入口。
- 验收：`python3 tools/rule-inject.py --self-test` → `SELF-TEST OK rule-inject`；
  `--check` → `OK L0 prompt/review-rules/L0.md tokens≈328`；`--layer L0 --manifest`
  输出 workflow_version=4.0 与文件 sha256。

### 七表账本

- `rewrite-notes/meta/db/`：`doc_step`、`code_file`、`doc_code_ref`、`review_event`、
  `finding`、`step_dep`、`decision` 七张 CSV；`schema.sql`、`README.md`、
  `migration-report.md`。
- `tools/workflow-ledger.py`：`init`、`append`、`query`、`affected`、`check`、`migrate`、
  `--self-test`。写入走「读全量 → union 新行 → COPY 整体写出」；查询用 DuckDB 视图。
- 验收：`init --force` → `init OK ...（7 表；step_dep 已种）`；
  `--self-test` → `SELF-TEST OK workflow-ledger`；`check` → `check OK 7 表`。

### 迁移与冲突扫描

| 来源 | 目标 | 行数 | 说明 |
|---|---|---|---|
| `meta/review/events.csv` | `review_event` | 360（数据行） | 源为 CRLF，DuckDB 嗅探失败；一次性用标准库 csv 读入，写出仍经 DuckDB |
| `todo-ledger/{01-stage-kernel,02-stage-vm,coordination}.yaml` | `finding` | 115（40+28+47） | status `defer-approved` 映射为 `deferred-approved`；保留 refs 语义 |
| `DECISIONS.md` | `decision` | 123（12 条散文 + 111 条八字段表） | 三条表行含未转义 `|`（D-065/072/077），按 scope 单元格定位分界 |
| v4 裁决 | `decision` | 7 | SL-12 / 术语 WARN / editor 惯用法 / 范围 / 三处 me-agent provisional |
| 合计 | `decision` | 130 | `D-005` 标 `superseded`，`superseded_by=WORKFLOW-v4-SL-12` |

- `step_dep`：14 个上游条目展开为 21 条边，`doc_id='*'` 作全局模板。
- `check` 覆盖：表头、状态枚举、步骤 1–14 越界、`deferred-approved` 四要素、
  `deferred-unapproved` 不得 frozen、`superseded` 必须有 `superseded_by`、
  `doc_code_ref` 代码路径存在、四张表重复键。

### 目录与版本

- 新 `prompt/README.md`；`prompt/VERSION`=4.0。
- `rewrite-notes/meta/{scope,fact,outline,db}/README.md` 建好，字段与收敛判据写明。

### 已知中间态

- P2 的 L1/L2 任务包、briefs、checklists 尚未落；`rule-inject --task` 现在会按设计
  报缺并指名路径，P2/P3 补齐。
- `decision` 表中 D-122/123/124 是 D01 历史 rewrite-exception，保留为历史裁决；
  与本次「不做 D01 跑通」的范围裁决不冲突。

## P2 工具链（完成）

### 一次工具小步：TR-0/3/4/5/6 + SL-12

- `tools/tutorial-rubric-check.py` 重写：TR-0 删 `#### 问题入口` 标签通路，加目录复述
  （单段 ≥3 个节号）与跨章 LCS ≥20 字两条负例；TR-3 移出强制集；TR-4 只对 Ch3；
  TR-5/TR-6 降 WARN。自测覆盖 good / no_components / bad_opening / bad_dir / bad_ch3 / bad_dup。
- `tools/doc-style-lint.sh` 加 SL-12（error）：读 `prompt/review-rules/forbidden-words.tsv`
  （腿、接缝、射程、关在低地址）；`--diff` 增量阻断、存量报告；自测含 SL-12 正反例。
- 词表 `prompt/review-rules/forbidden-words.tsv` 两列，加词不改脚本。

### 其余 P2 装置

| 装置 | 工具 | 自测 |
|---|---|---|
| 失效传播 | `workflow-ledger.py affected` | 改代码只 stale 引用它的步骤，按 `step_dep` 递归 |
| 断言集合 | `tools/assertion-set.py` | 纯改写不失效；数字/结论词/锚点变化失效 |
| 零锚点 | `tools/anchor-zero-check.py` | 零锚点文档拦截；有锚点文档通过 |
| Ch5 测试断言 | `tools/test-claim-check.py` | 只调用不断言、缺测试函数拦截 |
| 构件按章 | `doc-code-density-check.sh --components` | 前置概念/最小示例/失败对照位置检查 |
| 大纲五字段 | `tools/outline-contract-check.py` | 缺字段/缺本质/占位锚点拦截；表格形态通过 |
| 引用作废 | `tools/rule-citation-check.py` | 未注入引用、RULE-SHA 不符拦截 |
| 轮次元数据 | `review-cost.py round-cost` | 缺事前声明 FAIL；`new_info_hit=no` 打印 STOP |
| me.md §9 | 文本修正 | `grep -n '§9' prompt/me.md` 零命中 |

### D01 / draft05 校准读数（`tmp/workflow-refactor/readings/`）

| 读数 | D01 | draft05 |
|---|---|---|
| rubric（新 TR） | 6 章缺项、14 WARN；TR-0 章首段缺失 | 3 章缺项；TR-0 因章首直接进 `###` 而红 |
| SL-12 | 164 行命中；原始「腿」252、「接缝」11 | 0 命中 |
| 构件按章 | 17 FAIL（前置概念/最小示例/失败对照旧形态） | 0 FAIL |
| 零锚点 | 70 节 / 81 锚 / 0 FAIL / 10 WARN | 43 节 / 18 锚 / 0 FAIL / 10 WARN |
| Ch5 测试断言 | FAIL（旧表头「不变量/宿主证据」） | FAIL（旧表头「文件/测试数」） |

D01 的红是「尚未按新需求改造」，不是工具缺陷；draft05 的 TR-0 红说明新的章首段要求
需要在后验重做时补一段章首散文。

### Briefs

- `prompt/briefs/`：六份章级 + reader-b + instructional-outline + editor-outline +
  summary-verifier + transition + README。
- reader-b 按 me-agent 裁决改五处：输入含 outline、`HARD-REJECTIONS: <n>`、
  输出用节号、加「大纲读者问句」、加盲重建；`RECONSTRUCTION-TRIVIAL` 仅作方法自检标记，
  不承担判据（见 PLAN §2.11.3）。
- 三项跨篇判据：instructional「架构对照点明语义同一」；editor「不是参考手册」+ 中文惯用法
  HARD（必须给替代建议）；全部六视角「先读主线声明再判详略」。
- `chapter-brief-check.py` 扩展大纲 brief 头（`STRUCTURE-VERDICT`），检查
  `prompt/briefs` 与旧目录均 PASS。

## P3 流程与规则（完成）

### 14 步编排器

- `tools/workflow-run.py`：`start/complete/status/next/invalidate/dispatch/inject`。
  强制上游冻结（`step_dep`）、一篇一篇推进（`--allow-parallel`/`--d00` 例外）、
  checklist 无空项、未批准 defer 拒绝冻结、`new_info_hit=no` 打印 STOP、
  代码失效只 stale 受影响步骤、引用作废扫描、dispatch 输入包四项校验。
- 自测：夹具 14 步全部 frozen；越序 start 拦截；deferred-unapproved 拒绝冻结；
  改 `os/kernel/src/lib.rs` 只 stale step 8/13/14，step 7 保持 frozen。
- checklist：`prompt/review-rules/checklists/step-01..14.md`，每项「结论/证据/位置」。

### 规则树、技能、路由器

- L1：`prompt/review-rules/{doc-review,code-review,test-audit,outline-review,style,process}.md`；
  L2：`triggers/{p0-patterns,chapter-contract,publication,unsafe,fix}.md`；
  模板：`outline-template.md`。
- 技能：`prompt/skill/{workflow,doc-review,code-review,test-audit,outline-review}/SKILL.md`；
  派生到 `.trae/.codex/.claude` 与 `.agents` 链接。
- `AGENTS.md` 重写为路由器：4,992 字符、粗估 1,701 token；含真值序、开工路由、14 步摘要、
  硬约束、构建/目录/版本。
- 三道一致性门重写：`lint-review-rules.sh`、`check-review-rules.sh`、
  `generate-derived-skills.sh`；均带 `--self-test`。

### CI 恢复与本地重放

- 删除 `gates` job 的临时 `if` 守卫；CI 安装 duckdb；新增 16 个新门/自测；
  `chapter-brief-check` 指向 `prompt/briefs`。
- 本地重放：16 个新门全部 exit 0；27 个旧自测全部 exit 0；全量门
  `pattern-gate`、`check-command-boundary`、`doc-structure`、`doc-citation`、
  `arch-gated-test-count`、`chapter-contract`（fixture + D01 Ch1 切片）全部 exit 0。

### 其余 P3 装置

- `tools/scope-check.py`：第 1 步五字段 + 具体 `doc_rerank_*` 来源存在性。
- `tools/ch6-repro-check.py`：Ch6 命令围栏 + 预期输出标注；`--run` 才执行（QEMU/真机门用）。
- 版本轴：`prompt/VERSION`=4.0，`lint-review-rules.sh` 机械检查。
- 夹具 dry-run 即 `workflow-run.py --self-test`；**未创建 D01 的 `doc_step` 行**。

### 已知范围边界

- D01 14 步运行、D01 重写、D01 可读性判定不在本次（作者 2026-11-25 裁定）；
  P4 不执行，留作后验。（此处的「本次」= 11-25 重构收口；不约束 11-26 夜间 Phase B 的 D01 实验。）
- `prompt/review-panel-chapters/` 旧 brief 目录仍在（CI 旧 fixture 用），
  P5 对账时处置；新 workflow 只加载 `prompt/briefs/`。

## P5 对账（完成）

- 产物：`rewrite-notes/meta/coordination/workflow-refactor/P5-reconciliation.csv`
  （749 行）+ `P5-summary.md`；生成脚本在 `tmp/workflow-refactor/P5/`（会话产物）。
- 行数：absorbed 296 / invalid 379 / not-applicable 73 / superseded 1。
- 处置粒度：旧规则按 `##`/`###` 节；skill/runtime 按文件；旧 brief 按文件。
- 关键处置：
  - `D-005`（腿是受控术语）→ superseded by `WORKFLOW-v4-SL-12`。
  - `review-patterns.md` 86 条编号模式 + 索引节 → invalid；高发模式进
    `review-rules/triggers/p0-patterns.md`。
  - 旧 `review-loop` / `review-scan` / 六命令 → absorbed 到 `process.md` + 五个新技能。
  - 旧 `review-coverage-skill`（覆盖度穷举）→ invalid（R-9 主线覆盖取代）。
  - 旧 `review-socratic-skill` / `todo-fix` → invalid（不入新强制集）。
  - 三端运行时副本 → not-applicable（不承载独立规则）。
  - `WORKFLOW-OPEN-ITEMS` 的 W-9 → SL-12；W-3 → 大纲/可读性判据；其余不自动继承。
- 覆盖：归档 17 规则 + 19 skill + 3 claude rules + 26 派生副本 + 3 旧过程文档 +
  9 旧 brief + `WORKFLOW-OPEN-ITEMS`，均在 CSV 中有行；`undecided=0`。
- 独立抽样与缺口核查见 §R3。

## 三轮回归（第一遍）

报告：`tmp/workflow-refactor/regression/round{1,2,3}.md`。

| 轮 | 焦点 | HARD | 主要发现 |
|---|---|---|---|
| R1 | 需求满足度 R-1..R-32 | 5 | R-4 顺序缺口、R-11 阶段豁免写反、R-22 无 code_file 生产者；TR-0 越界（作者待定）；TERM 归因 |
| R2 | 收敛/一致性 | 13 | L1 style/process 不可加载、briefs 不在 manifest、DOC-SHA/INPUT-SHA、空 reports 可冻结、status 崩溃、checklist 跨篇、code_file/doc_code_ref/review_event 无生产者、新信息代理不可计算、Ch5 brief 孤儿 |
| R3 | P5 抽样/失败模式 | 12 | P5 大量 absorbed 与 reason 矛盾；86 模式整批 invalid；doc-checklist 整批 absorbed；fixture 缺行；start 文档缺参数；DP/CP 未接线；作者阅读无执行者 |

## 修复轮（第一遍）

- 账本 schema：`doc_step` 增 `unit` / `artifact_path` / `new_info_proxy` / `round`；
  `init` 在 step_dep 为空时自动种 21 条边；`check` 增冻结产物 sha、open P0、
  deferred-approved 的 decision/日期/到期检查。
- 编排器：14 步线性顺序；另一篇未完成不得开新篇；`freeze-code` 写代码指纹，
  step 7 起 start 比对；`link-code` 产生 doc_code_ref；`check_reports` 校验六视角/大纲 3/3/
  Ch5 brief 的角色、头、HARD=0、最小内容、g18 模型/隔离；open P0 拒绝冻结；
  per-doc checklist；`--skip-gates` 必须带 reason；`new_info_hit=no` 冻结后 STOP；
  `status` 对 None 安全。
- 注入器：`--task style|process`；briefs 进 manifest；`--full --reason` L3；L2 触发器可选。
- 规则文本：R-11 阶段豁免；R-6/R-23 unit 行；DP 编号对齐；Ch5 语义 brief；
  R-16/R-19/R-27/R-32 落点；旧 checklist 细目（文档/代码）；fix-status 格式；
  README 三道门/派生/维护边界；Allowed Evolution 四判据。
- P5 重分类：absorbed 296 / invalid 379 / not-applicable 73 / superseded 1；
  86 模式中 47 条原则 absorbed、39 条 invalid；doc-checklist 42 absorbed / 32 invalid；
  补 fixture 行与 W-11/W-13/F-C 处置；`review-code-excellence.md` 实质判据 21 节
  absorbed 到 `code-excellence.md`、13 节 invalid（旧 Execute/Output/性能细目）。
- 复验：见下节。

## 复验与收口（第一遍）

- 上轮复验（`tmp/workflow-refactor/regression/re-review.md`）：`FAIL`，1 P0 + 17 P1 + 8 作者裁决。
- P0 已收：`start` CLI 移除 `--allow-parallel`；`--d00` 仅 `00-` 概览篇且必须 `--reason`；
  默认路径仍拦跳步、第二篇与代码指纹。
- P1 已收（可机械部分）：
  - DP-1 对 `T1`/`R32` 等技术名词加语境豁免；
  - `briefs/README.md` 进 doc-review 注入，step14 用 `DOC-SHA256` 并与正文 sha 比对；
  - `check_reports` 要求 ≥300 字符 + `##`/`NO-FINDINGS`；g18 `same-context` 无
    `AUTHOR-SIGN` 且 HARD=0 拒绝；
  - step 6 跑 pattern-gate/clippy，step 12 跑 ch6 `--strict` 并检查 rc，step 13 跑
    doc-code-map/anchor/notes-link；
  - `complete --skip-gates` 补 `--reason`；
  - TR-0 取消 <20 行短章豁免；`#### 问题入口` 单独通路不再通过；
  - P5 的 absorbed 且 reason 写「取代/判无效/不复用/移出强制集/不自动继承」= 0；
    汇总 86；`AGENTS.md` 增「技能必须显式调用」；
  - `workflow-run finding` 提供 finding 写/改入口；
  - checklist 证据在非 skip 时默认 replay。
- 收口复验：`CONDITIONAL`。唯一仍开的 TR-0 `#### 问题入口` 标签通路已修
  （`_opening` 把 `####` 当边界，补 `bad_tag` 负例自测）；机械门全绿。
  剩余 8 项为作者裁决，不是机械缺陷：
  1. TR-0 章首段新口径是否保留；
  2. `new_info_hit=no` 是否允许 frozen + STOP；
  3. 三条新信息代理是否只由主对话判定、工具只记录；
  4. `--skip-gates` 是否仅作者可用；
  5. 直接改账本是否接受人类信任边界；
  6. 作者阅读（D-116）是否在 14 步外；
  7. DP/CP 出版门是否在 14 步外另做；
  8. 旧 `prompt/review-panel-chapters/` 是否保留给 CI 旧 fixture。
- 已知 P1 边界（未修，非阻断）：
  - scope 的「无遗漏无越界」仍是语义判断；
  - 轮次只有 `round` 计数，无绝对上限（R-32 未给数值）；
  - `review-cost` 与 `doc_step` 双账，`doc_step` 为状态唯一源；
  - PLAN §2.3.2 的「六张表」是笔误，以 7 表（含 `step_dep`）为准。
- 机械门最终重放：20 项新门/自测 exit 0；旧 CI 自测 27 项 exit 0；全量
  pattern-gate / check-command-boundary / doc-structure / doc-citation /
  arch-gated-test-count / chapter-contract 均 exit 0。

## HY4 独立 review 后的第二轮（2026-11-26）

- 输入：`tmp/HY4-workflow-review-report.md`；作者要求按 review 再优化，me-agent 代裁。
- 采纳判定：HY4 对 v4 的批评成立；不成立的是「旧 workflow 本来也设计不好」——旧版有
  `review-code-excellence.md`（423 行）、`review-code-checklist.md`（503 行）和
  `code-excellence` 命令；v4 归档后只留 100 行 `code-review.md`，缺口是「未重建」，
  不是「旧版做不到」。
- 已修（可机械验证）：
  1. 设计审查：`code-excellence.md` CE-01..08；`briefs/design-review.md`；step 6 进
     `REPORT_STEPS`；`code-excellence-check.py`；`must-items.tsv` CE-01..08；step 6
     checklist 8 条。
  2. 收敛/独立性：六视角与大纲报告强制 `REVIEWER-MODEL`/`ISOLATION`、带位置证据；
     `INPUT-SHA256` 对大纲步骤与当前产物 sha 比对；`new_info_hit=yes/partial` 必带
     `--new-info-evidence` 且命中代理量；same-context 无 `AUTHOR-SIGN` 不算 PASS。
  3. 接线：14 份 checklist 全部换成真实 item；`complete` 执行 step
     1/2/4/6/8/10/12/13/14 门；checklist 证据必须覆盖本步 Gate 命令；
     `doc-style-lint` 对产物全文跑（不再只 `--diff`）；CI 增 code-excellence self-test。
  4. step 14：`SCOPE: SEAM-ONLY` 成为 `final-view-check` 硬头；`seam-review.md` 明确
     只查衔接。
  5. 作者阅读：`author-read` 写 `review_event`，`VETO` 追加 open P0；定位为出版前置，
     不改写已 frozen 的 step 14。
  6. 默认值：L1 未标 MUST 为 SHOULD；`must-items.tsv` 18 条；AGENTS/README/process 同步。
  7. P5：`review-code-excellence.md` 17 节 absorbed 到 `code-excellence.md`、17 节
     invalid；总行数 749，absorbed 296 / invalid 379 / not-applicable 73 / superseded 1。
- 未采纳/仍待作者：
  - 「学会什么」硬判据（A/B/C）仍属作者裁决；me-agent 倾向 B（大纲可验收问题，P1 不
    HARD），未写入强制集。
  - `new_info_hit` 仍由主对话判定，但已要求可复核证据；完全自动抽取需 diff/台账 schema
    扩展，留作后验。
  - step 14 仍是六份整篇视角 + SEAM-ONLY overlay，不是六份相邻章 transition；按
    me-agent 裁决保留六视角，只收窄范围。
  - token 总量/子代理成本仍未 instrumentation；`review-cost.py` 仍人工填。
- 收口仍为 `CONDITIONAL`：结构缺口已补，但 D01 未跑、作者未读，不能宣称「达成」。

## HY4 第二轮复评后的第三轮（2026-11-26）

- 输入：`tmp/HY4-workflow-review-report.md`（第三轮复评，199 行）；作者要求再优化，
  me-agent 代裁。复评的 C1–C4 实测成立，按「先堵盖章与绕闸」处理。
- 判据不再只验字符串：
  - `must-items.tsv` 的 `check_kind=report` 改为可编译正则（CE-02/05/06/07/08、
    D-SIX），标签式 check 被 `rule-inject --check` 拒绝。
  - `check_reports(step=6)` 逐条要求 `CE-01..08: PASS|FAIL | evidence: ...`，八行缺一即红；
    `evidence` 必须是冻结清单内的 `path:symbol` 或含 `exit 0`/`rc=0` 的命令输出；
    `CE: FAIL` 与 `HARD-REJECTIONS: 0`/`DESIGN-VERDICT: SOUND`/`MUST-ITEMS: 8/8`
    共存即红（自测负例）。
  - step 14 只注入 `process` + `seam-review`（实测 3 个 rule 头），不再叠加六份章级 brief；
    六份报告必须给 `类别 | ChN.M | ChM.K | 证据`，或 `SEAM-FINDINGS: 0` +
    含两章坐标与实质理由的 `SEAM-JUSTIFICATION`（自测负例）。`--task` 不再覆盖
    `TASK_FOR_STEP` 的步骤映射。
- 绕闸口收窄：
  - 证据命令必须含当前 artifact，禁止 `#` 注释与 `--self-test` 顶替；`rg --version #
    scope-check.py` 与 `tutorial-rubric-check.py --self-test` 均被拦（自测负例）。
  - `--skip-gates` 必须带 `--author-sign` + `--reason`，并写 `review_event`；
    署名须匹配 git 作者（自测用 `WORKFLOW_SELF_TEST` 显式豁免）。
  - `new_info_hit=no` 写 `doc_step.status=stopped`，下一步不得 start；`--reopen` 才能继续。
  - `hit=yes/partial` 的证据必须命中已登记台账：finding ID 在 `finding` 表、决策 ID 在
    `decision` 表、`path:symbol` 文件存在；构造 `F-AB` 不再能续命。
- 其他修复：
  - `code-excellence-check` 先校验冻结文件当前 sha，再判 CE；sha 不符即拒绝。
  - `doc-style-lint --diff-file <artifact>`：只查该产物相对 HEAD 的新增行；未跟踪新文件
    按全文算，避免「无 diff 即绿」；D01 存量不再被全量 SL-12 一口阻断。
  - `doc-publication-check --gate` 默认消费同 `doc_sha` 的
    `author-read PASS`；只写 veto 不够。
  - `rule-inject --task code-excellence` 与 `workflow-run inject --extra/--brief` 补齐；
    step 6 追加注入 `test-audit`；`D-OUTLINE` 的 task 改为 `outline-review`。
  - `RECONSTRUCTION-TRIVIAL` 从现行 brief/规则中删除，只留「必须写依赖边」。
  - `PLAN` 的编辑 brief 路径由 `prompt/review-panel-chapters/editor.md` 订正为
    `prompt/briefs/editor.md`。
  - step 4/8/10/12 的 `INPUT-SHA256` 现在与 `complete --artifact` 的 sha 比对，
    不再只验字段存在。
- 自测：`workflow-run --self-test` 增加 CE 假证据、CE FAIL 矛盾、接缝空 JUSTIFICATION、
  注释证据、`--self-test` 证据、`hit=no` 后 start、任意命令顶替等负例；新增一条
  `skip_gates=False` 的 step 1 端到端（真实 scope + 真实 Gate + 证据 replay），
  并断言 step14 注入不含章级 brief。
- 仍未处理：
  - scope 主线 ↔ rerank ↔ fact 三方对账、大纲四字段、dispatch 真派发、token 仪表未落地。
  - `new_info_hit` 仍由主对话声明，只是证据必须命中台账；完全自动派生留作后验。
  - D01 未跑、作者未读；收口仍是 `CONDITIONAL`。
- 复验：41 项自测 exit 0；`workflow-run --self-test` 全部负例按预期拦截；
  `pattern-gate`、`check-command-boundary`、`doc-structure`、`doc-citation`、
  `arch-gated-test-count`、chapter contract 均 exit 0。

## HY4 第四轮复评后的修复（2026-11-26）

- 输入：`tmp/HY4-workflow-review-report.md`（第四轮复评）；作者要求再优化，me-agent 代裁。
- P0 CLI：`start` 子命令补 `--layer`（默认 `all`）；自测新增 subprocess 调真实 CLI 的
  `start`/`complete`，断言 rc=0 且落盘 `injection.md`，不再只走 `_ns`。
- 证据：`evidence:` 只接受冻结清单内 `path:symbol` 或可 replay 的 Gate 命令；
  `rc=0`/`exit 0` 字符串不再算证据。`complete` 会重跑 `design-review` 里的 CE 证据命令。
- 判据自洽：`CE: FAIL` 与 `HARD-REJECTIONS: 0`/`DESIGN-VERDICT: SOUND`/`MUST-ITEMS: 8/8`
  共存即红。
- 接缝：`SEAM-JUSTIFICATION` 拒绝「无需改动/衔接自然」等模板句，必须指出术语/指针/
  摘要/引用等具体衔接点。
- 反空转：`start` 把 finding/doc_code_ref/decision 基线写进 `notes`；`complete` 要求
  `hit=yes/partial` 时本轮至少新增一项，复用旧 ID 不再成立。
- `doc-style-lint --diff-file` 修正为走行号 map；实测 tracked 文档只查新增 2 行，
  存量 164 处「腿」不再误报。
- `code-excellence-check` 拒绝 `files: []`；`must-items.tsv` 的 CE-01/03/04
  cmd 补 `--freeze {artifact}`。
- 仍未处理：
  - D5（scope 三方对账、大纲四字段）、D9（`DECISIONS.md` 追认）、D10（dispatch/成本仪表）未做。
  - `--allow-no-author-read` 仍是内部排查出口，需要作者署名才能开；正式出版默认要求 PASS。
  - `hit` 仍由主对话声明，只是必须本轮新增台账记录；完全自动派生留作后验。
  - D01 未跑、作者未读；收口仍是 `CONDITIONAL`。

## HY4 第五轮复评后的修复（2026-11-26）

- 输入：`tmp/HY4-workflow-review-report.md`（第五轮复评）；作者要求再优化，me-agent 代裁。
- CE 证据：
  - `path:symbol` 现在校验符号在文件中真实存在；
  - 证据命令白名单收窄到 `code-excellence-check.py` / `cargo test|clippy`；
  - 同一 CE 重复出现、任一 `FAIL` 都直接阻断（不再 last-wins）；
  - `HARD-REJECTIONS`/`DESIGN-VERDICT`/`MUST-ITEMS`/`VERDICT`/SHA/SCOPE 等头字段
    重复即红。
- 位置证据：`EVIDENCE_RE` 不再把裸 `CE-01`/`§1.1` 当作位置证据。
- 接缝：
  - `SEAM-JUSTIFICATION` 除模板词外，还要求具体 `path:symbol` 或反引号术语；
  - 接缝发现行第 4 字段必须可复核（存在符号的 `path:symbol` 或 Gate 命令），
    `见正文中的相关讨论段落` 不再通过。
- must-items 真执行：`complete` 读取 `must-items.tsv` 的 `check_kind=cmd` 行，
  按 scope 执行并用 `{artifact}` 替换当前产物；CE-01/03/04、D-SCOPE、D-OUTLINE、
  D-SL12、D-CITE、D-ANCHOR0、D-CH5、D-CH6、D-L0 都进 runner。
- 作者阅读：`author-read` 必须带匹配 git 作者的 `--author-sign`；事件里记
  `reviewer=author:<sign>`。
- 仍未处理：
  - CI 出版门仍只跑 report-only；没有把 `--gate` 接到每次改动（会让存量文档全红，
    需作者决定出版时点）。
  - E7（scope 三方对账/大纲四字段）、E8（DECISIONS 追认）、E9（dispatch/成本仪表）、
    E12（REPORT_STEP 非 skip CLI 全链路）未做。
  - `--diff-file` 零新增行时只警告「未检查存量」，不自动全量。
  - D01 未跑、作者未读；收口仍是 `CONDITIONAL`。

## HY4 第六轮复评后的修复（2026-11-26）

- 输入：`tmp/HY4-workflow-review-report.md`（第六轮复评）；作者要求再优化，me-agent 代裁。
- 代理量：`path_symbol` 现在必须命中该文档的 `doc_code_ref`，不再只查文件存在；
  `root_cause` 只认本文档、非 historical 的 finding，旧全局 ID 不再够。
- 增量文风门：`--diff-file` 零新增行不再 exit 0，改为按全量检查该文件；已提交的
  「腿」不会被静默放过（实测 D01 164 处会红，这是新稿进入 step 4 前应清理的口径）。
- 已确认保持：CE 符号存在性/命令 replay/重复 CE/重复头字段、must-items cmd runner、
  `author-read` 署名、step 14 接缝锚点、CLI 端到端。
- 有意不采纳 F1（CI 出版门全量阻断）：v4 仍处重构期，作者尚未读任何 v4 文档；
  把 `--gate` 接到每次 push 会让全部存量文档立刻红，且与作者「出版是显式时点」的
  节奏冲突。当前保留 report-only，出版时手动跑 `doc-publication-check --gate`
  （默认要求 author-read PASS）。这是裁决，不是遗漏。
- 仍未处理：F4（scope/fact 覆盖、大纲四字段）、F5（DECISIONS 追认）、
  F6（dispatch/token 仪表）、F7（REPORT_STEP 非 skip CLI 夹具）、F8 的语义部分。
- 复验：41 项自测 exit 0；`workflow-run --self-test` 全部负例按预期拦截；
  `pattern-gate`、`check-command-boundary`、`doc-structure`、`doc-citation`、
  `arch-gated-test-count` 均 exit 0。

## HY4 第七轮复评后的修复（2026-11-26）

- 输入：`tmp/HY4-workflow-review-report.md`（第七轮复评）。
- G1：不把出版门接到每次 push，但补了显式时点门：
  - 新增 `tools/publish-gate.sh <doc...>`，逐个跑 `doc-publication-check --gate`；
  - `AGENTS.md` 的 CI 声明改为「常驻规则/自测；出版门显式时点」；
  - `triggers/publication.md` 写明显式出版命令。
  这保留了 review 要的「可执行门」，同时避免存量文档在重构期全红。
- G7：`doc-style-lint --diff-file` 零新增行时先查
  `tools/style-baseline/<doc>.allow`；D01 已登记存量基线（164 处 SL-12），
  新稿无基线则全量检查。这样 P4 前 D01 不再死锁，新稿仍必清。
- 仍未处理：G2（scope 对账/大纲四字段）、G3（DECISIONS 追认）、
  G4（dispatch/token 仪表）、G5（REPORT_STEP 非 skip CLI 夹具）、G6 的语义部分。
- 复验：`publish-gate.sh` 语法通过；D01 `--diff-file` 走基线 exit 0；新文件无基线
  全量 exit 1；41 项自测与仓库门保持 exit 0。

## HY4 第八轮复评后的修复（2026-11-26）

- 输入：`tmp/HY4-workflow-review-report.md`（第八轮复评）。
- H1 出版审计：`publish-gate.sh` 现在写 `review_event`（`publication-gate`，
  reviewer=author:<sign>、doc_sha、rc、note_sha）；失败也写 FAIL 事件。
- H2 存量基线纳管：D01 `.allow` 增加 decision/finding/until/author 四行；账本新增
  `D01-STYLE-BASELINE`（`deferred-approved`，until 2026-12-31）与决策行；
  `workflow-ledger.py check` 对正式账本校验每个 `.allow` 都有对应 defer-approved finding。
- H3：`author-read pass|veto` 强制非空 `--note`；`doc-publication-check` 要求
  `report_path` 文件存在且 sha 等于 `report_sha`。
- H4：报告里的 `AUTHOR-SIGN` 现在过 `author_sign_ok`；`proxy_ok.path_symbol`
  只认同 step 的 `doc_code_ref`。
- H6b：`publish-gate.sh --code <rs...>` 真跑 `code-publication-check.py --gate`，
  并把结果写同一 `publication-gate` 事件。
- H5：D-DP 由 `publish-gate.sh` 的 `doc-publication-check --gate` 执行，不再是死行。
- 仍未处理：H7（scope 对账/大纲四字段、DECISIONS 追认、dispatch/token 仪表、
  REPORT_STEP 非 skip CLI 夹具、接缝语义部分）。
- 复验：`workflow-ledger --self-test` / `check`、`doc-publication --self-test`、
  `workflow-run --self-test`、41 项自测与仓库门均 exit 0。

## 范围边界（作者 2026-11-25）

- D01 跑通 14 步、D01 重写、D01 可读性判定不在「11-25 重构收口」这一次；P4 不执行。
  11-26 夜间 Phase B 以 D01 为实验场真实推进 14 步，不受本条约束。
- `os/` 无改动；`minix3/` 无改动。
- 分支 `workflow-refactor-v4`；未 commit/push，等作者审阅。





