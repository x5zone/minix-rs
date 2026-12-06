---
name: workflow
description: Workflow 的 14 步编排入口。2026-12-06 起 D01–D10 以 tools/wf5 为权威（next/round/done/status/author/audit）；旧 tools/workflow-run.py 的 ratify/me-case/provisional-frozen 只用于 D11/D12 legacy 与历史取证。用户说「推进 workflow」「跑 14 步」「开始某篇的某一步」时使用。
---
# Workflow 编排（v5：tools/wf5）

现行 D01–D10 的唯一权威入口是 `tools/wf5`；运行手册 `tools/wf5/README.md`，
六条规则与证据模型见 `prompt/WORKFLOW-V5-PLAN.md`。旧 v4 命令只服务 D11/D12 legacy
与历史取证（见文末）。

## 现行命令

```bash
python3 -m tools.wf5 next   --doc <篇> [--json]
python3 -m tools.wf5 round  --doc <篇> --unit <单元> [--model <模型>] [--notes <说明>]
python3 -m tools.wf5 done   --doc <篇> --unit <单元>
python3 -m tools.wf5 gates  --doc <篇> --unit <单元>
python3 -m tools.wf5 status --doc <篇> [--json]
python3 -m tools.wf5 author waive --doc <篇> --finding F-… --mid <作者消息号> --digest <原话片段>
python3 -m tools.wf5 author edit  --doc <篇> --commit <提交 sha> --mid <作者消息号> --digest <原话片段>
python3 -m tools.wf5 audit  --doc <篇> [--unit <单元>]
python3 -m tools.wf5 selftest
```

模型不设白名单：`--model` 传什么就用什么；每次派发显式传，验收逐条核对每条有实际用量的回复是否就是本轮指定的模型。不传时默认 `opencode-go/hy4-flash`。

## 按 next 行动

`next` 是唯一入口；它给出单元、状态、action 与理由。

| action | 主对话做什么 |
|---|---|
| `fix` | 按列出的 finding 改文件、提交。阻断项写 `Refs: F-…`，P3 写 `P3: F-…`；改动必须落在 finding 的位置上。 |
| `round` | 跑 `wf5 round`（默认 hy4-flash；`--model` 可换）。引擎自己生成任务说明、起会话、验收、入库；主对话不读报告、不转述提示、不写报告。 |
| `gates` | 门失败/过期：先修因，再跑 `wf5 gates` 重跑门；门全绿后 `next` 给 `round` 或 `done`。 |
| `done` | 跑 `wf5 done`：从 git 读最近两轮 plan 重做出处核验，跑全部门，全过才写完成记录。 |
| `upstream` | 先完成上游单元；上游变了，先让上游重新收敛。 |
| `author` | 停下来交给作者：证据损坏，或同一目标三次仍成立，或产物还不存在。 |
| `handoff` | 轮数用尽，如实移交；原文在 `handoff.json`。 |

修复提交被识别后，`next` 会要求 `round` 让提出者确认；确认必须写 RESOLVED 并引用
**位置文本里这次修复新增的原文**（只差空白不算；纯删句允许引用幸存原文；design 单元的
代码修复允许用当前位置文本）。同一 finding 三次仍成立、或同一位置三个不同轮次报阻断，转作者。

## 证据

```
rewrite-notes/meta/wf5/<篇>/<单元>/
  r<NN>-<角色>.md        评审报告：正文由会话写，一行 JSON 头部由引擎在接受时写
  r<NN>.plan.json        本轮事实：head、规则、上游、派发号、报告路径、读回执
  gates/<门>@<sha12>.json 门记录（内容绑定）
  done.json / handoff.json
rewrite-notes/meta/wf5/<篇>/author.jsonl   作者豁免 / 作者编辑
tmp/workflow-v5/runs/...                  运行草稿（不入库）
```

报告与 plan 必须只由一个提交引入、之后只读；被改过、被删除或被改名（含 `git mv`）即证据损坏。
`tmp/` 清掉也能从干净克隆复算状态。引擎的证据提交用 `--no-verify`；作者的内容提交走本地钩子。

## 14 步与单元

| 步 | 产物 | wf5 单元 |
|---|---|---|
| 1 scope | `meta/scope/<stage>/<doc>.md` | `scope` |
| 2 fact | `meta/fact/<stage>/<doc>.md` | `fact` |
| 3/4 Ch1–Ch2 大纲/正文 | outline-ch12 / 正文 | `outline-ch12`、`body-ch12` |
| 5 代码 + 审查收敛 | `os/`（代码集由引擎派生） | `code`（design-review + 三角色） |
| 7/8 Ch3–Ch4 | outline-ch34 / 正文 | `outline-ch34`、`body-ch34` |
| 9/10 Ch5 | outline-ch5 / 正文 | `outline-ch5`、`body-ch5` |
| 11/12 Ch6 | outline-ch6 / 正文 | `outline-ch6`、`body-ch6` |
| 13 Ch7 | 正式文档 Ch7 | `ch7` |
| 14 全篇 review | 六份衔接报告 | `seam` |

第 6 步已合并入第 5 步，不单独开工。每步的产物由主对话先写/改，再 `wf5 round`；
上游未 done 时 `next` 给 `upstream`。14 步的顺序、上游冻结与零欠账规则见 `AGENTS.md`。

## 质量纪律（内容规则，不随引擎变化）

- 报告按 P0–P3 分级：P0 事实/契约错误；P1 本步阻断；P2 应修；P3 记录级。
  P0/P1/P2 阻断收敛；P3 在计数器到 2 时当轮修。
- 报告正文最后一行必须是 `SUBAGENT WORK END`；缺了引擎按「没写完」拒收。它只判断终稿，
  不承担状态机（引擎等进程退出才读报告）。
- 文档步六视角 6/6（beginner-me / g18 / editor / navigator / reference / instructional）；
  大纲 gate 3/3（instructional-outline / editor-outline / reader-b）；
  代码步 design-review + `code-correctness` / `test-audit` / `design-subtraction`。
- 判断只看一手材料：C 源 `minix3/`、Rust `os/`、规则与 brief 原文。读材料要省，禁读别的报告、
  作者记录、旧账本、历史元数据。
- 锚点纪律、P0 六类、三档术语、中文惯用法与禁用词、代码注释（英文、自包含自解释、不含标号）
  都在 `prompt/review-rules/` 与 `prompt/briefs/`，评审者必读；不要用引擎简化它们。
- 技能必须显式调用；需要裁决按 `prompt/me.md` 起 me-agent，作者在场可直接覆盖。

## 旧 v4 命令（legacy，仅 D11/D12 与历史取证）

`tools/workflow-run.py` 的 `start/complete/status/next/dispatch-plan/dispatch-result/me-case/
me-result/finding/finding-reclassify/ratify/author-read` 只用于 D11/D12 legacy 与旧篇目追溯。
其 `ratify`、`provisional-frozen`、`me-case` 链**不得作为 D01–D10 的完成证据**；D01–D10 的
完成只看 `wf5 status` 与 `done.json`。旧纪律与判例在 `prompt/_archive-v3/` 与
`prompt/me.md` 的 v4 段落。
