# Minix-RS — 项目指令（Workflow v4）

Minix3 kernel modules rewritten in Rust (x86-64 / ARM64 / RISC-V, no_std). Not a translation —
a semantic rewrite preserving external behavior while using Rust's type system internally.

> **本文件只做路由。** 规则正文在 `prompt/review-rules/`；旧 workflow 已整体归档在
> `prompt/_archive-v3/`，只作素材，不是现行约束。加载顺序：L0 常驻 → L1 任务包 →
> L2 条件包；由 `tools/rule-inject.py` 注入并生成可重放的 manifest。
>
> 入口：规则 `prompt/review-rules/L0.md`；章/大纲 briefs `prompt/briefs/`；
> 任务技能 `prompt/skill/`。

## 真值优先序

Minix3 C 行为 > 设计契约 > Rust 实现 > 文档 > AI 分析。任何偏离都要说明偏离了什么、为什么。

## 开工路由

| 任务性质 | 加载 | 入口 |
|---|---|---|
| 推进单篇 14 步（D01–D10） | L0 + `process` + 对应 L1 | `tools/wf5` / skill `workflow`（运行手册 `tools/wf5/README.md`） |
| 旧 v4 流水线（D11/D12 legacy 与历史取证） | L0 + 旧 process | `tools/workflow-run.py`（只读/归档；其 ratify、provisional-frozen、me-case 不作为新流程完成证据） |
| 文档审查（章/篇） | L0 + `doc-review` + `style` + `briefs/` | skill `doc-review` |
| 代码审查 | L0 + `code-review` + `triggers/unsafe` | skill `code-review` |
| 代码设计审查（第 5 步 code 单元） | L0 + `code-review` + `code-excellence` + `briefs/design-review` | `wf5 round --unit code` |
| 测试审查 | L0 + `test-audit` | skill `test-audit` |
| 大纲审查 | L0 + `outline-review` + 大纲 brief | skill `outline-review` |
| 修复 | L0 + `triggers/fix` + 对应任务包 | 主对话；修复不派 subagent |
| 准备出版 | L0 + `triggers/publication` | `tools/publish-gate.sh --note <读者记录> [--code <rs...>] <doc...>` |

> **现行 workflow（2026-12-06 起）**：D01–D10 的 14 步以 `tools/wf5` 为唯一权威入口：
> `python3 -m tools.wf5 next --doc ... --json` 给出下一步（fix/round/done/gates/upstream/author/handoff）；
> `round/gates/done/status/author/audit/selftest` 是全部命令；规则与失败处理见
> `tools/wf5/README.md` 与 `prompt/WORKFLOW-V5-PLAN.md`。旧 `workflow-run.py` 的
> `ratify`/`provisional-frozen`/`me-case`/`author-evidence` 链只服务 D11/D12 legacy 与历史取证，
> **不得作为 D01–D10 新流程的完成证据**。

```bash
python3 tools/rule-inject.py --layer L0
python3 tools/rule-inject.py --layer all --task doc-review --trigger chapter-contract
python3 tools/rule-inject.py --layer all --task code-review --trigger unsafe
# 任务性质判不出来时：全量加载，不猜测（必须写 reason，可审计）
python3 tools/rule-inject.py --full --reason "task domain unknown"
```

L1 未标 MUST 的条目为 SHOULD；MUST 见 `prompt/review-rules/must-items.tsv` 的
`item_id` 与 check。`HARD-REJECTIONS` = P0/P1 发现数（P0 事实/契约，P1 本步阻断）；
P2/P3 不计，没有 check 的条目只作 SHOULD。

## 14 步（单篇）

| 步 | 名称 | 产物 |
|---|---|---|
| 1 | 划定知识范围 | `meta/scope/<stage>/<doc>.md` |
| 2 | C 源码事实（fact） | `meta/fact/<stage>/<doc>.md` |
| 3 | Ch1&&Ch2 大纲 | `meta/outline/<stage>/<doc>-ch12.md` |
| 4 | Ch1&&Ch2 正文 | 正式文档 Ch1–Ch2 |
| 5 | Rust 代码撰写 + 审查收敛 | `os/` + 代码集（引擎派生）+ design-review + 三角色对抗 |
| 6 | （已合并入 step5，不再单独开工） | — |
| 7 | Ch3&&Ch4 大纲 | `meta/outline/<stage>/<doc>-ch34.md` |
| 8 | Ch3&&Ch4 正文 | 正式文档 Ch3–Ch4 |
| 9 | Ch5 大纲 | `meta/outline/<stage>/<doc>-ch5.md` |
| 10 | Ch5 正文 | 正式文档 Ch5 |
| 11 | Ch6 大纲 | `meta/outline/<stage>/<doc>-ch6.md` |
| 12 | Ch6 正文 | 正式文档 Ch6 |
| 13 | Ch7 参见 | 正式文档 Ch7 |
| 14 | 全篇 review | 六份衔接报告 |

- **顺序不可跳**：一篇未完成不开下一篇；D00 在该 stage 收尾时才写。
- **上游冻结**：每步收敛即冻结；下游只拿上游摘要 + 本章，不读上游全文。
  唯一回改出口：下游发现上游明显错误矛盾，或对主线的重大遗漏；必须指名、留痕、定向重做。
- **代码冻结**：第 6 步后写 Ch3–Ch6 不得改代码；wf5 按上游内容指纹自动重开受影响的下游单元
  （改代码只作废 `doc_code_ref` 命中的步骤）。
- **零欠账**：不允许新增 defer/TODO；`deferred-unapproved` 不得使步骤 frozen。
  唯一例外是作者亲笔 `defer-approved`（decision / until / consequence），到期自动回到阻断项。
- **轮次**：wf5 一轮 = 这个单元的全部角色各自在干净上下文里通读整个单元；计数器连续两轮没有
  P0/P1/P2 即收敛；轮数预算 12，超出即移交。P3 在计数器到 2 时当轮修掉。
- **派发**：wf5 引擎自己生成任务说明、起会话、验收报告并入库；主对话不读报告、不转述提示、
  不写报告，只按 `next` 修文件与提交。人工发起的 doc/code review 仍按四项输入包派发：
  位置、前一单元结论、术语表、已裁决事项。回报每条 ≤100 字。

## 硬约束

- `#![no_std]` everywhere except `#[cfg(test)]`；错误必须映射 Minix errno，不自造错误码。
- 硬件通过 trait 抽象，不把 CR3/PTE 位之类暴露给 OS 语义层。
- **执行模型按模块类型区分**：用户态服务器 = 单线程事件循环（`Rc`/`RefCell` 合理）；
  Kernel = SMP + BKL（`Arc`/`Mutex`/`Atomic`，禁止 `Rc`/`RefCell` 跨 CPU；
  BKL 临界区不得 sleep / schedule / IPC）。
- **抽象语义，不描述机制（第一原则）**：通用层接口只表达 OS 语义，硬件机制留在架构实现；
  arch trait 自身可谈硬件名，启动契约不在适用范围。教学侧：Ch2/Ch4 讲机制是本职；
  三架构对照必须点明「实现各异、语义同一」。
- **三档术语**：Rewrite（保持外部行为）/ Refactor（不改语义的重构）/
  Architectural Evolution（三处一致标 `[ARCH: ...]`：文档 + 设计 + 代码）。
- **P0 六类**：P0-fact / P0-code-bug / P0-design-deviation / P0-design-missing /
  P0-design-wrong / P0-test-missing。
- **锚点纪律**：事实断言带 `[symbol](path)` 锚点（可见文本只写符号名、路径在链接目标；旧 `path:symbol` 保留兼容）；行号只允许工具派生，不手写。
- **中文惯用法**：禁用直译/生造词（腿、接缝、射程、关在低地址）；
  词表 `prompt/review-rules/forbidden-words.tsv`，SL-12 error；词表外的新词由 editor brief 兜底。
- `minix3/` 是 C 源真值，禁止修改。重构期间不顺手改 `os/`。
- 规则版本轴：`prompt/VERSION`（4.1）；旧版本号只在 `_archive-v3/`。

## 审查与证据

> **现行（2026-12-06 起，D01–D10）**：编排、证据与完成判定由 `tools/wf5` 负责。
> `wf5 next` 是唯一入口：`round` 起会话、验收、入库；`done` 重做核验并跑全部门；
> `status` 从 git 复算；`author waive|edit` 登记作者记录；`audit` 重做在线核验。
> 证据在 `rewrite-notes/meta/wf5/<篇>/<单元>/`，报告与 plan 入库后只读；
> 规则与失败处理见 `tools/wf5/README.md` 与 `prompt/WORKFLOW-V5-PLAN.md`。

- 机械门：`tools/` 下的自测与增量门；没有命令与输出的「已完成」一律作废。
- 结构门：章级六视角 6/6（beginner-me / g18 / editor / navigator / reference / instructional）；
  大纲 gate 3/3（instructional-outline / editor-outline / reader-b）。reader-b 是附加报告，
  不计入正文 6/6。wf5 的文档单元按角色表派发，报告头部由引擎写，不再要求手写 `INPUT-SHA256`。
- 修复：按 `prompt/review-rules/triggers/fix.md` 的动手前五件事；一次一条；修后留痕。
  wf5 下阻断项提交写 `Refs: F-…`，P3 写 `P3: F-…`，改动必须落在 finding 的位置上。
- **技能必须显式调用**：需要技能时经 Skill 工具真正调用；「规则已加载」不算调用。
- 需要裁决：按 `prompt/me.md` 起 me-agent；wf5 下 me-agent 只用于作者豁免/分歧与流程外决策。
  作者在场可直接覆盖。

> **旧 v4 路径（legacy，仅 D11/D12 与历史取证）**：以下 `workflow-run.py` 的 dispatch/me-case/
> ratify/provisional-frozen 链只服务旧篇目与历史追溯，**不得作为 D01–D10 的完成证据**。

- 派发出处（legacy）：语义步的六视角 / 大纲三视角 / 代码步三角色经
  `workflow-run.py dispatch-plan` → harness Task 真派发 → `dispatch-result` 登记；
  `report-provenance-check.py` 验正文信息量 + 角色探针 + 发现句不重复。
- author-pass / author-read（legacy）：只在旧 v4 终态使用；wf5 的作者介入只有
  `wf5 author waive|edit` 与 `next=author`。
- CI：`.github/workflows/rules-consistency.yml` 常驻执行规则一致性、工具自测；出版门在
  显式出版时运行（`tools/publish-gate.sh --note <读者记录> [--code <rs...>] <doc...>`），
  不随每次 push 阻断。

## 构建与测试

- `cargo build` / `cargo test`（workspace 根在 `os/`）。
- 内核宿主测：`cargo test -p minix-kernel --features mock`（默认形态被编译期绊线挡住，是设计行为）。
- 权威编译门配方（仓库根执行）：
  `docker run --rm -v "$PWD:/work" -w /work/os -m 2g minix-ci:1.94 cargo test -j 1 -p <pkg>`。
- 三架构真机门见 `os/qemu-tests/README.md`。
- 账本与编排自测：`python3 tools/workflow-ledger.py --self-test`、
  `python3 tools/workflow-run.py --self-test`（legacy）；现行引擎是
  `python3 -m unittest discover -s tools/wf5/tests -t . -q` 与
  `python3 -m tools.wf5 selftest`（测试 + 14 个门工具自测）。

## 目录

```
minix3/              — 原始 Minix3 C 源码（ground truth，禁止修改）
os/                  — Rust 实现：内核、用户态服务器、驱动、库
rewrite-notes/       — 教程正式稿：<stage>/<NN>-<slug>.md
  meta/              — 中间产物：scope/ fact/ outline/ db/ design/ review/ coordination/
  meta/wf5/          — wf5 证据：<篇>/<单元>/{rNN-*.md,rNN.plan.json,gates/,done.json}
prompt/              — 规则与技能的唯一规范源
  review-rules/      — L0、L1 任务包、L2 triggers、checklists、词表、大纲模板
  briefs/            — 六视角 + reader-b + 大纲两视角 + design-review + 三对抗 + 摘要/衔接
  skill/             — 五个任务入口
  me.md              — 裁决章程
  _archive-v3/       — 旧 workflow 归档（只作素材）
tools/               — 门禁与机械校验工具（路径真源：tools/notes-layout.conf）
  wf5/               — 现行 workflow 引擎（next/round/done/status/author/audit）
  _archive/wf/       — 旧 v4 引擎归档（只服务 D11/D12 与历史取证）
tmp/                 — 会话产物与取证（整域不入库）
```

仓库根不允许散落文件；会话产物进 `tmp/` 的功能子目录。正式文档不得引用
`rewrite-notes/meta/` 下的中间产物（引用即 P0-process-violation）。

## 版本与归档

- 规则版本：`prompt/VERSION` = 4.1；现行编排引擎是 `tools/wf5`。
- 旧规则、旧 skill、旧 README、三份旧过程文档、三端运行时副本在 `prompt/_archive-v3/`；
  只作素材，不参与现行判定。旧 v4 引擎在 `tools/_archive/wf/`，只服务 D11/D12 与历史取证。
- 重构材料（2026-12-05 整理后）：
  - `prompt/WORKFLOW-REFACTOR-DIALOGUE.md` —— 作者 2026-11-25 原始对话，**最高真值源，不动**；
  - `prompt/WORKFLOW-REFACTOR-PLAN.md` —— 只留第一部分（作者需求 R-1..R-32，已冻结）；
  - `prompt/WORKFLOW-V5-PLAN.md` —— wf5 的设计与六条规则（现行）；
  - 第二部分（实施计划）与 PENDING / REVIEWS / KICKOFF / EXECUTION 四份，
    架构已被 `tools/wf5` 取代，移入 `prompt/_archive-v3/refactor-v4-inputs/`（过程材料，非规则）。
- 现行待办与长期原则：`prompt/TODO-workflow.md`（唯一 TODO；2026-12-05 由两份旧 TODO 合并）。
