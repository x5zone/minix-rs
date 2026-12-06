# prompt/ — Minix-RS workflow（v5 引擎 / 规则 4.1）

本目录是规则与技能的唯一规范源。旧 workflow 已整体归档在 `_archive-v3/`，只作素材，
不是现行约束。

## 加载模型（R-1）

| 层 | 位置 | 加载方式 |
|---|---|---|
| L0 常驻 | `review-rules/L0.md` | 每次任务注入；≤600 token |
| L1 任务包 | `review-rules/{doc-review,code-review,test-audit,outline-review,style,process,code-excellence}.md` | 按任务注入，模型不选 |
| L2 条件包 | `review-rules/triggers/*.md` | 命中确定性触发器时注入 |
| L3 全量 | `_archive-v3/` 与全部新规则/briefs | 仅显式 `--full --reason`；失败回退用 |

任务性质判不出来时，用 `python3 tools/rule-inject.py --full --reason "..."` 全量加载，
不猜测。L1 未标 MUST 的条目为 SHOULD；MUST 见 `review-rules/must-items.tsv` 的
`item_id` 与 check，只有 MUST 失败与 P0 计入 `HARD-REJECTIONS`。

> 关于加载顺序：P0 归档是旧体系整体退场，不是「从清单里移除部分规则」，因此不适用
> R-1 的「先建证据门再卸载」；该约束适用于 v4 内部的 L0/L1/L2 加载。
> `review-units.py` 等旧工具保留在 `tools/` 供历史自测，不参与 v4 状态；v4 状态只经
> `workflow-ledger.py`。

## 目录

- `review-rules/L0.md` — 五条常驻核心。
- `review-rules/` — L1 任务包、大纲模板、禁用词表、`must-items.tsv`、checklists。
- `review-rules/code-excellence.md` — 第 6 步设计卓越判据（CE-01..08）。
- `review-rules/triggers/` — P0 模式、章契约、出版标准、unsafe、fix-guard。
- `review-rules/checklists/step-01.md` … `step-14.md` — 14 步逐项清单。
- `briefs/` — 六视角章级 brief、reader-b、大纲两视角、`design-review`、`seam-review`、
  summary-verifier/transition。
- `skill/` — 任务入口与 14 步编排技能。
- `me.md` — 裁决章程（作者授权 me-agent 的边界）。
- `VERSION` — 单一版本轴。
- `_archive-v3/` — 旧 workflow 归档（rules/skill/README/三份旧过程文档/三端运行时副本），只作素材。
- `WORKFLOW-V5-PLAN.md` — 现行 wf5 的设计、六条规则与证据模型。
- `WORKFLOW-REFACTOR-*.md` — 本次重构的输入与执行台账（历史材料）。

## 真值优先序

Minix3 C 行为 > 设计契约 > Rust 实现 > 文档 > AI 分析。

## 构建与测试

- `cargo build` / `cargo test`（workspace 根在 `os/`）。
- 内核宿主测：`cargo test -p minix-kernel --features mock`。
- 机械门自测：`python3 tools/<tool>.py --self-test`、`bash tools/<tool>.sh --self-test`。
- wf5 编排：`python3 -m unittest discover -s tools/wf5/tests -t . -q`、
  `python3 -m tools.wf5 selftest`。
- 账本（legacy）：`python3 tools/workflow-ledger.py --self-test`。

## 改完必跑（三端）

```bash
bash tools/generate-derived-skills.sh
bash tools/check-review-rules.sh
bash tools/lint-review-rules.sh
```

三道门在 CI `rules-consistency.yml` 常驻；本地改规则后必须重放。

## 派生关系

| 源 | 派生 |
|---|---|
| `prompt/skill/<name>/SKILL.md` | `.trae/skills/<name>/SKILL.md`、`.codex/skills/<name>/SKILL.md`、`.claude/skills/<name>/SKILL.md` |
| `prompt/skill/<name>/` | `.agents/skills/<name>` 符号链接 |

派生文件不手改；改源后重跑 `generate-derived-skills.sh`。

## 维护边界

- 规则只写 `prompt/review-rules/` 与 `prompt/briefs/`；`_archive-v3` 只作素材。
- 新增规则必须有真实案例与可重放证据；没有装置的要求只作建议，不进强制集。
- 评审报告、执行台账、过程记录不是规则，不承担门禁。
- `review-units.py`、`chapter-freeze-check.py` 等旧工具保留自测；旧 v4 状态只经
  `workflow-ledger.py` / `workflow-run.py`（legacy，D11/D12 与历史取证）。
- 现行 D01–D10 的编排与证据只经 `tools/wf5`；`tools/_archive/wf/` 只作历史归档。

## 版本

`VERSION` = 4.1（规则版本轴）。现行编排引擎是 `tools/wf5`（2026-12-06 切换）；
所有新规则、brief、技能、README 只引用这个版本轴；旧版本号只存在于 `_archive-v3/`。
