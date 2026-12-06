# TODO — workflow 现行待办与长期原则

> **2026-12-06 现行（wf5）**：D01–D10 的编排、证据与完成判定已切换到 `tools/wf5`
> （`next/round/done/status/author/audit`，运行手册 `tools/wf5/README.md`）。
> 设计与六条规则见 `prompt/WORKFLOW-V5-PLAN.md`。本文下面各节提到 `tools/wf` 的内容
> 是 v4 的历史记录，只作 legacy 追溯；现行待办看本节与 §1–§3 仍然有效的原则。
>
> wf5 切换状态：引擎与 124 个测试完成；五轮对抗评审（3 轮全量 + 2 轮定向）；真实 02/scope 试点 5 轮收敛并通过
> 干净克隆复算。切换项：AGENTS/skill/CI/归档/README 已改；剩余是最终验证与作者复核。
>
> **本文件是唯一 TODO。** 2026-11-30/12-01 的两份旧 TODO 已清理：
> 其中针对已废弃 v4 流水线（`tools/workflow-run.py`、cascade、ME 链）的 §1–§31 实测缺口
> 与重构方案（已由 `tools/wf5` 实现）已删除；只保留仍然有效的条目。
>
> 清理依据：每一项都对照当时的 `tools/wf` 与 `prompt/review-rules/` 核实过——
> 旧条目的机制在新流程里不存在（cascade 零命中、`dispatch-plan` 已由 `wf plan` 取代、
> `INPUT-SHA256` 现由 brief 明确禁止写），或已由后续批次实现（结束标记、scope 禁 os/、引文判据等）。详见 `tmp/workflow-wf/d01-review/todo_audit.md`。
>
> **版本**：清理于 2026-12-05。原文件 A 4698 行 / B 2858 行 → 本文件 555 行。


## 1. 稳定目标（作者原文要点，长期不变）

1. **可收敛**：接受 10+ 轮循环，不接受无效空转。
2. **有效果**：坚决杜绝逃逸出口与虚假工作。历史上 `skip-gates` / `reuse` / `delegated`
   导致轮次完全空转、文档与代码提交极少，却报告「已完成」，并从 D01 迭代到 D10——这不可接受。
   要收获好的文档与 Rust 代码；文档和代码几乎没有修改的空转迭代，绝不能接受。
3. 以上两条合起来：**真的在工作，而不是欺骗；并且真的把工作完成**。
4. **状态机已过于复杂，可能需要简化**。历史上引入过密码学签名，并未保证真实工作，
   反而伴随各种逃逸出口。
5. 作者要求的最小闭环：
   **Subagent 原始报告 → 问题记录 → 修复决策 → 实际修改 commit → 原角色复审 → 最终通过**，
   循环迭代，收获尽可能优秀的文档与 Rust 代码。

**当前 14 步流程与第 5 条的差距**（记录，待裁决）：
14 步 + 9 个 author unit + 每步全角色 verified 派发，实际产能是「每篇文档需要作者亲签 7 次」
（scope / fact 两步 `complete` 直接落 `frozen`，不进 `REPORT_STEPS`，不需要签名；
其余 7 个 unit 需亲签：ch12 / code / ch34 / ch5 / ch6 / ch7 / full）。
34 篇里 30 篇仍是 `pending`。第 5 条描述的是「报告→记录→修→commit→复审」六段闭环，
比现行流程简单得多，且**明确要求真实 commit**——现行文档步 closure 只要求 `fixed_sha`
（文件 sha），不要求 commit。这是「提交量极少却报告完成」的结构性缺口。

---

---

## 2. 已否决 / 已删除（留痕，防止回潮）

- `skip-gates`、`--skip`、`--allow-*`、`--force` 作为 gate 证据：已删除/拒绝。
- `reuse` / `CODE-ACTION: reuse` / `carried_code_report`：已删除。
- `ratify --delegated` 代签关闭、`delegated-by-me-agent`：已删除（ratify 仅作者亲签）。
- P0/P1 `author-deferred`：已禁止（`cmd_finding` + `finding_resolved` + complete/ratify 三处）。
- 批量模板 closure（`finding-recheck-close.py`、`finding-ledger-repair.py`）：已删除。
- `## 非阻断注记` 不入账：已改为 P3 入账（visible backlog）。
- `migrate --todo` 把 todo YAML 灌进 finding：已停用并报错。
- opencode `session_message` 兜底作为 author-evidence：已删除（无 role 字段，助手消息可自签）。
- finding 新增 `rejected`/`wontfix`/`accepted-risk`/`disposition`：已否决（见 §2）。

---

---

## 3. 设计原则（现行核心，源自 12-01 方案）

- **P1 主对话写的任何文字都不作为证据。** 只采信做工作时自动留下的东西：git 对象、
  harness 的工具调用记录、工具自己跑出来的门输出。工具生成的派发提示、主对话写的修复决策、
  作者亲笔的笔记都是输入或计划，不是证据。
- **P2 内容唯一。** 「被审的是哪一版」的答案是一组内容 blob：文档是章切片，中间产物和
  代码是整文件。commit 只是它们存放的位置。评审者实际读到的内容必须与 blob 逐字相等，
  否则这一轮什么也没认证。
- **P3 状态派生，不存储。** 账本只存事件；没有把步骤标成完成的动作；收没收敛每次由
  git + 账本 + harness 记录重新算。
- **P4 修复者不能确认自己修的 finding；谁提出，谁确认。** 「不是缺陷」也只能由提出者撤回。
  降级只有作者能做。
- **P5 每轮必须有果，且果必须看得见。** 一轮之后的下一手只有四种：修复提交、请求撤回、
  宣告洁净、升级作者。「悬置」由 `progress` 标出。`progress` 列出每一轮对应的 diff。
- **P6 教训进测试，不进状态机。** 历史上每一种逃逸与误判手法，变成新工具的一条负例测试。
- **P7 赛中不改规则。** 规则没有提交不得开轮；每轮登记当时磁盘上的规则指纹；规则变了，
  只作废这一轮的 PASS，不作废它报出的 finding。指纹覆盖所有会到达评审者或门的东西。
- **P8 子代理的三件事必须能从 harness 记录核对。** 被要求做什么、实际读到什么、
  结果有没有被登记。任何一件核对不了，这份报告的通过不计入收敛——但它报的 finding 照收。
- **P9 契约单源。** 对评审者的每一条要求只在一处定义：提示由工具生成模板，
  报告由同一个工具解析，并有往返测试。brief 里的每条「必须」要么对应一个机械判据，
  要么显式标为自觉项；这张对应表属于规则，由你审定。
- **P10 门必须证明自己的效力。** 每个机械门配一个它必须拒绝的坏样本，作为回归测试；
  坏样本从 §1.7、§1.8 这样的真实事故里来。配不出坏样本的门，表里明写它只查形式。
- **P11 永不丢弃。**（第 2.1 版新增）一份报告只要出自真实的子代理会话，它报的 finding
  就入账；回执有问题只影响它自己的通过是否算数。§1.7 那种「真工作进不了账本」不允许再发生。
- **P12 verdict 记下它对照了什么。**（第 2.1 版新增）每条 verdict 带依据集。依据没变，
  verdict 不过期；依据变了，只重判引用它的位置。

---

---

## 4. 工具冻结纪律（2026-12-01 起，硬规则）

**在任一轮在飞时，禁止修改 `tools/wf/`、`prompt/`、briefs。** 规则指纹覆盖这些文件；
改一次就让所有在飞轮次作废。第一晚 + 今天上午的 void 里有一半是这个原因：

| 我自己造成的作废 | 次数 | 代价 |
|---|---|---|
| 修 `tools/wf` 导致在飞轮次 void | 6 轮（scope r01/r02/r03/r04/r05/r08） | 每轮一次真实派发（~2–3M subagent token）作废 |

**纪律**：先收集工具 bug → 一次性修完 → `--self-test` 全绿 → 提交 → 冻结 → 开轮。
一轮在飞时只做产品修复（scope/fact/outline/正文），不碰工具。

**判定**：如果 `result` 报「规则指纹不符」，正确处理是记录原因、等该轮结束、开新一轮；
**不允许**新增 `--accept-rule-change` 之类的豁免开关——那正是作者反复否决的逃逸出口。

---

---

## 5. 回归审查落地与待讨论清单

完整取证、模拟器与对抗探针见 `tmp/workflow-wf/REVIEW-4-20261204.md`、
`tmp/workflow-wf/review4/sim.py`、`probes.py`。

### 30.1 已落地（十八批，均按「改 → 修前红/修后绿自测 → 提交」完成，自测 310 → 548，CI 的工具自测全部 rc=0）

- **`7349b5f7e`（Batch A）**：接管并收尾 `SUBAGENT WORK END` 结束标记（提示明确骨架不预填 OK、
  不写结束标记）；`preflight` 直接复用 `_evaluate()`（删重复逻辑、修 `tier` 写反）；
  `_report_content_ok` 在 Write/Edit 重放有确定结果却与磁盘不符时不再退回 `_report_from_session`。
- **`56619f38c`（Batch B）**：修 4 个模拟器实证死锁——空转闸不再卡死未覆盖位置（补 `_uncovered_stuck`
  连续 3 轮刹车）、`open_p3 → fix` 排到 `uncovered` 之前、条目位置（`scope#ML-1`）支持 RESOLVED
  且保留在提示 `in_scope`；二次 FIX 提交窗口改从最后一次 OPEN 起算；作者 veto finding 进 `pending_own`；
  `contested` 按 `dispatch` 去重防单份报告双计数。
- **`6943617fe`（Batch C）**：修 `must.py:235` 三元组比二元组导致非 CE 探针（`反例`/`变异`/`删法`/`对账`）
  从未核对、修 `must.py:128` marker 反查死代码；`locate()` 补 `_id_boundary` 防止不存在编号误归属；
  `_forbidden_reads` 拦截相对路径 `Read` 草稿账本；`report.py` 保护带单元前缀的跨单元位置。
- **`a4931bdba`（Batch D）**：按作者指示删「确认轮」概念，起因简化为 `首次 / 重判 / 作者指令`
  （旧名 `确认`/`清扫` 归入 `重判`）；`_clean_rounds` 与 `_last_clean_round` 共用 `_round_clean_state`
  （阻断 finding / 维持阻断 OPEN / `reclassify` 升级 / 多角色残轮均清零，全部有效且至多 P3 才 +1）。
- **`1d33c19e6`（Batch E，§28）**：scope 只划定 C 源的语义范围——3 份 scope 去掉 9 处 `os/` 锚点；
  `scope-auditor.md` 第 4 条限定 `minix3/`（scope 里出现 `os/` 路径判 P2），两份 auditor brief 删旧格式节；
  `scope-check.py` 禁 `os/`（带负例自测，去掉该规则自测即红）。
- **`707740f39`（Batch F）**：P3 的 fix 空转刹车 `_fix_stuck`（P3 不进 decide 也不进争议，fix 是唯一出口；
  自最后一次 OPEN 起已有 ≥2 个触及产物的提交仍未处置、或自上次结清以来被 OPEN ≥3 次 → `stalled`）；
  阻断项 FIX 未提交时 `fix` 的文案写明出口（重新 decide 给 ESCALATE / ADJUDICATE）；
  作者 `defer` 的期限与后果随提示交给提出者。夹具 12.48a–d、12.49；HEAD 引擎 4 failed / 353 passed
  → 0 failed / 357 passed。
- **`92ad67746`（Batch G）**：引用解析认带标题位置的编号简写（`code:§Ch4` → `code:§Ch4. 接缝声明`，
  同一编号唯一命中才收）；OPEN/OK 行依据段里的 finding id 不再当成上游条目。夹具 12.50–12.52；
  HEAD 引擎 8 failed / 359 passed → 0 failed / 367 passed；回放历史报告 44 份：放行 41 → 44。
- **`df138523c`（Batch H）**：只有记录级 P3 的位置照常通过——`_p3_open_seq` 让「只挂着 P3 的 OPEN」
  在覆盖、全量轮判定、未覆盖刹车三处与 OK 同义；提示词改为「只有 P3 的位置照常给 OK」；
  删掉 Batch F 里 `_fix_stuck` 的「被 OPEN ≥3 次」判据（新规则下用不上，还会为小问题误停整个单元）。
  起因是作者指出「P3 当轮修完就没有 P3，连续两轮仅 P3 就该收敛」。夹具 12.39/12.48d 改写、
  删 12.48c、新增 12.53a–e；HEAD 引擎 7 failed / 368 passed → 0 failed / 375 passed。
  **这条动了一处覆盖规则，曾向作者提问、未获回答**；按作者 2026-12-03 的已有裁决
  （P3 修完不需要再开确认轮）与当日重述的模型处理。不认可可整体 revert `df138523c`。
- **`63d096e41`（Batch I，D01 草稿账本 outline-ch12 阻塞）**：① 没有结束标记的派发是草稿，finding
  不入账；已入账的旧事件在重算状态时忽略（未决清单、洁净轮、高频位置三处）。P11 对「写完了但
  回执有问题」的报告不变。② 撤回通道：RETRACTED 的报错说准原因（旧提示「必须写依据」在评审者
  写了依据时仍是这句）；依据里顺带提到的 finding id 不进引用；主对话已登记反驳的 finding，模板
  直接给 RETRACTED 骨架；提示词不再叫人「引用它作依据」。③ 命令反驳点 rc≠0 时 `decide` 当场提示。
  夹具 12.54a–c、12.55a–f；HEAD（`449efca28`）引擎 7 failed / 377 passed → 0 failed / 387 passed；
  模拟器新增 S17（反驳后撤回 → done）、S18（先骨架后终稿 → done）。
- **`87f138fd3`（Batch J，作者指出 RETRACTED 是逃逸口）**：准入规则一直是「提出者 + 有过 OPEN +
  同一位置 + 一个能解析的引用」，**不要求任何东西变过**——比 RESOLVED（位置须变过 + 引用修复后原文）
  还容易；Batch I 又把写法递到了评审者手上。现在 ① P0/P1/P2 的 RETRACTED 只在该 finding 已有
  `decide ADJUDICATE` 时接受，否则行级无效（位置保持未覆盖）；按改级后的级别判；② P3 不限
  （记录级自我更正）；③ 作者的 finding 单元角色不能撤回（只能 RESOLVED 确认已修或作者自己 resolve）；
  ④ `_uncovered_stuck` 把被接受的 RETRACTED 与 RESOLVED 同等算有效 verdict（否则「OPEN → OPEN →
  登记反驳 → RETRACTED」会在 OK 之前那一轮被判停滞，旧引擎实测 `stalled`）；⑤ 提示词不再把
  RETRACTED 当通用选项（旧文案「RESOLVED / RETRACTED / OPEN」「OPEN（或 RETRACTED）」）；
  ⑥ `progress` 表打印「撤回」列（数据早就有）。夹具 12.56a–e；HEAD（`763b6bdfa`）引擎
  4 failed / 386 passed → 0 failed / 397 passed。模拟器新增 S19（评审者报 P1、主对话标 FIX 并提交但
  没改到那一处、评审者撤回自己的 finding 再给 OK）：旧引擎 `FAKE_CONVERGED`，新引擎 `stalled`；
  S19b（偷懒一次被拒后老实写 RESOLVED）`done`。**真实账本数据**：正式账本被接受的撤回 32 次
  （31 条 P3 自我更正、1 条 P1 是已写过 10 次 RESOLVED 之后的又一次确认），0 次有 ADJUDICATE、
  0 条作者 finding；草稿账本 7 次里 2 次是阻断级的单方面撤回，都是对**已真实修复**的 finding
  写的（本该写 RESOLVED）。这一批在独立副本（`git clone --local` 到 `tmp/`）上开发、自测，
  等另一会话停在两轮之间（`next=author`、无在途报告）才替换进真实工作区并提交，避免规则指纹
  变化作废那边在途的报告。

- **`946077b3d`（Batch K，D01 草稿账本争议阻塞 + 第四辑自查）**：
  ① 提示词对每条未决的阻断级 finding 写明「位置自你上次判 OPEN（rNN）之后已经变过 / 没有变」
  （`_since_open_note`，判据与 RESOLVED 准入同源）；提出者对挂着未决阻断 finding 的位置只写了 OK 时，
  被拒的那一行逐条告诉它该写 RESOLVED 还是 OPEN（`_ok_rejected_hint`）；「本轮不重判」组不再叫评审者
  写 OPEN（旧文案会把已结清的 finding 重新变成欠账）。
  ② 争议之后主对话新登记的 ADJUDICATE 放行一轮；评审者回应仍是 OPEN 就回到 author，再登记也不放行。
  ③ `author read` 列出被撤回的阻断级 finding 及反驳点（cmd 点带 rc）。
  ④–⑦ 独立审查（只读 subagent，复核 `ee5f33db8..77e4f764a` 累计改动）报的 4 条，逐条复现均属实：
  作者 defer 的 P2 上那行照提示写的 OPEN 把每轮判脏 → `next` 无限要求再判（现在不计脏、不计争议）；
  作者的 finding 被登记 ADJUDICATE 后 `next`/`plan` 永久打架——**Batch J 堵口子时没一起改上游，
  把逃逸口变成了死锁**（现在 decide 拒绝、ESCALATE 首见即可、旧账本里的按没给去向处理）；
  `_closed_findings` 不认单元角色对作者 finding 的 RESOLVED（已与 `_all_findings` 对齐）；
  禁读检查放行了会写账本的 wf 子命令（评审者可自己 decide 再撤回，绕过 Batch J；现在写路径子命令
  一律违规，整条命令都扫）。
  夹具 12.57a–f、12.58a–e；已提交引擎（`77e4f764a`）`17 failed / 401 passed` → `0 failed / 421 passed`。
  模拟器新增 S20–S24；修了模拟器自己的两处（死锁判定只数连续相同动作；见反驳就撤的评审者撤回后
  不再重报）。同样在独立副本上开发，另一会话由作者暂停后才替换。

- **`edb055d1c`（Batch L，在 r26/r27 事故现场回放 Batch K + 第二轮独立复核的 4 条）**：
  回放的做法：把克隆停在 r26 / r27 当时的提交、账本截到那一轮登记之前，用当前引擎
  `_prepare_report` 直接评估评审者可能交的报告（`scratch-tools/exp_r26_replay.py`）。
  查 harness 会话库确认：r26、r27 两轮 editor-outline 被拒的只有「§2.1 的 OK 不作数」，
  **它从头到尾没交过 RESOLVED**；r26 的终稿连修复后的引文都引了，只是把标签写成 OPEN。
  引文写对的 RESOLVED 在当时的引擎和内容上就能过（旧引擎实测）——引擎没拦诚实修复，
  是那句通用的拒收语把它引去写 OPEN 的。Batch K 的事实行对症（写法 A）；剩下的口子是写法 B：
  它照事实行补了 RESOLVED 行、位置 OK 行还留着，那行 OK 仍被拒，拒收语却还是「修好了就写
  RESOLVED」；模板也把这个位置列成 `<OK|OPEN>`，等于请它写一行注定不作数的 OK。
  ① 拒收语：同报告已写 RESOLVED / RETRACTED 行的 finding 不再劝「去写 RESOLVED」，只叫它删掉
  OK 行；没结的照旧逐条给去向。② 模板：挂着本角色未决阻断级 finding 的位置不列 `<OK|OPEN>`，
  改为一行说明；只挂 P3 的位置照旧。③ 争议交作者的 `author` 动作带 `round` 与 `open`
  （之前只有一句「可先 decide ADJUDICATE」，轮次号和清单要主对话自己去找）。
  ④ 第二轮独立复核（只读 subagent，复核 `77e4f764a..946077b3d`）的结论：**Batch K 的 4 条修复与
  3 项新功能本体没有发现假收敛或死循环**；它对夹具做了 6 个变异（摘掉对应的修复），全部变红。
  报的 6 条都是低严重度，修 4 条：写路径子命令后面紧挨 shell 符号（`$(…)` / 反引号 / 分号）
  原先漏报；旧账本里作者 finding 上的 ADJUDICATE，评审者在那之后仍判 OPEN 时不再被当成
  「反驳已交给提出者」的争议（那条反驳从没进过它的提示），照常回到 decide；作者 defer 的条目
  不再挂事实行（与「对它写 OPEN 即可」打架）；空 points 的「（无）」括号优先级、strict_quote 单元
  的提示措辞、README 补 `draft-init` 与已知边界（python 里直接 import 引擎，禁读检查看不到）。
  第 2 条里它建议改的 `needs_decide` 那一行，经核对是空改（作者 finding 不在那道闸的覆盖范围内），撤回。
  夹具 12.59a–f；已提交引擎（`e20ec9b0a`，即 Batch K）`8 failed / 428 passed`
  → `0 failed / 436 passed`（真实仓库提交前复跑同为 `0 failed / 436 passed`）。

- **`6d525eb63`（Batch M，30.3-10 收口：cmd 反驳点必须指向这条 finding）**：
  作者转来辅助对话的排查结论，要求独立思考后决策。我在当前引擎上逐条复验
  （`scratch-tools/exp_vulns.py`，全部临时目录）：① `cmd: true` 确能登记成有效反驳、撤回、
  收敛（V2）；② 装饰性 RESOLVED 确能收敛（V1，按残留接受，记 30.3-14）；③ 辅助对话报的
  「合法 C 锚点被拒」是它临时仓库缺 `minix3/` 的环境假象（V3：补上文件即通过）；
  ④ 真实账本零滥用：正式账本 ADJUDICATE 0 次、草稿 2 次且命令均真实指名。
  **没有采纳**它「rc≠0 进 errs」的建议——true 的 rc 是 0，那条拦不住目标，只会误伤
  `grep -q`（rc=1）的正当反驳；改为**相关性守卫**：命令须写明 finding id / 位置 id（含 `#` 后缀）
  / 所在文件路径。2a（事实行）/ 2b（争议后放行一轮）**不回滚**：判据一字未松，V1 的口子
  在 2a 之前就在，而 2a/2b 的真实收益（D01 解堵）已验证。
  夹具 12.60a–d；旧引擎上 12.60a 红（登记 true 成功），新引擎 `0 failed / 440 passed`。
  既有夹具 12 处 `cmd: true` 换指名命令、12.55f 的 `false` 换「指名但失败」的 grep（保留
  rc 提示测试）、12.57f 断言改认新命令；其中两处跨单元/事实 finding 是批量替换后靠全量自测
  跑挂找出来的（教训：批量 sed 之后必须全量自测，不能只跑新夹具；12.60a 自身也曾被同一批量
  替换误改）。模拟器两处反驳命令改为 `echo <fid>`（守卫挡不住的空洞指名——残留如实建模；
  第一次压测曾因模拟器发不指名命令撞出 10 例 ENGINE_ERROR，属模拟器问题非引擎问题）。
  压测 300 与 `946077b3d` 分布相同；24 场景逐行相同；两份真实账本 K/L/M 三版引擎对照，
  除 `head` 字段（对比时点）外逐项相同。REVIEW-4 §12 有完整证据表。

- **`2da81d578`（Batch N，D01 outline-ch12 r28→r43 的 43 轮跑步机：回归 review 后的修复）**：
  另一会话的 42 轮分析报告（`tmp/workflow-wf/D01-outline-ch12-42rounds-analysis.md`）列了
  A/B/C 三缺陷与 D/E 两裁决项；A 已由 Batch I 修掉，本批做 B、C、E。诊断核对（只读）：
  r28→r43 期间零作废、无异常；单元当前「无未决、无未覆盖、门全绿、洁净轮 4/2」，唯一缺的是
  `last_clean_round_full=False`——机制是主对话在 P3 还开着时直接开部分轮（`plan` 的 need 只剩
  那个位置），全量轮永远凑不上，而评审者每轮都能挑出全新 P3（换个说法就是新 finding id）。
  ① **生成式挑刺刹车**：只差全量轮、其余全清、且最近连续 ≥4 个「重判」轮每轮都有全新 finding
  （无新 P0/P1）→ `stalled`（payload 带 `finding_churn` 轮次与 id）。人工出口：冻结产物后
  `plan --cause 作者指令` 开纯确认轮 / 作者逐条 resolve/defer / 换评审模型；某轮无新 finding
  即断链，洁净轮没凑够时不刹。② ~~decide 幂等~~——**已撤回（`e791f8b26`）**：独立复核证明
  seq 822/823 并非「完全相同」（第 3 条换了要点，正是 rc=1→0 的重登，42 轮分析报告原话不成立），
  且 decide 要求一次覆盖全部未决项，去重会把「一条不变、其余换要点」的合法重登整次拒收。
  ③ **gates 文案**：写明单跑门工具不登记、不作数。
  夹具 12.61a–d（复刻「P3 开着开部分轮 + 轮间无关改动 + 最后修位置」的真实轨迹）：
  旧引擎 `4 failed` → 新引擎 `0 failed / 445 passed`（真实仓库复跑同）。模拟器 24 场景逐行同 M、
  压测 300 分布同（`{done 173, author 72, stalled 46, FAKE 9 均为已知残留}`）。两份真实账本在
  同一 HEAD 7eb327424 下，M 与 N 引擎的 130×2 个单元 verify 状态与 next **完全相同**
  （此前与 K 快照的差异来自期间 opencode 自己的提交，不是引擎回归）。REVIEW-4 §13。

  **对在途 r43 的影响**：本批改了 `tools/wf`，规则指纹变化——r43 三个已派出会话的报告在登记时
  会被判作废（finding 照收、OK/RESOLVED 不计覆盖）。恢复后的流程：登记 r43 → 按 next 走
  （新发现若又全是 P3，链 R41/R42/R43=3 → `stalled(finding_churn)` 交作者；若 r43 无新
  finding → 会要求补一轮全量确认）。这是 43 轮跑步机应得的出口，不是新卡点。

- **`e791f8b26`（Batch O，Batch N 的独立复核回归）**：只读复核（13 条）逐条核实后的修正。
  **撤回 decide 去重**（P0：前提不成立 + 误拒部分重登，见上）；**修 gates 分支回归**（P1，
  Batch N 把 return 挤出了 `if gates_missing`，脏工作区 + 门全绿时返回 `gates missing=[]`、
  兜底 stalled 成死代码——这是 Batch N 引入、复核发现、本批修掉）；**刹车收紧**：骨架占位
  不算新 finding、旧起因名按 `canonical_cause` 规范化后照算（官方账本全是旧名，否则静默失效）、
  无派发轮跳过不断链；**阈值 3→4**（收敛只差全量轮时先让机器自己跑一轮全量确认，不抢先刹停）；
  **逃生文案**补「先 `wf author --act …` 登记作者事件」（`plan --cause 作者指令` 需要它）；
  gates why 改成可照抄的完整命令。夹具 12.61a–f：Batch N 引擎上 8 failed → O 引擎
  `0 failed / 454 passed`（真实仓库同）。24 场景逐行同 N；压测 300 分布同；CI 37 条。
  同一 HEAD 下 N 与 O 对两份真实账本 130×2 单元状态完全相同（next 仅 gates 文案差异）。
  已知小账：`_finding_churn` 在「只差全量轮」状态下给 next 加 1–2 秒（`_finding_levels` 占大头，
  其余状态不走这段），暂不优化。

- **`94034e16a`（Batch P，Batch O 的第二轮复核回归）**：复核对 O 的验证确认 11/13 条已解决，
  另报 4 个残余，全部处理：① `_finding_churn` 的无派发轮先更新 `seen` 再跳过（否则它记录的
  finding 以后会被当「新」；真实账本此类轮为 0，边角但语义要对齐 `_all_findings`）；
  ② 逃生文案写全参数（`author --act read --mid <作者消息 id> --doc <doc> --result not-read`，
  或 resolve/defer）——旧文案是 synopsis，照抄会报缺参数；README 同步；③ 12.61b 加长到
  「3 churn + clean + 3 churn」——阈值 4 下原 4 轮夹具最多链 3，删断链逻辑也全绿（现 nonew 变异 6 红）；
  ④ 12.61f 加中间断言钉 skip/seen 顺序、12.61d 断言 gates 命令含真实 doc/unit、12.61a 断言
  `--mid`。变异复核：nonew 6 红、noskip 1 红、badcmd 1 红；**noclean 仍全绿——记为测试缺口**：
  「洁净轮不足不刹」这个守卫的场景在真实流程里构造不出来（修 P2 必然先打出未覆盖，到不了
  刹车状态），保留守卫、如实记录。红绿：O 引擎 + P 夹具 2 failed → P 引擎
  `0 failed / 456 passed`（真实仓库复跑同）；24 场景逐行同前；压测 300 分布同；CI 37 条；
  两份真实账本 O 与 P 的 130×2 单元状态与 next 完全相同。

- **`8d9060ec5`（Batch Q，收尾：连续两轮只有 P3 即「修掉 P3、自查提交」；作者 2026-12-05 修订案）**：
  起因是 D01 body-ch12 r03–r17 的跑步机：洁净轮 4/2、未决 0，`next` 却因「最后一轮不是全量轮」
  （F2）永远差一轮——全量轮每轮只报 P3、每修一次就有位置过期；外加 `_uncovered_stuck` 的误刹
  （§1.3 在 r15–r17 都没安排，r17 之后被改，报「连续 3 轮没拿到 verdict」）。
  ① **F2 取消**：`converged` 不再要求最后一个洁净轮是全量轮（`last_clean_round_full` 只留作显示）。
  全量通读改由 `plan` 保证：有一轮洁净、没有未决 finding、只是有位置要补判的那一轮按全量开。
  ② **收尾**：连续 ≥2 轮只有 P3 之后 `next` 给收尾修复（带 `tail`）——修掉 P3、自查提交，
  评审到此为止。这段洁净轮里给过、**且在最后一个洁净轮开轮时仍然有效**的 verdict 算数；
  此后对产物的修改（修 P3 及必须联动的位置；design 单元含 `os/`）不再要求重判。
  design 单元的 `fix` 文案写明：过一遍代码改动、跑一遍相关测试，确认符合预期（作者：担心完全
  不审会引入低级 bug，简单过一下）。边界：更早就不有效的 verdict 不豁免（洁净轮之前改过、
  评审者又漏判的位置照常重判——这是独立评审在原型 A/B 上找到的假收敛口子，那两个原型因此弃用）；
  引用的上游条目变了不豁免；有未决阻断 finding、`strict_revalidate` 单元、`plan.json` 读不到不豁免；
  没有收敛标记的单元只认现行规则下开的洁净轮（旧轮之后改过的产物照常重判，与旧引擎相同）。
  ③ **收敛标记**：单元收敛的那次写操作（`result` / `decide` / `author` / `gates` / `plan`）收尾
  往账本追加 `converged` 事件；标记之后又有产物提交就是收敛后的改动，要重新经过两轮，
  只重跑门不会重新收敛。
  ④ **收尾提交可见**：`verify.tail.commits` / `progress` / 终审清单列出最后一个洁净轮之后触及
  产物的提交（未经评审，主对话自查过，作者终审时过目）。
  ⑤ **`_uncovered_stuck` 只数 plan 安排了这个位置的轮**（plan 读不到时照旧数）。
  ⑥ **生成式挑刺刹车改锚**：只在「最近一轮有阻断级发现、下一步是 decide / fix」时刹；
  只有 P3 的轮是洁净轮，到不了这里（修掉即收敛）。
  夹具 12.2 / 12.38 / 12.57d / 12.61 改写，12.62a–h 新增（收尾、漏判不豁免、收敛后重开、
  没安排不算、上游变化、design 单元、作者 resolve、旧规则下的洁净轮）：旧引擎 + 新夹具
  `30 failed / 472 passed` → 新引擎 `0 failed / 506 passed`（真实仓库提交前复跑同）。
  变异对照：去掉「现行规则下的洁净轮」条件 → 12.62h 3 红；标记去重改回按 head → 12.62a 2 红。
  模拟器 26 场景结果类别全同、19 条轨迹逐行相同、7 条各少一轮（旧引擎多要的那一轮全量确认）；
  压测 300 分布同（`{done 173, author 72, stalled 46, FAKE 9 均为已知残留}`）；CI 37 条全过；
  真实草稿账本副本（HEAD `75510a8b3`，130 单元）与旧引擎逐项相同、`next` 全同；
  洗白形态（门先于末轮登记 → 收敛 → 改内容 → 重跑门）不收敛。
  **已知残留**：收尾期间的修改没有第二双眼睛（作者裁决：主对话自查，不另开评审轮）；
  主对话若夹带与 P3 无关的改动，引擎拦不住，只能事后从 `tail.commits` 看出来。

- **`cccf197fd`（Batch R，漏判处置行：`next` 与 `plan` 打架，照 `next` 走会反复报错）**：
  起因是收尾定向压测 `tmp/workflow-wf/review4/tail_fuzz.py`（300 回合）里 42 个 `ENGINE_ERROR`，
  全是同一形态：主对话对同一位置的两条阻断 finding 登记 FIX 并提交；重判轮里评审者只给一条写了
  RESOLVED。位置被这条 RESOLVED 覆盖、另一条仍未决——`next` 给「已有决策，可重判」，`plan` 的
  零新增闸只看位置有没有有效 verdict，报「上一轮零新增」拒绝开轮。新旧引擎都有；D01 outline-ch12
  §2.1 的三条同源 finding 就是这种形状。
  ① 漏掉的处置行本身是活：`plan` 不为它判空转，`next` 点名补判（带 `skipped`）。
  ② 连续 `SKIPPED_STUCK=2` 轮被安排给提出者却没有有效处置行（没写，或写了被判行级无效）→ `stalled`
  （作者规则：任一轮零新增有效结论即停并报告）。第一次漏判不刹：那一轮还有别的有效结论——复现用例
  的下一轮里评审者自己把漏掉的 finding 补上了。
  ③ 解除只有两条路：上一轮之后的作者事件（`next` 随即给 `plan 作者指令`）、开轮后规则指纹变了
  （`next` 给 `plan 重判`）。主对话重新登记 decide 不解除（否则「登记 → 开轮 → 又漏判」可以由主对话
  自己无限重复）。`plan` 侧同一道闸。位置未覆盖时不归它管：内容变了必须重审，`next` 照常给重判。
  ④ `preflight` / `result` 点名「你对这些未决阻断 finding 没有写任何一行」；只提示，不作废
  （没有可以判无效的行；整份作废又会丢掉写出来的真工作）。
  夹具 12.63a–p：旧引擎 19 failed / 513 passed → 0 failed / 548 passed（o、p 两条在后续提交
  56393e616 里补：作废报告里写对的处置行算答复、没派发的轮跳过）。变异对照 16 个
  （`review5/scripts/mutate.py`）全部变红（其中 1 个表现为自测在 12.9 没包 try 的 `plan` 上直接
  抛异常、非零退出）。模拟器 26 场景结果与轨迹逐字相同；压测 300 分布同；CI 37 条全过；真实草稿
  账本副本 130 单元（全部字段 + 10 篇 `next`）与旧引擎零差异。
  收尾压测 300 回合（与 `tail_fuzz.py 300 7` 整跑逐回同等价；旧引擎分布与上一批记录逐项相同）：
  旧 `{done 174, stalled 56, author 27, CAP 1, ENGINE_ERROR 42}` →
  新 `{done 190, stalled 78, author 30, CAP 2}`，不变量违反两边都是 0。数据与工具说明见 30.3-16。
  **已知残留**：(a) 刹住期间主对话若改产物，位置未覆盖、必须重判，`next` 照常给重判——主对话若靠
  「每次改一处产物」躲开刹车，引擎拦不住（每个循环都要一次真实提交，`progress` 的 diff 可见）；
  要加硬上限得新增一个阈值，等作者点头（README「已知限制」）；(b) 阈值 = 2：作者 2026-12-06 裁定
  按此定稿（三种阈值的数据见 30.3-16）；(c) 压测里的模拟评审者每个位置只写一条处置行、不跑 preflight，
  刹停率高于真实流程。

- **`b2b1effac`（Batch S，删掉 P3 的 RESOLVED→OPEN 降级：合成的 OPEN 污染「位置变过」基线）**：
  `27e4eaf36` 为「P3 的无效 RESOLVED 不 void 整份报告」，把这条 RESOLVED 记成一条 OPEN
  verdict 事件。这条 OPEN 是引擎的推断、不是评审者的判词，却被 `_finding_location_changed`
  （以及 `_last_open_any` / `_closed_findings`）当成「评审者仍判 OPEN」，用它的 deps 当
  「位置自上次 OPEN 后变没变」的基线。D01 code r05–r07 实测：内容在 `e368364e7` 已修好，
  r06/r07 的 RESOLVED 引文完全正确、唯一，仍被连续降级，`next` 永远给 `fix`，主对话只能改
  无关内容或找作者签字（`F-05c90d318b34`）。现在无效的 P3 RESOLVED 与 P0/P1/P2 一样只作
  行级无效（`line_invalid`）：不写 verdict 事件，finding 保持 open，基线停在评审者最后一条
  真实 OPEN 上；报告仍然不 void，原特性的目的不减。净 −21 行。
  夹具 12.64：旧引擎 4 failed / 548 passed（12.64a/b 红）→ 新引擎 0 failed / 553 passed。
  模拟器 26 场景逐字同；fuzz 300 与 tail 压测 300 同分布（`{done 190, stalled 78, author 30,
  CAP 2}`，刹车构成相同）；CI 37/0；真实草稿账本副本回放 130 单元零差异（改动只在 result
  登记时生效，不追溯旧事件）。
  **已知残留**：旧账本里已经写入的合成 OPEN 不会消失（append-only）。当前 D01 的
  `F-05c90d318b34` 需要一次作者 resolve：用作者真实消息「就按 fix 修」
  （`--mid msg_247725ae5001WdAyNAsmSqs9BQ --digest "就按 fix 修"`，裸 id，不要 `session:` 前缀）；
  之后不再发生。

### 30.2 模拟器与模糊压测的真实数字（2026-12-04，`df138523c` 上）

**整体进度（作者 2026-12-05 确认）**：这个 workflow 曾在旧版上跑到过 D10，但那是**虚假工作/空转假跑**，
不是真实完成。按「真实工作」的标准，**连 D01 都还没跑完**（草稿账本上 outline-ch12 仍在多轮 P3 循环，
scope/fact 虽已完成评审但因门过期而不 converged，见 30.3-15）。后续稳定化与修法的优先级，
应以「先把 D01 真实跑通」为准，而不是推进到更多篇。

- 模拟器 `tmp/workflow-wf/review4/sim.py` 用 `FakeHarness` + 临时 git 仓库驱动**真实引擎**，17 个场景：
  诚实的 6 个（干净、修 P1、行级无效后改对、漏判后补上、条目位置 finding、P3 修掉）全部 `done`；
  评审者反复重开同一 finding 的 3 个 → `author`；报告连续作废 / 骨架无结束标记 / 门连续失败的
  4 个 → `stalled`；P3 反复被报、作者 defer 后评审者仍写 OPEN 的 2 个 → `done`（Batch H 之后）。
- **P3 专项实验** `p3_stream.py`：评审者每轮都能挑出一条新 P3。位置写 OK 或写 OPEN、换位置或
  同一位置，四格**全部 2 轮、修 2 次、收敛**。Batch H 之前，「位置写 OPEN + 换位置」那一格是死循环。
- **两条如实的残留**：`S11b`（评审员撒谎写 OK、但打了结束标记）`FAKE_CONVERGED`——按「信任模型 +
  harness 可查」的裁决接受；`S14`（主对话无视 `fix` 指令、既不改文件也不重新 decide，只反复调 `next`）
  `NONTERMINATING`（115 步、fix=54）——`next` 只读不写账本，分不清第一次与第十次要 fix，见 30.3-5。
  这两类不在模糊压测的场景空间里。
- 模糊压测 300 次（随机问题/级别/评审者行为）：`{done 215, stalled 41, author 44}`，rc=0。
  按场景类交叉：`plain`/`bad-cite`/`skip-pos` 190 例**全部 done**；41 个 `stalled` 全部是门连续失败（22）
  与报告连续作废（19），没有一例是诚实工作被刹车误伤。
- **更正记录**：本节早先口头上报过「100 次模糊压测均正常收敛或按刹车停下」，当时真实结果是
  `done 62 / stalled 17 / author 16 / DEADLOCK 2 / NONTERMINATING 3`。那 5 个坏例就是 Batch B/F 修掉的
  死锁与 P3 无出口；此处以命令输出为准。另：30.3 第 3 条曾写「每轮挑出新的 P3 没有刹车」，
  经作者质疑后重测，准确说法是「P3 的位置被写成 OPEN 时修完会被迫再扫一轮」，已由 Batch H 修掉。
- **`87f138fd3`（Batch J）上的复测**：21 个场景与改动前逐一相同，只多了 S19（`stalled`）与
  S19b（`done`）；`p3_stream.py` 四格仍全部 2 轮收敛。模糊压测的空间里新加了 8% 的
  `lazy_retract`（评审者想靠撤回提前收工）：`{done 196, author 62, stalled 40, FAKE_CONVERGED 2}`，
  **rc=1**。两次 `FAKE_CONVERGED`（seed 22、164）都是 **P3** 场景：`lazy_retract + noop 提交`——
  评审者撤回自己的 P3（P3 不设门槛，见 30.3-7），主对话提交了但没改到那一处。阻断级的同类场景
  （S19）已由本批堵住。前两次的 `{done 215, stalled 41, author 44}` 是在没有 `lazy_retract` 的
  压测空间上测的，两次数字不可直接相减。
- **`946077b3d`（Batch K）上的复测**：24 个场景全部符合预期（新增 S20 争议后反驳 → `done`、
  S21 回应仍是 OPEN → `author`、S22 空反驳 + 见反驳就撤 → `FAKE_CONVERGED`、S23 作者退回的 finding
  修掉 → `done`、S24 ESCALATE → `author`）。压测空间又加了 4% 的「空反驳 + 见反驳就撤」：
  `{done 173, author 72, stalled 46, FAKE_CONVERGED 9}`，rc=0——9 次假收敛全部是登记过的残留
  （S22 类，或 P3 + 偷懒撤回），模拟器现在把它们与「新坏例」分开计数。模拟器的死锁判定改成只数
  **连续**相同的动作：旧判定把一次运行里出现 5 次的同一动作（S20 里 5 次各有理由的重判开轮）
  也算死锁。
- **`edb055d1c`（Batch L）上的复测**：24 个场景的结论**与步数**同 `946077b3d` 逐行相同（`diff` 为空）；
  压测 300 的分布相同：`{done 173, author 72, stalled 46, FAKE_CONVERGED 9}`，rc=0。这一批没有动
  状态机（只改拒收语、模板、`author` 动作多两个字段和禁读检查的分词），场景与压测不变是应有的结果；
  真正的回归证据是夹具（旧引擎 8 条红）与两份真实账本的只读对照（见 30.1）。

### 30.3 留待讨论定案

1. **D01 `scope` 重判**：历史 `r16` 574 B 骨架仍在正式账本里；`1d33c19e6` 改了 scope 文件之后，
   `verify --unit scope --brief` 的现状是 `converged: false`、`uncovered: scope-auditor → [scope#锚点补充]`、
   `gates_missing: [scope-check, scope-no-facts]`，`next` 给 `plan 重判`。
   **切勿只重跑门让 `r16` 假收敛复活**——需要一次真实派发（只判 `scope#锚点补充` 这一个位置）。
2. **门 PASS 的规则指纹粒度（可选）**：当前任何 `tools/wf` 或任意 brief 改动都会使全部 13 个单元
   的门过期（含 `code` 约 25 分钟的 qemu 门）。评估是否改为「只绑定本单元实际用到的门脚本 + 规则」，
   还是保持当前全包绑定（最保守、零额外复杂度）。
3. **Batch H 的覆盖规则请作者过目**（`df138523c`，提问时未获回答、按已有裁决先做了）：只挂着 P3 的
   OPEN 现在与 OK 同义；连带的一条是「报了 P3 但漏写该位置的 verdict 行」也算通过（夹具 12.53d）——
   理由是评审者看过这一处、P3 是记录级。若要改成「漏写 verdict 行仍算未覆盖」，是一行条件的事。
4. ~~作者 `defer` 一条 P2 之后的文案~~ **已修（`946077b3d`，夹具 12.58a）**。原先这里的描述是错的：
   照提示对已 defer 的 finding 写 OPEN 时，位置其实被同轮的 OK 覆盖了，未覆盖刹车根本不会触发；
   真实表现是每轮都被这行 OPEN 判脏，`next` 无限要求再判一轮，且没有任何刹车。现在它不计脏、
   也不计争议。
5. **主对话不照 `next` 做时引擎刹不住**（S14）。`fix` 文案已写明出口，但这是对主对话的要求，不是机械保证。
   要不要加「FIX 登记后超过 N 小时仍无提交 → stalled」这类基于时间的刹车，待定；不加则保持现状
   （零额外状态）。
6. **`§01-design.v4` 不带单元前缀时解析不了**（既有行为，非本次引入）：设计文档的标题条目键是
   `code:§01-design.v4 — …`，评审者省略 `code:` 时既有的前缀规则只对不带前缀的键生效。历史 44 份里
   没有因此被拦的，暂不动。
7. **P3 的撤回不需要第二方**（Batch J 的残留，请作者定）。P3 可以随时自我更正；压测里
   `lazy_retract + noop 提交` 的 P3 场景 2 次假收敛。按作者对 P3 的模型（记录级、当轮顺手修、
   不必再开确认轮），P3 修没修本来就不复审，撤回只是少修一条小问题；要堵就得让 P3 进 decide，
   是一条新路径，我不建议。现在是 `progress` 的「撤回」列可见，撤回数异常多时逐条查账本。
8. **评审者不会写 RESOLVED，把已修好的 finding 判成「争议」**（D01 草稿账本 2026-12-04 21:42 起
   `next=author`，`F-7c4a0d55a1e0` @ §2.1）。事实链：§2.1 已按修法改掉（`ffc2f8e16`、`b7600fb58`，
   当前文本是「承接 §2.0 已完成的两次复制后…不重贴 §2.0 的两次 memcpy」）；提示词把这条 finding 列在
   「本轮重判范围内」并给了现成的 `- §2.1 RESOLVED — F-7c4a0d55a1e0 — "<修复后原文片段>" — 依据: <…>`；
   但两轮的预检输出里，editor-outline 被拒的只有「§2.1 的 OK 不作数」——它**从头到尾没有试过
   RESOLVED**，转而写 OPEN，并另报了两条说明性 finding（`F-47b18608ce07`「不能记 RESOLVED」、
   `F-c1a65eb1a79c`「同源未决」）。三次 OPEN → 争议 → 交作者。r02 的 FIX 说明里也有同一句
   「r02 editor 未能合规 RESOLVED」，主对话的应对是「微调措辞，确保位置自 OPEN 后有变更」——
   为了让 RESOLVED 能过而做的无谓改动。我对原因的判断：评审者读不到 diff，无法自己判断
   「位置自上次 OPEN 之后变没变」，又被规则文字「位置没变时 RESOLVED 不作数」吓住，于是选 OPEN。
   **两处小改已落地（`946077b3d`，夹具 12.57a–e；作者暂停另一会话后做的）**：
   (a) 提示词对每条未决的阻断级 finding 写出机械事实：「位置自你上次判 OPEN（r25）之后已经变过：
   问题已不在这里，就对这条 finding 写 RESOLVED，不要只给位置 OK」，没变的写「RESOLVED 不作数，写 OPEN」；
   只给位置写 OK 被拒时，报错也逐条这么说。每次 OPEN 都在账本里记了位置的内容哈希，所以这句话
   引擎判得了（§2.1：`b4aad07164` → `9cb5e2b301` → `1a965de3e8`；r26、r27 两轮位置都变过，
   RESOLVED 当时是被允许的）。P3 不挂这一行（记录级，不必劝它写 RESOLVED）。
   (b) 争议之后主对话新登记的 ADJUDICATE，`next` 给一次 `plan 重判`；评审者回应仍是 OPEN 就回到
   `author`，再登记也不放行。`author` 的文案里加了这句提示。
   这两处只防以后；当前这条争议要了结仍需下面 30.4 的步骤。
   **2026-12-05 回放补记（Batch L，`edb055d1c`）**：把克隆停在当时的提交、账本截到那一轮登记之前，
   用当前引擎评估三种写法——A 只给位置 OK（它当时的第一稿）、B 位置 OK + RESOLVED 行、C 只写
   RESOLVED 行。K 的引擎下 A 的拒收语已说清「位置已变，写 RESOLVED」；但 B 里那行 OK 仍被拒，
   拒收语与 A 一字不差；C 干净通过。L 之后 B 的拒收语改成「你在本报告里已经写了 RESOLVED 行：
   位置 OK 不能与它们写在同一份报告里，删掉这一行 OK」。模板也不再给这种位置列 `<OK|OPEN>`。
   查 harness 会话库的结果与上面一致：两轮被拒的只有「OK 不作数」，没有交过 RESOLVED。
9. **恢复的 `三架构:` 行过不了机械门**：`gates --unit outline-ch12` 里 `three-arch-line: FAIL rc=1`
   （「`三架构:` 行缺节坐标（ChN.M / §N.M）」）。当前行是「三架构: x86_64/aarch64/riscv64（CPU）× …」，
   需要补一个节坐标（P1 的最小修法里给过带 `§1.3` 的写法）。争议了结之后 `next` 会在这里停下。
10. ~~**两方合意仍是逃逸口**~~ **部分收口（`6d525eb63`，2026-12-05，批次 M）**。独立复验
    （`exp_vulns.py`，临时目录）证实 `cmd: true`（rc=0）能登记成「可核验的反驳」、评审者据此撤回、
    阻断级 finding 两方结清并收敛。现在 **cmd 反驳点必须指向这条 finding**：命令里写明 finding id、
    位置 id（含 `#` 后缀）或所在文件路径，恒真命令登记被拒（夹具 12.60a–d）。**没有**采纳
    「rc≠0 进 errs」的建议：true 的 rc 恰是 0，那条拦不住它，只会误伤 `grep -q`（rc=1）这类
    「证明某话不存在」的正当反驳；rc≠0 保持当场提示不拦登记。**残余**：指名但空洞的命令
    （`echo <fid>`、`grep -c "" <文件>`）守卫挡不住——模拟器的 rubber-stamp 场景改用 echo <fid>
    建模，S22 仍 FAKE_CONVERGED、压测 300 的 9 次假收敛全是这类已登记残留。真实账本零滥用
    （正式账本 ADJUDICATE 0 次；草稿 2 次，命令均真实指名）。终审 `author read` 照旧列出
    被撤回的阻断级 finding 及反驳点（cmd 带 rc）。
11. **D01 草稿账本里 P3 `F-1f3ac50af43a` / `F-78e232c3d2fa`（§1.3 形状）与机械门不是真冲突，只是摆放位置要有人定**。
    另一会话的报告写「需作者定向」。核对条文后的结论（2026-12-05）：brief
    （`prompt/briefs/instructional-outline.md:24`）与机械门 `_gate_three_arch_line` 要求的都是
    **整份大纲有一行** `三架构: <ChN.M + 一句结论>` 或 `三架构: 无（理由）`，没有规定放在哪一节。
    P3 反对的是它作为第五个字段并列在 §1.3 的「讲什么 / 学会什么 / 代码锚点 / 教学要点」里。
    两种写法都能同时过门与回应 P3：把这一行挪到节的字段表之外（例如「大纲原则」处）并带上坐标；
    或留在 §1.3 只补坐标（能过门，但 P3 的形状主张还在，由 editor 判）。当前那一行是
    「三架构: x86_64/aarch64/riscv64（CPU）× …」，缺的只是节坐标。不需要改规则，也不需要改门。
12. **评审者在已修好的位置上误写 OPEN 之后，RESOLVED 的基线被重置**（D01 这条争议的真正成因；
    设计问题，请作者定）。RESOLVED 要求「位置自**最后一次** OPEN 之后变过」。r26 时 §2.1 自 r25 之后
    变过，RESOLVED 本可过；评审者却写了 OPEN（它的错），这次 OPEN 把基线挪到了已修好的内容上，
    r27 又重演一次。此后内容不再变，RESOLVED 就永远不作数——诚实修复只能靠 `author resolve`，
    或走「登记反驳 + 撤回」，账本上记成「撤回」而不是「修好」。另一会话当时的应对是「微调措辞再提交
    一次」——为了让位置变过而改，是假工作。两个选项：
    (a) 维持现状。每次「仍成立」之后必须再有一次改动，这是防「提了 finding、谁都没动、自己说好了」
    的那条性质；代价是误写 OPEN 之后要作者出面或走撤回（争议刹车会停下，不会循环）。
    (b) 基线改成「自这条 finding **首次** OPEN 之后变过」。少一种卡死，但评审者说过「仍成立」之后
    谁都不改也能结案。
    我建议 (a)：K/L 的事实行与模板已经把误写 OPEN 的机会压得很小（位置变过时直接告诉它写 RESOLVED），
    剩下的少数情形正是争议刹车该交给人判断的。
13. **`plan_path` 按仓库根解析，不看 `--runs`**（既有行为，P3）。`--runs` 指到别处时，
    读不到上一轮的 plan.json：`_last_clean_round_full` 只影响显示（Batch Q 起不参与收敛）；
    收尾豁免与「没安排不算没拿到」的判据都依赖 plan.json，读不到就按不豁免、照旧数处理
    （fail-closed：多判一轮或误刹，不会假收敛）；`preflight` 遇到 plan.json 不在时抛 `FileNotFoundError`
    回溯，而不是一句干净的报错。默认目录下没有影响（2026-12-05 在克隆里换 `--runs` 时实测）。
14. **RESOLVED 不判「主张是否真的解决」**（2026-12-05 独立复验确认的既有边界，按残留接受，请作者知悉）。
    装饰性改动（在原句尾部加括号）+ 引用该新文本的 RESOLVED 能过 `_quote_in_position`
    （位置变过 + 引文在且唯一），一路走到 converged（`exp_vulns.py` V1，当前引擎实测）。
    机械上无法判「语义上解决了」；改用「引文必须是修复提交的新增行」（strict_quote 全局化）
    是引擎明确放弃过的方向——那会逼出「在旁边加一行凑引文」的另一种假工作（`_quote_in_position`
    的注释）。真实账本零滥用：出现过的虚词级改动都是在**已实质修复之后**为满足「位置必须变过」
    做的形式动作。与 S11b（撒谎的评审者）同一信任档：靠 harness 查「真的在工作」+ 账本可回放，
    不靠判据堵死。压测里未单列此场景（它需要主对话配合造假提交，与 S22 同类）。
    另：辅助对话报告的「合法 C 锚点被拒」经复验是它实验环境的临时仓库缺 `minix3/` 文件所致
    （补上文件即通过），不是引擎问题。
15. **规则指纹是全局的，粒度不可接受**（2026-12-05 只读核查；作者已确认要修，但等 workflow
    进一步稳定后再动）。现状与证据：
    - `rules_fingerprint()`（`engine.py:742`）**没有 doc/unit 参数**，一次哈希覆盖
      `tools/wf/*.py`（14 个，不含 samples/selftest）、全部 19 份角色 brief、全部 32 个门工具、
      `.agents/skills/*.md`，合计 45 个文件 / 646 KB。
    - `_gate_binding()`（`engine.py:3360`）把这个**同一个全局值**写进**每个单元**的门 binding；
      门 PASS 要求 binding 逐键相等，于是**任何一处改动 → 全仓库所有单元的门 PASS 失效**。
    - 实测（草稿账本 D01，当前引擎）：`scope` 与 `fact` 的 `clean=2/2`、`uncovered={}`、
      `open_blocking=0`、`open_p3=0`（评审工作全部完成且有效），但 `converged=False`，
      唯一原因是 `gates_missing=['scope-check','scope-no-facts']` / `['anchor-zero','scope-coverage']`。
      scope 历史上已有 10 次 PASS 门；最近一次 binding 与现在的差异**只有 `rules` 一个键**
      （`60e4005e…` → `f5e00f26…`）。
    - **不重跑评审，只重跑门**：verdict 的 deps（`_prepare_report.deps_for`）只含位置 blob、
      依据条目、代码集，**不含 rules**，所以 OK/RESOLVED 不会因规则变化过期。代价集中在门：
      `code` 单元的 `cargo-test`（超时 3600s）与 `qemu-tests`（超时 7200s）会被重跑。
    - **跨文档污染**：指纹不分文档、不分 stage。改 D01 用到的东西会让 D10 的门过期，反过来也一样；
      所以「D01 已全部 converged 之后去跑 D02，途中改一次引擎，D01 的 13 个单元门全部过期」
      是现行设计的必然结果（作者 2026-12-05 提出，已确认成立）。
    - **保留不改的部分**：在途轮作废（`plan["rules"]` 与登记时的 `_evaluate` 比对）是对的——
      评审者按旧提示写的报告理应作废。
    - **候选修法（均未实施、未验证，供作者稳定后选）**：
      (a) `_gate_binding` 里把 `binding["rules"]` 从「全局 engine 哈希」换成「本单元的 brief +
          本单元门工具」逐项哈希。收益：改 fact 的 brief 只让 fact 过期、改 scope-check 只让
          scope 过期。代价：改 `engine.py` 里的门判据不再让任何单元过期——需要另配一条「改引擎
          须人工重跑相关门」的自觉纪律，或把门函数按单元打 tag 后聚合。
      (b) 给引擎函数打 `# rules: <unit>` 标记，指纹按 tag 聚合（粒度最准，但要全量标注 + 维护）。
      (c) 保持全局指纹，但让 `code` 单元的门做「内容哈希未变则复用上次 PASS」的短路，
          以避开 qemu 重跑（只治 `code` 的费用，不治病根）。
    - **决定前需要先答的问题**：引擎判据改动（如 `_p3_open_seq`、`_quote_in_position`）是否需要
      让旧单元的门/结论过期？若需要，就不能把 engine.py 从指纹里移出去。
16. **收尾定向压测（`tail_fuzz.py`）的结果与漏判处置行**（2026-12-05，Batch R `cccf197fd`）。工具在
    `tmp/workflow-wf/review4/tail_fuzz.py`：随机时机改产物、随机 P3/P2、无效行、懒修、反驳，按 `next`
    诚实推进；不变量三条（收尾阶段之外改过的位置必须在当前版本上判过；收尾阶段的提交必须出现在
    `tail.commits`；fact 的上游条目改过就不能收敛）。证据在 `tmp/workflow-wf/review5/out/`。
    - **结果**（并行驱动 `review5/scripts/tail_par2.py`，与 `tail_fuzz.py 300 7` 整跑逐回同等价；
      旧引擎的分布与上一批记录 `review4/T_new.txt` 逐项相同）：旧引擎
      `{done 174, stalled 56, author 27, CAP 1, ENGINE_ERROR 42}`；
      修后 `{done 190, stalled 78, author 30, CAP 2}`，`ENGINE_ERROR` 0；不变量违反两边都是 0。
      42 个原本 crash 的回合：17 个走到 done、3 个 author、21 个 stalled、1 个 CAP。
    - **由 done 变成 stalled 的只有 #287 一个**：同一位置上更早的、已处置但需要重判的旧 finding
      还没处理完，模拟评审者每个位置只写一条（`own[0]`），连续两轮漏掉真正未决的那两条；旧引擎
      多给一轮后它补上了。不是引擎误判，是阈值取舍（下表）。
    - **阈值数据**（同一 300 回合样本；只在压测脚本里覆盖常量，引擎里没有这个开关）：

      | 漏判阈值 | done | author | stalled | 其中漏判刹车 | CAP |
      |---|---|---|---|---|---|
      | 旧引擎 | 174 | 27 | 56 | —（另 42 个 crash） | 1 |
      | 1（第一次漏判就停） | 172 | 27 | 100 | 44 | 1 |
      | 2（现行） | 190 | 30 | 78 | 19 | 2 |
      | 3 | 197 | 32 | 68 | 8 | 3 |

      真评审者结束前要跑 `preflight`（现在会点名漏写的 finding），模拟评审者不跑，所以这张表高估
      真实流程的刹停率。我的倾向是 2：作者规则是「任一轮零新增有效结论即停并报告」，派单时的倾向是
      第一次漏判就停；我多给了一轮让它自愈（第一次漏判的那一轮还有别的有效结论，补判的一轮没有
      它才是零新增）。**作者 2026-12-06 裁定：就取 2**，按此定稿。要改只动 `Engine.SKIPPED_STUCK`
      一个数。
      修后 78 个 stalled 的刹车构成：P3 没修 32、位置未覆盖 16、漏判处置行 19、生成式挑刺 11。
      逐回合配对（`review5/out/T2_pair.txt`）：257 个回合结果不变；旧引擎 42 个 crash 回合的去向是
      17 done / 3 author / 21 stalled / 1 CAP；旧 stalled / author 没有一个变成别的。
      CAP 是模拟器的 80 步上限：阈值 1 / 2 / 3 下的 CAP 回合（77；16、77；16、77、247）放到 400 步
      都到了终态，没有死循环。
    - **工具说明**：`tail_fuzz.py N seed i`（单回合模式）与整跑里的第 i 回合**参数相同、评审者随机流
      不同**——单回合模式只对实际执行的回合消耗一次 `base.random()`。复现命令 `tail_fuzz.py 10 7 9`
      复现的是形态，不是整跑里的同一个回合；逐回合对照用 `tail_par2.py`。同进程顺序跑多个回合没有
      状态泄漏（控制随机流后日志逐字相同）。

### 30.4 D01 草稿账本恢复步骤（`63d096e41` 之后；已在账本副本上走通，真实账本未写入）

现状：`outline-ch12` 的未决阻断项只剩 `F-1ec0ba9de3c2`（r16 评审者自己报的说明性 finding，
内容是「请主对话作废那条占位 finding」）；伪 finding `F-6fc09fbd0d8a` 不再计入。`next` 不再是
`author`。恢复会话按 `next` 走即可，共三步：

1. `tools/wf` 改过，所有单元已通过的门过期：`next` 先给 `scope`、再给 `fact` 的 `gates`，各重跑一次
   （副本上四道门全 PASS）。
2. `next` 给 `outline-ch12 → decide`（open: `F-1ec0ba9de3c2`）。它要的「作废」已经做到，登记
   ADJUDICATE，反驳命令要 **rc=0**（`verify --brief` 在单元未收敛时返回 1，不能直接当反驳命令）：
   ```
   python3 -c "import json,subprocess,sys;o=subprocess.run(['python3','-m','tools.wf','--ledger','rewrite-notes/meta/wf/ledger-draft-d01-boot-shim','--runs','tmp/workflow-wf/runs','verify','--doc','01-stage-kernel/01-boot-shim-bootstrap','--unit','outline-ch12','--brief'],capture_output=True,text=True).stdout;d=json.loads(o);sys.exit(1 if any(f['id']=='F-6fc09fbd0d8a' for f in d['open_blocking']) else 0)"
   ```
   （2026-12-04 在真实草稿账本上只读实测 rc=0。）
3. `next` 给 `plan 重判`；下一轮提示的模板里有现成的一行
   `- §1.1 RETRACTED — F-1ec0ba9de3c2 — 依据: <§1.1>`，评审者照填即结清；之后位置照常重判，继续收敛。

不需要作者事件；我没有伪造任何 author 操作。

**2026-12-04 21:42 之后的现状（`87f138fd3`）**：上面的恢复步骤已被另一会话走完，之后 r17–r27 正常推进
（r17 骨架派发按新规则作废、finding 没入账；`F-1ec0ba9de3c2` 在 r17 一次撤回成功）。现在
`next = author`：争议 finding `F-7c4a0d55a1e0`（原因见 30.3-8）。在**账本副本**
（`tmp/workflow-wf/review4/unblock-copy/`，真实草稿账本未写入）上核对过的事实：

- `tools/wf` 改过 → 门全部过期，`next` 先给 `scope`、`fact` 的 `gates`；重跑后 outline-ch12 的
  `three-arch-line` 是红的（30.3-9），要先补节坐标并提交。
- `outline-ch12` 未决阻断项 3 条，全是 editor-outline 在 §2.1 的同源 finding：
  `F-7c4a0d55a1e0`、`F-47b18608ce07`、`F-c1a65eb1a79c`；未覆盖位置：instructional-outline 的 §1.3、
  editor-outline 的 §2.1。
- 对这 3 条登记 ADJUDICATE（命令反驳点
  `grep -c "承接 §2.0 已完成的两次复制后" rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md`
  → 输出 `1`，rc=0）后，**`next` 仍给 `author`**；但直接 `plan --cause 重判` 被接受，新轮的
  editor-outline 提示里三条 finding 各带反驳点与 `- §2.1 RETRACTED — <id> — 依据: <§2.1>` 骨架行。
  评审者照填即结清，争议随之解除。这条路不需要作者事件；另一会话的主对话若只跟着 `next` 走，
  就只能等作者（`author --act resolve`，须真实作者消息）。我只验证到「开轮、提示里有骨架行」为止，
  没有在副本上登记报告（那需要一个真实子会话）。

**`946077b3d` 之后（另一会话已由作者暂停；以下在新副本 `tmp/workflow-wf/review4/unblock-copy-k/` 上重走）**：
`next` 不再卡在 `author`。续跑步骤（都不需要作者事件；真实草稿账本我没有写入）：

1. `decide --round r27-bfe475ac…`：对 3 条同源 finding（`F-7c4a0d55a1e0`、`F-47b18608ce07`、
   `F-c1a65eb1a79c`）登记 ADJUDICATE，命令反驳点
   `grep -c "承接 §2.0 已完成的两次复制后" rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md`
   （实测输出 `1`，rc=0）。`decide` 要求一次覆盖全部未决阻断项，正好是这 3 条。
2. `next` → `gates`（`tools/wf` 改过，门全部过期）：scope、fact 各 2 道 PASS；outline-ch12 的
   `three-arch-line` 是红的（30.3-9），要给 `三架构:` 行补节坐标并提交，否则最后收敛不了。
3. `next` → `plan 重判`（「阻断 finding 已有决策且可重判」）。r28 的 editor-outline 提示里三条 finding
   各带反驳点和 `- §2.1 RETRACTED — <id> — 依据: <§2.1>` 骨架行，评审者照填即结清。§1.3 上挂着的是
   两条 P3（`F-1f3ac50af43a`、`F-78e232c3d2fa`，都主张「独立的 `三架构:` 标签行与『讲什么』并列、
   节形状不一致」），不挂事实行。机械门只要求存在一行 `三架构: <含 §N / ChN 的结论>`
   （`engine._gate_three_arch_line`），当前那一行缺的只是节坐标；补上坐标能过门，但两条 P3 的
   形状主张仍在（见 30.3-11）。之后按 `next` 走到收敛。

**`edb055d1c` 之后（2026-12-05；在克隆里的账本副本上跟着 `next` 逐步重走，真实草稿账本未写入）——
以这一段为准。上面 K 那段的顺序有误：跟 `next` 走先到的是门，不是 decide。**

1. `next` → `gates` / scope（2 道 PASS）→ `gates` / fact（2 道 PASS）：`tools/wf` 改过，门全部过期。
2. `next` → `author` / outline-ch12，动作里带 `round: r27-bfe475ac` 与
   `open: [F-7c4a0d55a1e0, F-47b18608ce07, F-c1a65eb1a79c]`。对这 3 条登记 ADJUDICATE，命令反驳点
   `grep -c "承接 §2.0 已完成的两次复制后" rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md`
   （rc=0）。**语义提醒**：这 3 条其实是真修好了（30.3-8、30.3-12），只是 RESOLVED 的基线被评审者
   自己的 OPEN 重置了。走这条路，账本上记的是「主对话反驳、提出者撤回」，`author read` 会连同
   grep 一起列出来；想让账本记成「修好」，只能由作者 `author --act resolve`（须真实作者消息）。
3. `next` → `plan 重判`。r28：instructional-outline 判 §1.3；editor-outline 判 §1.3、§2.1，模板里
   §1.3 是 `<OK|OPEN>`，§2.1 是一行说明加三条 `- §2.1 RETRACTED — <id> — 依据: <§2.1>` 骨架行。
   评审者照填即撤回；§2.1 之后还要一轮 OK 才算覆盖。
4. 再往后 `next` 会停在两处：§1.3 的两条 P3（未清 P3 必须当轮修，怎么摆见 30.3-11）与 outline-ch12
   的门 `three-arch-line`（红，缺节坐标，30.3-9）。

只验证到「r28 的提示生成」为止；登记报告需要真实子会话。

**`8d9060ec5` 之后（2026-12-05；Batch Q 收尾修订案落地后，在账本副本上跟着 `next` 走通，真实草稿账本未写入）——
以这一段为准。** 落地时 `next` 的头几步：

1. `next` → `gates` / scope、fact、outline-ch12（`tools/wf` 改过，门全部过期；副本上三个单元的门全过）。
   登记即重新收敛，并各自写下收敛标记（`converged` 事件）。**在这之前不要改这三个单元的产物**——
   没有标记、洁净轮也不是现行规则下开的，改动照常要重判（不会被当成收尾修复）。
2. `next` → `plan 重判` / body-ch12：全量轮（安排 Ch1–Ch2 全部 §N.M；§1.3 等位置最后一次改动在
   r17 之后，没在现行内容上判过）。
3. 这一轮只有 P3（或没有发现）→ `next` 给收尾修复：修掉 P3、提交前自查这次提交 → `gates` →
   收敛（写标记）→ step 5。这一轮若报 P0/P1/P2，照常 decide / fix，修完再判。
4. code 单元目前是红的（三条根因见 `tools/wf/README.md`「已知限制」），恢复流程不改变它的门。

**Batch R（`cccf197fd`）之后**：恢复步骤不变。`tools/wf` 又改过一次，门按第 1 步重登记；真实草稿
账本副本 130 单元回放与旧引擎零差异（最终 HEAD 上重跑：`review5/out/cmp_final.txt`），D01 的
`next` 仍是 `gates scope`。若之后 `next` 给 `stalled`、文案是
「未决阻断 finding … 没有给出有效处置行」，说明评审者连续两轮漏写了同一条 finding 的处置行：出口见
30.1 Batch R ③（作者事件之后 `next` 给 `plan 作者指令`；主对话重新登记 decide 不解除）。

---

## 6. Ch1/Ch2 三架构对照的边界裁决与改稿（2026-12-05，作者在场）

**裁决**：Ch1/Ch2 的对象只到 C 侧——「实现各异、语义同一」作为教程核心理念保留并强调，
但对照必须落在真实 C 源上：真实构造路径只有两条（x86-32 的 Multiboot、earm 的 bootargs）；
riscv64 在 Minix3 C 源没有实现，只能以明确标注的「示意」出现（只说明契约如何适用）；
Ch3 的路径分类/命名（生产链/辅助面、UEFI、shim、bootface）与 `os/` 锚点不得出现在 Ch1/Ch2。
「三架构在设计层如何统一」归 Ch3（trait 取件抽象 §3.5、路径分类 §3.6）。

**起因**：r45 reader-b 的 P2（07bbdd）在给 §1.3 的两条 UEFI 链补锚点——审的是本来就该删的
内容。根因：r01 时 scope-auditor 的 P2（49e9ad）只修了 scope 的 ML-3（链身份归 Ch3），
大纲与正文的 §1.3 没有跟着改，此后 r31/r45 两轮 P2 都在为越界内容补锚点。C 侧事实
（逐条对过源码）：C 内核 arch 只有 i386/earm，无 riscv64；UEFI 全树仅 ACPI 头一处无关
引用（fact F4 本就写着「minix3 没有 UEFI」）。

**改动**（`e18686f4e` + `143ddbc37`）：大纲 §1.3/§1.4/§2.2/§本质、正文标题/§1.3/§1.4/§2.2、
三视角 brief 各加一条边界检查（riscv 标示意、不得展开移植细节、评审不得要求细讲、
读者追问按「示意、超出本书范围」回应；Ch3 分类/命名或 os/ 锚点出现按 P1）。
Ch3/Ch4 的 UEFI 内容是合法归属，未动（正文 diff 全部在 222 行以内）。

**回归**（只读）：`outline-contract-check` PASS、`three-arch-line` 0（新行带 §1.3 坐标）、
`anchors-unique` 0；大纲与正文 Ch1/Ch2 的「UEFI/生产链/辅助面/五条/bootface/os/」残留清零；
自测 `0 failed / 456 passed`；账本未由本会话写入。
自查即发现并修掉一处漏网（§1.4 收尾句「这十三行」——表改 3 行后是 11 行）。
独立只读复核已派出（逐条 C 事实核对 + 教学 + 边界 + 机械门），结论见下批记录。

**与刹车的衔接**：opencode 会话在改稿期间自行跑到 r49，被生成式挑刺刹车
（Batch N/P）刹停（连续多轮 §1.1/§1.3 新 finding）。本次边界改稿正是它等着的作者裁决；
恢复后流程：补三个单元的门（briefs 变更使指纹过期）→ 清 7 条累积的 §1.1 P3（一批措辞
清理提交）→ §1.3/§1.4 在新规则下重判 → 收敛或再次被刹车兜底。
