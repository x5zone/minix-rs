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
| 推进单篇 14 步 | L0 + `process` + 对应 L1 | `tools/workflow-run.py` / skill `workflow` |
| 文档审查（章/篇） | L0 + `doc-review` + `style` + `briefs/` | skill `doc-review` |
| 代码审查 | L0 + `code-review` + `triggers/unsafe` | skill `code-review` |
| 代码设计审查（第 6 步） | L0 + `code-review` + `code-excellence` + `briefs/design-review` | workflow step 6 |
| 测试审查 | L0 + `test-audit` | skill `test-audit` |
| 大纲审查 | L0 + `outline-review` + 大纲 brief | skill `outline-review` |
| 修复 | L0 + `triggers/fix` + 对应任务包 | 主对话；修复不派 subagent |
| 准备出版 | L0 + `triggers/publication` | `tools/publish-gate.sh --note <读者记录> [--code <rs...>] <doc...>` |

```bash
python3 tools/rule-inject.py --layer L0
python3 tools/rule-inject.py --layer all --task doc-review --trigger chapter-contract
python3 tools/rule-inject.py --layer all --task code-review --trigger unsafe
# 任务性质判不出来时：全量加载，不猜测（必须写 reason，可审计）
python3 tools/rule-inject.py --full --reason "task domain unknown"
```

L1 未标 MUST 的条目为 SHOULD；MUST 见 `prompt/review-rules/must-items.tsv` 的
`item_id` 与 check。只有 MUST 失败与 P0 计入 `HARD-REJECTIONS`；没有 check 的条目
只作 SHOULD。

## 14 步（单篇）

| 步 | 名称 | 产物 |
|---|---|---|
| 1 | 划定知识范围 | `meta/scope/<stage>/<doc>.md` |
| 2 | C 源码事实（fact） | `meta/fact/<stage>/<doc>.md` |
| 3 | Ch1&&Ch2 大纲 | `meta/outline/<stage>/<doc>-ch12.md` |
| 4 | Ch1&&Ch2 正文 | 正式文档 Ch1–Ch2 |
| 5 | Rust 代码撰写 | `os/` + `code-freeze.json`（step5 冻结）+ 三对抗报告 |
| 6 | Rust 代码+测试收敛 | `code-freeze.json` + design-review + 三对抗复核 |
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
- **代码冻结**：第 6 步后写 Ch3–Ch6 不得改代码；改代码只作废 `doc_code_ref` 命中的步骤。
- **零欠账**：不允许新增 defer/TODO；`deferred-unapproved` 不得使步骤 frozen。
  唯一例外是作者亲笔 `defer-approved`（decision / until / consequence），到期自动回到阻断项。
- **轮次**：第 5–6 步不设数值上限，但任一轮零新增有效结论即停并报告；其余步骤有限轮次。
  每轮事前声明 `expected_new_info`，完成记 `new_info_hit`。
- **派发**：读/审/核对可派 subagent；P0/P1 定级、冲突消解、DoD、修复、正文撰写留主对话。
  派发输入包四项必填：位置、前一单元结论、术语表、已裁决事项。回报每条 ≤100 字。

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

- 机械门：`tools/` 下的自测与增量门；没有命令与输出的「已完成」一律作废。
- **派发出处（subagent P0 修复）**：语义步的六视角（文档步）/大纲三视角/代码步
  三对抗角色（step5=三角色；step6=design-review+三角色）必须经
  `workflow-run.py dispatch-plan` → 主 agent 用 harness Task 真派发 → `dispatch-result`
  登记；`report-provenance-check.py` 验正文信息量 + 角色探针 + 发现句不重复。
  报告自报的 `REVIEWER-MODEL/ISOLATION` 不再是独立性证据。me-agent 每语义步
  `me-case`/`me-result` 预审（verdict 不作冻结门，但 BLOCK/ESCALATE 会拦住 ratify），
  完成落 `provisional-frozen`；`ratify --delegated` → `completed-waived`（进追认队列），
  `ratify --author-evidence` → 状态同为 `completed-waived`、记 `ratified-by-author`
  事件（「作者签过」以事件为准，亲签步骤出队并消警）；override 须显式
  `--override-block --reason` 并留 open P0，且只能由作者亲签通道放行。细则见 `prompt/skill/workflow/SKILL.md` 与
  `prompt/me.md`；迁移裁定见 `rewrite-notes/meta/coordination/workflow-refactor/P0-MIGRATION-RULING.md`。
- 结构门：章级六视角 6/6（beginner-me / g18 / editor / navigator / reference / instructional）；
  大纲 gate 3/3（instructional-outline / editor-outline / reader-b）。
  reader-b 是附加报告，不计入正文 6/6。报告必须写 `INPUT-SHA256`，不符即作废。
- 修复：按 `prompt/review-rules/triggers/fix.md` 的动手前五件事；一次一条；修后留痕。
- **技能必须显式调用**：需要技能时经 Skill 工具真正调用；「规则已加载」不算调用。
- 需要裁决：按 `prompt/me.md` 起 me-agent；me-agent 判不了才停。作者在场可直接覆盖。
- **author-pass 只在最终终态**：14 步全部完成（frozen / completed-waived）、**全严重级 open=0**、各语义步真实派发报告与 me 预审齐备后，
  先过 `workflow-run author-read-eligibility --doc ... --stage ... --author-evidence <gpg:<commit>|session:<message-id>>`（session: 须命中本地会话库真实用户消息，查无即拒），才允许 `author-read`。
  中途任何步骤都不要求作者阅读或对半成品求 PASS；读者验证由派发的 beginner-me/编辑/学生报告承担。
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
  `python3 tools/workflow-run.py --self-test`。

## 目录

```
minix3/              — 原始 Minix3 C 源码（ground truth，禁止修改）
os/                  — Rust 实现：内核、用户态服务器、驱动、库
rewrite-notes/       — 教程正式稿：<stage>/<NN>-<slug>.md
  meta/              — 中间产物：scope/ fact/ outline/ db/ design/ review/ coordination/
prompt/              — 规则与技能的唯一规范源
  review-rules/      — L0、L1 任务包、L2 triggers、checklists、词表、大纲模板
  briefs/            — 六视角 + reader-b + 大纲两视角 + design-review + 三对抗 + 摘要/衔接
  skill/             — 五个任务入口
  me.md              — 裁决章程
  _archive-v3/       — 旧 workflow 归档（只作素材）
tools/               — 门禁与机械校验工具（路径真源：tools/notes-layout.conf）
tmp/                 — 会话产物与取证（整域不入库）
```

仓库根不允许散落文件；会话产物进 `tmp/` 的功能子目录。正式文档不得引用
`rewrite-notes/meta/` 下的中间产物（引用即 P0-process-violation）。

## 版本与归档

- 当前 workflow 版本：`prompt/VERSION` = 4.1。
- 旧规则、旧 skill、旧 README、三份旧过程文档、三端运行时副本在 `prompt/_archive-v3/`；
  只作素材，不参与现行判定。
- 本次重构的输入与台账：`prompt/WORKFLOW-REFACTOR-*.md`；执行记录在
  `prompt/WORKFLOW-REFACTOR-EXECUTION.md`（过程材料，非规则）。
