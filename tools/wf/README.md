# tools/wf — 一个闭环 × 一张表

14 步的差异全部在 `table.py`；`engine.py` 只有规则。状态从 git、harness 会话库与只追加
账本 `rewrite-notes/meta/wf/ledger-exp-20261201/events.jsonl` 重算，账本里没有可改写的「状态」字段。

「只追加」靠 git 历史核验，不靠自觉：账本必须提交入库。账本从未提交、或提交之后又追加了
事件时，`verify` 的 `ledger.anchored` 为 false、`progress` 打一行 `⚠ 账本未入库`、
作者终审 pass 被拒（单元的 converged 不受它影响）。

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

## 报告合同（2026-12-01 起；2026-12-03 行级无效修订）

- 只有 `## Findings` 与 `## Verdicts` 两节；多一个 `##` 节整份拒收。
- 发现行：`- [P0|P1|P2|P3] <位置> — <主张> — <最小修法> — 依据: <id, id>`。
  `[HARD]`→P1、`[SHOULD]`→P2 兼容；修法可以留空（`decide` 的 `detail` 仍必填）。
  P0 只用于事实错误，评审者不得把别的问题自升为 P0。
- 「依据:」之后**整段都是依据**：文档标题里含 ` — ` 不再把字段拆坏。
- 依据只认 id（`fact#F1`、`scope#ML-1`、`§N.M`、`F-xxxxxxxxxxxx`）；散文说明放 note，
  **note 不参与依据集**。一段里抽不出 id 只丢弃那一段；一个 id 都抽不出时该 verdict 不作数，
  但不作废整份报告。
- 无级别的「标签: 说明」列表项（`回读: …`、`结构判定: …`）是 brief 要求的角色探针/自评行，
  进 notes，不产生 finding，也不作废报告。**需要修改的问题必须另写成带级别的 finding 行**。
  带了级别却解析不了的行（缺字段、位置写错）→ `unparsed` → 整份作废。
- 报告只能用 Write / Edit 工具写。登记时按会话库重放它对该文件的全部 Write / Edit，
  结果必须等于磁盘内容；用 shell/python 改过的报告退回整行出处核对（磁盘上每一行都得是
  该会话自己写过的**整行**，被 Edit 删掉的行不得复活）。
- RESOLVED 要 finding id + 双引号引文，且必须由提出这条 finding 的角色（或作者）给出。
  引文必须是该位置**当前文本**里唯一的片段（≥8 字符），且该位置自这条 finding 最后一次
  OPEN 之后变过（design 单元也认 `os/` 下的提交）。不再要求引文是 diff 的 + 行。

## 命令

```bash
python3 -m tools.wf next     --doc 01-stage-kernel/01-boot-shim-bootstrap --json
python3 -m tools.wf plan     --doc <doc> --unit <unit> --cause 首次|重判|确认|作者指令 [--notes ...]
python3 -m tools.wf dispatch-check --round <rid>                       # 派发后立刻核对（只读）
python3 -m tools.wf preflight --round <rid> --role <role> [--report p]  # 评审者结束前自检（只读）
python3 -m tools.wf result   --round <rid> --role <role> --report <path> --session <sid>
python3 -m tools.wf decide   --round <rid> --decisions <json>
python3 -m tools.wf gates    --doc <doc> --unit <unit>
python3 -m tools.wf verify   --doc <doc> --unit <unit> [--brief]
python3 -m tools.wf progress --doc <doc>
python3 -m tools.wf handover --doc <doc>
python3 -m tools.wf audit    --doc <doc>
python3 -m tools.wf author   --act read|reclassify|resolve|defer --mid <message-id> ...
python3 -m tools.wf recover  --round <rid>
python3 -m tools.wf --self-test
```

## 无人值守循环（主对话按 `next` 执行）

1. `next --doc D` → `{action: plan|dispatch|decide|fix|gates|author|stalled|done}`。
2. `plan`：按返回的 `cause` 开轮。起因只有四种（旧名 重派/依据集变化/规则变化/裁决 归入
   重判，清扫 归入 确认），各有准入：
   - **首次**：本单元还没有轮。
   - **重判**：有活可干（未决 finding / 缺覆盖 / 缺派发 / 门未过），且上一轮之后发生过点什么
     （新 finding、触及本单元或上游的提交、decide/作者事件、规则变了、有缺派发）。
     上一轮零新增且此后无变化 → 拒绝：不为空转开轮。
   - **确认**：全部位置已有有效 verdict 且无未决 P0/P1/P2；用来凑够「连续两轮仅 P3/无发现」。
   - **作者指令**：上一轮之后必须有作者事件（author read/defer/resolve/reclassify）。
   所有起因都要求：工作区干净、上游全部 converged、上次标了 FIX 的都有对应提交。
3. `dispatch`：**首条消息逐字用 `next` 给出的 `bootstrap`**（每个角色一段，几百字），
   不要增删一个字符；**不要把提示文件读进主对话的上下文**。子代理第一步自己 Read 任务说明
   （`<role>.prompt.md`），读回执核对它逐行读全、且读到的就是账本记下的那一版（内容哈希）。
   报告写到 `out` 指定路径。
   模型档位：评审子代理不得是已知的低档/免费档（名字里带 economy、eco、free、mini、lite、haiku），
   查不到模型名同样不合格；主对话用什么模型不影响。
   派发后立刻跑 `dispatch-check --round <rid>`：首条消息差一个空格这类错误，在成本还小时
   就能发现。
4. `result`：登记报告。作废分两类：
   - **整份 void**：首条消息不符、后续 user 消息、必读没读全、读禁读集（本轮与历史报告、
     账本）、报告不是该会话 Write/Edit 的产物、模型档位、轮中规则或必读内容变了、
     nonce/节结构不对、有解析不了的行。void 报告的 finding 照收（P11），位置不计覆盖。
   - **行级无效**：verdict 行自身的证据不成立——引用解析不了、RESOLVED 的引文/位置/身份
     不对、位置不属于本单元、在自己有未决阻断 finding 的位置写 OK。这一行不计覆盖，
     其余行照常登记。
   评审者结束前先跑 `preflight --round <rid> --role <role>`：与登记同一套规则，只读，
   按提示补读或改行，不必知道自己的 session id。它不给任何豁免。
5. `decide`：每个未决 P0/P1/P2 给 FIX / ADJUDICATE / ESCALATE 去向；FIX 必须有触及该位置的提交。
6. `fix`：未清 P3 当轮修掉（同样要有提交）；修完 → `gates` → 回到 1。

**工具批次之后**：规则指纹（本包 + 表里引用的 brief + 门工具 + 技能）绑定在每一轮和每一次
门 PASS 上。任何一处变了：所有单元的门过期 → 逐个 `gates` 重跑即可，已登记的 verdict 不过期、
不需要重开轮；只有「还有角色缺报告」的在途轮才过期 → `next` 给 `plan 重判` 并标 `stale_round`。

`verify` 的 `converged` 要求（作者裁决，2026-12-01；P3 与处置语义 2026-12-03 修订）：

1. 每个位置有有效 OK/RESOLVED（OPEN 一律不算覆盖）；**最后真实轮**的 verdict 允许
   对回该轮 plan 记录的位置 blob——该轮 P3 的修复提交会让 verdict 的 deps 过期，
   这不等于没评过，不算欠账；
2. **无未决 P0/P1/P2**。一条阻断级 finding 算「已处置」只有两条路：提出者在非 void 报告里
   给了 RESOLVED / RETRACTED；作者亲笔 `author resolve` / `author defer`（记 `defer-until` /
   `defer-consequence`，到期自动回到阻断）。**位置变了不算处置**——旧实现里任何一次触及
   `os/` 的提交都会把 code 单元的全部未决 P1 从阻断清单里抹掉。
   提出者已经 RESOLVED、之后因位置或上游又变而过期的 finding 不重新成为欠账（已复审过一次），
   但它的位置要重判，提出者会在下一轮的未决清单里再看到它；
3. **P3 必须当轮修掉**，修完不需要再开确认轮。判据是 finding 的位置在最后一次 OPEN 之后
   变过（design 单元也认 `os/` 下的提交）；位置没变的 P3 仍是未决、继续阻断；
4. **连续两轮「只出现 P3 或无发现」**（`clean_rounds >= 2`；轮次要有非 void 派发，
   且该轮没有产生新的 P0/P1/P2）；
5. 每个角色至少一次非 void 派发；6. 门在当前切片/内容上通过；7. 上游全部 converged；
8. 工作区干净。

收敛之后再改正文或代码：涉及位置的 verdict 过期 → 未覆盖 → 重开轮；只重跑门不会让它重新
收敛。最后一批 P3 的修复提交本身不会再触发确认轮。

## 省 token 的用法（不影响判据）

- **主会话每个单元（或每几轮）换一个新会话**，只读 `handover --doc D` 的几 KB 简报。
  实测两个长命主会话平均上下文 45 万 token，占总 token 的 64%。
- 看状态用 `verify --brief` / `progress` / `handover`；完整 `verify` 只在排查时用。
- 派发用 `bootstrap`，不把 16–27 KB 的提示文件读进主对话，也不再逐字抄一遍。
- 评审者结束前跑 `preflight`：账本里 45 份报告（1.1 亿 input token）只因一行引文或引用写错
  就被扔掉重跑。
- `plan` 拒绝就是不该开轮：按它的话处理，不要换起因硬开。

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

级别写 `[P0]`–`[P3]`；兼容旧 brief 词：`[HARD]→P1`、`[SHOULD]→P2`。OPEN 的引用只从
`依据:` 段提取，说明段不参与引用解析。多余 `##` 节整份拒收；发现行解析不了 → `unparsed`
→ 整份作废；verdict 行证据不成立 → 行级无效（见上）。

## 已知限制

- `code` 单元以设计文档为位置、C 源为必读，门是 `cargo-check` 而不是 `cargo test`；Rust 代码
  由角色按 brief 读，读回执不逐文件覆盖 Rust 源码；设计 claim 的依据集不含 Rust 代码 blob。
- 正文与大纲的 `§N.M` id 相同；finding id 已把 unit 计入哈希，但正文 verdict 引用
  「大纲节点」时仍用同一个 id（basis 优先取正文自己的节）。
- 确认轮是全量重判（每个角色判全部必判位置）；窄轮切片、增量确认轮尚未实现。
- P2/P3 工作清单见 `prompt/TODO-workflow-glm5.4-20261130.md` §16、§23；P2-16（模板往返测试）、
  P2-17（外部门坏样本全跑）仍是待办。
- `plan.json`/提示在 `tmp/workflow-wf/runs`，不入库；账本记了 `plan_sha`/`prompt_shas`，
  tmp 被清理后该轮不能重放。
- opencode 读回执的 P0 已修，但尚未在真实 opencode 会话上复验。
