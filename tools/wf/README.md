# tools/wf — 一个闭环 × 一张表

14 步的差异全部在 `table.py`；`engine.py` 只有规则。状态从 git、harness 会话库与只追加
账本 `rewrite-notes/meta/wf/ledger-exp-20261201/events.jsonl` 重算，账本里没有可改写的「状态」字段。

## 单元

每篇文档 13 个单元，顺序即依赖：

```
scope → fact → outline-ch12 → body-ch12 → code
      → outline-ch34 → body-ch34
      → outline-ch5  → body-ch5
      → outline-ch6  → body-ch6
      → ch7 → seam
```

- `scope/fact/outline-*`：整份 meta 产物。
- `body-ch12/ch34/ch5/ch6`、`ch7`：正式文档的章切片（`## N.` + 章内 `### N.M`）；
  评审者只读切片，不读整篇；门也只跑切片。
- `code`：最新 `meta/design/<stage>/<NN>-design.vN.md` + `doc_code_ref.csv` 里的 C 源；
  代码冻结后重开本单元要先解冻。
- `seam`：全篇章级位置；只查衔接，finding 必须给两个真实存在的节坐标（C1.7）。

角色、输入、门都在 `table.py`。D01–D10 用同一套单元；`units_for(doc)` 生成路径。

## 报告合同（2026-12-01 起）

- 只有 `## Findings` 与 `## Verdicts` 两节；多一个 `##` 节整份拒收。
- 发现行：`- [P0|P1|P2|P3] <位置> — <主张> — <最小修法> — 依据: <id, id>`。
  `[HARD]`→P1、`[SHOULD]`→P2 兼容；修法可以留空（`decide` 的 `detail` 仍必填）。
- 「依据:」之后**整段都是依据**：文档标题里含 ` — ` 不再把字段拆坏。
- 依据只认 id（`fact#F1`、`scope#ML-1`、`§N.M`、`F-xxxxxxxxxxxx`）；散文说明放 note，
  **note 不参与依据集**。一段里抽不出 id 只丢弃那一段；一个 id 都抽不出时该 verdict 不作数，
  但不作废整份报告。
- RESOLVED 要 finding id + 双引号引文；引文必须在最后一条 OPEN 之后的新增行里、且当前仍存在。

## 命令

```bash
python3 -m tools.wf next     --doc 01-stage-kernel/01-boot-shim-bootstrap --json
python3 -m tools.wf plan     --doc <doc> --unit <unit> --cause 首次
python3 -m tools.wf result   --round <rid> --role <role> --report <path> --session <sid>
python3 -m tools.wf decide   --round <rid> --decisions <json>
python3 -m tools.wf gates    --doc <doc> --unit <unit>
python3 -m tools.wf verify   --doc <doc> --unit <unit>
python3 -m tools.wf progress --doc <doc>
python3 -m tools.wf author   --act read|reclassify|resolve|defer --mid <message-id> ...
python3 -m tools.wf recover  --round <rid>
python3 -m tools.wf --self-test
```

## 无人值守循环（主对话按 `next` 执行）

1. `next --doc D` → `{action: plan|dispatch|decide|fix|gates|done}`。
2. `plan`：按返回的 `cause` 开轮；读生成的 `*.prompt.md`。
3. `dispatch`：用 Agent 工具**逐字**把提示文件内容作为子代理的首条消息（不要增删一行），
   报告写到 `out` 指定路径；子代理模型与主对话同档。
4. `result`：登记报告。任何首条消息不一致、后续用户消息、没读全、读禁读集、报告不是
   该会话 Write 的产物、模型不同档、报告格式不合、`unparsed` 非空——整轮 void，
   finding 保留（P11）。
5. `decide`：每个未决 P0/P1/P2 给 FIX / ADJUDICATE / ESCALATE 去向；FIX 必须有触及该位置的提交。
6. `fix`：未清 P3 当轮修掉（同样要有提交）；修完 → `gates` → 回到 1。

`verify` 的 `converged` 要求（作者裁决，2026-12-01；P3 语义 2026-12-03 修订）：

1. 每个位置有有效 OK/RESOLVED（OPEN 一律不算覆盖）；**最后真实轮**的 verdict 允许
   对回该轮 plan 记录的位置 blob——该轮 P3 的修复提交会让 verdict 的 deps 过期，
   这不等于没评过，不算欠账；
2. **无未决 P0/P1/P2**——P2 是阻断级，必须当轮修；只有作者亲签 `author defer`
   （记 `defer-until` / `defer-consequence`，到期自动回到阻断）能把它移出阻断；
   **P3 必须当轮修掉**，但修完不需要再开确认轮。判据是 finding 的位置在最后一次
   OPEN 之后变过（design 单元也认 `os/` 下的提交）；位置没变的 P3 仍是未决、继续阻断。
   已修 P3 因后续提交而 RESOLVED 签名过期，不重新变成欠账；
3. **连续两轮「只出现 P3 或无发现」**（`clean_rounds >= 2`；轮次要有非 void 派发，
   且该轮没有产生新的 P0/P1/P2）；
4. 每个角色至少一次非 void 派发；5. 门在当前切片/内容上通过；6. 上游全部 converged；
7. 工作区干净。门在修复后的当前内容上重跑，因此收敛之后的任何改动都会让门过期，
   必须重新开轮；最后一批 P3 的修复提交本身不会再触发确认轮。

## 报告合同（P9）

模板由 `report.template()` 生成，解析器同一模块。只有两节：

```
DISPATCH-ID: <nonce>

## Findings
- [P1] <位置> — <主张> — <最小修法> — 依据: <上游条目>

## Verdicts
- <位置> OK — <上游条目>
- <位置> OPEN — <finding id> — <说明> — 依据: <上游条目>
- <位置> RESOLVED — <finding id> — "<修复后原文片段>" — 依据: <上游条目>
```

级别写 `[P0]–[P3]`；兼容旧 brief 词：`[HARD]→P1`、`[SHOULD]→P2`（P0 仅事实错误，评审者不得自升）。OPEN 的引用只从 `依据:` 段提取，说明段不参与引用解析。

多余 `##` 节整份拒收；`unparsed` 非空整份作废；RESOLVED 引文必须在**最后一次 OPEN**
之后的新增行里、且当前仓库仍有这段文字；引文位置必须等于 finding 的位置。

## 已知限制

- `code` 单元以设计文档为位置、C 源为必读；Rust 代码由角色按 brief 读，读回执不逐文件
  覆盖 Rust 源码；设计 claim 的依据集不自动含 Rust 代码 blob。
- 正文与大纲的 `§N.M` id 相同；finding id 已把 unit 计入哈希，但正文 verdict 引用
  「大纲节点」时仍用同一个 id（basis 优先取正文自己的节）。
- P2/P3 工作清单见 `prompt/TODO-workflow-glm5.4-20261130.md` §16；P2-16（模板往返测试）、
  P2-17（外部门坏样本全跑）仍是待办。
- `plan.json`/提示在 `tmp/workflow-wf/runs`，不入库；账本记了 `plan_sha`/`prompt_shas`，
  tmp 被清理后该轮不能重放。
- opencode 读回执的 P0 已修，但尚未在真实 opencode 会话上复验。
