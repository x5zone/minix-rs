# Minix-RS — 项目指令（所有 agent 共用的唯一入口）

Minix3 kernel modules rewritten in Rust (x86-64 / ARM64 / RISC-V, no_std). Not a translation — a semantic rewrite preserving external behavior while using Rust's type system internally.

> **本文件是唯一的项目指令入口。** 各运行时的加载方式：Claude Code 在没有 `CLAUDE.md` 的项目里按
> `claude-md-or-agents-md` 模式加载本文件与 `.claude/rules/`；Codex CLI 读本文件与 `.codex/`；
> Trae 用 `.trae/skills/`。**规则的权威内容在 `prompt/`，派生端不得另立一套。**
>
> `CLAUDE.md` 已于 2026-10-07 退役：它的 323 行里唯一未见于规范源的是「Doc Code Sync 七项」，
> 已并入 `prompt/review-rules/review-doc-checklist.md` §4；`.claude/rules/fix-guard.md` 的内容
> 一直只在运行时端，已回填为规范源 `prompt/review-rules/fix-guard.md`。
> 过程与取证见 `prompt/WORKFLOW-OPEN-ITEMS.md`（裁决存档；逐条取证日志已归档于 git 历史）。

## 开工前必读（路由表）

任何 review / 修复工作开始前，按顺序读规范源。**不要凭记忆动手**，也不要引用本文件未覆盖的旧文档：

| 顺序 | 文件 | 它管什么 |
|---|---|---|
| 1 | `prompt/review-rules/review.md` | 核心不变量：执行模型、真值优先序、P0 六分类、三档术语 |
| 2 | `prompt/review-rules/review-process.md` | Step 0–7 全流程、Blocker Gates、Gate 证据规则、H.2–H.5 设计语义 |
| 3 | `prompt/review-rules/fix-guard.md` | 修复守则（动手前 5 件事、一次一条、修后留痕） |
| 4 | `prompt/review-rules/review-cmds.md` | 6 个任务命令入口与不可裁剪的通用强制门 |
| 5 | `prompt/review-rules/review-patterns.md` | 模式库（含 P0 必检清单与验证命令） |
| 5.5 | `prompt/review-rules/review-publication.md` | **出版标准（V3.7）**：DP-1..DP-6 文档、CP-1..CP-6 代码、零欠账（禁 defer）、顺序迭代、Review 期间代码冻结 |
| 5.6 | `prompt/review-rules/review-tutorial-rubric.md` | **教程 rubric（V3.12）**：TR-0..TR-6（问题入口/示例/失败对照/小结/术语），G13；G18 冷读 |
| 5.7 | `prompt/review-rules/review-units.md` | **单元级 review（V3.12）**：每篇独立账户、至少 2 轮 full、每单元至少 2 次 review、审查事件、学习范围、G14–G19 |
| 5.8 | `prompt/review-rules/review-me-agent.md` | **me agent 常驻裁决层（V3.12）**：输入边界、职责边界、案件卷顺序、G18 抗辩边界 |
| 5.9 | `prompt/review-rules/review-chapter-contract.md` | **章契约与章级六视角（V3.13）**：Ch1–Ch6 边界、Ch1 抽象级不变量、outline 合同、章切片、CHAPTER-FREEZE |
| 6 | `prompt/README.md` | 三端同步机制：改了源必须同步哪些文件、跑哪些校验 |

> **加载模式（2026-11-25 裁决）**：保持 Full 必读；Lite/按需加载**未启用**。
> `Skill Invocation Log` 只能做形状检查（无法证明真实 Skill 调用），在补上可验证性之前，
> 不得以节省 token 为由跳过本表。

运行时副本 `.claude/rules/review-core.md`、`.claude/rules/review-process.md`、`.claude/rules/fix-guard.md`
由上面三个源手工同步，内容同源。

## Build & Test

- Build：`cargo build`（workspace 根在 `os/`）
- Test：`cargo test`；Lint：`cargo clippy`
- 内核宿主测必须显式带形态：`cargo test -p minix-kernel --features mock`（CI 作业 `kernel-tests.yml` 的 `host-default-form` 腿即此命令，`2026-10-12` 现跑 831 通过 / 0 失败 / 8 忽略）。`SD-30` 已清空三包默认形态，裸跑 `cargo test -p minix-kernel` 会被 `os/kernel/src/lib.rs` 的 `form_contract` 编译期绊线当场挡住——那是设计行为，不是缺陷，别去放宽绊线
- 权威编译门配方：docker `minix-ci:1.94` + `-m 2g -j 1`，**挂载仓库根并把工作目录指到 `os/`**：
  `docker run --rm -v "$PWD:/work" -w /work/os -m 2g minix-ci:1.94 cargo test -j 1 -p <pkg>`（在仓库根执行）。
  挂载点不是可有可无的：以 `os/` 为根挂载会让任何读仓库内 C 源或工具的宿主测试假红
  （判例：`minix-types` 的 `test_c_bridge_fs_stat_offsets_match_rust_layout` 读 `tools/atf-c-compat/posix-stubs.c`，
  旧配方下报 `NotFound` 而被误记成代码债）；三架构真机门见 `os/qemu-tests/README.md`

## Directory Layout

```
minix3/              — 原始 Minix3 C 源码（ground truth，禁止修改）
os/                  — Rust 实现：内核、用户态服务器、驱动、库
rewrite-notes/       — 活跃重写文档：rewrite-notes/{stage}/{doc}.md；过程元数据在 rewrite-notes/meta/
redesign-notes/      — 方向探索文档（重写稳定后启用；现存内容是未收敛的存量思考）
study-notes/         — 早期 Minix3 学习笔记（AI 生成，不作事实基线）
book/                — mdBook 成品区（后续从笔记树抽取）
prompt/              — 规则与技能的唯一真相源（含本文件所路由的规范）
.claude/ .codex/ .trae/ .agents/ — 三端运行时适配（派生自 prompt/，不手写新规则）
tools/               — 门禁与构建脚本（路径真源：tools/notes-layout.conf）
tmp/                 — 会话产物与取证，整域不入库（evidence/ log/ bin/ nk4a/ 等）
```

三棵笔记树于 2026-10-07 取代旧的 notes 伞目录，并剥掉 rewrite 分区下那层已废弃的模块目录：正式稿只保留 `<stage>/<NN>-<slug>.md` 一层；`16-smp.md` 当前在 `draft/` 待迁。2026-11-21 起过程元数据（todo 账本、review 轨迹、设计快照）统一在 `rewrite-notes/meta/`；`draft/` 与 `archive/` 暂留 stage 目录，待稿件稳定后删除。旧→新逐文件对照见 `rewrite-notes/MIGRATION.md`。

**中间产物目录约定**：`rewrite-notes/meta/`（todo 账本、review 轨迹、设计快照；原各 stage 的 `.design/` 已迁入 `meta/design/<stage>/`）与已废弃的 `tmp_design_and_todo/` 视为中间产物，**正式文档绝不引用**（引用即 P0-process-violation）；正式文档必须自包含，引用指向文档、代码、C 源的绝对路径。会话产物（日志、镜像、评审证据）一律进 `tmp/` 的功能子目录，仓库根不允许散落文件——细则见 `prompt/WORKFLOW-OPEN-ITEMS.md` F-C。

## Key Constraints

- `#![no_std]` everywhere except `#[cfg(test)]`
- 错误类型必须映射到 Minix3 的 errno 值，禁止自造错误码
- 硬件通过 trait 抽象，不把 CR3/PTE 位之类暴露给 OS 语义层
- **执行模型按模块类型区分**：用户态服务器（VM/PM/VFS 等）= 单线程事件循环，`!Send`/`!Sync`/`Rc`/`RefCell` 合理；**Kernel = SMP + BKL（自旋锁）**，共享数据需 `Arc`+`Mutex`/`Atomic`，禁止 `Rc`/`RefCell` 跨 CPU；BKL 临界区内不得 sleep / schedule / IPC
- **⛔ 抽象语义，不描述机制（本项目的第一原则）**：区分「OS 语义对象」与「硬件承载对象」。同一层的代码拥有同一语义，不同层的差异待在该待的地方——优美不是让三个实现长得像，而是让接口根本看不见硬件差异。判据三问、边界条款（arch trait 自身可谈硬件名；启动契约不在射程内；禁止为漂亮提前改契约）见 `prompt/review-rules/review-core-semantics.md` 与模式库的对应总括模式
- **真值优先序**：`Minix3 C 源码行为 > 设计契约 > Rust 实现 > 设计/技术文档 > AI 分析`。拿不准就去 `minix3/` 读原始 C 代码
- **三档术语**：Rewrite（保持外部行为）/ Refactor（不改语义的重构）/ Architectural Evolution（必须三处一致标注 `[ARCH: ...]`：文档 + 设计 + 代码）
- **⛔ 仓库级 CI 门**：`pattern-gate` / `check-command-boundary` / `arch-gated-test-count` 见 `.github/workflows/rules-consistency.yml`；`prompt/` 不重抄其检查项。
- **⛔ 出版标准（V3.7）**：文档与代码都必须达到出版标准才可 CONVERGED——文档禁过程编号/中间产物引用/迭代历史/待办（`tools/doc-publication-check.py` DP-1..DP-6；用户本人笔记只允许放 `<!-- user-note: … -->` 注释块），代码禁占位实现/静默抑制/过程编号与迭代叙事注释（`tools/code-publication-check.py`）
- **⛔ 教程就绪（V3.12）**：每章必须先有问题入口（TR-0），并有最小可运行示例、失败对照、小结、术语定义（`tools/tutorial-rubric-check.py`）；学习目标/前置知识由结构评审与 G18 判定，不再强制章首小节；缺项 = P1，不得 CONVERGED
- **⛔ 可读性冷读（V3.12）**：确认轮必须新起独立 READER-C 做整篇冷读，学习范围表由作者确认，报告 `HARD-REJECTIONS: 0`（G18）；机械门全绿不能替代人工读得进去
- **⛔ 审查事件（V3.12）**：单元 review 先 `review-units.py event plan/complete`，`mark`/`gate` 消费 `meta/review/events.csv`；旧版报告、跨篇报告、同一报告重复背书一律拒绝（G19）
- **⛔ 轮次硬上限（V3.8）**：同一篇最多 3 个修改轮（跨 edition 累计）；未收敛即强制整节重写，不开第 4 轮；重写后只允许 1 次确认轮
- **⛔ 零欠账（V3.7）**：不允许 defer。`②/⑥/SUGG/OPEN-DEBT/非阻断 backlog` 不再作为延期出口；唯一例外是 `DECISIONS.md`（全路径 `rewrite-notes/meta/coordination/review-eval/DECISIONS.md`）的 `defer-approved` 判决行（日期 + 具体条目 + 到期条件 + 不做后果）。**STOPPED 不是欠账出口**：`STOPPED` 仅当 G1–G19 全绿（G3/G8/G12 也不例外）；`STOPPED-LIST` 只能记录作者签字的 `wontfix/out-of-scope` 且 `status=CLOSED`，不得记录 open/improve/suggestion，不得结转，再启用须重新立 finding。顺序迭代：当前篇及其之后的文档/代码可改（迭代 D01 = 全仓可改）；已批准的前序篇是冻结区，改动需用户人工批准；当前篇 CONVERGED 前不得开下一篇。TODO 单一账本 = `rewrite-notes/meta/coordination/todo-ledger/<stage>.yaml`（`tools/todo-ledger.py`）；01/02 旧 todo markdown 已迁移删除，其余 stage 迁移后同样删除
- **P0 六类**：P0-fact / P0-code-bug / P0-design-deviation / P0-design-missing / P0-design-wrong / P0-test-missing
- **⛔ 显式调用技能**：必须通过 Skill 工具真正调用技能，scan.md 的 Skill Invocation Log 只记实际调用；"规则已加载"不算调用
- **⛔ Gate 证据强度分级**：L1 工具输出（A/D/E 门必需）、L2 手工 grep（B/C 可接受）、L3 推断（视为 FAIL，除非写明 `MANUAL_FALLBACK` 理由）。**没有附命令与输出的「✅ 通过」一律作废**；A/D/E/G10–G13 还要 `tools/verify-check.py --scan <scan.md> --require-replay --doc <doc>` 重跑 `command:` 并比对 exit/stdout-sha256，只有关键词不算 L1
- **文档与代码同步**：任何文档 review 必跑 Doc Code Sync 七项（`prompt/review-rules/review-doc-checklist.md` §4）
- **VERIFY-CHECK 的同 agent 局限**：单 session 里验证者与被验证者是同一个模型，必须显式标注"同 agent 验证 + 已重放 grep 命令"；consistency < 90% 就写 NOT PASS，不给模糊结论；有条件时优先跨工具只读复核

## Review Workflow

1. **声明 scope**：目标文件、模式（doc / code / full）、STATE.md 状态；doc 模式同时用 `tools/review-units.py next <doc>` 声明本轮 T1/T2 单元。状态目录按 `{stage}` 分组且三工具隔离：`.review/{tool}/{stage}/`（Trae 用 `scans/` 扁平结构，Claude 与 Codex 用 `{doc-stem}/` 子目录）
1b. **裁决默认走 `prompt/me.md` me agent**：遇到需要裁决的事项，读 `prompt/me.md` 起 subagent 扮演作者判决并写 `deputy-log.md`；作者在场时可直接说"我来裁"覆盖。不需要在 kickoff prompt 里重复声明。
2. **Step 0 硬阻断预检**（所有模式强制）：STATE 预检（`review-state-validate.py`）+ 制品存在性（scan/structure/SYMBOLS/VERIFY-CHECK，由 `verify-check.py --preflight` 检查）+ 关联代码清单。design/outline 快照是**可选写作输入**，不再要求 `ls` 四条快照、不再做快照覆盖检查，缺失也不补生成；Gate H 只查 H.2–H.5 的语义一致性。
3. **Blocker Gates**（0 / A / B / C / D / D-6 / D-Impl / E / G / H）：每门必须附实际命令与输出证据；任一门失败 → scan.md 标 DRAFT，STATE.md 不更新
4. **产出**：scan.md（单文件汇总：Skill Invocation Log / Blocker Gates 状态 / Step 0 预检结果 / Issue List / structure 摘要）+ structure.md（文档 review 的 12 节骨架分析）+ SYMBOLS.md（覆盖率穷举）+ VERIFY-CHECK.md（独立验证，consistency ≥ 90% 才可 CONVERGED）
5. **修复原则**：P0 全修完才可 CONVERGED；文档与代码保持同步；严格遵守 `prompt/review-rules/fix-guard.md`
6. **收敛停止**（Step 7.1）：同篇修改轮达 3 轮即停止修改并整节重写（V3.8 硬上限，跨 edition 累计）；第 3 轮后仍 `open>0` 时只能 `NOT CONVERGING`；`STOPPED` 仅当 G1–G19 全绿、零欠账（G3/G8/G12 也不例外）。不得开第 4 轮 / 连续两轮新增 P1 ≤ 1 停止寻找新问题（状态仍按出版标准判定） / 本轮成本 > 上一轮 80% 而新发现 < 20% 停止 / 首轮零发现触漏检自检（随机抽 3 项重跑，仍零发现才交付）。**本条只适用于普通 review 命令；review-loop 轨道的收敛判定以 `review-evals.md` §6A 四态模型为准**（V3.4-r8 消歧，不得混用两套收敛定义）
7. **每次 review 记录 Step 5.7 Rule Discovery 候选**，但规则升版只在批次边界评估（每两篇/一个明确批次）；不在当前篇中途加门；新增规则必须说明替代或合并了哪条旧规则，否则只记录不晋升

## 任务命令与技能

任务一律先走**决策树**再落命令：`prompt/review-rules/review-cmds.md` §一b 给「任务性质 → 命令 → 技能」的路由树（新会话第一眼该看它，别先看名字最像的技能）。6 个命令入口：`full-review`、`style-fix`、`code-excellence`、`test-audit`、`todo-fix`、`style-bible`。旧 Profile A–K / O / P / R / AG 保留为别名，对账表见该文件 §八。**通用强制门任何命令都不可裁剪**：锚点纪律门、测试名对账门、文风门、translate 防线、fix-guard、文档-代码同步、教学构件承载门（机制文档的分析/实现章无码、诊断章无命令 = P1，`tools/doc-code-density-check.sh`）。

技能清单与调用时机见 `.codex/skills/`、`.claude/skills/`、`.trae/skills/`；源在 `prompt/skill/`（9 个领域技能、`review-scan` 与 `review-loop` 两个编排器）。

**Review workflow 试点循环（2026-11-07 新增）**：`review-loop` 是文档加关联代码的固定循环与流程评测入口，源在 `prompt/skill/review-loop.md`，规范源为 `prompt/review-rules/review-panel.md` 与 `prompt/review-rules/review-evals.md`，数据在 `rewrite-notes/meta/coordination/review-eval/`。它不是第七个任务命令，复用上面六个命令；普通 review 不走它。试点批次：`01-stage-kernel` 的 01–10 篇，之后 `02-stage-vm` 与 `03-stage-rs` 的 01–10 篇。

> **一致性约定**：`.trae/skills/`、`.codex/skills/` 与 `.claude/skills/review-scan/` 全部由 `prompt/skill/` 经 `tools/generate-derived-skills.sh` 生成（编排器源在 `prompt/skill/review-scan/`，运行时差异用 `<!-- @if:claude -->` / `<!-- @if:codex -->` 条件块表达，Claude 专有的 `allowed-tools` 字段只进 Claude 份）；只有 `.claude/rules/*` 三份运行时副本属手工同步。改完源必须跑：`tools/generate-derived-skills.sh` → `tools/check-review-rules.sh` → `tools/lint-review-rules.sh`，三条全绿才算改完（历史文本里的“四道门”= 这三道 + 各工具 `--self-test`，不是第四种漂移检查）。这三道门已由 `.github/workflows/rules-consistency.yml` 在 CI 常驻执行（连同门自身的 `--self-test` 与各工具自测：文风/锚点/承载门/引用对账/迁移/unsafe/模式/断链），不依赖任何人记得跑。
