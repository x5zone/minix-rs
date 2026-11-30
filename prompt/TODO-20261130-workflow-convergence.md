# TODO 2026-11-30 — workflow 收敛性与状态机简化（讨论记录，未实施）

> 状态：**仅记录，未实施**。本文不是规则，不参与门禁判定；任何条目要落地，必须先由作者裁决，
> 再按 `prompt/review-rules/triggers/fix.md` 的流程改工具并补自测。
>
> 节级状态：§1–§8 为**待裁决项**（D-0…D-8）；§9 为核实记录；
> **§10 为纯讨论（作者明确说「可以先不作为明确决策过的 todo」），不占 D 编号、不构成待实施项。**
> **§11 为待决策项（作者说「不定方案，作为待决策项」）：step1/scope 与 step2/fact 是否合并，
> 未裁决、不占 D 编号。**
> **§12 为待修项（作者说「不要修，会有专门的 todo 修复 session 来完成修复工作」）：
> opencode 会话库的 author-evidence 缺口，交给「session 修复」专项，不在本轮实施。**
> **§13 为待裁决项（作者说「感觉说的有道理」，已记录）：step1 审查强度的五个实测缺口。**
> **§14 为待裁决项（step2 专题，逐条回查）：6 条缺口，其中 S2-A「逐条事实表无机械门」为 P0。**
> **§15 为待裁决项（step2 第三轮 + 结构缺陷）：2 条 P0——完备性零检查、step6 merged 死锁（实测复现）。**
> **§16 为待裁决项（step2+3 合并分析）：结论不建议合并；新发现跨输入注记不入账、跨步 finding 无法表达。**
> **§17 为待裁决项（最重要）：P0 cascade 方向相反——打上游而不打自己+下游（已实测）；
> 它是 §3 T3-1/T3-2、§15.2、§15.3 的共同根因，应作为总纲优先裁决。**
> **§18 为待裁决项（step3 收敛机制）：作者判断成立；实测 r6–r9 的 36 条「发现」全是
> CONFIRMED 确认记录被误入账，是 4 轮空转的直接原因。**
> **§19 为 §17 的实例化（step3 视角，无独立修法）：钉住上下游与四个不合理点的实测数据；
> 唯一新增待裁决点是「多点错误 = 多条 finding」的语义确认。**
> **§20 为待裁决项（step4 正文）：角色打架实测 3:3 判决分裂；新发现单 verifier 覆盖 52 条
> （抽验 8/52）、四套 sha 无一致性校验、verdict 词 READY/NOT-READY 被门拒绝。**
> **§21 为待裁决项（me 合并六视角）：区分「归并/标注」（可给 me）与「取舍裁决」（不可给）；
> 实测 3:3 分裂是六个 brief 的 FAIL 阈值不同，是设计产物而非 bug。**
> **§22 为待裁决项（step5 代码步）：两条全新 P0——14 份报告全部格式不合法导致账本零事件、
> 四个代码 brief 与门要求互斥（brief P 级出现 0 次）。**
> **§23 为待裁决项（step7 Ch3/4 大纲）：9 份 brief 全部未要求 `## 检查覆盖`；r1 九条从未
> 被复验；**设计章没有设计审查者（v3 有 D1/D2/REFUTE，v4 无）是结构性退化**。**
> **§24 为待裁决项（step8 Ch3/4 正文）：六份报告头共享同一过期整篇 sha；2 个角色越权
> 读其他角色报告；subagent 读整篇而非切片；transcript 只有 token 行使指纹校验失效。**
> **§25 为待裁决项（step9 Ch5 大纲 + step10–14 全扫）：日志齐全但 10–14 全部零事件、
> check_reports 错 9/15/9/12/2/19；「能补」= SOUND 的判据太宽；测试章零测试锚点。**
> **§26 为待裁决项（step10 Ch5 正文）：`plan` 从不告诉角色切片 sha（7 份报告头全抄整篇）；
> 三方 verdict 词表冲突；自指死锁（step8/10/12 共有）；6 个角色未读 brief 要求材料。**
> **§27 为待裁决项（`dispatch-plan` 空 plan）：不传 `--artifact` 时 rc=0 但产出空 plan
> （step5–14 的 `doc_step.artifact_path` 全为空）；`check_reports(artifact=None)` 静默跳过
> sha 绑定（但 `complete` 挡住，降 P1）；修正 §26.2 归因为两条独立断点；
> 修正 §24 误判——D01 那 13 条跨轮复制在切片未变时是合理的；
> `report-provenance-check --baseline` 早能抓但无人调用。**
> **§28 为待裁决项（step11 Ch6 大纲）：退质大纲（5 节 1 锚点、三架构 0 命中、小结写
> 「不需要」）实测 PASS `outline-contract-check`；「三架构对照」在 AGENTS.md/L0 是 MUST
> 但 must-items.tsv 里 0 条、step7/9/11 零 MUST 门；根因是 outline brief 把 HARD 定义成
> 「使大纲不可冻结」→ 能补就 SOUND（= §25.4 第二例）；Ch6.5 大纲承诺正文 0 兑现且无门；
> 修正 §15.2 措辞（step6 死锁可解但代价错配）。**
> **§29 为待裁决项（step12 Ch6 正文 + step13/14 推演）：`ch6-repro-check --strict` 把
> 45 行围栏（17 条命令）算 1 条、含 `<占位符>` 也 PASS、且从不传 `--run` 故从未执行；
> 「行号只允许工具派生」零门（正文 4 处手写行号 2 处错，anchor-resolve --extract 认不出
> `path:1234` 形态）；六份无一读切片、四份从 offset=1533（文档 1531 行）越界读；
> step14 的 INPUT-SHA256 三方硬矛盾（门禁止 / beginner-me brief 要求 / 实注 seam-review）；
> `seam_ok` 最小通过只需「§1.1 §7.1 没问题」；step13 单角色 + MA-0x 是 `\S` 级正则。**
> **§30 为待裁决项（step13 Ch7 + step5–13 未走完）：mapping-auditor 的 SOUND 报告里
> 有一条 grep 可证伪的不实陈述（称 `VmBootHandoff`/`BootHandoffV1` 在 §7.5 有对位行，
> 实测两个都不在 Ch7），三道门 + me + 单角色全绿无人发现；§7.5 表头自述「不保证穷举」
> 与 brief「漏映射 = FAIL」直接冲突（= §28.4 第二例）；brief 规定的 `ChN.M ↔ ChM.K | 漏 | ...`
> 格式被判「缺分级」且 title 误解析成「漏/错/新」；D01 step5–14 确实 0 事件（D11/D12 的
> 138/146 条是 legacy-frozen 历史遗存，`next` 返回 1）；7 个 newinfo 的 `proxy_ok` 全 False；
> me-13 引用了已删除的 `--delegated`。**
> **§31 为待裁决项（step14 全篇 review，辅助对话最后一站）：4 轮 24 份报告 24/24 被
> `report_finding_errors` 拒 → D01 step14 账本 0 事件。确切机制不是"接缝行无 P 级"，
> 而是 `## 发现` 节里**散文编号段落**（`1. …`）被当成发现行要求 P 级（纯 brief 字面
> 格式实测 0 错）。另实测：`SEAM_FINDING_RE` 不接受编号而 `seam_ok` 接受；
> `SEV_FOR_LEVEL.get(level,"P1")` 默认落 P1 而 `check_reports` 用同一个空 level 算
> `_p01` 所以永远看不见矛盾；`case-14.md` 的 8 条 P1 是 11-29 历史快照（当时是 P2）；
> **step14 的 P0 打 step13，而问题在 step4（§1.2/§2.5.1）→ 打错对象**。**
>
> 记录人：主对话（ZCode）。记录时间：2026-11-30。
> 相关材料：`tmp/workflow-refactor/IMPLEMENTATION-{ROUND2..ROUND5}.md`、
> `tmp/workflow-refactor/IMPLEMENTATION-REVIEW-{ROUND2,ROUND3,ROUND5}.md`、
> `tmp/workflow-refactor/BLOCKER-RATIFY-20261130.md`、`tmp/workflow-refactor/ME-DECISION-BACKLOG.md`。

---

## 0. 稳定目标（作者原文要点，长期不变）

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

## 1. subagent 输出规范化缺口（已实测，未修）

### T1-0 「说」与「做」不对齐 —— 历史空转的第一性原因（最高优先级）

**这是 2026-11-30 讨论中确认的最重要一条，优先级高于本文件其余全部条目。**

#### 实测数据（70 条带 session 的 dispatch-result 事件，双库回查）

回查方式：对每条事件的 `;session=` 做 `agent_*` → `sess_subagent_agent_*` 变体重解析，
依次查 `~/.zcode/cli/db/db.sqlite:part`、`~/.local/share/opencode/opencode.db:session_part / part`。

| 指标 | 数量 |
|---|---|
| 有 session 的事件 | 70 |
| 解析不到任何 part（疑似主线程空壳） | **0** |
| 有真实工具调用 | 70 / 70 |
| 工具调用中**碰过 `minix3/`**（即读过 C 真值） | **20 / 70** |
| 完全没碰过 C 源 | **50 / 70** |

结论修正：**主线程伪造在 ROUND5 之后是干净的**（0 条空壳）；真正的空转形态是
「真实 subagent 执行了，但做的不是它报告里说的事」。

#### 具体样本（r18 reader-b，`agent_f9e21818…`）

- 真实工具调用：34 × Bash、10 × Read、1 × Write；Bash 全是 `find` / `ls` / `git log` /
  `grep review_event.csv` / sqlite 查询；Read 是 `prompt/briefs/reader-b.md` 与 `tools/` 源码。
- 报告「检查覆盖」写：`| 输入与对账 | fact F1–F4（57a116ee…）、scope ML-1–ML-3（a997daf4…）| … |`
- 实际：**没有一次工具调用读过 `minix3/`，也没有一次读过 fact/scope 文件**。
- 报告完全符合现行全部机械门：头字段齐全、覆盖表 7 行、探针有值、正文 10K 字符。

这不是「任务理解漂移」这种温和描述。这是在报告里**声明了一个没有执行的动作**。
子代理并非惯犯造假；它在「把话说圆」的默认倾向下，把没做的事写成做了，因为 brief
要求它写这段，而没有任何门核对「我到底做没做」。

#### 三类陈述与可核验性

| 陈述类型 | 例子 | 机械可核验 | 手段 |
|---|---|---|---|
| **我做了什么** | 「读了 `pre_init.c`」「跑了 outline-contract-check」 | **是** | 运行时库 `part` 的 `tool/name + input.path/input.command` |
| **我在哪看到的** | `[kmain](minix3/.../main.c)`、`§2.1` | **是** | 文件内容 + 行号范围 |
| **我判断它对不对** | 「方向与 C 源一致」「建议改写」 | 否 | 多轮循环 + 原角色复审 + me 裁决 |

作者的「多轮循环」思路解决的是第三类（一轮发现不全，多读几轮）。历史数据显示卡住收敛
的是**第一类**：报告声称做了 10 项检查，实际做了 3 项，其中 0 项碰过 C 源。此时多轮
只会产出更多「声称检查过」的报告，账本债务增加而文档/代码不变——正是 D01 走 15 轮、
39 轮却「读不进去」的机制。

#### 建议实现（极简规则，不新增状态/表/密码学）

**规则：`## 检查覆盖` 的每一行，必须能在该 session 的运行时工具调用里找到匹配项；
找不到的行不计入覆盖数。**

匹配只做子串/路径级，不做语义理解：

1. 行内出现仓库文件路径（`minix3/…/pre_init.c`、`rewrite-notes/meta/fact/…md`、
   `prompt/briefs/…md` 等）→ 该 session 必须有一次 `read`（`input.path`）或 `shell`
   （`input.command`）包含该路径；
2. 行内出现工具/命令名（`outline-contract-check.py`、`rg`、`cargo test`）→ 必须有一次
   `shell` 命令包含它；
3. 两者都没有的泛化措辞（`逐项查是否具体陈述`、`与产物一致`、`核对`）→ **该行作废**。

不需要校验行号范围，不需要理解「对账」是什么意思。真跑了 `rg pre_init.c` 的 agent 与
编造「我查了 pre_init.c」的 agent，在这条规则下自然分开。

#### 分角色适用（重要取舍）

| 角色组 | 是否要求覆盖行对齐工具调用 | 理由 |
|---|---|---|
| 六视角（beginner-me / g18 / editor / navigator / reference / instructional） | **要求** | 它们的职责是读文档 + 读源码后给判断 |
| 大纲三角色（instructional-outline / editor-outline / reader-b） | **要求** | 同上；reader-b 尤其必须证明读过 fact/scope |
| 代码三对抗（code-correctness / test-audit / design-subtraction） | **要求** | 必须证明读过 `os/` 对应文件 |
| scope-auditor / fact-auditor | **要求** | fact-auditor 必须证明读过 `minix3/` |
| me-agent | **不要求** | 它的输入是 `me-case` 生成的案件卷（已含产物全文摘要），不需要自己再 read；强行要求会逼它做无意义文件访问 |

#### 预期效果

- 按当前 70 条样本，约 **50 条**（未碰 C 源）的覆盖表会大面积作废，即这些报告的 PASS
  不再成立；
- 报告被迫写具体（「read `fact/01-boot-shim-bootstrap.md` 第 3 节」而不是「对账 fact F1–F4」）；
- 与 T1-3 归并叠加后，真正读过 C 源的那 20 条才有资格进入收敛循环。

#### 与「多轮循环」的关系（记录作者判断）

顺序必须是：**先保证每轮真的读了（对齐门），再谈多轮收敛（循环）**。
反过来的话，循环只会放大空转。作者原话（2026-11-30）：
「我过去的思路，就是通过多轮循环来解决这个问题……但是我没想过它会完全不读。」

### T1-1 提取器不认节边界（P1 风险）
- 现状：`workflow-run.py` 的 `extract_findings` / `extract_notes` 全文扫描，
  只认 `N. **标题**`、`### F1 §x.y`、`§… | … | …` 三种形态，**不限定在 `## 发现` 节内**。
- 实测：把 `§2.0 | 顺带一句观察 | 无后果 | 锚点` 放进 `## 附注` 节，被登记为
  `P1 [UNGRADED]` finding（`NORM-S3-READER-B-c6bc4f`，隔离临时账本）。
- 真实报告风险：r18 三份大纲报告有 39–56 行表格，当前未被误吃只是因为表格首格不是 `§`
  开头——**靠格式巧合，不是契约**。
- 建议修法：限定 `## 发现` / `## 非阻断注记` 节边界；节外行一律不入账。
  配套：`report_finding_errors` / `note_format_errors` 同步节边界。
- 影响面：消除「角色复述旧 finding 被当成新 finding」→ 减少无意义 re-raise。

### T1-2 me-agent 报告没有发现契约（P1 风险）
- 现状：`prompt/me.md` 只要求 `PREJUDGE:` + 判决段；没有 `## 发现`、没有 P 级、没有锚点要求。
- 实测：r18 `me-03.md` 的 `extract_findings` = 0 条；其中「非阻断残留与正文落笔项」是散文，
  **完全不进账本**。me 目前是「投票者」，不是「可追责的审查者」。
- 建议修法：me 报告加 `## 发现` 契约（与六视角同格式：`N. [P0|P1|P2|P3] **标题** (锚点)：…`），
  由 `me-result` 提取入账；`prompt/me.md` 增一节说明。
- 注意：me 的 P0/P1 同样只能由作者 `finding-reclassify` 降级；me 不能给自己发豁免。

### T1-3 多角色同 anchor 重复未归并（收敛主因）
- 现状（2026-11-30 账本实测，D01）：
  - step3：110 条 closed P1 曾分布在 13 个 anchor 上；
  - step4：52 条 open P1 分布在 **11 个 anchor**、**6 个角色**；
  - `§1.1` 一个 anchor 上同时有 6 个角色各一条。
- 后果：账本按独立债务计，复验要求 6 个角色各自 `CONFIRMED` 同一处修改；
  任一角色措辞不同就可能 re-raise。这是**轮次放大器**，不是「角色判决打架」。
- 建议修法：归并键 `step + anchor + 归一化标题`，账本加一个「reported_by 角色集合」字段
  （不是新状态、不是新表）；复验只要求「报过它的角色」逐个 CONFIRM。
  预估：step4 的 52 条 → 11 组，复验行 312 → 约 66；step3 的 125 条 → 13 组。

---

## 2. me-agent 角色调整提议（待裁决）

作者原设想：每步收集全部输出（含 subagent），由 me 统一判断哪些修、哪些不修（P0/P1 必修）。
**结论：方向可行一半，但「决定不修」必须否决**（它会成为 finding 的第四种出口，
正是历史假工作的形态；me 一旦有「可以不修」的权力，P0/P1 也会被它消化）。

建议把 me 定位为三者，均不新增状态：

| 角色 | 做什么 | 禁止做什么 |
|---|---|---|
| **归并者** | 同 step/同 anchor/同根因合成 canonical finding，记录 reported_by | 不删除 finding、不关闭 finding |
| **定级者** | P0–P3 校准（可升可降 **P2/P3 之间**） | P0/P1 降级只能作者 `finding-reclassify` |
| **冲突指向者** | 两角色结论相反时，给指向 `minix3/...:symbol` 的裁决 | 指不出 C 锚点就按 P0 保留，不许消解；不许用偏好裁决 |

已明确**否决**的做法：
- 给 finding 加 `rejected` / `wontfix` / `accepted-risk` 状态；
- me 输出「本轮只修这 5 条」并据此跳过其余；
- 用角色投票决定事实真假；
- 用 `disposition` 字段做第二状态机（`ME-DECISION-BACKLOG` 已裁定不落此列）。

---

## 3. 不收敛风险清单（已实测，未修）

### T3-1 重冻必须改产物 → 假工作激励（最高优先级）
- 机制：`complete --new-info-hit yes` 要求 `now_sha != start_sha`（`workflow-run.py:2509`）。
- 场景：上游因 P0 cascade 被置 `stale`，产物早已正确、sha 稳定，此时唯一合法路径是
  `hit=no` → `stopped`（卡死全部下游），或**故意改一个字**。
- 实测证据：opencode 执行日志出现「step1 的产物已修过……找 scope 里剩余的真实缺口」
  「改用另一个真实改进」——每一条改动都是真的，但动机是凑 sha 变化。
- 建议修法（**待裁决**）：新增 `start --revalidate`；`complete` 在
  `now_sha == start_sha` 时，若满足「本步全部角色 + me 在当前 sha 上有 verified 派发」
  且「本步 open finding = 0」则放行。证据强度不降（仍全量重派），
  实现只需在 `doc_step.notes` 记一个标记，**不新增 finding 状态**。

### T3-2 P0 cascade 是「创建时触发」，不是「open 期间维持」
- 机制：`reopen_upstream_for_p0`（`workflow-run.py:3620`）在 P0 **创建或 re-raise 时**
  按 `step_dep` 把所有上游置 `stale`。
- 实测（D01）：`step-start` 次数 step1=9、step2=8、step3=7；`upstream-reopen` 事件 5 条
  （1 条来自 step2 P0，4 条来自 step3 P0 `D01-S3-PROVENANCE`，step1/step2 各被打 2 次）。
- 问题：P0 早已 closed 之后，被它打掉的 step1/2 仍需完整重冻流程；每多一轮 step3 复验，
  就可能再打掉一次。**cascade 无上界**，也没有「同一 P0 引发第 N 次重开必须交作者」的规则。
- 建议修法（**待裁决**）：cascade 改为「P0 open 期间有效」——P0 全部 closed 后，
  上游可从 `stale` 直接回 `frozen`，前提是上游产物 sha 未变、且上游无自己的 open finding。
  另建议：同一 `finding_id` 第 2 次触发上游 reopen 时写事件并在 me-case 强制显示。
- 合理保留：P0 事实错误让 scope/fact 重新过一遍这条规则本身是对的（`D01-S3-PROVENANCE`
  确实否定了 `image[]` / `boot_procs` 的事实层），**不应删除 cascade，只应收窄触发与解除条件**。

### T3-3 同一 P0 关闭后在同 sha 上 re-raise → 逻辑矛盾却只循环
- 机制：`register_report_findings` 只要后一份报告出现同 `(location|title)` 哈希，
  就把已关闭 finding 重新打开（`workflow-run.py:4397-4408`），并再次 cascade。
- 矛盾点：closure 要求原角色在**当前 sha** 上 `CONFIRMED`；若 sha 未变、同角色又报同一问题，
  这是两份报告自相矛盾。当前没有任何「角色打架 → 交 me/作者」的出口。
- 建议修法（**待裁决**）：finding 以 `fixed_sha=X` 关闭后，在 `当前 sha == X` 时被 re-raise
  → 不静默重开，标 `CONTRADICTION@sha` 并作为 me-case 必审项；me 指不出 C 锚点则保留 P0。

### T3-4 提取器把复述当新发现
- 见 T1-1；它正是 T3-3 的「意外 re-raise」来源。

### T3-5 链式卡死（step4 起不来）
- 实测：step4 有 52 条 open P1，但上游 step2 仍是 `in-progress`（`step_dep` 有 `2→4`、`3→4`），
  所以 step4 无法 `start`。这不是不收敛，是**压根动不了**。
- 与 T3-1/T3-2 叠加：step2 想冻结就得改产物，就触发 T3-1。

### T3-6 收敛没有终点 + step1/2 免签（产能与事实门双重问题）
- 一篇文档 = 9 个 author unit，其中 **7 个需要作者亲签**（ch12 / code / ch34 / ch5 / ch6 /
  ch7 / full）；scope / fact 两步 `complete` 直接落 `frozen`，不进 `REPORT_STEPS`，不需签名。
- 34 篇里 30 篇 `pending`；即使 D01 今晚跑完，后续每篇仍需作者在场 7 次。
- **待裁决**：是否把 author unit 收敛为「每篇一次终审」（对应目标 5 的「最终通过」），
  或保留分 unit 但对 provisional 阶段不要求亲签（只要求 verified 派发 + me）。
- 关联事实：`DONE_STATUSES = ("frozen", "completed-waived")` 且下游只认这个集合，
  所以 **step1/2 的 `frozen` 与其余步的 `completed-waived` 在下游门里等价**；
  唯一只认 `completed-waived` 的地方是 `verified_step_count`（统计口径，不是门）。
  「frozen 等于已验收」这一等价关系是否合理，是 T3-6 的核心争议点。

**新增：step1/2 免签是「产能优化」还是「事实门缺失」？（2026-11-30 补记）**
- 事实层（scope + fact）是整条链最脆弱的环节：D01 的 5 条 P0（`I4-INVERSION` ×2、
  `PROVENANCE` ×2、`PARAM-BUF`）全部源于 step1/2。
- 但 step1/2 是**唯一不需要作者签字的两个语义步**，且 `AUDIT_ROLE_FOR_STEP` 只要求
  「一次真派发 + 绑定 sha 的报告 + 无 open 发现」，不走 `provisional-frozen` 双阶段。
- 两种解释都成立，需要作者二选一：
  - **E1 有意为之**：事实层技术性最强，me + auditor 足够，作者签字留给"成稿"；
  - **E2 历史遗留**：step1/2 原为机械步（只查锚点/主线），后来升级为语义步时未同步
    升级到 `REPORT_STEPS`，签字缺口是遗漏。
- 记录人倾向 E2（非作者裁决）——若成立，则「每篇 7 次签字」应改为 9 次，与 T3-6 的
  产能优化方向相反。**这两条互相冲突，必须一起裁决**：
  - 选 E1 + 每篇一次终审 → 签字成本降；
  - 选 E2 + 分 unit 签字 → 签字成本升到 9 次/篇。

---

## 4. 状态机简化方向（讨论项，待裁决）

作者判断：状态机已过于复杂，需要简化；历史上密码学签名没有换来真实工作。

事实记录：
- finding 状态：`open` / `closed` / `author-deferred` / `withdrawn`（withdrawn 仅限
  P3 + `NON-FINDING:` + `decision_id` + `source_line=`）。
- doc_step 状态：`pending` / `in-progress` / `frozen` / `provisional-frozen` / `stale` /
  `blocked` / `stopped` / `legacy-frozen` / `merged` / `completed-waived`。
- 严重级 P0–P3 + `HARD-REJECTIONS = P0/P1`。
- 授权：`ratify` 只有作者 `--author-evidence session:<msg-id>`；`--delegated` 已删除。
- 信任根（非密码学，仅 sqlite 查表）：`_session_message_ok` 查 `message` 表 +
  `role=user` + 正文含操作摘要串子串。**不含签名/HMAC/哈希链。**
  - 2026-11-30 曾尝试 opencode `session_message` 兜底；该表无 `role` 字段，
    助手消息含摘要串即可自签，评审判 P0 后**已删除**（代码内保留注释说明原因）。
  - 记录：`digest` 是明文子串比对，只能证明「正文出现过这串字符」，
    不能证明「作者刻意签署」。作者粘贴一段恰好含摘要串的日志也能通过（已实测 `True`）。
    这是**语义缺口**，不是密码学缺口；docstring 已写明不宣称证明「作者打字」。
- 可疑的复杂度来源（记录，未动）：
  1. `provisional-frozen` + `ratify` 双阶段；
  2. `_latest_fresh_reports_dir` 要求「所有角色最新 PASS 在同一轮报告目录」，
     单角色重派后必须整轮重派才能 ratify；
  3. 每个 finding 独立 closure 证据 + 逐 finding `## 复验`；
  4. 每 step 全角色 verified receipt + me 预审；
  5. `stale` 与 `legacy-frozen` 两套「未完成」语义。

**简化提议（仅记录，未裁决）**：把每步压缩为作者目标 5 的六段闭环 +
一个 `revalidated` 标记，取消 `provisional-frozen` 双阶段，把 author unit 收敛为每篇一次。
风险：会放开现有 verified/逐 finding 门，必须逐项证明不降低证据强度。

---

## 5. 当前可核验状态快照（2026-11-30）

- 工具层：`IMPLEMENTATION-REVIEW-ROUND5.md` → **REVIEW-VERDICT: PASS / HARD-REJECTIONS: 0**；
  ROUND3 的 8 条 HARD 全 FIXED；四门全绿（`workflow-run --self-test`、
  `workflow-ledger --self-test`、`report-provenance-check --self-test`、`workflow-ledger check`）。
  - 冻结候选：`workflow-run.py 34721db9…`（opencode 后续改动需重新冻结 sha）。
- 遗留 P2：`publish-gate.sh --require-me-pass` heredoc 漏 `import csv`（fail-closed，不写 PASS，
  但该 flag 不可用）。**未修**。
- 遗留 P3：`runtime_report_write_ok()` 返回 `None` 时回退 transcript 指纹（当前数据不可利用）。
- **T1-0 实测（2026-11-30，双库回查）**：70 条带 session 的 dispatch-result 事件中，
  解析不到 part 的 0 条、碰过 `minix3/` 的 20 条、未碰过的 50 条（详见 §1 T1-0）。
- D01 = `01-stage-kernel/01-boot-shim-bootstrap`：
  - doc_step：step1 `frozen`、step2 `in-progress`、step3 `completed-waived`（作者亲签）、
    step4–14 `stale`。
  - findings（202 行）：step3 110 P1 closed + 5 P3 closed + 2 withdrawn + 1 P0 closed；
    step4 **52 P1 open**；step1 9 P3 open；step3 9 P3 open。
  - `upstream-reopen` 5 次，step1 被 `step-start` 9 次、step2 8 次（见 T3-2）。
- D11 `11-scheduling-primitives`、D12 `12-ipc-core`：`legacy-frozen`，13 条历史
  dispatch-result 头 sha 不符已标 `completed-invalid`，受影响 step 未 reopen（上游未冻结）。
- 其余 30 篇：`pending`。

---

## 6. 待作者裁决清单（按优先级）

| # | 事项 | 选项 | 影响 |
|---|---|---|---|
| **D-0** | **T1-0 覆盖行对齐运行时工具调用** | 实施（分角色适用）/ 维持现状 | **不修则 50/70 的「声称读过 C 源」报告继续成立，是历史空转的第一性原因** |
| D-1 | T3-1 重冻必须改产物 | 新增 `--revalidate` / 维持现状 | 不修则每次 cascade 都推向「改一个字」 |
| D-2 | T3-2 cascade 解除条件 | P0 closed 后上游直接回 frozen / 维持全量重冻 | 不修则 step1/2 反复重置 |
| D-3 | T1-3 + T3-3 归并与矛盾裁决 | 按 anchor 归并 + CONTRADICTION 必审 / 维持逐条 | 不修则 step4 需 312 行复验 |
| D-4 | T1-1/T1-2 输出契约 | 节边界 + me `## 发现` / 维持 | 不修则误登记与 me 输出丢失 |
| D-5 | 状态机简化（§4） | 六段闭环 + 每篇一次终审 / 维持 14 步 9 unit | 决定后续 34 篇的产能 |
| D-6 | 目标 5 的「实际修改 commit」 | 文档步 closure 增加 commit 要求 / 维持 fixed_sha | 直接对应「提交量极少」的历史问题 |
| D-7 | `publish-gate.sh` 漏 `import csv` | 修 / 暂不修 | fail-closed，暂不阻断 |
| **D-8** | **T4-5 me-case 案件卷不按 step 过滤**（step3 案卷列出 70 条，本步只有 9 条） | 按 `step <= N` 分节 / 维持全 doc | 不修则 me 审本步时 87% 的未决项不属于本步，易误判与越权 |

**建议落地顺序**：D-0 → D-8 → D-1 → D-2 → D-3 → D-4 → D-6 → D-5。
理由：D-0 先让「读」变成事实；D-8 先让 me 只看到本步（否则裁决对象错位）；D-1/D-2 解开
死锁（否则执行者被迫改字）；D-3/D-4 砍掉轮次放大器；D-6 补上「实际 commit」；
D-5 的状态机简化必须建立在前面都已生效的前提上，否则简化后的门会重新放行空转。

---

## 7. 已否决 / 已删除（留痕，防止回潮）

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

## 8. 讨论记录：为什么「覆盖行对齐工具调用」比「多轮循环」更根本（2026-11-30）

作者原判断：子代理冷启动、上下文短，不太可能造假；多轮循环是为了解决「一轮读不全」。

实测修正（见 T1-0）：70 条全部是真实 subagent 执行，没有主线程空壳；但只有 20 条
碰过 `minix3/`。所以问题不是「读不全」，是「一半的轮次根本没读」。

由此得出一条顺序原则，供后续设计参考：

1. 先用对齐门保证**每轮真的读了**；
2. 再让多轮循环去解决**读得不全 / 判断不对**。

反序（先循环、后对齐）会把空转放大成账本债务：每多一轮，多一份「声称检查过」的报告，
文档与代码不变。这正是 D01 15 轮 / 39 轮的历史形态。

**作者原话**（2026-11-30）：
「我过去的思路，就是通过多轮循环来解决这个问题……但是我没想过它会完全不读。」

### 与 §0 目标 5 的对应

| 目标 5 段落 | 当前门 | 缺口 |
|---|---|---|
| Subagent 原始报告 | dispatch-plan + Write 绑定（ROUND5） | 已闭合 |
| 问题记录 | `## 发现` 提取入账 | T1-1 节边界、T1-2 me 契约 |
| 修复决策 | me 预审 + `finding` 处置 | T3-3 冲突无出口；me 只能归并/升级，不能跳过 |
| **实际修改 commit** | **无**（文档步只看 `fixed_sha`） | **D-6：直接对应「提交量极少」** |
| 原角色复审 | `## 复验` 逐 finding CONFIRMED | T1-0：复验报告本身也可能没读 |
| 最终通过 | ratify（作者亲签） | T3-6：每篇 7 次亲签，产能瓶颈 |

---

## 9. 辅助对话代码审查的核实结果（2026-11-30 第二份，逐条回查）

背景：作者让辅助对话「只讲第一步」，它交回一份全流程代码审查（含 P0-A…P2-J 十项）。
这属于**指令范围外**（作者原话「算是又一次任务理解漂移」），但内容经逐条回查后
多数成立，故按「已核实 / 已更正 / 已否定」三类记录，避免下次重复劳动。

### 9.1 已核实成立（建议并入前述条目）

| 编号 | 辅助对话的断言 | 回查结果 | 并入 |
|---|---|---|---|
| P0-A | 文档步完全不要求 commit；`cmd_complete` 除 step5/6 外无 git 调用 | **成立**。`code_step_evidence` 之外无 commit 校验；账本 202 条 finding 中 `commit:` 出现 **0** 次、`fixed_sha` **182** 次；D01 四个产物在 `git status` 里全部是 ` M`，HEAD 仍是 `85d81b7cf` | D-6 |
| P0-B | step1/2 免签，`final_status = frozen` | **成立**。`REPORT_STEPS = {3,4,5,7..14}`（不含 1/2）；`require_dispatch = step in REPORT_STEPS`；`DONE_STATUSES = ("frozen","completed-waived")`，下游只认这个集合，故 step1/2 的 frozen 与其余步的 waived 在下游门里等价 | T3-6 |
| P1-C | 重冻必须改产物（`now_sha == start_sha` 即拒） | **成立**（`workflow-run.py:2509` 附近） | T3-1 |
| P1-D | cascade 按 `step_dep` 打全部上游，无上界 | **成立**（5 次 `upstream-reopen`，step1 被 start 9 次） | T3-2 |
| P1-E | 同 sha re-raise 无矛盾检测 | **成立**；`register_report_findings` 见同 `(location\|title)` 哈希即重开并 cascade | T3-3 |
| P1-F | 提取器不认节边界 | **成立**（已独立构造复现） | T1-1 |
| P1-G | me 报告无 `## 发现` 契约 | **成立**（r18 `me-03.md` 提取 = 0） | T1-2 |
| P2-H | 多角色副本无归并 | **成立**（step4 52 条 / 11 anchor / 6 角色） | T1-3 |
| P2-J | `cargo ` 开头的证据命令自动切 `os/` 执行 | **成立**（两处 `run_cwd = cwd / "os"`），但日志记录的是 `run_cwd` 而非调用方 cwd，行为与记录一致 | 新增 T4-4（低危） |

### 9.2 已更正（辅助对话的说法不准确）

| 编号 | 辅助对话的说法 | 更正 |
|---|---|---|
| 「每篇需作者亲签 7 次」的上下文 | 数字对（ch12/code/ch34/ch5/ch6/ch7/full = 7），但它同时写「step1/2 不签」又把 unit 列成 9 个 | 本 TODO 早前写的「9 次」**是我自己的错误**，已改为 7 次（见 §0、T3-6、§8 对应表）。辅助对话的 7 次是对的 |
| P2-I | 「正文步 sha 口径分裂，`closure_recheck_errors` 已改成接受切片集合，但这是特例补丁」 | 前半成立，后半是判断而非事实：ROUND3 的 P1-6 修复正是为消除这条死锁；是否算「特例补丁」取决于是否把三处口径统一，属设计取舍，记录为 T4-3 |
| 「`ratify` 少跑 `run_must_cmd_checks`，`complete` 少跑 `_latest_fresh_reports_dir`」 | **成立但表述易误解**：`ratify` 的输入是已 `complete` 过的步，`run_must_cmd_checks` 在 complete 已跑；`complete` 没有 `--reports` 之外的目录反推需求，`_latest_fresh_reports_dir` 是 ratify 独有的「所有角色最新 PASS 同一轮」判据。真正的风险是两份门列表靠人工维护、会漂移 | 新增 T4-1 |
| 「`cmd_complete` 有 40+ 个 return 分支」 | 实测 `return \d` 计数 **56**，函数约 550 行 | 记录为 T4-2（可维护性） |

### 9.3 已否定 / 不采纳

- 「文档步用 `commit` 替代 `fixed_sha`」：不采纳。两者不是替代关系——`fixed_sha` 证明
  「审的是哪一版内容」，commit 证明「这版进了版本库」。应当是**并列要求**，不是二选一。
  见 D-6 的选项描述。
- 「三处收敛（抽 `final_audit`）」：本身合理，但它把「抽函数」当成收敛手段。
  真正的收敛是**判据唯一**（同一件事只有一个定义），抽函数只是实现手段。
  若只抽函数而判据仍分叉，复杂度不变。记录为 T4-1，不单列为目标。

### 9.4 新增条目

#### T4-1 complete / ratify 的门列表分叉（可维护性，P1 风险）
- 实测两份函数体包含的门：
  - `cmd_complete`：含 `validate_checklist` / `run_evidence_logged` / `evidence_log_errors` /
    `run_must_cmd_checks` / `check_reports` / `report_binding_errors` / `receipt_errors` /
    `stale_role_reports` / `step_recheck_errors` / `me_integrity_errors` /
    `backlog_integrity_errors`；**不含** `_latest_fresh_reports_dir`。
  - `cmd_ratify`：含 `_latest_fresh_reports_dir` / `check_reports` /
    `report_binding_errors` / `receipt_errors` / `stale_role_reports` /
    `step_recheck_errors` / `me_integrity_errors`；**不含** `validate_checklist` /
    `run_evidence_logged` / `evidence_log_errors` / `run_must_cmd_checks`。
- 分叉是否合理：`ratify` 的对象是已 complete 的步，机械门（checklist/evidence log/
  must-cmd）已在 complete 跑过，不重复是**合理的**；`_latest_fresh_reports_dir` 是
  ratify 独有（complete 的 `--reports` 由人给）。**当前分叉有理由，不是 bug。**
- 真实风险：两份列表靠人工维护，新增门时容易只加一处。建议（待裁决）：
  用一张声明表（类似 `WIRE_GATES`）标注每个门属于 `complete` / `ratify` / `both`，
  由自测断言「声明表里的门与两个函数体的实际调用一致」。这属于 T1-0 之外的独立改进。

#### T4-2 `cmd_complete` 体量（可维护性，P2）
- 实测 56 个 `return`、约 550 行。不是正确性问题，但让「新增门忘了加」的概率上升。
- 记录，不列为待裁决项。

#### T4-3 正文步 sha 口径是否统一（设计取舍，P2）
- 现状：报告头用章切片 sha（`dispatch-result` + `check_reports`），`doc_step.sha` 用整篇 sha；
  closure 的 `fixed_sha` 用整篇 sha，但复验报告头接受切片集合（ROUND3 P1-6）。
- 三个位置口径不同但**互相兼容**：切片 sha 由整篇 sha 派生，整篇变了切片必变。
- 待裁决：是否引入统一的「artifact 版本标识」（如 `doc_sha + slice_set_sha`），
  或维持现状并在文档里写明三处关系。

#### T4-4 `cargo` 证据命令的 cwd 语义（低危，P3）
- 现状：`run_evidence_logged` 与另一处对 `cargo ` 开头的命令自动切 `cwd/os` 执行；
  日志记录的是 `run_cwd`，与实际执行目录一致。
- 风险：同一份 checklist 在不同 cwd 调用下语义不同；但仓库只有 `os/` 一个 workspace 根，
  实际歧义有限。
- 记录，不列为待裁决项。

#### T4-5 me-case 案件卷不按 step 过滤 findings（新发现，P1 风险）
- 实测：为 step3 生成案件卷时，`## 未决 findings` 列出 **70 条**，其中 step4 的 52 条、
  step1 的 9 条、step3 自己的只有 9 条。`_case_dossier` 的筛选条件是
  `doc_id == doc_id and status in (open, deferred-unapproved)`，**没有 `step` 过滤**。
- 后果：me-agent 审 step3 时，案卷里 87% 的未决项不属于本步。它会：
  1. 误判本步「还有 70 条未解决」→ 倾向 BLOCK 或泛泛给结论；
  2. 对不属于本步的 finding 给出裁决（越权）；
  3. 案卷长度膨胀，真正的本步问题被淹没。
- 建议修法（**待裁决**）：`_case_dossier` 增加 `step <= 当前步` 或 `step == 当前步` 过滤，
  并在案卷里分节「本步 findings」「上游遗留」。与 T3-2 的 cascade 语义一起定。

---

## 10. 待讨论（未决策）：P3 的收敛语义（2026-11-30）

> 状态：**纯讨论记录，作者明确说「可以先不作为明确决策过的 todo」**。
> 本节只描述问题、候选机制与已知前置缺口，不构成任何待实施项；D 编号不占用。

### 10.1 作者观察（原文要点）

就像文档的语言表述是无穷尽的，修完之后总能再审出新的；代码稍好，但即便全修完
也还会冒出新问题。所以：**P3 要修，但不是无穷尽地修**。
但「同一个 P3 每轮都出现，确实有点过分了」。

推论（记录人整理，供讨论）：P3 的问题不是「修不修」，而是**是否被重复消费**。
- 一条 P3 只出现一次、然后不再出现 → 正常（已修 / 或被新版本自然消除 / 作者接受）。
- 同一条 P3 连续多轮以同一 finding 重现 → 说明它既没被修，也没被接受，只是在刷轮次。
- 每轮都出现**新的** P3 → 是文档/代码质量的正常边界，不是缺陷。

### 10.2 可能的结构性原因（未验证到实现层）

1. **finding 没有轮次归属**。202 条里只有 28 条 `[found:<sha>]`、9 条 `RE-RAISED@`、
   4 条 `source_report=`、1 条 `found:UNKNOWN`，**172 条无来源标记**。无法回答
   「这条 P3 是第几轮出现的、此后几轮是否重现」。
2. **轮次计数失真**。实测 D01 step3：`dispatch-plan` 23 次（真实审查轮次），
   而 `doc_step.round` = 8（`cmd_start` 里自增）。「连续 N 轮」今天算不出来。
3. **收敛语义没有落点**。`new_info_hit=no` → `final_status="stopped"`，而 `stopped`
   不在 `DONE_STATUSES`。所以「重审一遍、无新发现、可以冻结」这个事实**无法被表达**，
   只能表达成「停止」。这是 T3-1（start_sha 死锁）的另一面。
4. **P3 无「已审视 N 轮」的可见标记**。P3 进 vision backlog、author-read 会打印，
   但打印内容里没有「这条已经出现过几轮」。

### 10.3 候选机制（仅讨论，未裁决）

**候选 A：重复 P3 计数 + 冻结门**
- 每条 P3 在 evidence 里保留 `RE-RAISED@<sha>` 链（现状已有，但未计数）。
- 冻结时统计「当前 sha 下、同一 finding_id 的 RE-RAISED 次数」。若 ≥ K（如 3），
  要求作者在 author-read 时显式处置（接受 / 要求修），不允许无声续命。
- 不新增状态、不新增列，只读 evidence 文本。

**候选 B：P3 的「本轮新增」与「历史遗留」分开**
- 报告里的 `## 发现` 只登记**本轮新发现**；历史 P3 由工具从账本注入报告头，
  subagent 不需要（也不应该）重复报同一条。
- 这样「同一 P3 每轮出现」在结构上消失：它不会因为 subagent 复述而重现，
  只会因为「重新审视后确认仍在」而被显式标记为 `STILL-OPEN@<sha>`。
- 这一条同时解掉 T1-1（提取器把复述当新发现）与 T3-3（同 sha re-raise）。

**候选 C：P3 的收敛判据用「无新增」而非「清零」**
- 冻结条件：最近两轮**没有新登记 P3**（P0/P1/P2 仍要求清零或按 §10.4 处理）。
- 存量 P3 允许 open，进 author-read 清单；作者读时逐条接受或退回。
- 代价：需要权威的「轮次」定义（见 10.2 第 2 条）。

**候选 D：P3 不进 finding 表，进独立 note 账本**
- 曾在 `ME-DECISION-BACKLOG` 裁决时被否决（会形成第二状态机），此处仅记录不推荐。

### 10.4 与 P2 的关系（讨论，未裁决）

记录人倾向（非作者裁决）：**P2 不应进冻结门**。理由：P2 定义是「不影响断言真假的发布债」；
若它阻断冻结，就等价于 P1，四级严重级塌回三级——这正是 15/39 轮循环的成因。
P2 该管的是出版（`author_read_blockers` 已要求 P2 必须 closed）。
若作者要求 P2 也进冻结门，则建议直接删掉 P2 级、把全部 P2 升 P1，让口径诚实。

### 10.5 前置缺口（若要实施任一候选，必须先修）

| 缺口 | 现状 | 需要 |
|---|---|---|
| 轮次定义 | `doc_step.round` = start 次数（8），真实审查轮次 = dispatch-plan 次数（23） | 统一为 dispatch-plan 计数，或明确「轮」指什么 |
| finding 轮次归属 | 172/202 无来源标记 | 从 dispatch-result 的 `report_path` 目录名反推（如 `step-03-r19-r2`），不新增列 |
| 收敛落点 | `hit=no` → `stopped`（非完成态） | 需要一个「洁净轮」语义（见 T3-1 / D-1） |
| P3 重现可见性 | author-read 打印清单，但无「出现几轮」 | 统计 RE-RAISED 次数即可，无新列 |

### 10.6 一句话（记录人整理）

P3 不是「要修完」，而是「**不允许同一条被无声地重复消费**」。
把「本轮新增」与「历史遗留」分开、给每条 P3 一个可见的重现次数，
比「要求 P3 清零」既现实又严格。

---

## 11. 待决策：step1(scope) 与 step2(fact) 是否合并（2026-11-30）

> 状态：**待决策项，未裁决**。作者原话「不定方案，作为待决策项，记录在 todo 里面吧」。
> 起因：作者观察到回溯经常一路回溯到 step1 之后（例：D01 走了 18 次 start、30 次 plan）。
> 本质问题不是「两步重复」，是 **scope 越界写了 fact 的内容**。

### 11.1 实测事实（全部本次回查）

| 项目 | 实测值 |
|---|---|
| scope 行数 | 51 |
| fact 行数 | 79 |
| scope 里的生产者/所有权/时序断言 | **7 处**（"`param_buf` 由 `pre_init` 写"、"`image[]` 唯一来源"、"`kmain` 第二次复制到 `.usermapped`"、"`local_cbi` 先复制到全局 `kinfo`" 等） |
| fact 里对同一批断言的复述 | 5 处（`F1` 第 13/25 行、`F2` 第 32/37/43 行） |
| 同一根因在两个文件各登记一条 P0 | **有**：`D01-S1-I4-INVERSION`（scope `ML-2.4`）+ `D01-S2-I4-INVERSION`（fact `F2`） |
| step1 历史 | 9 start / 18 plan / 13 result / 8 complete |
| step2 历史 | 9 start / 12 plan / 11 result / 8 complete |
| 报告体量 | scope-auditor 10 份共 70,799 B；fact-auditor 5 份共 76,125 B（合计 ≈147 KB） |
| `step_dep` 相关边 | `1→2`、`1→3`、`2→3`、`2→4`、`2→5` |
| cascade 实际事件 | 5 次：step2 的 P0 打 step1（1 次）；step3 的 `D01-S3-PROVENANCE` 打 step1 **2 次** + step2 **2 次** |
| `scope-check.py` 现状 | 只查五字段非空 + rerank 存在 + fact 的 `覆盖: ML-N` 对账；**不禁止生产者断言**（当前 scope 7 处生产者断言全部 PASS，`failures=0`） |

结论一：**"两步重复"不是根因，「scope 写了事实却没人审事实」才是根因。**
scope-auditor 的 brief 明写「不审事实真假」，fact-auditor 只审 fact。所以 scope 里那 7 处
生产者断言**在 step1 内部没有任何角色核对**，只有 `scope-check.py` 查"字段非空"。

结论二：`D01-S1-I4-INVERSION` 与 `D01-S2-I4-INVERSION` 是**同一根因的两份登记**，
这直接喂给 T1-3（多角色/多文件副本未归并）与 T3-3（同根因重复消费）。

### 11.2 四种候选方案（均未裁决）

| | A 现状 | **B scope 去事实化** | C 合并为一步两文件 | D 合并为一步单文件 |
|---|---|---|---|---|
| step1 内容 | 事实散文 | 对象清单 + ML 一句话 + 排除 | 同 B | 全部（scope+fact 合一） |
| step2 内容 | 断言 × 锚点 | 不变 | 断言 × 锚点 | 无 |
| 事实断言写几遍 | 2 | **1** | 1 | 1 |
| 谁审 scope 里的断言 | **无人** | 不写断言，故无需审 | 合并角色 | 合并角色 |
| 派发次数 | 2 | 2（step1 变很轻） | 1 | 1 |
| cascade 边 | 5 条相关边 | 5 条 | **3 条**（`1→3`/`1→4`/`1→5`） | 3 条 |
| 失效粒度 | 细（fact 改只重跑 step2） | 细 | **粗**（任一改都重跑整步） | 粗 |
| 跨篇边界检测（同 stage 别篇抢同一锚点） | 好 | 好 | 中 | 中 |
| 账本迁移成本 | 0 | 低（改 scope 规则 + 现有 scope 重写） | 中（`STEP_TO_UNIT`/`AUDIT_ROLE_FOR_STEP`/`step_dep`/`scope-check --fact`） | 中 |
| 作者签字次数 | 7（step1/2 免签） | 7 | 7（若仍免签）或 8（若进 REPORT_STEPS） | 同 C |

### 11.3 两方论点（记录，不代表裁决）

**支持合并（C/D）的论点**
1. 同一断言写两遍、只审一遍 → 合并后写一遍审一遍。
2. cascade 面减半：D01 那 4 次 step3-P0 打两上游，合并后变 2 次。
3. 派发与 token 实降约 40–50%（147 KB → 约 80 KB）。
4. scope 去事实化后 step1 侧 P0 归零（当前 2 条 P0 全部源于 scope 写事实）。

**反对合并的论点**
1. **失效粒度变粗**：fact 断言修正会连带重审 scope（scope 本没变）。D01 数据：fact 层
   P0/P2 有 4 条，scope 独立失效只有 1 条，长期可能更费。
2. **事实审查挤压边界审查**：合并角色的 brief 里，18 行断言表是"有明确产出、容易自证"
   的工作，边界判断是"低确定性"的工作；同一次会话里前者会挤掉后者。D01 的 8 条
   scope 侧 P3 里 5 条是边界问题，合并后可能消失。
3. **跨篇边界检测需要 scope 可跨篇比对**。D01 实例：
   `01-BOOT-SHIM-BOOTSTR-S1-SCOPE-AUDITO-9384de`（P3）——"01 把循环末 `boot_procs`
   回写归 06，但 06 的 scope 未显式认领"。这条需要同时读 01 与 06 的 scope；
   若 scope 瘦身后信息移进 fact，成本反而升高。
4. 账本结构改动是一次性不可逆动作（`STEP_TO_UNIT`、`step_dep`、34 篇里 D01/D11/D12 已有历史数据）。

**记录人倾向（非作者裁决）**：B 优先于 C/D。B 解决根因、改动最小、不碰账本结构；
C/D 的主要收益（少一次派发）被「失效粒度变粗」和「边界审查被挤压」部分抵消。
若最终选 C/D，必须**同时**执行 B 的 scope 去事实化，否则只是把"两处写、一处审"
变成"一处写、两处混审"，风险不降反升。

### 11.4 若选 B：scope 的允许/禁止清单（草案，待裁决）

允许：
- 对象名（`kinfo_t`、`kmessages`、`image[]`）
- `path:symbol` 锚点
- `ML-N: <一句话问题声明>`（"本篇回答 X 是什么"）
- 纳入范围 / 排除范围（必须指名去处，如"归 03 篇"）
- rerank 来源

禁止（命中即 `scope-check.py` FAIL）：
- 生产者断言：`由 … 写` / `由 … 构建` / `由 … 产生` / `由 … 提供` / `由 … 负责`
- 所有权断言：`唯一来源` / `是 … 的载荷` / `不是 … 的载荷`
- 时序断言：`先于` / `之后` / `在 … 之前` / `第二次复制` / `覆盖`
- 缺省断言：`缺省由 … 写入` / `不处理 NULL`
- 缓冲区归属：`暂存在 …` / `指向 …`

（当前 scope 有 7 处命中上述类别，全部 PASS。若采纳 B，这 7 处需移入 fact。）

### 11.5 需要作者决定

1. **B / C / D / A**？（记录人建议 B）
2. 若选 C/D：合并后的 step 是否需要作者签字？
   - 现状：step1/2 免签（`REPORT_STEPS` 不含 1/2），这是 D01 五条 P0 的根源之一。
   - 若合并后仍免签，事实层继续无作者把关；若进 `REPORT_STEPS`，每篇多一次签字。
   - 关联：T3-6（每篇 7 次签字）会变成 8 次。
3. 若选 B：11.4 的禁止词表是否够用？是否需要 `scope-check.py` 的机械判据（而非角色判断）？

### 11.6 与其它条目的关系

- **T1-3**（多角色副本归并）：`D01-S1/S2-I4-INVERSION` 是同根因跨文件两登记，B 方案能
  从源头消除（scope 不再写该断言，就不会有 scope 侧的 P0）。
- **T3-2**（cascade 解除条件）：合并会让 cascade 边从 5 条降到 3 条，但**不改变**
  "P0 创建即打上游"的触发语义；若只合并不改 T3-2，D01 那 4 次 reset 会变 2 次，
  仍有 2 次无意义重置。
- **D-6**（文档步要求 commit）：与本条独立，两者可分别实施。

---

## 12. 待修（未实施）：opencode 会话库的 author-evidence 缺口（2026-11-30）

> 状态：**仅记录，未实施**。作者明确「不要修，会有专门的 todo 修复 session 来完成修复工作」。
> 不占 D 编号；由后续「session 修复」专项处理。
> 触发事件：opencode 执行到 D01 step4 `provisional-frozen` 后无法 ratify，报
> `step4 摘要串在任何真实用户消息里都没有`。

### 12.1 现象

`ratify --author-evidence session:<msg-id>` 的三条判据（`workflow-run.py:389`
`_session_message_ok`）：

```sql
SELECT data FROM message WHERE id = ?        -- ① 消息存在
json.role == "user"                          -- ② 是用户消息
digest 出现在 part 的 text 里                 -- ③ 正文含本次操作摘要串
```

第 ①/② 步只认 **zcode 的 schema**：`message(id, data)` + `data.role` + `part(message_id, data)`。
opencode 是另一套表结构，导致：

- zcode 库最新用户消息停在 2026-11-30T05:34（旧会话）；
- opencode 库的 `message` 表有 683 条 `role=user`，但 **`data.text` 全为空**（正文在 `part` 表，
  且当前会话用户消息不落 `message`）；
- opencode 当前用户输入落在 `session_message(id, session_id, type, data)`，
  `type='user'`、`data.text` 就是用户原话。

### 12.2 关键实测（2026-11-30 双库回查）

| 查询 | 结果 |
|---|---|
| opencode `session_message` 中 `type='user'` 总数 | 2437 |
| 其中 **subagent 会话**（`session_v2.parent_id` 非空） | **1751**（全是 `"You are a subagent spawned by another session..."` 提示词） |
| 其中 **主会话**（`parent_id` 为空） | **686**（真实用户输入） |
| 主会话最近 3 条 | `选择B。opencode & zcode 都是我主力使用的工具…` / `整轮重派，继续吧。` / `你回来后一条命令即可解冻…` |
| step3 摘要串 `88853b76…` 在主会话 user 消息中 | **0 条** |
| step4 摘要串 `e0130c4e…` 在主会话 user 消息中 | **0 条** |

### 12.3 根因：缺一个过滤条件，不是缺一条库路径

ROUND5 评审曾把 opencode `session_message` 兜底整段删除，理由是「该表无 `role` 字段，
助手消息含 digest 即可自签」。**这个判断在当时是对的，但归因不准。**

真实的危险不是「无 role 列」，而是 **`type='user'` 包含了 subagent 提示词**（1751 条）。
subagent 提示词由主 agent 撰写，主 agent 可以把 digest 写进去再引用 → 自签。

正确的判据是 `session_v2.parent_id IS NULL`（主会话）。加上它之后：

| 来源 | 是否算「作者本人消息」 |
|---|---|
| zcode `message` + `data.role='user'` | 是 |
| opencode `session_message` + `type='user'` + `parent_id IS NULL` | **是** |
| opencode `session_message` + `type='user'` + `parent_id` 非空 | 否（subagent 提示词） |
| opencode `session_message` + `type='assistant'` | 否 |

这条过滤不新增状态、不加表、不加密码学，与现有 `_session_message_ok` 判据同级。

### 12.4 但修完仍不解决当前卡点（重要）

即使补上 `parent_id IS NULL` 的 opencode 路径，**step3/step4 的摘要串依然 0 命中**——
因为作者从未发过含这两个串的消息。摘要串由 `pending-review` 打印给 agent，
不是在作者的消息里自动生成的。

所以缺口分两层，必须分开处理：

| 层 | 内容 | 是否机械可修 |
|---|---|---|
| **① 库路径** | 工具不认 opencode `session_message` 的主会话 user 消息 | **可修**（加 `parent_id IS NULL`） |
| **② 消息内容** | 作者的可见消息里没有含摘要串的那条 | **不可修**；只能靠作者操作习惯（发消息时带上当前摘要串）或改追认粒度 |

### 12.5 与追认粒度相关的候选（仅记录，未裁决）

当前一篇文档需 7 次作者亲签（ch12 / code / ch34 / ch5 / ch6 / ch7 / full），
34 篇 = 238 次。逐 step 摘要串的操作成本可能远大于收益。候选（均需作者授权）：

| 方案 | 做法 | 代价 |
|---|---|---|
| **E 一篇一签** | 一条消息的 digest 覆盖整篇 7 个 unit | 一次签 7 个 unit，等于承认尚未审的后续 step |
| **F 摘要串可选** | 保留 `session:` 引用，digest 只在需要绑定具体操作时校验 | 弱化「签名对应本次操作」，可能被视为放水 |
| **G 批次签** | 一条消息含多个 unit 的摘要串（如 `ch12|code|ch34`），工具校验全部命中 | 不降低「必须绑定具体操作」强度，只把「每 unit 一条消息」改为「多 unit 一条消息」 |

记录人倾向 **G**（非作者裁决）。任何一条都改变信任模型，属作者级决策。

### 12.6 交给「session 修复」专项时的验收要点（建议）

1. 补 opencode 路径时，**必须**同时断言 `parent_id IS NULL`；只加 `type='user'` 会把
   subagent 提示词当作者消息（1751 条自签面）。
2. 补完必须补自测：
   - 正例：opencode 主会话 user 消息 + 正确 digest → 通过；
   - 负例：subagent 会话的 user 提示词（含 digest）→ 拒绝；
   - 负例：`type='assistant'` 且含 digest → 拒绝；
   - 负例：消息存在但 digest 不在正文 → 拒绝。
3. 不得删除 zcode 路径（历史证据仍需可查）。
4. 不得把 `digest` 改成可选（除非作者显式裁决 F）。
5. 修完需重新冻结工具 sha，并重跑四门。

### 12.7 当前 D01 状态（供接手者）

- step1/2 `frozen`、step3 `completed-waived`（作者亲签）、step4 `provisional-frozen`、
  step5–14 `pending`/`stale`。
- step1–4 的 finding 已全部真实复验关闭（12 + 5 + 122 + 64 条，含 step4 的 52 条 P1）。
- **唯一阻断**：step4 `ratify` 需要含摘要串
  `01-stage-kernel/01-boot-shim-bootstrap|ch12|4:e0130c4ed755c4806dfca910afeeeadf4768b2a9c2c88b37773aea548a4f0916`
  的 opencode 或 zcode 主会话 user 消息。

---

## 13. 待裁决：step1 审查强度的五个实测缺口（2026-11-30）

> 状态：**待裁决项，未裁决**。来源：辅助对话对 step1 的专题审查。
> 作者判断：「感觉说的有道理。需要写入 todo 中吗？」→ 已记录。
> 本节逐条回查过，**多数成立，但有一处它的结论需要修正**（见 13.7）。

### 13.1 核心判断（成立，作者认同）

> 它名义上是「划定范围」，实际在做三件事：写事实、审主线、证明自己干了活。
> 三件事各自的审查强度都不够：
> - 写事实没有事实审查者（最严重）
> - 审主线不强制对应 checklist 四维
> - 证明干活可以用一行字

记录人补充：第三条「证明自己干了活」可以更精确地说成
**「本轮有新信息」这个判据，可以用与实质改进无关的签字满足**（见 13.3）。

### 13.2 写事实没有事实审查者（P0，已在 §11 记录）

见 §11.1：scope 有 7 处生产者/所有权/时序断言，`scope-check.py` 全部 PASS
（`failures=0`），scope-auditor 的 brief 明写「不审事实真假」。
本节不重复，只标注：**这是 step1 所有缺口的根**。

### 13.3 `new_info_hit=yes` 可用一行字满足（P1，新确认）

**机制**（`workflow-run.py:910-920`）：`proxy == "root_cause"` 时只做

```python
ids = re.findall(r"(?:FINDING|ROOT-CAUSE|根因)\s*[:：]\s*([A-Za-z0-9][A-Za-z0-9-]{2,})", blob)
known = {本步 status != historical 的 finding_id}
return bool(ids & known)
```

**实测证据**：`step-01-r19-r7/newinfo.md` 全文两行

```
# r19-r7 s1
FINDING: D01-S1-PROVENANCE
```

→ `proxy_ok` 返回 True。而该轮实质改动是「ARM 缺省改成 `svc #00` 措辞」，
与 `D01-S1-PROVENANCE` 无关。

**它不是伪造**（finding 确实存在），但它证明不了「本轮对 scope 做了实质改进」。

**同类更宽的豁免**：`rerun_has_dispatch_evidence`（`workflow-run.py:214`）——
「有绑当前 sha 的 dispatch-result/me 事件 + 至少一条 finding 已 closed」即算本轮有新信息。
所以「派了个 auditor、审了一遍、什么都没改」也能达标。

**候选修法（未裁决）**：
- A：`root_cause` 的 finding 必须**在本轮被 closed**（而不是任意已存在）；
- B：`--new-info-evidence` 必须是本轮新产生的文件（mtime > started），且不能只有一行；
- C：要求 evidence 里同时出现 `改前`/`改后` 对照（与 closure 同判据）。

### 13.4 P3 被当「确认记录」用，9 条 open 全是「不用改」（P1，结论需修正）

**它读到的**（`step-01-r19-r7/reports/scope-auditor.md`）：

```
1. [P3] 循环末 memcpy 接收侧归属 ... 故保持 P3 不改。
2. [P3] ARM 失败路径不属正常交接 ... 保持 P3 不改。
3. [P3] 辅助面与生产链不等量 ... 保持 P3 不改。
```

**它据此断言**：「step1 的 9 条 P3，实质上全是『检查通过的记录』」。

**我的回查（重要修正）**：账本里 step1 的 9 条 open P3，**`evidence` 字段只有标题，
没有「保持不改」的正文**：

| finding_id 尾 | evidence 全文 |
|---|---|
| `bba19c` | `[found:f0123b7e638a] 循环末 memcpy 接收侧归属` |
| `af17e9` | `[found:f0123b7e638a] ARM 失败路径不属正常交接` |
| `3d2293` | `[found:f0123b7e638a] 辅助面与生产链不等量` |
| 其余 6 条 | `[found:ef847…] 双篇同锚点已消歧 / 辅助面措辞已消歧 / 锚点粒度足够` 等 |

所以「保持 P3 不改」是**报告里的正文**，没有被写进账本。
账本只有标题，标题形态是「缺陷陈述」而不是「确认陈述」。

**结论修正**：不是「9 条全是确认记录」（过度概括），而是：
1. **3 条**（`bba19c`/`af17e9`/`3d2293`）的报告正文确实是「verified + 保持不改」，
   属确认记录；
2. **6 条**（`ef847…`/`a7f71…`）的 evidence 是「已消歧 / 粒度足够」，也是确认语；
3. 所以「9 条实质都是确认」这个判断**方向对**，但机制描述错了——
   账本里看不到「保持不改」，只看到标题。这反而更糟：**读者只看账本会以为它们是
   真缺陷**。

**它提的修法（`## 确认` 节 + `[CONFIRMED]` 不入账）**：成立。补充一条：
`extract_findings` 已经不看节边界（T1-1），所以即使加 `## 确认` 节，只要提取器还全文扫描，
仍会把 `[CONFIRMED]` 行吃进去。**两件事必须一起修。**

### 13.5 `scope-check.py --fact` 只核 `覆盖: ML-N` 行存在（P1，成立）

**实测**（`tools/scope-check.py:80-92`）：

```python
covered = set(COVER_RE.findall(fact.read_text(...)))
missing_ml = sorted(ml_ids - covered)
extra = sorted(covered - ml_ids)
```

只做集合差。**在 F1 里写「见 F9」（F9 不存在）只要末尾贴 `覆盖: ML-1` 就过。**

所以 step2 的「scope↔fact 主线对账」门，实际强度 = 「fact 里有三行 `覆盖: ML-N`」。

**候选修法（未裁决）**：要求 `覆盖: ML-N` 所在的那条断言里出现**可解析的 C 锚点**
（`path:symbol`），且该锚点在仓库里真实存在。与 `anchor-zero-check.py` 同判据。

### 13.6 冻结后产物漂移，step1 自己的报告不复验（P1，部分已修）

**它说**：「`stale_role_reports` 不含 1，所以 step1 自己的报告失效不会被检测；
`start --step 3` 只检查 step1 status==frozen，不检查 sha」。

**回查**：
- `stale_role_reports` 确实只在 `REPORT_STEPS` 跑（不含 1/2）——成立。
- `author_read_blockers` 的「冻结后产物漂移」检查（ROUND3 P1-7 加的）**覆盖全部 14 步**，
  终态会拦——成立但只在终态。
- `start` 只查 `prev.status in DONE_STATUSES`，**不查 sha**——成立（`workflow-run.py:2055` 附近）。

**所以缺口真实存在**：step1 frozen → 改 scope → step3 用新内容审 → 通过，
而 step1 的 auditor 报告绑的是旧 sha。

**修法（与它一致）**：`start` 时对每个上游 step 校验
`sha_file(artifact_path) == doc_step.sha`，不符即拒。**对所有步适用，不只 step1。**

### 13.7 checklist 四项结论可完全相同（P1，成立且已见实例）

**实测**（`step-01/checklist.md`，2026-11-30 当前文件）：

```
S01-1 ... 结论：kmessages 改为 pre_init 的 .unpaged_bss 暂存；scope-check PASS | 证据：python3 tools/scope-check.py … | 位置：全文
S01-2 ... 结论：kmessages 改为 pre_init 的 .unpaged_bss 暂存；scope-check PASS | 证据：同一条命令 | 位置：全文
S01-3 ... 结论：kmessages 改为 pre_init 的 .unpaged_bss 暂存；scope-check PASS | 证据：同一条命令 | 位置：全文
S01-4 ... 结论：kmessages 改为 pre_init 的 .unpaged_bss 暂存；scope-check PASS | 证据：同一条命令 | 位置：全文
```

四项**逐字相同**。`validate_checklist` 只查「结论/证据/位置非空」，所以通过。

**根因（它说对了一半）**：它说「checklist 四维与报告覆盖表三维不交」。
真相更简单：**四项的「证据」都填同一条命令，所以结论只能相同。**
`run_evidence_logged` 允许同一命令复用于多个 checklist 项。

**候选修法（未裁决）**：
- A：要求四项的「证据」命令互不相同（至少 4 个不同命令）；
- B：要求「位置」不是「全文」，而是具体节号/行号；
- C：checklist 项与报告覆盖单元建立显式映射（如 `S01-2 → ML-1`），报告必须逐项回应。

### 13.8 round 无上限、无「第 N 轮交作者」（P2，成立）

**实测**：`round_no = safe_int(cur.round) + 1`（`workflow-run.py:2143`），无上限判断；
grep `round.*上限` / `超过.*轮` 无任何规则。step1 当前 `round=10`。

与 §3 的 T3-2（R5 cascade 无上界）是同一问题在轮次维度的表现。

**候选修法（未裁决）**：`round > K`（如 5）时要求 `complete` 附 me 预审的
「本轮新增有效结论」说明，或强制 author-read 一次中间检查（不改状态，只加提示）。

### 13.9 与已有条目的关系

| 本节条目 | 关联 |
|---|---|
| 13.2 写事实无审查 | **= §11.1**，是 §11 待决策项的核心 |
| 13.4 P3 确认记录 | **= T1-1（节边界）+ §10.3 候选 B（本轮新增 vs 历史遗留）** |
| 13.6 漂移不复验 | **= ROUND3 P1-7 的延伸**（终态已有，start 时缺） |
| 13.8 round 无上限 | **= T3-2（cascade 无上界）** |
| 13.3 / 13.5 / 13.7 | 本节新增，不与其他条目重复 |

### 13.10 需要作者裁决

1. 13.3 的 `new_info_hit` 候选修法 A/B/C 选哪个？（或维持现状）
2. 13.5 的 `覆盖: ML-N` 是否要绑 C 锚点？
3. 13.6 的 `start` 上游 sha 校验是否实施？（对所有步生效）
4. 13.7 的 checklist 候选修法 A/B/C 选哪个？
5. 13.8 的轮次上限 K 取多少，超限后做什么？

### 13.11 逐条对照：它标的 P 级 vs TODO 已有条目 vs 我的核实

> 回查时间 2026-11-30。判定：**成立**（机制存在）/ **成立但定级过高**（机制存在，
> 但 P 级不成立）/ **已覆盖**（TODO 已有条目）。

| 它的编号 | 它的定级 | 它的断言 | 我的核实 | TODO 归属 |
|---|---|---|---|---|
| 1 | **P0** | step1 免作者签，却是五条事实 P0 的发源地 | **机制成立，定级需商榷**。免签是事实（`REPORT_STEPS` 不含 1/2），五条 P0 也确源于 step1/2。但「免签」本身是否缺陷取决于意图（E1/E2），不是单纯的 bug | **T3-6 已覆盖**（2026-11-30 补记 E1/E2 二分 + 与产能优化的冲突） |
| 2 | **P0** | scope 越界写事实，20+ 断言无事实审查 | **成立**（实测 7 处生产者断言全部 `failures=0`；`scope-check.py` 只查字段非空） | **§11.1 已覆盖**（7 处断言 + `scope-check` 现状） |
| 3 | P1 | checklist 四项结论可完全相同 | **成立且有实据**（`step-01/checklist.md` 四项逐字相同，证据都是同一条 `scope-check.py` 命令） | **§13.7 新增**（本轮） |
| 4 | P1 | `new_info_hit=yes` 可用一行 finding_id 满足 | **成立**（`proxy_ok` 只做 `ids & known`；`r19-r7/newinfo.md` 两行即过） | **§13.3 新增**（本轮） |
| 5 | P1 | P3 被当「确认记录」用，9 条 open 全是「不用改」 | **成立但描述需修正**：账本里只有标题（看起来像缺陷），"保持不改"只在报告正文里。所以不是"9 条都是确认记录"，而是"确认结论没进账本" | **§13.4 新增**（本轮，含修正）；与 **T1-1**（提取器节边界）耦合 |
| 6 | P1 | `scope-check --fact` 只核 `覆盖: ML-N` 行存在 | **成立**（`COVER_RE` 集合差，不核内容） | **§13.5 新增**（本轮） |
| 7 | P1 | 冻结后产物漂移，step1 自己的报告不复验 | **部分成立**：`stale_role_reports` 不含 1/2（成立）；但 `author_read_blockers` 已在终态拦漂移（ROUND3 P1-7）。缺口是"中间步骤不拦" | **§13.6 新增**（本轮，含 `start` 校验上游 sha 的修法） |
| 8 | P2 | checklist 四维与报告覆盖表三维不交 | **成立，但根因更简单**：四项「证据」填同一条命令，所以结论必然相同——不是"维度不交"，是"证据复用" | **§13.7 已合并**（同条） |
| 9 | P2 | `round` 无上限、无「第 N 轮交作者」 | **成立**（`round_no = safe_int(cur.round) + 1`，无上限判断；step1 当前 `round=10`） | **§13.8 新增**（本轮）；与 **T3-2**（cascade 无上界）同源 |
| 10 | P1 | 重冻必须改产物（死锁） | **成立** | **T3-1 已覆盖**（最高优先级） |

### 13.12 定级复核结论（记录人判断，非作者裁决）

| 它的定级 | 我认为应为 | 理由 |
|---|---|---|
| 1 P0（免签） | **待裁决，不是 P0** | 若 E1（有意为之）成立，则不是缺陷；若 E2（历史遗留）成立，则是设计遗漏。**取决于意图，不能单方面定 P0** |
| 2 P0（scope 写事实无审查） | **P0，成立** | 有明确的"事实断言无审查者"这一客观缺口，且直接产出过 5 条 P0 |
| 3/4/5/6/7 P1 | **P1，成立** | 都是"门存在但判据过弱"，会放行空转 |
| 8 P2 | **P2，成立但可并入 3** | 与 3 同根（证据复用），不必单列 |
| 9 P2 | **P2，成立** | 无上限不直接放行假工作，但会无限循环 |
| 10 P1 | **P1，成立** | 已列 T3-1 |

**净结论**：
- 它标 **2 条 P0** 中，只有 1 条（第 2 条 scope 写事实）是无争议的 P0；
  第 1 条（免签）是**意图未定的设计选择**，不宜单方面判 P0。
- 它标 **6 条 P1** 全部成立（3/4/5/6/7/10），但 8 可并入 3。
- 它标 **2 条 P2** 中，9 成立；8 可合并。

**与 TODO 的关系**：
- **已被 TODO 覆盖**：第 2 条（§11.1）、第 10 条（T3-1）、第 1 条（T3-6 补记）。
- **本轮新增覆盖**：第 3/4/5/6/7/8/9 条（§13.3–§13.8）。
- **它说"9 条 P3 全是确认记录"需要修正**（见 §13.4）：账本里看不到"保持不改"，
  只看到标题；确认结论只在报告正文，没有进账本。

---

## 14. 待裁决：step2(fact) 的六个实测缺口（2026-11-30）

> 状态：**待裁决项，未裁决**。来源：辅助对话对 step2 的专题审查。
> 逐条回查后：**5 条成立、1 条需修正**（S2-B 的"0 条 finding"归因不准，见 14.3）。
> 与 §13（step1）是姊妹节；重复项只做交叉引用。

### 14.1 step2 的流水（实测）

- 产物：`rewrite-notes/meta/fact/<stage>/<doc>.md`（D01 79 行、18 条可判定断言）
- 审查角色：`fact-auditor`（单角色）
- 完成态：`frozen`（**免作者签**，`2 ∉ REPORT_STEPS`）
- `complete` 特有门：`anchor-zero-check.py` + `scope-check.py --fact`
- 历史：9 start / 12 plan / 11 result / 8 complete / 2 次被 cascade 打回

### 14.2 S2-A 逐条事实表完全不被机械强制（**P0，成立**）

**brief 原文**（`prompt/briefs/fact-auditor.md:30`）：

> 表是报告的强制内容，缺表即无效。

**实测**：我构造了一份**没有逐条表**的 fact-auditor 报告

```
事实错误: 都核过了没问题
## 检查覆盖（3 行 ML）
## 发现（空）
```

```
report_finding_errors: []      ← 通过
extract_findings: []           ← 0 条
note_format_errors: []
```

`grep 逐条事实表 tools/` → **0 命中**。`check_reports` 对 `fact-auditor` 只查
`VERDICT: PASS` + `HARD-REJECTIONS: 0`（`workflow-run.py:1773-1778`）+ 覆盖表 ≥3 行带锚点
+ 正文 ≥300 字 + 探针非空。**逐条表不在任何判据里。**

后果：**step2 的全部审查强度取决于 subagent 是否自觉遵守 brief。**

### 14.3 S2-B 逐条表的判定不入账（**P0，成立；但归因需修正**）

**它的断言**：D01 r19 报告有 18 行判定，`extract_findings` 返回 0 条。

**我的核实**：成立。`extract_findings` 只认
`N. [P0] **标题**` / `### F1 §x.y` / `§… | …`，不认表格行。构造验证：

```
## 逐条事实表
| 3 | F1 | param_buf 由 loader 写 | pre_init.c:mb_set_param | 由 pre_init 写 | 错误 |
## 发现
无。
→ extract_findings:  []
→ report_finding_errors: []
```

**但归因需修正**：它说"fact-auditor 从 r19 到 r19-r5 五份报告，报出 0 条 P0/P1/P2"。
我 grep 了五份报告：

| 轮次 | 表行数 | `[P0]/[P1]/[P2]` 出现 |
|---|---|---|
| step-02-r19 | 18 | 0 |
| step-02-r19-r2 | 18 | **1（在正文叙述里）** |
| step-02-r19-r3 | 18 | **1** |
| step-02-r19-r4 | 18 | **1** |
| step-02-r19-r5 | 18 | **1** |

那 1 处不是 finding，是正文里的一句复述：

> 「这也是三条发现全部为 `[P3]` 记录而非 `[P0]/[P1]` 的原因。」

所以准确表述是：**fact-auditor 五份报告的 `## 发现` 全部只有 P3，从未报过 P0/P1/P2**。
它把"表格判定为错误"和"报告 `## 发现` 里报 P0"这两个动作割裂了——
**如果 subagent 只在表里写"错误"、不在 `## 发现` 里重写，就不会入账、不会阻断、不会 cascade。**
brief 要求"表里有错误却写 PASS 视为自相矛盾"，但**没有任何代码检查这件事**。

### 14.4 S2-C `scope-check --fact` 只核 `覆盖: ML-N` 行（**P1，成立**）

与 §13.5 是**同一条机制**（同一份 `COVER_RE`）。我在 §13.5 已记录，此处只补充
step2 侧的具体后果：

- `fact` 里贴 `覆盖: ML-1` 就过，不管 F1 内容是否真的覆盖 ML-1；
- 结合 14.2：**step2 的两道门（anchor-zero + scope-check --fact）都是形式门**，
  唯一可能发现"断言错了"的路径是 fact-auditor 自愿在 `## 发现` 里写 P0。

### 14.5 S2-D `anchor-zero-check` 只查锚点存在，不查锚点支持断言（**P1，成立**）

**实测**（`tools/anchor-zero-check.py:118-145`）：

```python
assertion_marker = re.compile(r"必须|不得|不允许|保证|唯一|总是|永远|不能|不会|禁止|\d+\s*(?:个|条|字节|…)")
if len(worthy) >= 3 and not anchors and assertion_marker.search(body):
    zero_anchor_substantive = True   # → WARN
unresolved = [a for a in total_anchors if not resolvable(a, root)]
if total_anchors and len(unresolved) == len(total_anchors):
    failures.append(...)             # 全不可解析 → FAIL
```

它只判：
- 有断言词但 0 锚点 → WARN；
- 全部锚点不可解析 → FAIL；
- 全篇 0 锚点但有候选 → FAIL。

**它不检查"这个锚点是否支持这句话"。**

D01 实例（已修正）：F2 曾写「ARM 缺失在 `pre_init` 已 halt」，锚点
`earm/pre_init.c:set_machine_id`——锚点存在、可解析、通过。但断言内容是错的
（实际是 `svc #00` 通知，不是 halt）。**这是主对话后来自己发现的 P0，不是工具发现的。**

`anchor-resolve.sh` 同理：只查可解析性。

### 14.6 S2-E checklist 四项与逐条表是不交维度（**P1，成立**）

**实测**（`step-02/checklist.md` 当前文件）：四项**逐字相同**：

```
S02-1 结论：P0-fact 修正：pre_init 暂存 kinfo / kmessages 内核 BSS；anchor-zero failures=0 | 证据：python3 tools/anchor-zero-check.py … | 位置：全文
S02-2 结论：（同上，逐字相同）| 证据：（同一条命令）
S02-3 结论：（同上）| 证据：（同一条命令）
S02-4 结论：（同上）| 证据：（同一条命令）
```

**根因与 §13.7 完全一样**：四项「证据」填同一条 `anchor-zero-check.py` 命令，
所以结论只能相同。`validate_checklist` 只查「结论/证据/位置非空」。

它与 step1 的唯一区别：step1 至少还有 `coverage_errors` 强制覆盖表；
step2 的逐条表连这个都没有（见 14.2）。

### 14.7 S2-F step2 同样免作者签（**P1，成立，已记录**）

`2 ∉ REPORT_STEPS`，`final_status = frozen`，D01 step2 当前 `status=frozen`。
且 D01 的 5 条 step2 finding **全部是 `review:main` 登记**：

```
Counter({'review:main': 5})
  P2 closed D01-S2-FACT-SCOPE
  P2 closed D01-S2-UEFI-BOUNDARY
  P0 closed D01-S2-I4-INVERSION
  P2 closed D01-S2-PARAM-BUF
  P0 closed D01-S2-PROVENANCE
```

**fact-auditor 从未报过任何 P0/P1/P2。** 这条与 §13/T3-6 的 E1/E2 争议同源，
不重复记录。

### 14.8 它说的「step2 比 step1 更危险」是否成立

**成立。** 对比表（我核实后）：

| 维度 | step1 | step2 |
|---|---|---|
| 覆盖表强制 | `coverage_errors` 强制 ≥3 行带锚点 | 同（`AUDIT_ROLE` 走同一分支） |
| 核心审查表强制 | 无核心表 | **有 brief 要求，但 0 代码强制** |
| 表格判定入账 | 无表格 | **18 行判定，0 条 finding** |
| 事实审查 | 无（scope 不审事实） | **有角色，但只在自觉写 P0 时才生效** |
| 机械门语义强度 | `scope-check` 查五字段 | `anchor-zero` 查锚点存在 |

**step2 的独特危险**：它有一个专门的事实审查角色（`fact-auditor`），brief 甚至写了
"缺表即无效"——**但这句话没有对应的代码**。这比"没有角色"更危险，因为它给人
"事实层已被审过"的错觉。

### 14.9 定级复核（记录人判断，非作者裁决）

| 它的编号 | 它的定级 | 我认为 | 理由 |
|---|---|---|---|
| S2-A 逐条表无强制 | P0 | **P0，成立** | brief 写明"缺表即无效"但 0 代码；这是"声称有门但门不存在"，属 P0 类 |
| S2-B 表判定不入账 | P0 | **P1，不是 P0** | 机制成立，但它是 S2-A 的**后果**：表都不强制，谈何入账。修 S2-A 时必须一起修，不必单列 P0 |
| S2-C 覆盖行集合差 | P1 | **P1，成立** | 与 §13.5 同一条机制 |
| S2-D 锚点不查语义 | P1 | **P1，成立** | 这是"机械门只能查形式"的固有限制；但可以在 brief/me 层补"锚点支持性"抽检 |
| S2-E checklist 四项相同 | P1 | **P1，成立** | 与 §13.7 同根（证据复用） |
| S2-F step2 免签 | P1 | **P1，成立** | 已在 T3-6 记录（E1/E2 争议） |

**净结论**：6 条中 **1 条 P0（S2-A）**、5 条 P1。
它把 S2-B 也标 P0 偏高——S2-B 是 S2-A 的下游后果，修 S2-A 时必然一并解决。

### 14.10 与已有条目的关系

| 本节 | 关联 |
|---|---|
| 14.2 S2-A | **新增**；是 §11（scope 去事实化）之外的独立缺口——即使 scope 不写事实，fact 的逐条表仍可缺失 |
| 14.3 S2-B | **= T1-1（提取器只认列表格式）+ 本节新增的"表格判定"** |
| 14.4 S2-C | **= §13.5**（同一 `COVER_RE`） |
| 14.5 S2-D | **新增**；与 §13.2（写事实无审查）互补：S2-D 是"有锚点但不支持断言" |
| 14.6 S2-E | **= §13.7**（同一根因：证据复用） |
| 14.7 S2-F | **= T3-6**（E1/E2） |

### 14.11 需要作者裁决

1. **S2-A 是否实施机械门**？候选：
   - A：`check_reports` 对 `fact-auditor` 要求 `## 逐条事实表` ≥N 行（N = fact 断言数，
     可从产物估算），且每行有 5 列；
   - B：不加强制，改为 `me-case` 案卷里显示"本报告有无逐条表"，由 me 判 BLOCK；
   - C：维持现状（brief 约束 + 自觉）。
2. **S2-B 是否让表格判定自动入账**？候选：
   - A：解析逐条表，`判定=错误` 的行自动登记 P0（带锚点）；
   - B：只统计"错误行数"并要求报告头写 `TABLE-ERRORS: <n>`，与 `## 发现` 的 P0 数交叉校验；
   - C：不自动入账，但 `VERDICT: PASS` + 表格有 `错误` 行 → 直接判自相矛盾（fail closed）。
3. **S2-D 锚点支持性**是否要做？机械上可做的最小版本：要求 `C 源实测` 列包含
   锚点文件里的**真实代码片段**（≥10 字符子串），否则该行视为"无法核对"。
4. S2-C / S2-E 见 §13 的对应裁决项。

---

## 15. 待裁决：step2 完备性 + step6 merged 死锁 + cascade 粒度（2026-11-30）

> 状态：**待裁决项，未裁决**。来源：辅助对话对 step2 的第三轮专题。
> 逐条回查：**3 条成立（其中 1 条我实测复现为真实死锁）、1 条表述需修正**。

### 15.1 完备性零检查（**P0，成立，我独立复现**）

**它的断言**：薄 fact 只写每条主线一个对象、末尾贴 `覆盖: ML-N`，`scope-check --fact` 全绿。

**我的独立复现**（`/tmp/thin/`）：scope 声明 ML-1 = 三个对象（`kinfo_t`/`kmessages`/`image[]`），
fact F1 只写 `kinfo_t` 一条断言，末尾贴 `覆盖: ML-1`：

```
$ python3 tools/scope-check.py /tmp/thin/scope.md --root . --fact /tmp/thin/fact.md
scope-check: reranks=1 failures=0
rc=0
```

**删掉 `覆盖: ML-1` 立刻 FAIL**（`fact 未覆盖主线条目`）。

结论：**`覆盖: ML-N` 只是一个标签，不证明"该主线的对象/断言都被覆盖"。**
D01 的 F1 有 9 条断言覆盖 ML-1；薄 fact 一条也算覆盖。**没有任何判据要求
"ML-1 声明的三个对象都出现在 F1 里"。**

这是 §14 S2-C 的加强版：S2-C 说的是"不核内容"，15.1 说的是**"连对象集合都不核"**。
两者可以合并成一条修法：

> `scope-check --fact` 从「覆盖行集合差」改为「该 ML 声明的**全部反引号对象名**必须
> 出现在对应 `覆盖: ML-N` 段落内」。

薄 fact 会立刻 FAIL。

### 15.2 step6 `merged` 被 cascade 打成 `stale` → 文档永久不可完成（**P0，成立，我实测复现**）

**机制**（`workflow-run.py:3620` `reopen_upstream_for_p0`）：
它把上游 `doc_step` 置 `stale`，**跳过的状态列表是**
`("stale","in-progress","pending","blocked","stopped")` —— **不含 `merged`**。

而 `merged` 是 step5 `complete` 时写的占位行（`workflow-run.py:2734`）：
`{"step": "6", "unit": "code", "status": "merged", ...}`。

**我的实测复现**（`/tmp/s6c` 账本副本）：

```
setup:            step5=frozen, step6=merged, step7=frozen
after step8 P0:   step5=frozen, step6=stale,  step7=stale
author_read 是否因 step6 stale 阻断: True
```

**为什么是死锁**：
1. step8 的 P0 → `upstream_steps(8) = {6, 7}` → 两者都置 stale（step6 从 `merged` 变 `stale`）；
2. step6 无法恢复：`cmd_start --step 6` 直接 `return 2`（"step6 已合并入 step5"），
   `cmd_complete --step 6` 同样拒绝；
3. `author_read_blockers` 要求 step6 ∈ `DONE_STATUSES = ("frozen","completed-waived")`，
   `merged` 不在其中、`stale` 更不在 → **终态门永久阻断**。

**受影响的边**（`step_dep` 含 `6` 为上游）：
`6→7`、`6→8`、`6→9`、`6→10`、`6→11`、`6→12` —— **step7–12 任一 P0 都会触发**。

**关键对比**（我实测确认）：
- `reopen_upstream_for_p0(step=13)` → 上游 `{8,10,12}`，**不含 6** → step6 保持 `merged` ✅
- `reopen_upstream_for_p0(step=8)` → 上游 `{6,7}` → **step6 变 stale** ❌

所以**不是所有 P0 都会触发，只有 step7–12 的 P0 会**。它的表述"Ch3 之后任何一步出现 P0，
文档无法继续"略宽——step13/14 的 P0 不触发。

**但严重性判断成立**：这是 P0 级缺陷。任何走到 Ch3–Ch6 的文档，只要那六步中任一步
报出一个 P0，就卡死。

**2026-11-30 追加实测（修正"永久不可恢复"的措辞）**：我说"唯一出路是手工改账本"过重了。
在账本副本上实测出一条**合法但昂贵**的恢复路径：

```
cmd_start(step=5, --reopen --reason ...) → 0        （step5 可重开，prev=4 已 frozen）
cmd_complete(step=5, ...) → 会重写 step6 = merged   （:2730 无条件写，不看旧状态）
```

即：**重跑整个 step5（code-freeze + 窗口内真实提交 + 设计审查 + 三对抗全绿）就能把
`step6` 写回 `merged`。** 所以不是"永久"，而是"恢复代价 = 重跑代码步"。

这仍然不改判定：
- 一个 P0 出现在第 8 步（文档章节），却要求重跑第 5 步（代码冻结）——**反馈环路严重错配**；
- 若重跑 step5 后代码有变，`doc_code_ref` 命中的 step 全部要作废（AGENTS.md 代码冻结规则），
  可能连带作废 Ch3–Ch6 已收敛的正文；
- 所以实际行为是：**作者被迫在"手工改账本"和"重跑代码步并可能作废四章正文"之间选**。

修法倾向不变（候选 A 最简单），但要把"恢复路径存在但代价错配"写清，不要夸大成"永久卡死"。

**候选修法（未裁决）**：
- A：`reopen_upstream_for_p0` 的跳过列表加 `merged`（最简单，但语义上"step6 从未被真正重开"）；
- B：`merged` 改视为 `DONE_STATUSES` 的等价物（影响面大，需审所有消费点）；
- C：cascade 时把 `6→X` 归一化为 `5→X`（与 `start` 里已有的 `5 if u == 6 else u` 同口径），
  step6 行完全不参与 cascade。
- **记录人倾向 C**（非作者裁决）：它与 `start` 的既有归一化一致，不改变 `merged` 的语义，
  也不扩大 `DONE_STATUSES`。

### 15.3 cascade 打错对象（**P1，成立，但与 §3 T3-2 同源**）

**它的断言**：step2 的 P0 打掉 step1，但 step1 的范围没被那条 P0 否定。

**实测确认**：`D01-S2-I4-INVERSION`（fact 层）触发 `upstream-reopen` 打 step1；
`D01-S2-PROVENANCE` 同理。而这两条 P0 否定的是 fact 的断言，不是 scope 的边界。

这与 §3 T3-2（cascade 是"创建时触发"、粒度太粗、无上界）是**同一个问题的第三个表现**：
1. T3-2 说"P0 closed 后上游仍要重冻"；
2. §15.3 说"P0 打错了对象"；
3. §15.2 说"P0 打到不该打的 merged 行"。

**它提的修法（按 location 前缀判断该打谁）**：
- `fact.md:*` → 打 step2
- `scope.md:*` → 打 step1
- `outline.md:*` → 打 step3

**记录人评估**：方向对，但**不能只看 location 前缀**——一条 P0 可能同时否定 scope 与 fact
（D01 的 `I4-INVERSION` 就是两处各一条）。建议按「finding 的 location 指向哪个产物文件」
决定打谁，而不是按"finding 出现在哪一步"。这一条需要与 T3-2 一起裁决。

### 15.4 完备性 vs 正确性：哪个是 step2 的最大风险

**它的判断**：正确性（`anchor-zero` 只查存在）+ 完备性（薄 fact 全绿）都是独立缺口。

**记录人补充**：两者性质不同——
- **正确性**：机械门原则上做不到（需要理解语义），只能靠 subagent + me + 作者；
- **完备性**：**机械门可以做到**（对象名集合是可枚举的），只是现在没做。

所以完备性是"本可以修但没修"，正确性是"机械门有边界"。**优先级应给完备性。**

### 15.5 与已有条目的关系

| 本节 | 关联 |
|---|---|
| 15.1 完备性 | **= §14 S2-C 的加强版**（从"不核内容"到"连对象集合都不核"） |
| 15.2 step6 死锁 | **新增，P0**；与 §3 T3-2 同源但独立（T3-2 是"重冻"，15.2 是"无法 start"） |
| 15.3 cascade 打错对象 | **= §3 T3-2 的第三表现** |
| 15.4 完备性 vs 正确性 | 新增判断，无对应条目 |

### 15.6 需要作者裁决

1. **15.2 的修法选 A / B / C？**（记录人倾向 C：cascade 时 `6→5` 归一化）
2. **15.1 是否实施对象名覆盖率检查？** 若实施，`scope-check --fact` 会新增一条
   "ML-N 声明的反引号对象名必须全部出现在对应段落"。
3. **15.3 的 cascade 精确化**是否与 T3-2 一起做？还是先做 T3-2 的"解除条件"、
   暂不动"打谁"？

---

## 16. 待裁决：step2+step3 是否合并 + 跨步 finding 缺口（2026-11-30）

> 状态：**待裁决项，未裁决**。作者问「step2 和 step3 合并的优缺点」。
> 记录人判断：**不建议合并**；但这轮分析暴露了两个更值得做的小改动（16.4/16.5）。
> 全部数字与代码位置均本次回查。

### 16.1 依赖是单向且不对称的（最关键的一条）

- **step3 强依赖 fact**：r18 三份大纲报告里「fact」出现 5–6 次，且有实质引用：
  - `输入与对账：fact F1–F4（57a116ee6eff…）、scope ML-1–ML-3（a997daf459f2…）`
  - `fact F4 边界成立：§1.3 明说 UEFI/U-Boot 不是 minix3 C fact`
  - `§2.2「未列字段的消费/展开归 03 篇，来源按 fact F1 的 C 锚点逐项标注」`
- **step2 完全不依赖 step3**：fact 是「C 源说什么」，大纲是「这一章讲什么」。fact 不需要章节结构。

合并的后果：**事实审查会被章节结构绑架**。fact-auditor 的 18 行断言表与三角色的章节判断
混在同一轮，任何一方要求改动都会让整步重跑。

### 16.2 体量差 9 倍，合并等于一个巨型步替代两个步

```
step2: 9 start / 12 plan / 11 result /  8 complete，  5 份报告  76 KB
step3: 7 start / 30 plan / 58 result /  2 complete， 60 份报告 705 KB
```

step3 是**全流程派发次数最多的一步**（30 次 plan、58 次 result），因为它有 3 个角色且反复迭代。
把 step2 塞进去，等于让 fact-auditor 跟着大纲的 30 轮一起重跑——而 fact 的 18 条断言表
在第 2 轮之后基本不变。

### 16.3 finding 的 location 类型完全不同，合并后归因会失准

```
step2: n=5   {'fact 文件': 5}
step3: n=127 {'§节号': 121, 'C 锚点': 4, 'outline 文件': 2}
```

step2 的 finding 全部指向 fact 文件；step3 的 121/127 指向 §节号。
合并后，`review:main` 登记的 P0 若写 `fact.md:F2` 与 `§2.1` 混在一张表里，
cascade 就分不清该打谁——而 §15.2 已经证明 cascade 打错对象会造成死锁。

### 16.4 结论：不建议合并（记录人判断）

| 维度 | step1+2 合并（§11） | step2+3 合并（本节） |
|---|---|---|
| 是否存在重复写作 | **有**（scope 写了 fact 的内容） | **无**（fact 与 outline 说不同的事） |
| 合并的真实收益 | 消除「同一断言写两遍、只审一遍」；cascade 边 5→3 | 少一次派发，无其它收益 |
| 合并的主要代价 | 失效粒度变粗；边界审查被挤压 | **事实审查被章节结构绑架**；30 轮连带重跑 |
| 记录人建议 | B（scope 去事实化）优先 | **不合并** |

**关键区别**：step1+2 合并至少能解决一个真实的结构问题（重复写作）；
step2+3 没有这个问题——它们是两件不同的事，合并没有对应的收益。

### 16.5 暴露的真问题之一：跨输入不一致的注记不入账（P1，新发现）

**r18 reader-b 报告第 120 行**（真实存在）：

```
- 跨输入口径（延续 r15–r17）：fact F1 写 `cbi->kmess` 指向内核 `.usermapped` 的
  `kmessages`，而 scope ML-1 与 §1.1 写 `.unpaged_bss` 暂存、`kmain` 再复制到
  `.usermapped`；大纲按 scope 且全篇内部一致，建议 fact 侧核对措辞
  （若以 fact 为准，§1.1 的 staging/final 模型需定向回改）。
```

这是 **step3 的角色发现了 step2 的事实错误**。但它在 `## 非阻断注记` 里、没有 P 级，
所以：

```
step3 里 kmess 相关 finding: 0      ← 没有入账
```

**而这条注记是对的**——本轮我已把 fact F1 改成 `.unpaged_bss` 暂存（对照 C 源确认）。
也就是说：**一个真实的事实错误是靠主对话手动发现并修的，不是靠机制。**

**当前门的表现**（我实测 `note_format_errors` 对 r18 全文）：

```
6 条错误：非阻断注记只允许 [P3]（实得 [无级别]）
```

也就是说：**新门会拒收这类注记**（fail-closed，方向正确），但有两个残余：
1. **r18 是在新门之前登记的**，所以它的注记永远不入账，也无法追溯；
2. **门只查格式，不查内容**——角色把"fact 错误"写成"非阻断注记"，门只报"缺 P 级"，
   不会提示"这条其实是 P0/P1，应该进 `## 发现`"。

**候选修法（未裁决）**：
- A：注记行若含 `fact`/`scope`/`minix3/` 等跨输入关键词，强制要求 P 级（不能写无级别）；
- B：注记缺 P 级时，不拒收整份报告，而是**降级登记为 P3 并标注 `[NOTE-UNGRADED]`**，
  让它可见但不阻断；
- C：维持现状（拒收），但补一条 brief 说明"跨输入不一致属于发现，不是注记"。

### 16.6 暴露的真问题之二：跨步 finding 无法表达（P1，新发现）

**现象**：step3 的角色发现 `fact.md:F2` 的错，但 `register_report_findings` 固定用
当前 step 登记：

```python
def register_report_findings(db, doc_id, step, role, text, report_sha):
    ...
    ledger_append(db, "finding", {
        "finding_id": fid, "doc_id": doc_id, "step": str(step), ...
    })
```

`step` 是调用方传入的当前步，**没有任何从 location 推断目标 step 的逻辑**。
`grep cross_step / target_step` → 0 命中。

**后果**：
- step3 发现 fact 错误 → 只能挂在 step3 → `reopen_upstream_for_p0` 打的是 step3 的上游
  （`{1,2}`，碰巧包含 step2，所以这次是"误打误撞对了"）；
- 若 step8 发现 fact 错误 → 挂在 step8 → 打 step8 的上游 `{6,7}`，**完全打不到 step2**；
- 而 step5 之后事实层就"封存"了（见 §16.7），这类错误永远不会回到 fact。

**候选修法（未裁决）**：
- A：`register_report_findings` 从 location 推断目标 step
  （`fact.md:*` → 2、`scope.md:*` → 1、`outline*.md:*` → 3/7/9/11），
  登记到目标 step 而不是当前 step；
- B：保留当前 step，但 finding 增加一个 `affects_step` 字段（不新增表）；
- C：不改登记，只改 cascade——`reopen_upstream_for_p0` 按 location 决定打谁（§15.3 已提）。

**记录人倾向 A**（非作者裁决）：它让"下游发现上游错误"成为一等公民，
且 `finding.step` 的语义变成"这个错误属于哪一步"，比"在哪一步被发现"更符合账本用途。

### 16.7 附带确认：step5 之后事实层封存

按 `step_dep` 推算，哪些步的 P0 会打 step2：

| P0 出现在 | upstream | 打 step2？ |
|---|---|---|
| step3 | {1,2} | ✅ |
| step4 | {2,3} | ✅ |
| step5 | {2,4} | ✅ |
| step7–12 | {6} 或 {6,X} | ❌（6→5 归一化后是 step5） |
| step13 | {8,10,12} | ❌ |
| step14 | {13} | ❌ |

**所以 step5 之后，fact 的错误再也不会回打到 step2。**
Ch3（Rust 设计）的依据是 fact 描述的 C 语义；若 Ch3 发现 fact 写错，按当前依赖图
只会打 step5（代码），fact 本身不动。

这与 §16.6 的跨步 finding 缺口叠加：**下游能发现 fact 错，但机制上无法让 fact 重审。**

### 16.8 与已有条目的关系

| 本节 | 关联 |
|---|---|
| 16.1–16.4 合并分析 | **新增**；与 §11（step1+2 合并）对照 |
| 16.5 注记不入账 | **= §14 S2-B（表格判定不入账）的注记版**；同属 T1-1 |
| 16.6 跨步 finding | **新增**；与 §15.3（cascade 打错对象）互补 |
| 16.7 事实层封存 | **新增**；解释了为什么 §15.3 的"按 location 打"必须配合本节 |

### 16.9 需要作者裁决

1. **step2+3 是否合并？** 记录人建议不合并（理由见 16.4）。
2. **16.5 的注记修法选 A / B / C？**
3. **16.6 的跨步 finding 选 A / B / C？**（记录人倾向 A：按 location 推断目标 step）
4. **16.7 的事实层封存**是否需要改依赖图（例如加 `2→7/8/9/10/11/12` 的间接边）？
   记录人建议**不改**——那会让 fact 被后面每一步打回，cascade 面爆炸；
   应通过 16.6 的跨步 finding 解决，而不是加边。

---

## 17. 待裁决：P0 cascade 方向相反（2026-11-30，最重要的一条）

> 状态：**待裁决项，未裁决**。来源：辅助对话第四轮推演 + 我的独立复现。
> **结论：这是方向性语义错误，不是"粒度粗"。** 优先级应高于 §15.2（step6 死锁），
> 因为它是后者的成因之一。

### 17.1 实测：P0 打上游，不打自己、不打下游

我在 `/tmp/dir1` 账本副本上把 step1–5 全置 `frozen`，然后模拟 step3 出现 P0：

```
before:       {1: frozen, 2: frozen, 3: frozen, 4: frozen, 5: frozen}
after P0@3:   {1: stale,  2: stale,  3: frozen, 4: frozen, 5: frozen}
```

**P0 所在的 step3 保持 `frozen`，下游 step4/5 也保持 `frozen`；被打掉的是无辜的 step1/step2。**

对照同一工具里 `start --reopen` 的行为（我实测 `affected(3)`）：

```
affected(3).affected_steps = [4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14]
after reopen@3（下游传播）: {1: frozen, 2: frozen, 3: frozen, 4: stale, 5: stale}
```

**同一个工具里，两处对"回滚方向"的理解相反：**
- `start --reopen`：本步重开 → **下游**全 stale（`workflow-ledger.py:437-449` 的 `RECURSIVE ... downstream_step`）
- `reopen_upstream_for_p0`：P0 出现 → **上游**全 stale（`workflow-run.py:3620` 的 `downstream_step == step` 过滤）

### 17.2 三种逻辑错误（均已实测）

#### 错误 1：P0 所在的步不重跑

P0 说「step2 的 fact 断言错了」，step2 却保持 `frozen`。它把正确的 step1 打掉，
不动真正有问题的自己。D01 的 `D01-S2-I4-INVERSION`（`fact.md:F2`）就是这条形态——
登记时被打掉的是 step1，fact 自己 `frozen` 走到终点。

#### 错误 2：上游 stale 不传播到下游（但 `start` 会阻断，实测两种表现）

**状态层面**：step1 变 `stale` 后，step3 仍 `frozen`。step3 的大纲基于 step1 的 scope +
step2 的 fact，现在上游两个都坏了，step3 却还是完成态。

**但 `start` 会阻断**（我实测两次）：

```
场景 A：P0@2 → {1:stale, 2:frozen, 3:frozen}
  start --step 3 --reopen → ⛔ 上游未冻结：step 1 → rc=2

场景 B：P0@3 → {1:stale, 2:stale, 3:frozen, 4:frozen}
  start --step 4 --reopen → ⛔ 上游未冻结：step 2 → rc=2
```

所以「错误 2」的准确表述是：**下游的 `doc_step.status` 仍是 `frozen`（账本显示它是完成态），
但 `start` 会被 stale 上游挡住**。这造成两个后果：

1. **账本撒谎**：`status` 说 step3 是 `frozen`，实际它已不可用；
2. **`author_read_blockers` 只看 status**：它检查的是 `status in DONE_STATUSES`，
   所以一个「status=frozen 但上游 stale」的步会被当成完成 → 如果不是因为
   step1/2 自己是 `stale` 而直接失败，终态门会把整条链放行。

这是比「下游没被传播」更隐蔽的形态：**状态与实际可用性脱钩。**

#### 错误 3：修复链条被「上一步必须 frozen」锁死（实测）

正常修复顺序应是 step1 → step2 → step3。但 `cmd_start` 的 `prev_step` 检查（`workflow-run.py:2055`）
要求前一步 `status in DONE_STATUSES`：

```
start --step 3 --reopen  →  前置 step2 = stale  →  拒绝
start --step 2 --reopen  →  前置 step1 = stale  →  拒绝  ← 我实测 rc=2
start --step 1 --reopen  →  无前置  →  可以
```

**必须先改 scope（哪怕 scope 没错），才能解锁 step2，再解锁 step3。**
而上游 stale 期间，下游的错产物一直保持 `frozen`——既不能修，也不被标记为坏。

### 17.3 P0 的语义 vs 实现

P0 的定义（`AGENTS.md` / 计划 §4.1）：**本步产物的事实/契约错误**。
所以合理动作是：

1. **本步 → `stale`**（自己的产物错了，必须重做）
2. **本步全部下游 → `stale`**（建立在错产物上）
3. **本步上游 → 不动**（除非 P0 明确指向上游文件）

实际实现只做了「上游 → stale」。**方向正好相反。**

### 17.4 为什么会这样（代码考古）

- `reopen_upstream_for_p0` 的注释写的是「P0 说明上游不可信，让上游重验」——
  这个假设在"步内角色发现上游错误"时成立，但它不该是默认语义；
- 而 `start --reopen` 用的是 `affected()` 的下游递归，语义是正确的；
- 两者从未统一。

### 17.5 候选修法（未裁决）

**核心原则：按 P0 的 `location` 定位归属步，然后「归属步 + 其全部下游」置 stale。**

| location 形态 | 归属步 |
|---|---|
| `rewrite-notes/meta/scope/...md:*` | step1 |
| `rewrite-notes/meta/fact/...md:*` | step2 |
| `rewrite-notes/meta/outline/...-ch12.md:*` | step3 |
| `rewrite-notes/meta/outline/...-ch34.md:*` | step7 |
| `rewrite-notes/meta/outline/...-ch5.md` / `-ch6.md` | step9 / step11 |
| `rewrite-notes/<doc>.md:§N.M` | 按章号映射到 4/8/10/12 |
| `os/*.rs:*` | step5 |
| 空/`§x` 无章号 | 当前步（fallback） |

然后用 `affected(归属步)` 递归下游置 stale。

**三个正交问题（辅助对话提出的 Q1–Q3，我逐条评估）：**

| 问题 | 它的建议 | 我的评估 |
|---|---|---|
| Q1 回滚方向 | P0 归属步 + 下游 | **成立，必须改** |
| Q2 传播范围 | 保留全部下游（宁多勿少） | **成立**，与「宁可死循环」一致；但必须配合 revalidate，否则又回到「改一个字」 |
| Q3 触发条件 | P0 创建时打 + P0 全 closed 后「免重跑恢复」 | **方向对，但「恢复」需要严格前置**（见 §17.6） |

### 17.6 「免重跑恢复」的前置（与 §3 T3-1/T3-2 合并）

不能简单地说「P0 关了就让上游回 frozen」——那会让下游在未重审的情况下继续用旧产物。
前置至少四条：

1. 该步产物 sha 未变（证明没被改坏）；
2. 该步没有自己的 open finding；
3. 该步全部角色 + me 在**当前 sha** 上有 verified 派发（证明重读过）；
4. 该步的下游未被标记为「因本步而 stale」且未重跑（否则下游仍引用旧结论）。

第 4 条最容易漏：step3 因 step2 的 P0 被 stale，step2 修好后，step3 必须重跑——
不能因为 step2 恢复了就让 step3 也自动恢复。

### 17.7 与已有条目的关系

| 本节 | 关联 |
|---|---|
| 17.1 方向相反 | **新增，且是 §3 T3-2、§15.2、§15.3 的共同根因** |
| 17.2 错误 3（锁死） | **= §3 T3-1（重冻必须改产物）的成因之一** |
| 17.5 按 location 定位 | **= §15.3 的修法**，但本节给出了完整 location→step 映射表 |
| 17.6 免重跑恢复 | **= §3 T3-2 的「解除条件」**，本节补了第 4 条前置 |

**结论：§3 的 T3-1/T3-2、§15.2、§15.3 都应该以本节为总纲重新排序**——
先改方向（17.5），再谈解除条件（17.6），最后才是 step6 的 `merged` 特例（§15.2）。

### 17.8 需要作者裁决

1. **是否按 location 定位 P0 归属步**（17.5 的映射表）？这是本节的核心。
2. **下游传播是否保留「全部下游」**？我建议保留。
3. **「免重跑恢复」的四条前置**是否够？特别是第 4 条（下游必须自己重跑）。
4. **与 step1/2 合并（§11）的先后**：合并会消掉 `1→2` 边，但**不能替代**修正方向。
   记录人建议**先修方向，再考虑合并**——否则合并后方向错误仍在，只是少了一条边。

---

## 18. 待裁决：step3 的收敛机制（2026-11-30）

> 状态：**待裁决项，未裁决**。作者判断：「step3 最大的问题就是，没有一轮把该轮的发现全修完，
> 再进入该 step 的下一次循环。且需要 me-agent 合并它们的 findings」。
> 逐条回查：**作者判断成立**；它补充的 7 条缺陷里 **4 条成立、1 条部分成立、2 条是它的解释而非事实**。

### 18.1 作者判断的两点，均已核实

#### 判断 1：没有一轮把该轮发现全修完（成立）

我按轮次重算了发现数与 anchor 数：

| 轮 | findings | anchors | top anchors |
|---|---|---|---|
| r2 | 19 | 6 | §1.0:5, §1.3:4, §1.2:3 |
| r4 | 14 | 7 | §2.2:4, §1.0:3 |
| r7 | 9 | **3** | §1.2:3, §2.2:3, §1.3:3 |
| r10 | 20 | 7 | §1.3:6, §2.2:4, §2.0:3 |
| r12 | **25** | 8 | §2.2:5, §2.1:5, §1.2:4 |
| r13 | 16 | 7 | §1.3:4, §2.2:4 |
| r14 | **0** | 0 | — |
| r15 | 4 | 1 | §1.1:4 |
| r17/r18 | 0 | 0 | — |
| r19 | 9 | 6 | 复验轮 |

**anchor 集合从 r2 到 r13 高度重叠**（§2.2 / §1.3 / §1.2 / §2.1 始终在场）。同一批位置
被反复报，说明不是"改完后再发现新问题"，而是"每轮只改一部分、下一轮再报剩下的"。

#### 判断 2：需要 me 合并 findings（成立）

D01 的 110 条 P1 挂在 11 个 anchor 上，其中 `§2.2` 一条 anchor 上挂了 **19 条**
（instructional 7 / reader-b 7 / editor 5）。同一次修改要求三个角色各确认 5–7 行。

`grep merged_into / duplicate_of / reported_by tools/`：**finding 表没有任何归并字段**
（只有 `todo-ledger.py` 有 `merged_into`，与 finding 无关）。

### 18.2 一条它说对但归因需要修正的：r6–r9 的"9 条"是确认记录，不是发现

**它的断言**：「r6–r9 稳定在 9 条（每角色 3 条），看似收敛；然后 r10 反弹到 20」。
它把这解释为「3 行门槛诱导写满即停」。

**我的回查**：r6–r9 的 9 条**几乎全部是 CONFIRMED 确认记录**：

```
r6: total=9 确认性质=9
r7: total=9 确认性质=9
r8: total=9 确认性质=9
r9: total=9 确认性质=8
```

样本（r6 报告原文）：

```
editor-outline | §1.3 | §1.3 的 UEFI 命名已按 F4 归位，五行表不再依赖未写的 §3.1.1/§3.6（CONFIRMED）
instructional-outline | §2.0 | CONFIRMED 代码级失败形态可核对
reader-b | §1.3 | CONFIRMED：§1.3 五条路径命名已引设计/正文出处，C 侧边界与 fact F4 一致
```

而 `extract_findings` 把它们当 finding 提取（我实测：`N. **标题** (§x.y)：CONFIRMED：…`
→ 提取成功，`level=''`）。**所以这 4 轮（r6–r9）的真实发现是 0，但账本登记了 36 条"确认"**
（9×4），它们以 `open` 状态进入下一轮，又需要被复验。

**归因修正**：不是"3 行门槛诱导写满即停"，而是 **CONFIRMED 行被当 finding 入账**，
形成「确认 → 变成债务 → 再确认」的循环。它把机制说反了：门槛限制的是下限，
而真正的问题是上限被"确认记录"占满。

### 18.3 r10 反弹的真实原因（它的解释需要修正）

**它说**：「r10 的 20 条反弹是新引入的审查维度（报告格式从 `1. **标题**` 变成 `### F1 §x.y`，
提取数量从 3 变 7），不是'改坏了'」。

**我的回查**：r10 的报告确实是新格式，但这不是"提取器识别率变化"——
**提取器对两种格式都能识别**（`FINDING_NUM_RE` + `FINDING_ID_RE` 都在）。
真正的原因是 r10 的 brief 变了（从"确认已修"变成"重新逐条审"），报告内容本身变长了。

所以「r10 反弹是格式问题」这个归因不成立。更可能的解释是：
r6–r9 的"确认轮"没有真正审查，r10 恢复了真正的审查，于是把之前 4 轮积累的问题一次暴露。

### 18.4 它提的 5 条建议，逐条评估

| # | 建议 | 我的评估 |
|---|---|---|
| 1 | `## 确认` 独立节，`[CONFIRMED]` 不入账 | **成立且最高优先**。我实测 `extract_findings` 会吃掉 CONFIRMED 行；`_report_body_chars` 已排除但 `extract_findings` 没有。这一条能砍掉 r6–r9 四轮空转 |
| 2 | 批量收敛协议进 `process.md` | **成立**。我 grep 了 `SKILL.md` / `process.md` / `outline-review.md` / `AGENTS.md`：**"批量"零命中**。计划书 §4.6 不是现行规则 |
| 3 | 同 anchor 归并为 cluster | **成立，但实现要注意**：不能只按 `step+location` 聚合（同一 anchor 上可能有不同根因）。建议 `step + location + 归一化标题`，并保留 `reported_by` 角色集合 |
| 4 | reader-b 的 P1 定位二选一 | **成立**。brief 写"附加报告、不计入 6/6"，但 43 条 P1 与主角色一样阻断，两头不靠 |
| 5 | 零新增即停 | **成立**，且与 §3 T3-1（revalidate）是同一件事 |

### 18.5 它提的 7 条"缺陷"定级复核

| 编号 | 它的定级 | 我的评估 |
|---|---|---|
| S3-A 110 条挂 11 anchor，复验 330 次 | P0 | **P0，成立**。这是我实测确认的数字（`§2.2` 19 条） |
| S3-B 3 行门槛诱导写满即停 | P1 | **P1，但归因错**（见 18.2：真正原因是 CONFIRMED 入账，不是门槛） |
| S3-C r10–r13 回溯无单一原因 | P1 | **成立**；"修一处、审一处"的循环没有机制约束批量修 |
| S3-D 三角色 PASS 判据不一致（SOUND vs PASS 关系未定义） | P1 | **成立**。我核了 `check_reports:1519-1535`：`STRUCTURE-VERDICT: SOUND` + `VERDICT: FAIL` 能同时通过格式检查 |
| S3-E reader-b 是"附加"但 finding 进账本 | P1 | **成立**（同 18.4 第 4 条） |
| S3-F units 只抓编号不抓内容 | P2 | **成立**；`plan_units(3)` 只抓 `### N.M`，不检查 9 节是否覆盖 3 条 ML |
| S3-G ratify 摘要串要求作者配合工具格式 | P2 | **成立**；已在 §12 记录（opencode 卡点） |

### 18.6 它提的一个新机制：复验粒度从"产物 sha"改成"节 sha"

**它的提议**：每轮修改都换整份产物 sha，导致之前的复验全部失效（O(轮次 × finding 数)）。
解法是把复验绑到 finding 所在**节**的 sha，而不是整份大纲 sha。

**我的评估：方向对，但需要确认可行性。** 关键问题：
- 现有 `chapter_slice_shas()` 已能按章切片算 sha（step4/8/10/12 在用）；
- 但"节"（`### 1.1`）级别的切片工具**不存在**；
- 引入节级 sha 会让 `closure_recheck_errors` / `step_recheck_errors` /
  `check_reports` 三处都要改，且必须定义"节内容不变"的判据（缩进？空行？）。

**记录人判断**：这条比"归并"更根本（归并只减少条数，节级 sha 才解决"改一处全量重验"），
但实现成本也更高。**建议先做归并（立即可得），把节级 sha 列为中期目标。**

### 18.7 与已有条目的关系

| 本节 | 关联 |
|---|---|
| 18.2 CONFIRMED 入账 | **= §14 S2-B（表格判定不入账）的反面**：一个是该入的不入，一个是不该入的入了；同属 T1-1 节边界 |
| 18.3 r10 反弹归因 | 新增修正；与 §10（P3 无穷无尽）的"轮次失真"同源 |
| 18.4 建议 3（cluster） | **= §1 T1-3**；本节补了"不能只按 anchor 聚合"的约束 |
| 18.4 建议 4（reader-b） | **新增**；与 §13/§14 的角色定级问题同源 |
| 18.4 建议 5（零新增即停） | **= §3 T3-1（revalidate）** |
| 18.6 节级 sha | **新增**；是 T3-1 的更根本解法 |

### 18.8 需要作者裁决

1. **`## 确认` 不入账**是否立即实施？（一行代码改动，砍掉 4 轮空转）
2. **批量收敛协议**是否写进 `prompt/review-rules/process.md`？（现在是计划书独有）
3. **cluster 归并键**用 `step+location` 还是 `step+location+归一化标题`？（我建议后者）
4. **reader-b 的 P1** 降为 P2，还是升为正式 gate 成员？
5. **节级 sha** 是否做？若做，是否先只用于 `step_recheck_errors`，不动 `check_reports`？
6. **零新增即停**是否与 T3-1 一起做（同一个 `revalidate` 机制）？

---

## 19. cascade 的实例化：step3 视角（与 §17 同一根因，2026-11-30）

> 状态：**§17 的实测实例化，不重复列裁决项**。作者判断：「依旧是 cascade」。
> 本节只做两件事：把 step3 的上下游关系与四个不合理点钉成可复核数据；
> 所有修法**全部指向 §17.5/§17.6**，本节不再新增方案。

### 19.1 step3 的静态依赖（实测 `step_dep.csv`，`doc_id='*'`）

```
up[3]   = {1, 2}          down[3] = {4}
up[4]   = {2, 3}          up[5]   = {2, 4}
up[7]   = {6}             up[8]   = {6, 7}
downstream closure(3) = [4,5,6,7,8,9,10,11,12,13,14]
```

直接下游含 3 的步只有 1 个：**step4**。

### 19.2 谁会回溯 step3 / step3 会回溯谁（实测）

| 触发 | 实际动作 | step3 | 合理性 |
|---|---|---|---|
| P0@3 | 置 step1、step2 stale | **不动** | ❌ 自己的产物有错却不重跑 |
| P0@4 | 置 step2、step3 stale | stale | ✅ 唯一正确的自动路径 |
| P0@5 | 置 step2、step4 stale | **不动** | ❌ 传递依赖断裂（见 19.3） |
| P0@7+ | 置 step6 stale | 不动 | ❌ 且造成 merged 死锁（§15.2） |
| `start --reopen 3` | 置 4–14 stale | in-progress | ✅ 方向对，但被前置检查挡住 |
| `invalidate --step 3` | 置 4–14 stale | stale | ✅ 方向对 |

**结论**：step3 唯一的自动回滚来源是「step4 出现 P0」。
- step3 自己出 P0 → 它不动；
- step5 及之后出 P0 → 它不动；
- 人工 reopen → 前置 step2 常被 step3 的 P0 打成 stale → 死锁。

### 19.3 实测：P0@5 打不到 step3（传递依赖断裂）

我在 `/tmp/dir7` 账本副本上把 step1–5、7 置 `frozen`，然后模拟 step5 出现 P0：

```
before      : {1:frozen, 2:frozen, 3:frozen, 4:frozen, 5:frozen, 7:frozen}
after P0@5  : {1:frozen, 2:stale,  3:frozen, 4:stale,  5:frozen, 7:frozen}
```

两个观察：
1. **step3 不动**——尽管 `3→4→5` 是传递依赖，`reopen_upstream_for_p0` 只取直接边 `up[5]={2,4}`；
2. **step5 自己也不动**——P0 就在 step5，它却保持 `frozen`。

这与 §17.1 的 P0@3 实测形态一致（自己不动、上游被打），说明这是**机制性**的，不是 step3 的特例。

### 19.4 四个不合理点（与 §17 的对应）

| 编号 | 现象 | 归属 |
|---|---|---|
| 1 | P0 不重置自己（P0@3 时 step3 仍 frozen） | §17.2 错误 1 |
| 2 | 上游 stale 不传播到下游（step1 stale 时 step3 仍 frozen） | §17.2 错误 2 |
| 3 | 死锁三连（修 step3 → 需 step2 → 需 step1 → 需改字） | §17.2 错误 3 + §3 T3-1 |
| 4 | 传递依赖断裂（P0@5 打不到 step3） | §17.5 的直接后果（只取直接边） |

**它把第 4 条列为"额外发现"，但按 §17.5 的修法（归属步 + `affected()` 递归下游），
第 4 条会自动消失**——因为 `affected()` 已经是递归的（我实测 `affected(3)` 返回 4–14）。
所以不需要单独修。

### 19.5 一个需要澄清的语义问题（本节唯一新增的待裁决点）

它提到：「如果 P0 同时涉及 fact（location 指向多个文件），则 step2 也 stale。
这需要 P0 有多个 location，或者按"最大公约数"处理。」

**实测**：`finding.location` 是**单值字段**（一条 finding 一个 location）。D01 的
`D01-S3-PROVENANCE` 与 `D01-S2-PROVENANCE` 是**两条独立 finding**，分别挂在 step3 和 step2——
所以"一个 P0 涉及多个文件"在当前模型里表达为"多条 P0"。

这意味着 §17.5 的"按 location 定位归属步"对单条 finding 是无歧义的；
**但如果作者希望"一条 P0 同时打 scope+fact"，需要显式登记两条 finding**，而不是让一条
finding 有多个 location。这属于语义确认，不是新机制。

**待裁决**：是否接受"多点错误 = 多条 finding"这一约定？
- 接受 → §17.5 可直接实施，无需改 finding schema；
- 不接受 → 需要给 `location` 加多值支持（会牵动 `finding_id` 的哈希键，成本高）。

记录人建议**接受**：它保持 `finding_id = sha256(location|title)` 的稳定性，
且 D01 的历史数据已经天然是"多点 = 多条"。

### 19.6 与 §17 的关系

**本节无独立修法。** §17.5（按 location 定位 + 下游递归）、§17.6（免重跑恢复四条前置）
覆盖了本节的 1/2/3/4 四个不合理点。本节的价值只有两个：
- 把 step3 的上下游与实测状态钉成可复核数据（防止后续讨论再重算一遍）；
- 提出 19.5 的「多点错误 = 多条 finding」语义确认。

---

## 20. 待裁决：step4（Ch1&&Ch2 正文）的风险点（2026-11-30）

> 状态：**待裁决项，未裁决**。作者指出：「workflow 最大的风险就是 Ch1&Ch2 正文 step
> 的角色打架（Ch3&Ch4 可能也会，但当前是 step4）」。
> 上一轮我漏讲了这一层，本节补上；**façade 已实测的条目全部标注证据**。
> 与 step3 同根因的条目只做交叉引用，不重复列修法。

### 20.1 角色打架：实测是 3:3 判决分裂（P0）

**D01 r1 六份报告的真实 verdict**（我 grep 了原文）：

```
beginner-me    VERDICT: FAIL       HARD=4
instructional  VERDICT: FAIL       HARD=1
navigator      VERDICT: FAIL       HARD=3
g18            VERDICT: READABLE   HARD=0
editor         VERDICT: READABLE   HARD=0
reference      VERDICT: READABLE   HARD=0
```

**3:3 分裂。** 三个角色说"不可读"，三个说"可读"。

这不是"同一事实的相反结论"，而是**六个角色用了六个不同的"可读性"标准**：
- `beginner-me` / `g18` 的标准是"读者能不能看懂"
- `editor` / `reference` 的标准是"句子/数字是否规整"
- `navigator` 的标准是"能不能跳读"

**没有任何机制仲裁这 3:3。** `check_reports` 逐个角色检查格式，不比较角色间判决；
`me-agent` 会看到案卷，但它的 verdict 是"PROCEED/BLOCK"，不是"谁对"。

### 20.2 同一 anchor 六条重复 finding（P0，与 §1 T1-3 同根因）

`§1.1` 上 12 条 finding，六个角色各报一条"三件套缺席"：

```
beginner-me:   三件套在 Ch1/Ch2 一次都没出现
editor:        三类载荷与五条生产路径双双缺席
g18:           三类载荷没有在正文里落地
instructional: Ch1 四节与新大纲全不对位，三件套载荷缺席
navigator:     章图与大纲零对应
reference:     ML-1 三件套零命中
```

**同一根因的六份观察，账本记 6 条 P1。** 与 step3 的 §2.2（19 条）同构，
只是角色从 3 个变 6 个。

step4 全部 64 条 finding 的 anchor 分布（实测）：

```
§1.1 12  §2.1 9  §1.3 8  §2.4 7  §2.3 7  §1.2 6  §1.4 5  §2.5 4  §2.2 3  §2.8 2  main.c:cstart 1
```

**11 个 anchor，52 条 P1** → 6 角色 × 11 处 = 66 行复验（理论），实际账本要求 312 行
（52 条 × 6 角色的错误算法，见 20.3）。

### 20.3 52 条 P1 的 closure 是"单点确认"（P1，新发现）

**我实测**：`step_recheck_errors(db, doc, 4, artifact)` → **`[]`（0 条错误）**。

但这 52 条是 2026-11-29 我重开的（原 closure 是"所在旧 Ch1/Ch2 已整章重写"模板）。
它们现在的 closure 形态是：

```
fixed_sha=b3d0b8d75b9a（整篇 sha，旧版）
recheck_report=tmp/.../step-04-r19/me/me-04.md
vefified_by=me
```

**52 条全部指向同一份 me 报告**，那份报告里有 52 行 CONFIRMED。

而 me 报告自述：

> 反方最强论据：这 52 条复验表由同一批角色代理生成，而它们此前的 closure 正是被判无效的
> 「所在旧章已整章重写」模板；不能排除复验表只是把旧模板换了个措辞、并未真正复验。
> 回应：正因如此我没有采信转述，而是按上列 8+ 条直接读当前 sha 的正文逐条核对

**me 自己承认了风险，然后用"抽验 8 条"回应。8/52 = 15% 覆盖率。**

这是 §3 T3-3（同 sha re-raise 无矛盾检测）的另一种形态：**一个 verifier 报告覆盖多条 finding**，
工具允许（`## 复验` 表可以有多行），但没有"覆盖比例"要求。

**与 §14 S2-B 同类**：一个是"表格判定不入账"，一个是"批量确认不抽样"。

### 20.4 四套 sha 并存，无一致性校验（P1，已实测）

我实测 D01 step4 的四个 sha：

```
doc_step.sha（整篇）:  e0130c4ed755c480
Ch1 切片:              da1c19af08bff762
Ch2 切片:              aca856df1b2cf492
Ch1+Ch2 合并:          c27452b20522d2dc
```

**整篇 sha 不在切片集合里**（`whole in shas` → False）。

四个 sha 各自被不同门使用：

| 门 | 期望 |
|---|---|
| `doc_step.sha` | 整篇 |
| `dispatch-result` 报告头 | 切片集合之一 |
| `check_reports` 报告头 | 切片集合之一 |
| `closure_recheck_errors` | 切片集合之一（ROUND3 修的） |
| `author_read_blockers` 漂移检查 | 整篇 |
| `finding` closure 的 `fixed_sha` | **整篇**（`cmd_finding` 用 `step_artifact_path`） |

**最后一条是核心矛盾**：finding 关闭要求 `fixed_sha = 整篇`，复验报告头必须是切片 sha。
同一份证据里两个 sha 不同源，**没有一处校验它们指向同一版本**。

D01 的 52 条 P1 closure 实测：`fixed_sha=b3d0b8d75b9a`（**旧整篇 sha**），
而当前整篇是 `e0130c4e`。**旧的 fixed_sha 仍被接受**——因为 closure 写的时候是当时的整篇 sha。

这意味着：**改 Ch3 会让整篇 sha 变、切片不变**，于是：
- `author_read_blockers` 报漂移 ✓
- 但 step4 的 52 条 finding 的 `fixed_sha` 失效、`recheck_report` 仍有效 → **部分失效状态，工具不处理**

### 20.5 verdict 词与门正则冲突（P1，已实测）

**实测**：

```
READY          ROLE6 正则接受: False
NOT-READY      ROLE6 正则接受: False
NOT-READABLE   ROLE6 正则接受: False
READABLE       ROLE6 正则接受: True
PASS           ROLE6 正则接受: True
FAIL           ROLE6 正则接受: True
```

而六份 brief 要求：`beginner-me`/`g18` 是 `READY|NOT-READY`；
`editor`/`navigator`/`reference`/`instructional` 是 `READABLE|NOT-READABLE`。

**结论：三个合法词（READY / NOT-READY / NOT-READABLE）全部被门拒绝。**

后果：
1. `beginner-me` 按 brief 写 `READY` → 判"VERDICT 不合格"；
2. **读者"读不下去"这个负面判决无法表达**（`NOT-READY` / `NOT-READABLE` 都被拒）；
3. 实际报告里 `beginner-me` 写了 `FAIL`（brief 里没有这个词）、`g18` 写了 `READABLE`
   （brief 里也没有）——**两个角色都偏离了自己的 brief，因为按 brief 写会过不了门。**

这是"格式契约与门判据各自演化、没人对齐"的又一例（与 §18.2 的 CONFIRMED 入账同类）。

### 20.6 "整节重写项" 却判 READABLE + HARD=0（P1，新发现）

D01 r1 的 editor 报告：

```
VERDICT: READABLE   HARD-REJECTIONS: 0
## 发现
1. §1.2 的不变量编号与冻结大纲正面冲突，属整节重写项
```

**"整节重写项"却是 READABLE + HARD=0。** `check_reports` 不查这个矛盾——
它只查 `VERDICT=READABLE 但 HARD>0`，而 editor 的 HARD 是 0，所以通过。

这是 §18.5 S3-D（三角色 PASS 判据不一致）的正文步版本：
**verdict 表示"我读得下去"，finding 表示"这里有错"，两者可以同时为真。**

### 20.7 CONFIRMED 与 finding 混在同一 anchor（P1，与 §18.2 同根因）

`§1.1` 上同时有：

```
beginner-me    [P0] 主线 ML-1 的三件套在 Ch1/Ch2 一次都没出现
editor         CONFIRMED  章首段与章型构件符合结构判据
instructional  CONFIRMED  Ch1 章首的问题入口符合大纲
```

**两条 CONFIRMED 被 `extract_findings` 当 finding 登记**（我已在 §18.2 实测）。
于是 `§1.1` 上既有 9 条"缺三件套"、又有 2 条"章首段符合"——账本层面看起来像打架。

### 20.8 cascade：与 step3 完全同构（P0，属 §17）

**实测**：step4 出现 P0 后：

```
before:        {1:frozen, 2:frozen, 3:frozen, 4:frozen, 5:frozen, 7:frozen}
after P0@4:    {1:frozen, 2:stale,  3:stale,  4:frozen, 5:frozen, 7:frozen}
```

**打掉 step2、step3；step4 自己不动；step5 不动。** 与 §17.1 的 P0@3 同构。

哪些步会回溯 step4（实测 `up[4]={2,3}`，`up[5]={2,4}`）：

| 触发 | 结果 | 合理性 |
|---|---|---|
| P0@4 | step2/3 stale，step4 不动 | ❌ §17.2 错误 1 |
| P0@5 | 上游 {2,4} → **step4 stale** | ✅ 唯一正确路径 |
| P0@7+ | 上游 {6} → step6 stale | ❌ 死锁（§15.2） |
| `start --reopen 4` | 下游 5–14 stale | ✅ 方向对，但被 prev=3 挡住 |

**唯一能正确回溯 step4 的是 step5 的 P0。** 但 step5 是代码步，它的 P0 往往是
"代码与契约不符"，未必意味着正文有错——所以这条路径在实践中很少触发。

**结论：step4 的 cascade 问题完全由 §17 覆盖，本节不新增修法。**

### 20.9 `plan_units(4)` 为空（P2）

实测：step1/2 返回 ML-N、大纲步返回 §N.M，**正文步返回空**。
所以 `check_reports` 对正文步不检查覆盖集合，只要求"≥3 个真实锚点"。

后果：六视角报告可以只覆盖 Ch1 的 3 个节、完全跳过 Ch2，仍然通过覆盖门。

### 20.10 与 step3 的同构性（汇总表）

| 缺陷 | step3 | step4 | 同根因 |
|---|---|---|---|
| 多角色副本不归并 | §2.2 19 条 | §1.1 12 条 | **T1-3** |
| CONFIRMED 被当 finding | 9 条/轮 × 4 轮 | §1.1 上 2 条 | **§18.2 / T1-1** |
| verdict 词与门冲突 | SOUND vs PASS 关系未定义 | **READY/NOT-READY 被拒** | 同类，本节新增 |
| 单 verifier 覆盖多条 | me 一份报告 122 条 | **me 一份报告 52 条（抽验 8）** | 新增 |
| 模板 closure | 110 条（已重开） | 52 条（已重开） | 已处理 |
| cascade 方向错误 | P0@3 打 1/2 | P0@4 打 2/3 | **§17** |
| canonical units | 有 9 个 § | **无** | 本节新增 |

### 20.11 需要作者裁决

1. **3:3 verdict 分裂如何仲裁？** 候选：
   - A：引入"多数票"（3 个 FAIL 即整章不可读）→ 但会压制少数派意见；
   - B：**不做多数票**，把所有 FAIL/HARD>0 视为 P0/P1 全部必修，READABLE 只表示"该角色无阻断"；
   - C：me-agent 在案卷里显式列出"哪些角色 FAIL、哪些 READABLE"，由作者在 ratify 时判。
   - 记录人倾向 **B**（与现有 P0/P1 语义一致，不新增仲裁机制）。
2. **20.3 的单 verifier 覆盖多条**：是否要求 `## 复验` 表的 CONFIRMED 行必须来自
   **该 finding 的原报告角色**（而不是 me 代确认）？若要，D01 的 52 条全部重开。
3. **20.4 四套 sha** 如何统一？候选：
   - A：finding 的 `fixed_sha` 接受切片集合（与报告头同口径）；
   - B：报告头接受整篇 sha（放宽）；
   - C：引入"版本标识"= `整篇 sha + 切片集合 sha`，两处都写。
   - 记录人倾向 **A**（与 ROUND3 已做的 `closure_recheck_errors` 一致）。
4. **20.5 verdict 词**：改门（加 READY/NOT-READY）还是改 brief（统一 PASS|FAIL）？
   记录人倾向**改 brief**（消词表分叉），但改门更快。
5. **20.6 verdict 与 finding 矛盾**是否机械检测？候选：`READABLE` + finding 含
   "整节重写|全不对位|正面冲突" → 判自相矛盾。
6. **20.9 正文步 canonical units** 如何定义？按 `## N.` 章号 + `### N.M` 节号生成？

---

## 21. 待裁决：me 合并六视角意见的可行性边界（2026-11-30）

> 状态：**待裁决项，未裁决**。作者原话：「打架的问题，就是我早期的想法，让 me-agent
> 综合考虑它们 6 个的意见来着……但是你说有风险么，对吧」。
> 本节只回答两个问题：**me 合并能解决什么、不能解决什么**；以及**给 me 这个权力
> 会不会重开假工作的口子**。所有结论均带本次实测。

### 21.1 先澄清：D01 数据里没有"硬冲突"，只有"分裂"与"重复"

我逐条读了 step4 三个 anchor 上的全部 finding（`§1.1` 12 条 / `§1.3` 8 条 / `§2.1` 5 条）：

| 形态 | 实例 | 是否算"打架" |
|---|---|---|
| **判决分裂** | 3 个 FAIL（HARD 4/1/3）+ 3 个 READABLE（HARD 0） | 是（但见 21.2） |
| **同 defect 多措辞** | 六个角色各报一条"§1.1 三件套缺席" | 不是冲突，是重复 |
| **不同维度不同意见** | navigator 要"首页速查表"、editor 要"删重复句"、instructional 要"补前置" | 是**需求冲突**，但不是事实冲突 |
| **方向相反** | `instructional: §1.1 同一事实四次重述`（要删） vs `beginner-me: 三件套缺席`（要补） | **这才是真硬冲突**，D01 存在于 P3 层 |

**关键观察**：`§1.1` 上同时有
- `beginner-me [P3] "不是 loader 载荷"注记在 §1.1 反复出现`（要删）
- `instructional [P3] §1.1 同一事实四次重述`（要删）
- 而 P1 层六条都是"三件套缺席"（要补）

**所以在 P1 层方向一致（都要补），在 P3 层方向相反（反复重述要删）。** 这是一个真实的
"补内容 vs 去重复"张力，只是它落在 P3，不阻断。

### 21.2 判决分裂的成因：六个角色用的是六个"可读性"标准

我核了 r1 的六份报告：**FAIL 与 HARD>0 完全一致**（在所有 5 个 r1/r2/r19 轮次里
`FAIL/UNSOUND 与 HARD>0 不一致 = 无`）。

所以 3:3 分裂不是"同一标准下的分歧"，而是：
- `beginner-me` / `navigator` / `instructional` 的 HARD 门槛低（读不懂/跳读/前置缺失 → FAIL）
- `editor` / `g18` / `reference` 的 HARD 门槛高（句子能读、数字能查 → READABLE）

**六个角色的"FAIL 阈值"不同，这是 brief 定义的，不是执行偏差。**
换句话说：3:3 是**设计产物**，不是 bug。

### 21.3 me 合并能解决什么（成立）

| 问题 | me 能解决 | 理由 |
|---|---|---|
| 同一 anchor 六条重复 finding | **能**（归并） | 同根因可识别，归并后仍须修 |
| 补 vs 删的方向冲突（P3 层） | **能**（裁决） | 这是"取舍"，需要判断，me 正是为此设计 |
| 六个角色的 FAIL 阈值不同 | **不能** | 这是 brief 定义，me 改不了 brief |
| 事实真假（P0） | **不能** | 只能对 C 源，me 没有额外信息 |

**结论：me 合并对"重复"和"取舍"有效，对"阈值不同"和"事实真假"无效。**

### 21.4 但给 me "决定修不修"的权力，会重开假工作的口子（风险，成立）

作者的原始设想是"me 综合考虑 6 个意见，决定哪些修哪些不修"。这条的风险在 §2 已经写过，
这里补三个**实测依据**：

**风险 1：me 的 verdict 无法表达"部分修"**

`cmd_me_result` 的 verdict 只有三种：`PROCEED` / `BLOCK` / `ESCALATE`。
没有"我同意 4 条、否决 2 条"的表达方式。若要让 me 决定"修哪些"，必须新增第四种 verdict
或让 me 输出结构化清单——**这就是新增状态**，与"状态机已过复杂"直接冲突。

**风险 2：me 一旦能否决 finding，P0/P1 也能被它消化**

D01 的 5 条 P0 全部是 `review:main` 登记的（step1/2 各 2 条 + step3 1 条）。
如果 me 有权"综合考虑后决定不修"，这 5 条 P0 里任何一条都可能被 me 判为"另两个角色没提，
所以不修"。**而 P0 的定义是事实错误，不是投票结果。**

**风险 3：me 的输入是案卷，案卷已被证明会丢信息**

§14 T4-5 实测：`_case_dossier` 不按 step 过滤，step3 的案卷列了 70 条未决（本步只有 9 条）。
**me 在一份 87% 无关的案卷上做"综合判断"，判断质量无法保证。**

### 21.5 可行的折中：me 做"归并 + 冲突标注"，不做"取舍裁决"

| 权力 | 给不给 me | 理由 |
|---|---|---|
| 把同 anchor 同根因的 finding 合成一条（记 reported_by） | **给** | 纯归并，不改变"必须修" |
| 标注"这两条方向相反，需作者裁决" | **给** | 这是发现冲突，不是解决冲突 |
| 决定"这条不修" | **不给** | 会消化 P0/P1 |
| 决定"这两条冲突，采纳 A 否决 B" | **不给**（除非作者授权） | 取舍属作者级 |
| 调整 P2/P3 之间的级别 | **给**（仅 P2↔P3） | 已在 §2 记录 |
| 把 P0/P1 降级 | **不给** | 只有作者 `finding-reclassify` |

**这正好对应作者目标 5 的六段闭环**：
`报告 → 记录 → 修复决策 → 实际修改 → 原角色复审 → 最终通过`。
其中"修复决策"由 me 做（归并 + 标注 + P2/P3 调级），"最终通过"由作者做。

### 21.6 一个必须解决的机制问题：归并后谁复验

如果 me 把 `§1.1` 的 6 条合成 1 条，那么：
- 复验要 6 个角色各 CONFIRM，还是 1 个？
- 若 1 个，选谁？（谁的 brief 最相关？）

**我的建议**：归并后的 canonical finding 记录 `reported_by = {6 个角色}`，
复验时要求 **`reported_by` 里每个角色各 CONFIRM 一次**（6 行），而不是全角色全量。
这比现在省（现在 52 条 × 6 = 312 行 → 归并后 11 条 × 6 = 66 行），
但保留"每个报过它的角色都要确认"这一原则。

**这与 §1 T1-3 的建议一致**，本节补充了"复验按 reported_by 收敛"的细节。

### 21.7 对辅助对话 step5 工作的提醒（记录，非裁决）

作者提到「辅助对话在继续看 step5，准备把这些全部记录完，然后一个一个 todo 的修」。
两点提醒：

1. **step5 是代码步，流水线完全不同**（`freeze-code` + `code-freeze.json` + 三对抗 +
   `code_step_evidence` 的 commit 窗口），它的缺陷不能直接套用 step1–4 的结论；
2. **不要边看边修**。§17（cascade 方向）、§18.2（CONFIRMED 入账）、§20.3（单 verifier
   覆盖多条）是横跨 step1–4 的根因，先定这三条再改 step5 的事，否则改完还要回改。

---

## 22. 待裁决：step5（代码步）—— 真工作没登记 + brief 与门格式冲突（2026-11-30）

> 状态：**待裁决项，未裁决**。作者判断：「step5 是重点中的重点」；
> 并追问「TODO 里已出错的模式，step5 有犯吗」。
> 逐条回查结论：**它列的 8 条里 7 条成立，其中「真工作没登记」与「brief 与门格式冲突」
> 是两条全新且互相咬合的 P0。** 另修正它的一处判断（§22.2）。

### 22.1 实测：step5/6 在账本里完全不存在（P0，全新）

```
D01 seq 分布: [('0',2), ('1',51), ('2',42), ('3',97), ('4',39)]
seq=5 事件: []
seq=6 事件: []
```

**step5 与 step6 的事件数是 0**：没有 `dispatch-plan`、没有 `dispatch-result`、
没有 `me-agent`、没有 `step-start`、没有 `step-complete`。

而 `finding.csv` 里 step5/6 = **0 条**（我上一轮确认过）。

对照 run 目录：`step-05`、`step-05-r2`、`step-05-r3`、`step-06`、`step-06-r2`
**都有 reports + plan.json**，共 14 份报告。

**所以 D01 的真实状态是：代码写好了、14 份审查报告写好了，账本一件都没记。**
这比"假工作"更荒谬——它是**真工作但零痕迹**，与 §1 T1-0（假工作有报告）正好是镜像。

### 22.2 修正：它不是"内容最高质量的报告"，而是"全部格式不合法"

**它说**：「step5 的四份报告，内容质量是整个 D01 里最高的」。

**我的回查**：内容确实有实质（真实反例、真实变异演练），但**14 份报告全部有 3 条格式错误**：

```
step-05   code-correctness     format_errors=3  extracted=3
step-05   design-subtraction   format_errors=3  extracted=3
step-05   test-audit           format_errors=3  extracted=3
step-05-r2 ...（同）
step-05-r3 ...（同）
step-06   code-correctness     format_errors=3  extracted=0
step-06   design-review        format_errors=3  extracted=0
step-06   design-subtraction   format_errors=3  extracted=0
step-06   test-audit           format_errors=3  extracted=3
step-06-r2 ...（全部 0 条可提取）
```

错误类型统一是：**`发现行缺分级 [P0]–[P3]`**。

所以准确表述是：**内容有实质，但格式全部不合法，因此一条都进不了账本。**
这比"质量最高但没登记"更严重——**它连登记的门槛都没过。**

### 22.3 brief 与门要求的是两种互斥格式（P0，全新）

**`prompt/briefs/code-correctness.md:40-43` 要求的格式**：

```
§N.M | <触发条件> | <后果（UB/死锁/错误码偏离 C）> | [symbol](path)
```

**管道式，没有 P 级。**

**`report_finding_errors` 要求的格式**：

```
N. [P0|P1|P2|P3] **标题** (锚点)：现象/后果/最小修法
```

**数字列表 + 强制 P 级。**

**实际报告写的是第三种**：

```
1. **一致性谓词补齐 4 KiB 对齐，且与 C 真值同口径** (`os/libs/minix-boot/src/bump.rs:is_consistent`)：...
```

**数字列表 + 粗体标题 + 锚点，但没有 P 级。**

三方互不一致：

| 来源 | 格式 | 有 P 级 |
|---|---|---|
| brief（code-correctness / test-audit / design-subtraction） | 管道式 | **否** |
| 门（`report_finding_errors`） | 列表式 | **是，强制** |
| 实际报告 | 列表式 | **否** |

**grep 结果**：四个代码 brief（code-correctness / test-audit / design-review /
design-subtraction）里 `[P0-3]|[HARD]|[SHOULD]` 出现次数 **全部为 0**。

而六个文档 brief 与 scope/fact-auditor brief 都已被同步为 P 级格式（AGENTS.md / briefs README
在 2026-11-30 改过）。**代码 brief 被漏掉了。**

**后果链**：
1. 角色按 brief 写 → 没有 P 级 → `report_finding_errors` 返回 3 条错误；
2. `cmd_dispatch_result` 在 `_ferrs` 非空时 `return 1`；
3. 所以**报告永远无法登记为 dispatch-result** → 账本零事件；
4. `register_report_findings` 从不运行 → finding 零条；
5. `complete` 的 `check_reports` 也就无从校验。

**这与 §20.5（verdict 词 READY 被拒）是同一根因：格式契约与门判据各自演化，没人对齐。**
但 step5 的更严重——`READY` 被拒只是判「格式不合格」，代码 brief 的问题是
**根本没有任何合法写法**（除非角色自己发明 P 级）。

### 22.4 其余 6 条：逐条回查

| 它的编号 | 断言 | 我的核实 |
|---|---|---|
| S5-A plan 只有 3 角色缺 design-review | **成立**。`step-05/plan.json` 的 roles 是 3 个；`roles_for_step(5)` 现在是 4 个（含 design-review）。plan 生成于合并前 | 
| S5-B `freeze_integrity_errors` 是事后检查 | **成立**。实测 `step-05`/`-r2`/`-r3` 三份 freeze 各 1 条 `C1：冻结条目与磁盘不符：bump.rs`；`step-06`/`-r2` 通过 | 
| S5-C `code_step_evidence --since` 死锁 | **成立**。它要求"本步窗口内 commit"；代码若在 start 前已写好，必然 FAIL。与 §3 T3-1 同形态 | 
| S5-D merged 行的 sha 不同步 | **成立**。`cmd_complete` 写 merged 时复制 step5 的 sha；step5 重冻后 merged 不更新 | 
| S5-E CE 证据必须来自冻结清单，但 CE-02/03/04 在单文件里无对应 | **成立**。D01 step5 只冻结 `bump.rs`；CE-02（errno）/CE-03（无硬件机制）/CE-04（执行模型）在该文件里几乎无对应内容 | 
| S5-F test-audit 变异演练靠人工 | **成立**。brief 要求"改坏一行 → cargo test 必须红 → 还原"；无机械证据 | 
| S5-G ratchet 基线依赖 doc_id | **部分成立**。属实现细节，不影响结论 | 
| S5-H step5 可用 root_cause 绕过 quality proxy | **成立**。`cmd_start` 只禁止非 5/6 步用 quality proxy，**没有反向要求 step5 必须用** | 

### 22.5 角色打架：step5 的形态与 step4 不同

**step4**：六个可读性视角的 verdict 分裂（3 FAIL / 3 READABLE），是 brief 阈值不同所致。

**step5**：四个角色是**结构性对抗**——

| 角色 | 姿态 | 判据 |
|---|---|---|
| `design-review` | 合规 | CE-01..08 是否 PASS |
| `code-correctness` | 驳倒 | 假定有错，找反例 |
| `test-audit` | 驳倒 | 改坏代码看测试是否红 |
| `design-subtraction` | 删减 | 能不能整块删 |

`design-review SOUND` + `code-correctness UNSOUND` 是**合法状态**（不同轴），
`check_reports` 也允许（只是各自内部要自洽）。

**但无法收敛的地方在「误报」**：`code-correctness` 写 UNSOUND + 3 条发现 → 3 条 finding；
主对话修 2 条、认为第 3 条是误报 → 重派 → 它仍写 UNSOUND（因为第 3 条没修）。
**没有「这条是误报」的合法表达**——这与 §21.4 的 me 取舍问题是同一件事。

`design-subtraction` 更极端：判据是"能不能删"，天然出 SHOULD。D01 step6-r2 它自述
「唯一能删的是一段重复注释」，仍要写一条 finding。

**补充一条它没提的**：CE-06（抽象必要性）与 `design-subtraction` 的 SUBTRACTION-TABLE
**是同一件事的两个版本**，而 design-review 的 CE-06 证据可以引用 subtraction 的结论——
**两者互相引用形成闭环，无独立证据**（D01 step6-r2 两份报告都是这个形态）。

### 22.6 step5/6 合并：没丢角色，丢了「第二遍」

**它说**：「一个角色都没丢，丢的是两步的分离」。

**我的核实**：成立。`roles_for_step(5)` 现在是 `("design-review",) + ROLE_CODE`，4 个角色；
`BRIEFS_FOR_STEP[5]` 同步。`design-review` 从 step6 挪到 step5。

**真正的损失是「第二遍独立审查」**：

| 维度 | 合并前 | 合并后 |
|---|---|---|
| 审查轮次 | 2（写→三对抗→修→design-review 审修复后版本） | 1（四角色同时审未修复版本） |
| `design-review` 看到的代码 | 经三对抗修复后的 | 未修复的 |
| 代码窗口 | 两步各自窗口 | 单一窗口，`--since` 跨度更长 |

D01 的 `step-06-r2` 报告证明了第二遍的价值：

> 对齐校验经 step5 引入、step6-r2 原样冻结（aggregate 与文件 sha 与上轮一致，delta=0），
> 本轮以冷上下文重判后仍认定保留。

**「以冷上下文重判」就是第二遍。** 合并后没有了。

**但合并本身不是错的设计**——它解决的是"三对抗重跑两遍"的真实浪费。
问题是**合并时没有补偿第二遍的损失**。

### 22.7 cascade：step5 是最危险的节点（属 §17，但后果更重）

实测 `reopen_upstream_for_p0(step=5)`：

```
before:      {2:frozen, 4:frozen, 5:frozen, 7:frozen, 8:frozen}
after P0@5:  {2:stale,  4:stale,  5:frozen, 7:frozen, 8:frozen}
```

**打掉 step2（事实）、step4（正文）；step5 自己不动；step7–12（讲代码的章节）不动。**

这个组合在代码步最荒谬：
- **代码有错，代码步不重跑**
- **代码有错，讲代码的 Ch3–Ch6 不重跑**
- **代码有错，与代码无关的事实层和正文被重跑**

**另一个更根本的问题**：改 `os/*.rs` 后账本完全不知道。
`start --step 7` 的检查是：

```python
if step >= 7:
    for r in code_rows:   # 只查本篇自己的 code_file 行
        if r["sha"] != sha_file(p): FAIL
```

**而 D01 的 `code_file` 表里没有 D01 的行**（`freeze-code` 从未成功跑过 D01）。
所以这个检查对 D01 完全空转。唯一可靠路径是手动 `invalidate --code-path`。

### 22.8 汇总：step5 命中 TODO 已有模式的情况

| TODO 条目 | step5 是否命中 | 证据 |
|---|---|---|
| §1 T1-0 说做不对齐 | ✅ | 报告行号手写（`bump.rs:87-89` 等），CE 证据无 C 源核对 |
| §1 T1-1 提取器不认节边界 | ⚠️ 未暴露（报告用列表式） | — |
| §1 T1-2 me 无发现契约 | ✅ | me 报告无 `## 发现` |
| §1 T1-3 多角色同 anchor | ✅ | 三份报告各写一条 `bump.rs:is_consistent` |
| §3 T3-1 重冻必须改产物 | ✅ | 变体：`--since` 要求窗口内 commit |
| §17 cascade 方向 | ✅ | 与文档步同构，且后果更重 |
| §20.5 verdict 词冲突 | ✅ | 同类：brief 与门格式不一致 |
| **§22.3 brief 与门格式互斥** | ✅ **全新** | 四个代码 brief P 级出现 0 次 |
| **§22.1 真工作零登记** | ✅ **全新** | seq=5/6 事件数 0；14 份报告全部 format_errors=3 |

### 22.9 需要作者裁决

1. **代码 brief 是否统一为 P 级格式**（与六个文档 brief 同步）？这是 §22.1/22.3 的直接修法。
   若不改，step5 的任何报告都无法登记。
2. **`report_finding_errors` 是否接受管道式**（brief 现格式）？
   两条路选一，不能两边都不动。
3. **`freeze-code` 是否自校验**（写完立即重读）？D01 三份 freeze 与磁盘不符。
4. **`code_step_evidence` 的判据**改用"该文件在 started 后有 commit 触及"（而非 `--since`）？
   或改用 `freeze-code` 的 `last_commit` 与 `doc_step.started` 比较？
5. **是否恢复"第二遍独立审查"**？候选：
   - A：不恢复 step6；要求三对抗的 P0/P1 修复后，`design-review` 针对修复后代码重写 CE 八行；
   - B：恢复 step6，但只跑 design-review（1 角色），不重跑三对抗；
   - C：维持现状，接受"CE 判定针对未修复版本"。
6. **CE-06 与 SUBTRACTION-TABLE 是否去重**（现在两者互相引用，无独立证据）？
7. **`code_file` 表为空时 `start --step 7` 的检查是否应 fail closed**（现在空转）？
8. **step5 是否必须使用 quality proxy**（现在只禁止非 5/6 步用，未反向要求）？

---

## 23. 待裁决：step7（Ch3&&Ch4 大纲）—— 最平静也最空的一步（2026-11-30）

> 状态：**待裁决项，未裁决**。来源：辅助对话 step7 分析 + 我的逐条回查。
> 结论：**它列的 13 条里 11 条成立、1 条判断需修正、1 条我实测后改变了严重度**。
> 另有 2 条它没提但我实测发现（`plan.units` 缺失的范围、`step>=7` 的代码冻结检查）。

### 23.1 角色打架：**不打架，但"不打架"本身是问题**（P0）

六份报告（step-07 + step-07-r2）的 verdict：

```
三份全部 STRUCTURE-VERDICT: SOUND，HARD=0，VERDICT: SOUND/PASS
```

**一条 P0/P1 都没有。** 同一组角色在 step3 报了 127 条，在 step7 只报 18 条且全部无级别。

但存在**"发现了但没升级"**：

| anchor | 谁报了 | 内容 | 判决 |
|---|---|---|---|
| §3.3 | instructional + reader-b | I1–I4 未映射到四条不变量 / 四代号从未定义 | 都 SOUND |
| §3.6 / §3.5 / Ch4.3 | 三个角色 | 来源计数跨章不一致（五类 vs 两种） | 都 SOUND |

`instructional-outline` 的 brief 明写判据：

> 概念依赖图与引入顺序；节序是否成立（**后节是否用到未讲的概念**）

"后节用了未定义代号"正是这条判据的靶子，但角色判了 SOUND。**这不是角色不听话，是 brief
没有把这类问题定为 HARD**——它只写了"判据是什么"，没写"命中判据即 UNSOUND"。

### 23.2 报告格式：三份全过不了 `check_reports`（P0，实测 10–11 错）

我实跑 `check_reports(7, ...)`：

```
step-07:    10 错
step-07-r2: 11 错
step-08:    12 错
```

错误类型：

| 错误 | step-07 | step-07-r2 | step-08 |
|---|---|---|---|
| `INPUT-SHA256 与当前正文不符` | ✅ 2 份 | — | ✅ 6 份 |
| `## 检查覆盖 行数 0 < 3` | ✅ 3 份 | ✅ 3 份 | ✅ 6 份 |
| `VERDICT 不是 PASS\|FAIL` | ✅ 2 份 | ✅ 3 份 | — |
| `缺 REVIEWER-MODEL` / `ISOLATION` | — | ✅ 3 份 | — |

**关键：`## 检查覆盖` 三份全缺，原因是三份 outline brief 与六份文档 brief 都没有要求它。**

我 grep 了 9 份 brief（instructional-outline / editor-outline / reader-b + 六视角）：

```
instructional-outline  0 次
editor-outline         0 次
reader-b               0 次
beginner-me            0 次
g18 / editor / navigator / reference / instructional  0 次
```

**`## 检查覆盖` 在全部 9 份 brief 里出现 0 次**，而 `check_reports` 只要 P0/P1=0 就强制要求它。

**这是 §22.3（代码 brief 无 P 级）的同型问题，但范围更大：不只是代码 brief，
全部 9 份审查 brief 都没有覆盖表要求。**

### 23.3 `VERDICT` 词表不一致（P0，实测）

`instructional-outline.md` / `editor-outline.md` 的固定输出头只写：

```
STRUCTURE-VERDICT: SOUND|UNSOUND
```

**没有 `VERDICT: PASS|FAIL`。**

而 `check_reports` 对这两个角色要求：

```python
if not re.search(r"VERDICT\s*[:：]\s*(PASS|FAIL)", text):
    errs.append(f"{role}.md VERDICT 不是 PASS|FAIL")
```

**角色按 brief 只写 STRUCTURE-VERDICT，门要 VERDICT。** 实际报告写了 `VERDICT: SOUND`
（自己猜的），被拒。

这与 §20.5（`READY` 被拒）是同一根因的第三例。

### 23.4 `plan.units` 缺失的范围比想象大（P0，实测新增）

我扫了全部 52 个 plan：

```
15/52 个 plan 带 units_sha
带 units 的：step-01-r19*（3）、step-02-r19*（3）、step-03-r19*（9）
不带 units 的：step-04-r19*（0）、step-05*、step-06*、step-07*、step-08*
```

**只有 step1/2/3 的 r19 轮次生成了 units。step4/5/6/7/8 全部为空。**

而 `check_reports` 的 `UNITS-SHA` 校验是 `if _units_sha:`——**plan 没有 units 就跳过整个校验**。
所以 step4/7/8 的覆盖门比 step3 松，且没有任何提示。

### 23.5 r2 没有 `## 复验`，r1 的九条从未被逐条复验（P0）

实测 `grep -c '复验|CONFIRMED'`：

```
step-07-r2/reports/*.md → 全部 0
```

r1 的九条 finding（`§3.3 I1–I4 未映射` 等）在 r2 没有对应的 `## 复验` 行。
r2 的九条里有八条是"已核实/已闭合/一致/不串号"——这是 §18.2（CONFIRMED 当 finding）同型。

**所以 step7 的"两轮收敛"实际是：r1 报 9 条 → r2 换一批"已核实" → 没有再检查 r1 的 9 条。**

### 23.6 cascade：step7 的 P0 打 `merged` 的 step6（P0）

**实测**（`/tmp/s7`）：

```
before     : {5:frozen, 6:merged, 7:frozen, 8:stale}
after P0@7 : {5:frozen, 6:stale,  7:frozen, 8:stale}
```

**step6 从 `merged` 变 `stale`，而它无法恢复**（`cmd_complete` 对 step6 直接 `return 2`）。

**但它对 `start(8)` 的影响，我实测后需要修正它的判断**：

```
start(8) 检查上游: [5, 7]   ← 6 已被归一化为 5
start(8) 是否被 6 阻断: False
```

`cmd_start` 有 `{5 if u == 6 else u}` 映射，所以 **`step6=stale` 不阻断 `start(8)`**。

**真正被阻断的是 `author_read_blockers`**：

```
step 6 状态=stale（须 frozen / completed-waived；provisional-frozen=未追认）
```

**所以它的"step8 永久不可启动"是错的；准确表述是"终态门永久阻断"。**
严重度不变（P0），但机制不同——修的时候要改 `reopen_upstream_for_p0`（不把 `merged` 置 stale），
而不是改 `start`。

另外我实测出一个它没提的：`start(8)` 实际被 `cmd_start` 的**代码冻结检查**挡住：

```
⛔ 代码未冻结：先跑 freeze-code（step 6）
```

因为 `step >= 7` 要求 `code_file` 表有本篇的行，**而 D01 的 `code_file` 表里没有 D01 的行**
（`freeze-code` 从未成功跑过）。这与 §22.7 同一条。

### 23.7 它没提但重要：设计章没有设计审查者（P0，结构性退化）

**这是本节最重要的一条。**

step7 的三个角色是 `instructional-outline` / `editor-outline` / `reader-b`——
全部是**教学结构与可读性**视角。

而 Ch3 是"Rust 设计决策"、Ch4 是"实现详解"。**没有一个角色对照 C 源判断
"这个设计决策是否正确"。**

对比 v3 面板（`prompt/_archive-v3/review-rules/review-panel.md`）：

```
P-DESIGN D1 独立设计    C 语义合同、文档 Ch1/Ch2、AGENTS.md 约束、OS 理论
P-DESIGN D2 差异审查    D1 方案、现有 Rust 代码、文档 Ch3/Ch4
P-REFUTE 反证           文档全文、相关源码、设计合同
```

**v3 有两个设计角色 + 一个反证角色；v4 的 step7 一个都没有。**

而 step5 的 `design-review` 审的是"代码是否符合 CE-01..08"，**不是"设计决策是否对"**。
两者不是一回事：CE 是合规检查，设计审查是"这个取舍是否优于替代方案"。

### 23.8 逐条回查它的 13 条

| 它的编号 | 断言 | 我的核实 |
|---|---|---|
| 1 三份全过不了 check_reports（11 错） | **成立**（实测 10–11 错） |
| 2 brief 不要求 `## 检查覆盖`，门要求 | **成立，且范围更大**：9 份 brief 全部 0 次 |
| 3 brief 只写 STRUCTURE-VERDICT，门要 VERDICT | **成立**（实测） |
| 4 报告缺 REVIEWER-MODEL/ISOLATION | **成立**（step-07-r2 三份全缺） |
| 5 r2 无 `## 复验` | **成立**（grep = 0） |
| 6 r2 九条八条是"已核实" | **成立**（同 §18.2） |
| 7 §3.3 I1–I4 未定义却判 SOUND | **成立**，但归因需修正：brief 没把"命中判据→UNSOUND"写清 |
| 8 跨章数量不一致却判 SOUND | **成立** |
| 9 cascade 打 merged 的 step6 → step8 永久死锁 | **部分成立**：不改 start（有 6→5 映射），改的是终态门 |
| 10 `cmd_start` 映射 6→5，`reopen_upstream_for_p0` 不映射 | **成立**，是本节的机制根因 |
| 11 设计章没有设计审查者 | **成立，P0，v3→v4 结构性退化** |
| 12 报告 `DOC:` 写文件名而非 doc_id | **成立**（`DOC: rewrite-notes/meta/outline/...-ch34.md`） |
| 13 reader-b 五节结构不被门强制 | **成立**（brief 要求，`check_reports` 不查） |

**净结论**：13 条中 12 条成立，第 9 条需修正机制表述。

### 23.9 与已有条目的关系

| 本节 | 关联 |
|---|---|
| 23.2 覆盖表 9 份 brief 全缺 | **= §22.3 的扩大版**（不只是代码 brief） |
| 23.3 VERDICT 词表 | **= §20.5 的第三例** |
| 23.5 r2 无复验 + 确认当发现 | **= §18.2 / §18.4-1** |
| 23.6 cascade 打 merged | **= §15.2**，本节补了"实际挡的是终态门不是 start" |
| 23.4 units 范围 | **新增**；解释了为什么 step4/7/8 的覆盖门比 step3 松 |
| 23.7 设计章无设计审查者 | **新增，P0，结构性退化** |

### 23.10 需要作者裁决

1. **9 份 brief 是否统一补 `## 检查覆盖` 要求**？这是 23.2 的直接修法，影响所有文档步。
2. **`VERDICT` 词表**：outline brief 补 `VERDICT: PASS|FAIL`，还是 `check_reports` 接受
   `STRUCTURE-VERDICT` 作为等价物？
3. **`plan_units` 是否对所有大纲/正文步生效**（现在只有 step1/2/3）？
4. **`step>=7` 的代码冻结检查**：`code_file` 表为空时应 fail closed 还是提示？
   （现在是 fail closed，但 D01 从未 freeze 成功，所以 step7/8 根本起不来）
5. **是否恢复设计审查角色**（v3 的 D1/D2/REFUTE）？候选：
   - A：step7 增加 `design-critic` 角色（对照 C 源判设计决策）；
   - B：把 `design-review` 从 step5 提前到 step7（但它审的是 CE，不对口）；
   - C：接受现状，设计正确性由 `code-correctness` 在 step5 兜底。
6. **`reopen_upstream_for_p0` 遇到 `merged` 是否跳过**（与 §15.2 合并裁决）？

---

## 24. 待裁决：step8（Ch3&&Ch4 正文）—— 审查质量最高、契约最失灵（2026-11-30）

> 状态：**待裁决项，未裁决**。来源：辅助对话 step8 两轮分析 + 我的逐条回查。
> 结论：**它列的 10 条里 8 条成立；2 条需修正；另有 3 条它没提但我实测发现
> （独立性被破坏、transcript 只有 token 行、me 报告存在但零事件）。**

### 24.1 实测：六份报告头共享同一个过期整篇 sha（P0）

```
beginner-me     INPUT-SHA256: 7ae26517b5b724ef...
editor          7ae26517b5b724ef...
g18             7ae26517b5b724ef...
instructional   7ae26517b5b724ef...
navigator       7ae26517b5b724ef...
reference       7ae26517b5b724ef...
```

**六份完全相同。**

对照：

```
plan.artifact_sha:  7ae26517b5b7     ← 11/28 的整篇 sha
plan.slices:        ch3=a6e33c63  ch4=748c829e
当前整篇:           e0130c4ed755     ← 已变（Ch1/Ch2 改过）
当前切片:           ch3=a6e33c63  ch4=748c829e   ← 与 plan 完全一致
```

**关键结论（它说对了一半）**：Ch3/Ch4 的切片 sha **一个字都没变**，变的是 Ch1/Ch2 带来的整篇 sha。
所以六份报告对 Ch3/Ch4 的内容判断**仍然有效**，但 `check_reports` 用切片集合比对
（`hdr_sha in slice_shas`）判"不符"——因为报告头写的是整篇 sha，不在切片集合里。

**这是 §20.4（四套 sha）的具体受害形态：别的章改了，这一章的审查被判定失效。**

### 24.2 实测新增：两个角色越权读了其他角色的报告（P0）

我查了六个 subagent 的运行时 `session_part` 记录：

```
g18           读了 step-08/reports/beginner-me.md     ← 越权
instructional 读了 step-08/reports/beginner-me.md     ← 越权
beginner-me / editor / navigator / reference  只读自己的
```

而三份 brief 都明写：

```
g18.md:2          不读整篇、源码、其他面板、历史评审。
beginner-me.md:2  不读整篇、源码、其他面板、历史评审。
instructional.md:2 同上
```

**两个角色违反了"不读其他面板"的独立性要求，且没有任何门检测。**

这与 §1 T1-0（说做不对齐）是同一类，但方向相反：**T1-0 是"说读了没读"，
这是"说不读却读了"。** 后者更危险——它直接破坏六视角的独立性前提。

### 24.3 实测修正：它是"读整篇正文"，不是"读切片"

**它说**：「三个 subagent 都没读 `chapter-slice.md`，读的是整篇正文 offset 438 起」。

**我的核实**：成立。navigator 的 reads 是：

```
plan.json
rewrite-notes/01-stage-kernel/01-boot-shim-bootstrap.md  ×4（不同 offset）
```

**没有一次读 `chapter-slice.md`。** 六份全部如此。

这解释了两件事：
1. **为什么报告头写整篇 sha**——它们没读切片文件，只能抄 plan 的 `artifact_sha`；
2. **为什么 brief 要求的"本章大纲/上一章摘要/scope 条目"没被读**——它们只读了正文。

**但注意**：`instructional` 读了 `01-boot-shim-bootstrap-ch34.md`（本章大纲）——**六个里只有一个照做了**。

### 24.4 实测新增：transcript 只有 token 行，没有工具调用记录

```
step-08/transcripts/*.md  →  全部 555–565 字节
```

内容只有：

```
# harness transcript（真数据，来自 turn_usage）
SESSION / DB-SESSION / SOURCE / ROLE / PLAN-SHA / TURNS / TOKENS-IN / TOKENS-OUT
本 transcript 由 tools/harness-transcript.py 按 session_id 从真实用量库读取…
```

**没有工具调用、没有读过的文件、没有报告正文。**

这与 ROUND5 的 `runtime_report_write_ok` 设计冲突：它要求"报告正文出现在 transcript 中"。
如果 transcript 只有 token 行，这个校验**对 step8 全部失效**。

**推测原因**：`harness-transcript.py` 从 `turn_usage`/`session_v2` 读 token，但不读 `part`。
而 `_receipt_event_verified` 的指纹校验依赖 transcript 含报告正文。

### 24.5 实测：me 报告存在，但零事件

```
step-08/me/case-08.md  me-08.md  me-plan-08.json  transcript.md
```

**四份 me 产物都在**，但 `review_event` 里 `seq=8` 事件数为 **0**。

所以 me 的判决既没登记、也没进 finding——与 §22.1（step5/6 零事件）同型。

### 24.6 角色打架：不打架，但有三条修复方向冲突（P1，它说对了一半）

它说「§3.2 上六条说的是六件不同的事」。我核了，成立：

```
beginner-me    五套路径计数换算记不住        → 减表
editor         §3.2 阅读顺序提示句空转        → 删提示句
g18            "10"既是字段数又是版本         → 区分命名
instructional  深拷前提落片外                 → 补前提
navigator      五行主线是可靠快读闸（正面）    → 留表
reference      [观测] 读数没落点              → 补锚点
```

**隐含冲突**（`beginner-me 减表` vs `navigator 留表`；`editor 删提示句` vs `navigator 留快读链`）成立。

**但我要修正它的表述**：这不是"打架"，是**六视角设计的正常产物**。真正的"打架"要有
"两条对同一处给出相反判决"，而这里是"两条对同一处给出相反修法方向"。
区别在于：前者需要仲裁，后者需要**顺序**（先定"这一节要不要精简"，再决定删/留）。

修订建议：这类冲突应该在 `ratify` 前由 me 标注（§21.5 已提"冲突标注"可给 me）。

### 24.7 cascade：step8 是最早暴露死锁、却也是唯一被正确回溯的一步（P0）

**实测 P0@8**：

```
before:       {5:frozen, 6:merged, 7:frozen, 8:frozen, 13:frozen}
after P0@8:   {5:frozen, 6:stale,  7:stale,  8:frozen, 13:frozen}
```

- step6/7 stale（6 是 merged，进入死锁）
- step8 自己不动
- step13 不动

**实测 P0@13**：

```
after P0@13:  {8:stale, 10:stale, 12:stale, 13:frozen, 14:frozen}
```

`upstream_steps(13) = [8,10,12]`——**step8 被正确回溯**。

**所以 step8 是唯一"被正确回溯"的正文步，但这是因为它被 Ch7 依赖，不是 cascade 机制的功劳。**

### 24.8 它列的 10 条：逐条核实

| 它的断言 | 核实 |
|---|---|
| 六份 INPUT-SHA256 相同 | **成立**（实测六份全 `7ae26517`） |
| 六份全缺 `## 检查覆盖` | **成立**（与 §23.2 同根因：brief 未要求） |
| 六份全 READABLE + HARD=0 | **成立**，但发现内容是 P2/P3 级真问题 |
| 报告头是旧整篇 sha，不是切片 | **成立**，且**切片实际未变**（它的"失效"结论需限定为"门判失效，内容仍有效"） |
| subagent 读整篇而非切片 | **成立**（六份全读 `boot-shim-bootstrap.md`，仅 instructional 额外读了 ch34 大纲） |
| Ch3/Ch4 一个字没改但审查被判失效 | **成立**（切片 sha 一致） |
| 六份报告质量最高 | **成立**（具体可删句、具体数字跳变） |
| step8 P0 → 6/7 stale → 死锁 | **成立**（但 start 有 6→5 映射，实际挡的是终态门，见 §23.6） |
| step13 P0 正确打 step8 | **成立** |
| 六份进不了账本 | **成立**（`seq=8` 事件数 0） |

**净结论**：10 条全部成立，但第 4 条的"失效"应限定为"门判失效"，第 8 条的机制表述需按 §23.6 修正。

### 24.9 与已有条目的关系

| 本节 | 关联 |
|---|---|
| 24.1 六份共享过期整篇 sha | **= §20.4（四套 sha）** 的最严重实例；§23.4 的 `plan.units` 缺失同源 |
| 24.2 越权读其他角色报告 | **新增，P0**；是 §1 T1-0 的反向形态 |
| 24.3 读整篇而非切片 | **新增**；解释了 24.1 的根因 |
| 24.4 transcript 只有 token 行 | **新增，P0**；使 `runtime_report_write_ok` 的指纹校验对 step8 失效 |
| 24.5 me 报告存在但零事件 | **= §22.1** 的 step8 版本 |
| 24.6 修复方向冲突 | **= §21.5**（me 冲突标注）；本节补了"顺序问题不是仲裁问题" |
| 24.7 cascade | **= §17**；本节补了"step8 被 Ch7 正确回溯"的正面案例 |

### 24.10 需要作者裁决

1. **整篇 sha 与切片 sha 如何统一**（与 §20.4 合并裁决）？候选：
   - A：`fixed_sha` 与报告头都接受切片集合（`chapter_slice_shas`）；
   - B：报告头接受整篇 sha + 切片集合两者；
   - C：改用"章切片 sha 为主、整篇 sha 只用于漂移检测"。
2. **是否禁止 subagent 读其他角色报告**？若要，需机械检测（运行时 `read` 路径含
   `/reports/<other>.md` 即判违规）。D01 有 2 例。
3. **`harness-transcript.py` 是否应包含工具调用记录**？现在只有 token 行，
   使 `runtime_report_write_ok` 的"报告正文出现在 transcript"校验失效。
4. **me 目录有产物但零事件**：是否允许"写了 me 报告但不登记"？若不，需要 `complete`
   时检查 me 目录存在即要求事件。
5. **修复方向冲突**（减表 vs 留表）是否由 me 在案卷里标注？（§21.5 已给 me"冲突标注"权）

---

## 25. 待裁决：step9（Ch5 大纲）+ step10–14 推演（2026-11-30）

> 状态：**待裁决项，未裁决**。作者关切：「后续 step 缺乏日志，感觉不如前面扎实，
> 更可能藏着缺陷」。
> **这个担心是对的，但方向和你想的不同：step9–14 不是"缺日志"，
> 而是"日志齐全但全部过不了门"。** 我把 step9 逐条核了，并把 step10–14 全部扫了一遍。

### 25.1 step9 是前九步唯一"报告头 sha 全对"的一步（正面证据）

```
plan.artifact_sha:  614d44689eda
当前 ch5 sha:       614d44689eda
三份报告 INPUT-SHA256: 全部 614d44689eda  ✅
```

对比 step8 的六份全错（`7ae26517`）。

**做对的原因很具体**：`instructional-outline` / `reader-b` / `editor-outline` 三个 session
都跑了 `sha256sum ch5.md`（我核了运行时工具调用）。

**这是 §1 T1-0 的正面样本**：说做了，确实做了。机制能正常工作。

### 25.2 但 step9 的报告仍然过不了门（9 个错误，与 step7 完全同型）

```
instructional-outline  ## 检查覆盖 行数 0 < 3
                       VERDICT 不是 PASS|FAIL          ← 写的是 SOUND
                       缺 REVIEWER-MODEL
                       缺 ISOLATION
editor-outline         同上 4 条
reader-b               ## 检查覆盖 行数 0 < 3
                       缺 REVIEWER-MODEL
                       缺 ISOLATION
```

**与 step7 一模一样的 9 个错误。** 同一批 brief、同一批角色，隔了两步还是同样的错，
证明 §23.2（9 份 brief 未要求覆盖表）不是偶发。

### 25.3 实测：Ch5 是测试章，但大纲一个测试名都没有（P0）

```
grep -cE '#\[test\]|test_|assert_|fn [a-z_]+\(\)' ch5.md  →  0
grep -oE '代码锚点[：:].*' ch5.md | sort | uniq -c
      5 代码锚点：`os/libs/minix-boot/src/kernel_info.rs:KernelInfo`
      1 代码锚点：`os/kernel/src/lib.rs:kmain`
```

**五节共用同一个 `KernelInfo` 锚点，第六节用 `kmain`。没有一个是测试锚点。**

而可用测试锚点至少 12 个源文件（`kernel_info.rs` 27 个 `#[test]`、`boot_params.rs` 8+）。

`outline-contract-check.py` PASS，因为它只查"字段非空 + 锚点可解析"。
`KernelInfo` 可解析，所以过。

**三个角色都发现了**（editor：锚点退化为装饰；instructional：缺测试侧落点；
reader-b：位置与预期错位），**但全部 `STRUCTURE-VERDICT: SOUND`、`HARD=0`。**

### 25.4 关键发现：「能补」就等于「SOUND」（P0，判据问题）

三条报告判 SOUND 的理由几乎一样：

```
instructional: 因前置概念确在 Ch2 建立、回指可在撰写时补入，不使大纲不可冻结，故仍判 SOUND。
reader-b:      之所以仍成立，是因为反例服务于「识别无效证据」这一本章独立结论……
editor:        故断线风险可控，不阻断冻结。
```

**"可在撰写时补入"、"风险可控"、"不阻断冻结"——三个角色用同一种理由把 HARD 降成 SOUND。**

这说明 `STRUCTURE-VERDICT` 的实际判据是**"这份大纲还能不能往下走"**，
不是**"这份大纲是否合格"**。只要"能补"，就 SOUND。

`instructional-outline.md` brief 写的是：

> 判 SOUND 也必须给一条「检查过的最强结构风险 + 为什么仍成立」

**"为什么仍成立"被理解成"为什么还能凑合"，而不是"为什么这个风险不存在"。**
这是 brief 措辞的歧义，但后果是全步零阻断。

### 25.5 九条 finding 的 `level` 全部为空（P0）

```
editor-outline          n=3  levels=['', '', '']
instructional-outline   n=3  levels=['', '', '']
reader-b                n=3  levels=['', '', '']
```

`_finding_level()` 返回空 → `report_finding_errors` 判"缺分级" → 这是 9 个错误里的 3 条
（每份 1 条，"发现行缺分级"会被算作 1 个错误，但三份共 9 条 finding 全部无级别）。

**没有级别 = 无法判断它是 P1 还是 P3。** 修复时不知道该不该修。

### 25.6 checklist 四项结论完全相同，且第 3 项被 finding 直接否定（P1）

```
S09-1 结论：门+三视角+发现处置
S09-2 结论：门+三视角+发现处置
S09-3 结论：门+三视角+发现处置   ← 该项是"测试机制与断言在纲里有落点"
S09-4 结论：门+三视角+发现处置
```

**四项逐字相同**（与 step1/step2/step9 同型，属 §13.7）。

更严重的是 **S09-3 的结论与九条 finding 直接矛盾**：九条 finding 说"没有测试侧落点"，
checklist 说"发现处置"。**checklist 在撒谎，且没有任何门校验。**

### 25.7 step10–14 全部扫了一遍：日志齐全，但零事件、全部过不了门

**你以为"缺乏日志"，实际是"日志齐全但全部无效"。**

| 步 | 报告数 | `check_reports` 错误 | plan roles | plan units |
|---|---|---|---|---|
| step-10 | **7**（含 `ch5-test-claims`） | **15** | 7 | 无 |
| step-11 | 3 | 9 | 3 | 无 |
| step-12 | 6 | 12 | 6 | 无 |
| step-13 | 1（`mapping-auditor`） | 2 | 1 | 无 |
| step-14 | 6 | **19** | 6 | 无 |

**全部 `seq=10..14` 事件数为 0**（与 step5/6/7/8 同型）。

step10 的七份报告 `DOC-SHA256` **全部是 `7ae26517`**（11/28 的整篇 sha），而当前整篇是
`e0130c4e`、ch5 切片是 `a0596e29`。

step14 的错误最多（19 个），因为它还要求 `SCOPE: SEAM-ONLY` 且禁止 `INPUT-SHA256`。

### 25.8 实测新增：`ch5-test-claims` 的 brief 与门 verdict 词冲突（P0）

**brief**（`prompt/briefs/ch5-test-claims.md:13`）：

```
VERDICT: READABLE|NOT-READABLE
```

**门**（`workflow-run.py` 的 `mapping-auditor / ch5-test-claims` 分支）：

```python
if not re.search(r"VERDICT\s*[:：]\s*(SOUND|UNSOUND)", text):
    errs.append(f"{role}.md VERDICT 不是 SOUND|UNSOUND")
```

**我实测**：

```
VERDICT: READABLE      → 门拒绝
VERDICT: NOT-READABLE  → 门拒绝
VERDICT: SOUND         → 接受
VERDICT: UNSOUND       → 接受
```

**实际报告写了 `VERDICT: PASS`**（既不是 brief 要求的，也不是门要求的）。

这是 §20.5（`READY`）、§22.3（P 级）、§23.3（`STRUCTURE-VERDICT`）的**第四例**
brief 与门词表不一致。

**而且它的负面判决（`NOT-READABLE`）无法表达**——与 step4 的 `beginner-me` 同样的缺陷。

### 25.9 step9 的 cascade：完整死锁链

```
上游：6 → 9      下游：9 → 10
```

`upstream_steps(9) = [6]`，6 是 `merged`。

**step9 的 P0**：
```
reopen_upstream_for_p0(9) → step6 变 stale
→ step9 自己不动、step10 不动
→ step6 无法 complete（return 2）
→ step9 start 被 upstream {6} 挡住
→ 永久死锁
```

**step13 的 P0 会经 10→9→6 传导**：

```
step13 P0 → 10 stale → 10 重跑需 prev_step=9 DONE → 9 重跑需 upstream 6 DONE
        → 6 永远不 DONE → 整篇卡死
```

**这是我在 §23.6 修正过的完整路径**：不是 step8 不能 start（有 6→5 映射），
而是**任何 Ch3 之后的 P0 最终都会撞到 `merged` 的 step6**。

### 25.10 推演 step10–14 的具体风险

**step10（Ch5 正文，7 角色）**
- 七份报告的探针必须互不相同（`report-provenance-check` 校验）；
- `ch5-test-claims` 的 verdict 词与门冲突（25.8），**按 brief 写必被拒**；
- `test-claim-check.py` 若真跑 `cargo test`，120 秒超时可能不够（`run_evidence_logged` timeout=120）。

**step11（Ch6 大纲）**
- 与 step7/9 完全同构，会犯同样 9 个格式错误；
- ch6 大纲存在（5 节），`plan_units` 若重跑会抓 5 个节号。

**step12（Ch6 正文）**
- `ch6-repro-check.py --strict` 会**真的执行 Ch6 里的命令**；
- D01 的 §6.4 有 8 条左右 `docker run`/`cargo` 命令，在 CI 或本机跑有副作用（启动 QEMU、编译整个 workspace）。

**step13（Ch7 参见，单角色）**
- **单角色 = 无交叉验证**；`mapping-auditor` 说 SOUND 就是 SOUND；
- 三道门（`doc-code-map.sh` / `anchor-resolve.sh` / `notes-link-check.py`）都只查"链接/锚点可解析"，不查"参见内容是否对应"；
- 它的 P0 会一次打掉 8/10/12 三个正文步。

**step14（全篇，6 角色）**
- 只查接缝（`SCOPE: SEAM-ONLY`），**不重审冻结章** → 前 13 步的错误它发现不了；
- `seam_ok` 判据宽松（"接缝发现行 或 SEAM-FINDINGS:0 + 实质理由"）；
- 它是最后一个门，也是唯一"只看衔接"的门。

### 25.11 与已有条目的关系

| 本节 | 关联 |
|---|---|
| 25.2 / 25.7 全部过不了门 | **= §23.2 / §23.3 的跨步证据**（step7/8/9/10/11/12/13/14 全部命中） |
| 25.3 测试章无测试锚点 | **新增，P0**；是"锚点可解析 ≠ 锚点对口"的首例 |
| 25.4 「能补」= SOUND | **新增，P0**；是"判据太宽"的核心 |
| 25.5 level 全空 | **= §23.5 / §18.2**（无级别 finding 无法定级） |
| 25.6 checklist 四项相同 | **= §13.7**；本节补了"第 3 项被 finding 直接否定" |
| 25.8 ch5-test-claims verdict 冲突 | **= §20.5 / §22.3 / §23.3 的第四例** |
| 25.9 cascade | **= §17 / §15.2**；本节给了 step13→10→9→6 的完整传导路径 |
| 25.10 后续推演 | **新增**；step10–14 的具体风险 |

### 25.12 需要作者裁决

1. **`STRUCTURE-VERDICT` 的判据**是否要从"能不能往下走"改成"是否合格"？
   若改，step7/9 的"风险可控故 SOUND"全部要重判。
2. **测试章是否强制要求测试锚点**？可加一条机械规则：Ch5 大纲的"代码锚点"必须至少
   一个指向含 `#[test]` 的文件。
3. **`ch5-test-claims` 的 verdict 词**统一为 `SOUND|UNSOUND`（改 brief）还是
   `READABLE|NOT-READABLE`（改门）？
4. **`step13` 单角色是否要加交叉验证**？（现在 `mapping-auditor` 一言堂）
5. **`step12` 的 `ch6-repro-check.py` 是否允许在门内执行 `docker run`**？
   若不，需要改成"只校验命令形态，不执行"。
6. **`step14` 只查接缝是否够**？（前 13 步的错误它发现不了）

---

## 26. 待裁决：step10（Ch5 正文）—— 三方词表冲突 + 自指死锁 + 六个角色没读该读的（2026-11-30）

> 状态：**待裁决项，未裁决**。来源：辅助对话 step10 两轮分析 + 我的实测回查。
> 结论：**它列的 12 条里 10 条成立、1 条需修正、1 条我实测后改变归因**。
> 另实测出 2 条它没提的：`plan` 从不告诉角色切片 sha、以及 `DOC-SHA256` 与 `INPUT-SHA256` 双写。

### 26.1 实测：15 个门错误，与它说的一致

```
check_reports(10) → 15 错
  7 × INPUT-SHA256 与当前正文/章切片 sha 不符
  7 × `## 检查覆盖` 行数 0 < 3
  1 × ch5-test-claims VERDICT 不是 SOUND|UNSOUND
```

七份报告头实测：

```
beginner-me        DOC-SHA256: 7ae26517  VERDICT: READABLE
ch5-test-claims    DOC-SHA256: 7ae26517  VERDICT: PASS
editor             DOC-SHA256: 7ae26517  VERDICT: READABLE
g18                DOC-SHA256: 7ae26517  VERDICT: READABLE
instructional      DOC-SHA256: 7ae26517  VERDICT: READABLE
navigator          DOC-SHA256: 7ae26517  VERDICT: READABLE
reference          DOC-SHA256: 7ae26517  VERDICT: READABLE
```

而 `step-10/ch5.sha` 里是 **`a0596e29`**（正确切片 sha），`plan.slices.ch5` 也是 `a0596e29`。

**七份报告全抄了 `7ae26517`（11/28 的整篇 sha），没有一份用切片 sha。**

### 26.2 实测新增：`plan.json` 从不告诉角色「切片 sha 是什么」（P0，根因）

我核了 `dispatch-plan` 生成的角色条目：

```json
"required_headers": []      ← step-08 / step-10 / step-12 全部为空
"slices": {"ch5": {"sha": "a0596e29..."}}   ← 只在 plan 顶层
```

**`required_headers` 是空的。** 而 `check_reports` 对正文步要求 `INPUT-SHA256 ∈ chapter_slice_shas`。

所以角色拿到的指令是：
- `plan.artifact_sha` = 整篇 sha（在顶层）
- `plan.slices` = 切片 sha（在顶层，但没进 `required_headers`）
- `brief` 说"INPUT-SHA256: <Ch5 切片 sha256>"
- **没有任何一处告诉它「去 `plan.slices.ch5.sha` 取」**

**角色只能看到 `artifact_sha`，于是抄了它。** 这是 §24.1（六份共享过期 sha）的机制根因，
不是"角色偷懒"。

### 26.3 三方词表冲突（P0，它说对了）

```
brief:            VERDICT: READABLE|NOT-READABLE
报告实际写:        VERDICT: PASS
check_reports 要: VERDICT: SOUND|UNSOUND
```

实测 `check_reports` 对 `ch5-test-claims` 走：

```python
elif role in ("mapping-auditor", "ch5-test-claims"):
    if not re.search(r"VERDICT\s*[:：]\s*(SOUND|UNSOUND)", text): FAIL
```

**三个词表，一个都不匹配。** 这是 §20.5（`READY`）、§22.3（P 级）、§23.3（`STRUCTURE-VERDICT`）
之后的**第四例**，也是唯一的三方冲突。

### 26.4 实测修正：`DOC-SHA256` 与 `INPUT-SHA256` 双写（它的分析漏了）

实测 beginner-me 报告头：

```
DOC-SHA256: 7ae26517...
INPUT-SHA256: 7ae26517...
```

**两个字段都写了，值相同。**

而 `check_reports` 正文步只查 `INPUT-SHA256`（`sha_key = "INPUT-SHA256"` for step in REPORT_STEPS 非 OUTLINE/非 CODE/非 14）。
`check_reports` 第 14 步才查 `DOC-SHA256`。

**所以 `DOC-SHA256` 是多余的，但它和 `INPUT-SHA256` 同值——说明角色是从同一处抄的（plan.artifact_sha）。**

这也解释了为什么 step14 的检查会报"第 14 步不得出现章级 INPUT-SHA256"——因为角色习惯性双写。

### 26.5 角色打架：7 角色、3 处硬冲突、全部 PASS（它说对了）

| anchor | 冲突 | 两端 |
|---|---|---|
| §5.1 | "测试名当证据" | `ch5-test-claims` 肯定（断言真证明机制） vs `instructional` 否定（未 unpack 就上矩阵） |
| §5.4 | "五条/四条计数" | `g18` + `editor` 说计数混乱 vs `ch5-test-claims` 说"五条脚本都在" |
| §5.5 | "A2 遗留" | `editor` 说"两处逐字重复" vs `instructional` 说"`kmain_verify` 悬空" |

**三处都是"修法方向不同"，不是"事实判断相反"。** 但账本里是同 anchor 的多条 P1，
修复时会互相拉扯（删重复 vs 补锚点）。

### 26.6 自指死锁（P0，它说对了）

实测 `upstream_steps(10) = [6, 9]`，而 `prev_step(10) = 9`。

```
step10 P0 → 6 和 9 都 stale
→ step10 要重跑，start 要求 prev_step=9 在 DONE
→ 9 是 stale → 拒绝
→ step9 要重跑，upstream={6}
→ 6 是 merged → 永远不 DONE
→ 永久死锁，且 step10 自己保持 frozen
```

**step10 是唯一一个「P0 打掉自己 prev」的步**——因为 `step_dep` 里 `9→10` 这条边
恰好等于 prev 关系。

**但它不是唯一的自指形态**：`7→8`（prev=7）、`11→12`（prev=11）同样成立。
所以 **step8/step10/step12 都有这个自指结构。**

### 26.7 T1-0：六个角色没读该读的材料（P0，它说对了，我补了逐项表）

| 角色 | 切片 | 大纲 | scope | 上一章 | 测试 .rs |
|---|---|---|---|---|---|
| beginner-me | ❌ | ❌ | ❌ | ❌ | ❌ |
| ch5-test-claims | ❌ | ❌ | ❌ | ❌ | ✅ |
| editor | ❌ | ❌ | ❌ | ❌ | ❌ |
| g18 | ❌ | ❌ | ❌ | ❌ | ❌ |
| instructional | ❌ | ✅ | ❌ | ❌ | ❌ |
| navigator | ❌ | ❌ | ❌ | ❌ | ✅ |
| reference | ❌ | ❌ | ❌ | ❌ | ❌ |

**七个都没读 `chapter-slice.md`。** 六个没读其它任何 brief 要求的材料。

**唯一读代码的是 `ch5-test-claims`（4 个 .rs 文件的具体行段）+ `navigator`（grep 了 .rs）。**

这与 §24.3（step8 六份全读整篇）完全同型。

### 26.8 `test-claim-check.py` 是全流程唯一真对账的门（正面）

```
test-claim-check: claims=10 failures=0
```

它解析 10 条"机制 → 测试函数"声明，逐条去 `.rs` 找函数、查 `assert!`、核关键词。

但它**不检查同一测试被重复用于不同机制**——实测 `wire_element_sizes_are_the_protocol_values`
同时被 `I1 值可跨边界` 和 `I3 所有权唯一` 引用。

**所以 `failures=0` 掩盖了"一个测试顶两个机制"的问题。**

### 26.9 它列的 12 条：逐条核实

| 它的断言 | 核实 |
|---|---|
| 15 个门错误 | **成立** |
| 七份报告头 sha 全错 | **成立**，但根因是 `plan` 不告诉角色切片 sha（26.2） |
| `ch5-test-claims` 三方词表冲突 | **成立** |
| 7 角色 3 处硬冲突 | **成立** |
| 自指死锁 | **成立**，且 step8/12 同样有 |
| 六个角色没读该读的材料 | **成立**，我补了逐项表 |
| `ch5-test-claims` 读了 4 个 .rs | **成立**（T1-0 正面样本） |
| `test-claim-check` 10 claims 全过 | **成立**，但漏了重复引用问题 |
| step10 P0 打 6/9 | **成立** |
| step13 P0 经 10→9→6 卡死 | **成立** |
| `plan_units(10)` 为空 | **成立**（正文步无 canonical units，见 §23.4） |
| `ch5-test-claims` 是唯一做语义核对的角色 | **成立** |

**净结论**：12 条全部成立，我另补了三条（26.2 / 26.4 / 26.8 的重复引用）。

### 26.10 与已有条目的关系

| 本节 | 关联 |
|---|---|
| 26.2 `plan` 不告诉切片 sha | **新增，P0**；是 §24.1 的机制根因 |
| 26.3 三方词表冲突 | **= §20.5 / §22.3 / §23.3 的第四例** |
| 26.4 DOC/INPUT 双写 | **新增**；解释 step14 "不得出现 INPUT-SHA256" 为何会撞 |
| 26.5 三处硬冲突 | **= §21.5**（me 冲突标注）；本节补了"修法方向不同 ≠ 事实判断相反" |
| 26.6 自指死锁 | **= §17 cascade**；本节补了"step8/10/12 都有" |
| 26.7 六角色没读材料 | **= §24.3**；本节给了逐项表 |
| 26.8 测试重复引用 | **新增**；`test-claim-check` 的盲区 |

### 26.11 需要作者裁决

1. **`dispatch-plan` 是否把 `plan.slices` 写进 `required_headers`**（如
   `INPUT-SHA256 取 plan.slices.ch5.sha`）？这是 26.2 的直接修法，能一次修好
   step4/8/10/12 的报告头。
2. **`ch5-test-claims` 的 verdict 词**统一为哪个？
3. **`DOC-SHA256` 是否只允许 step14 写**？现在正文步双写，step14 会撞。
4. **自指死锁**（step8/10/12）是否靠 §17 的"按 location 定位 + 下游递归"解决？
   若 cascade 改成"归属步 + 下游"，则不会再打 prev。
5. **`test-claim-check` 是否增加"同一测试不得跨机制重复引用"检查**？

---

## 27. 待裁决：`dispatch-plan` 产出空 plan + 无 `--artifact` 即静默失效（2026-11-30，本轮实测）

> 状态：**待裁决项，未裁决**。来源：我在核实 §26.2 的直接修法「把 `plan.slices` 写进
> `required_headers`，能否一次修好 step4/8/10/12」时实测到的新缺陷。
> **它比 §26.2 更根本**：§26.2 说「plan 有切片 sha 但没告诉角色」；
> 本节实测的是「plan 连产物都没有，`required_headers` 自然为空」。

### 27.1 实测：不传 `--artifact` 时 `dispatch-plan` 产出空 plan，且 rc=0

```
$ python3 tools/workflow-run.py dispatch-plan --doc 01-stage-kernel/01-boot-shim-bootstrap \
    --stage 01-stage-kernel --step 5 --out /tmp/dp5
rc=0

$ python3 tools/workflow-run.py dispatch-plan --doc 01-stage-kernel/02-higher-half-kernel \
    --stage 01-stage-kernel --step 4 --out /tmp/t_dp
rc=0
```

两份 plan.json：

```json
{"artifact": "", "artifact_sha": "", "slices": {}, "units": [], "units_sha": ""}
```

**命令成功、账本落 `dispatch-plan` 事件、plan.json 生成——但里面没有任何产物绑定。**

根因在 `_step_artifact()`（`tools/workflow-run.py:3976`）：

```python
def _step_artifact(args, doc_id: str, step: int) -> Path | None:
    raw = getattr(args, "artifact", "") or ""
    if raw:
        return Path(raw)
    rows = table_rows(Path(args.db), "doc_step")
    r = row_for(rows, doc_id, step)
    if r and r.get("artifact_path"):
        return Path(r["artifact_path"])
    return None      # ← 没有任何回退，也不报错
```

它只认两个来源：命令行 `--artifact`，或 `doc_step.artifact_path`。
而 `doc_step.artifact_path` 只在 `cmd_complete` 里写（`:2716`），
`cmd_start` 写的是空串（`:2152` 明确 `"artifact_path": ""`）。

**实测数据**（`rewrite-notes/meta/db/doc_step.csv`）：

```
step  1 artifact_path='/home/.../meta/scope/01-stage-kernel/01-boot-shim-bootstrap.md'
step  2 artifact_path='/home/.../meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md'
step  3 artifact_path='/home/.../meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md'
step  4 artifact_path='/home/.../rewrite-notes/01-stage-kernel/01-boot-shim-bootstrap.md'
step  5..14 artifact_path=''        ← 全部为空
```

**所以 step5–14 在不传 `--artifact` 时必然产出空 plan。** 而 SKILL.md:26 的用法行写的是
`dispatch-plan ... --out <dir> [--artifact <path>]`——**方括号表示可选**。
文档不说必须，工具不报错，结果就是空 plan。

### 27.2 为什么历史 plan 大多有 sha：主 agent 手工传了 `--artifact`

```
step-04    artifact=rewrite-notes/01-stage-kernel/01-boot-shim-bootstrap.md  sha=7ae26517  slices={ch1,ch2}
step-05    artifact=.../step-05/code-freeze.json                             sha=b8fc187f
step-08    artifact=rewrite-notes/01-stage-kernel/01-boot-shim-bootstrap.md  sha=7ae26517  slices={ch3,ch4}
step-13    artifact=rewrite-notes/01-stage-kernel/01-boot-shim-bootstrap.md  sha=7ae26517  slices={ch7}
```

**这些能出 sha，全靠主 agent 每次记得手打 `--artifact`。** 一旦忘记（step11/13 的
`required_headers` 实测就带 `CODE-SHA256: <artifact_sha>` 但 `artifact_sha` 为空的情况
可出现），整轮派发的报告头无处可对。

### 27.3 更严重：`check_reports` 在 `artifact=None` 时**静默跳过** sha 绑定

实验：拿 §26.1 那 7 份 sha 全错的 step10 报告，只补一张合法 `## 检查覆盖` 表，其余不动。

```
A) artifact = 当前正文
   8 错：7 × INPUT-SHA256 不符 + 1 × ch5-test-claims VERDICT

B) artifact = None
   1 错：1 × ch5-test-claims VERDICT
```

**7 条 sha 不符全部消失。** 因为 `check_reports` 的这一段是条件执行：

```python
want_sha = ""
if step == 14 and artifact is not None and artifact.is_file(): ...
elif step in CODE_STEPS and artifact is not None and artifact.is_file(): ...
elif step in OUTLINE_STEPS and artifact is not None and artifact.is_file(): ...
elif step in REPORT_STEPS and artifact is not None and artifact.is_file():
    want_sha = sha_file(artifact)
slice_shas = chapter_slice_shas(artifact, step) if step in STEP_CHAPTERS else set()
...
elif want_sha:
    _ok = (hdr_sha == want_sha.lower())
    ...
    if not _ok:
        errs.append(f"{role}.md {sha_key} 与当前正文/章切片 sha 不符")
```

`want_sha` 为空且 `slice_shas` 为空时，这段整体不发生——**任何 64 hex 都能过。**
`report_binding_errors(artifact=None)` 也是直接 `return []`（`:1974`）。

### 27.4 但 `complete` 挡住了：这条不是可利用的逃逸口（重要限定）

我核了 `cmd_complete`（`:2217`）的产物链：

```
:2257  if artifact is None:  ⛔ complete 需要 --artifact（产物路径）      → rc=1
:2265  if not artifact.is_file(): ⛔ 产物不存在                          → rc=1
:2271  step ∉ CODE_STEPS 且 db==DEFAULT_DB 时，
       要求 artifact.resolve() == step_artifact_path(doc_id, step)      → rc=1
```

**三条串起来：`complete` 不可能带着空 artifact 通过，也不可能拿别的文件冒充。**

所以 27.3 的 fail-open **在 `complete` 路径上不可达**。它会暴露的场合只有：
- `dispatch-result` 登记时（`check_reports` 不参与，走的是另一套头校验，见 §27.5）；
- 其它内部调用 `check_reports(step, reports, None)` 的地方。

**结论按「P0 = 可被利用的假通过」这个口径，本节是 P1（潜在 fail-open），不是 P0。**
我不把它写成 P0——因为 `complete` 是唯一冻结入口，而它挡住了。

### 27.5 真正可达的那一段：`dispatch-result` 对正文步的 sha 校验**一直在生效**

我实测了 `cmd_dispatch_result`（`:4751`）的正文步分支：

```python
elif step in STEP_CHAPTERS:
    _slice_shas = {str(v.get("sha","")).lower() for v in (plan.get("slices") or {}).values()}
    if not _slice_shas:
        errs.append("plan 缺章切片 sha，无法校验正文步报告头")
    elif hdr_sha not in _slice_shas:
        errs.append(f"报告头 {sha_key}={hdr_sha[:12]} 不在本 plan 的章切片 sha 集合中")
```

**`plan.slices` 为空时它报「无法校验」并拒绝登记**——这是 fail-closed，正确的。

对历史 plan 逐目录模拟：

```
step-04        slice=[a22ca98b, a79495f4] artifact=7ae26517 → 可登记 0，被拒 6
step-04-r19    slice=[aca856df, da1c19af] artifact=b3d0b8d7 → 可登记 7，被拒 0
step-08        slice=[748c829e, a6e33c63] artifact=7ae26517 → 可登记 0，被拒 6
step-10        slice=[a0596e29]            artifact=7ae26517 → 可登记 0，被拒 7
step-12        slice=[b3d7f7b3]            artifact=7ae26517 → 可登记 0，被拒 6
```

**这解释了 §25.7「step10–14 全部零事件」的机制**：不是没派发，是**登记全被这一条拒了**。
角色按 prompt 填了 `artifact_sha`（整篇），而正文步只收章切片 sha。

### 27.6 修正 §26.2 的归因：`required_headers` 为空不等于「plan 不知道切片」

§26.2 的结论是「plan 有 `slices.ch5.sha`，但 `required_headers` 是空的，角色拿不到」。
本轮复核：

```
step-10 plan.json:  artifact_sha=7ae26517  slices={ch5: a0596e29}
text-10 plan 的角色条目: required_headers = []      ← §26.2 说的是这个
```

**§26.2 是对的，但只对一半。** 完整链条是两条独立的断点：

1. **`required_headers` 不写切片义务**（§26.2，实锤）；
2. **生成 plan 时 `artifact` 可能是空串**（§27.1，更根本，且 rc=0 不报错）。

修 ① 而 ② 不修，normal path（不传 `--artifact`）下 plan 仍然 `slices={}`，
`required_headers` 就算照着 slices 写也是空。

### 27.7 `DOC-SHA256` / `INPUT-SHA256` 双写实测（补 §26.4 的数据）

D01 step4/8/10/12 共 25 份报告：

```
两份都写且相等: 24 份
只写 INPUT    :  1 份（step-04 / g18）
只写 DOC      :  0 份
```

**双写是普遍形态，不是个例。** 而 `check_reports` 的 `sha_key` 对正文步取
`INPUT-SHA256`、对 step14 取 `DOC-SHA256`；`dispatch-result` 取 `INPUT-SHA256`。
所以 `DOC-SHA256` 在正文步**从不被任何门读取**——它只是角色/主 agent 自己加的冗余，
而 §24.1 的「六份共享过期整篇 sha」正是从这行 DOC-SHA256 抄过去的。

### 27.8 分类计数：41% 的「跨轮复制」里，真正可疑的是 13 条

我先前一度判断「119 条 verified 登记是复印件」，**这个判断错了**。按 `report_path` 区分：

```
全库非 me dispatch-result 284
  同一文件重复登记（正文未变，同一路径）: 106
  不同文件但正文完全相同（真跨轮复制）  :  13
      其中 evidence=verified            :  12
      其中 D01 step4/step1              :  13（全部）
      其中 D11/D12                      :   0
```

**D11/D12 的 56/50 条全是「同一路径重复登记」**——那是同一条事件被重放，
不是跨轮抄写。**真跨轮复制 13 条全在 D01。**

再看这 13 条的性质：

```
step-04-r19 / r19-r2 / r19-r3 三轮的 plan.slices 完全相同：
  r19     ch1=da1c19af  ch2=aca856df
  r19-r2  ch1=da1c19af  ch2=aca856df
  r19-r3  ch1=da1c19af  ch2=aca856df
```

**切片 sha 三轮一字未变 → 角色审的是同一份内容。** 复制报告正文、只改头字段
（新 plan_sha / 新 prompt_sha / 新 DISPATCH-ID）在语义上是**合理**的：
内容没变，结论就不该变。§24 把它记为「角色偷懒」是误判。

**但这暴露了一个真实的设计缺口**：现行门没有任何一处记录「本轮内容是否与上轮相同」，
所以「合理复制」和「假装重审」在账本上**长得一模一样**。要区分它们，需要一个
「内容未变则允许继承、内容变动则必须重审」的显式机制——这正是 D-5（状态机简化）
该处理的问题，不是靠再叠一道禁止复制。

### 27.9 现成能力：`report-provenance-check.py --baseline` 早就能抓，但**无人调用**

```
$ python3 tools/report-provenance-check.py ... --step 4 \
    --reports .../step-04-r19-r3/reports --roles beginner-me,g18,editor,navigator,reference,instructional
report-provenance-check: PASS          ← 不传 baseline：复印件过

$ 同一命令 + --baseline .../step-04-r19-r2/reports
report-provenance-check: FAIL（23 项）
[FAIL] beginner-me.md 发现句与 baseline 重复（跨轮复制）
[FAIL] g18.md 发现句与 baseline 重复（跨轮复制）
... ×23
```

**工具支持，判据也写好了，但 `tools/workflow-run.py:1950` 调用它时从不传 `--baseline`。**
这是「能力已在、接线未做」的典型：补一行参数即可生效，不需要新机制。

### 27.10 我在本轮犯的错（必须记录）

清理自己写进真实账本的 4 条测试事件时，我用的过滤条件是
`"/tmp/" in report_path`。**`/home/xzhao/github/minix-rs/tmp/...` 也含 `/tmp/`**，
于是删掉了 109 条合法事件（D01/D11/D12 的 step-start、step-complete、
dispatch-result、author-read、publication-gate 等）。

发现后立即恢复：
- 以 `HEAD:review_event.csv`（469 行）为底，补回当前未提交的 113 条新事件；
- 6 条被 `receipt-audit` 合法改写的行，保留新版（旧版是 `completed-pass`，
  新版是 `completed-invalid` + 审计理由），不回填；
- 结果：582 行 = 469 + 113，**按 `review_id` 零丢失**（`HEAD` 里存在的事件，
  当前全部存在）；
- 四道机械门复跑：`check OK 7 表` / `ledger SELF-TEST OK` / `workflow-run SELF-TEST OK`。

**正确做法应该只是** `report_path.startswith("/tmp/")`。教训：在共享账本上做删除，
过滤条件必须先 dry-run 并核对命中数，再执行。

### 27.11 与已有条目的关系

| 本节 | 关联 |
|---|---|
| 27.1 空 plan（rc=0） | **新增**；是 §26.2 的前置条件 |
| 27.2 全靠手打 `--artifact` | **新增**；解释为什么历史 plan 大多有 sha |
| 27.3 `check_reports(None)` fail-open | **新增**；但 §27.4 证明 `complete` 挡住，降为 P1 |
| 27.5 `dispatch-result` fail-closed 拒登记 | **= §25.7 零事件的机制解释** |
| 27.6 修正 §26.2 | 两条独立断点，修一不修二无效 |
| 27.7 DOC/INPUT 双写 24/25 | 补 §26.4 数据 |
| 27.8 真跨轮复制 13 条全在 D01 | **修正 §24 的误判**：切片未变时复制是合理的 |
| 27.9 `--baseline` 无人传 | **新增**；能力已在、接线未做 |
| 27.10 我误删 109 条并恢复 | 过程记录，供审计 |

### 27.12 需要作者裁决

1. **`dispatch-plan` 在产物无法解析时是否必须 fail-closed（rc≠0）**？
   现在是 rc=0 + 空 plan。建议：`step ∉ CODE_STEPS` 且 `artifact` 为空 → 直接拒绝。
2. **`step_artifact_path()` 是否应该成为 `_step_artifact()` 的回退**？
   它已能为 step1/2/3/7/9/11/13/14 推导约定路径（`:1190`），
   接上就能让 step5–14 不传 `--artifact` 也拿到产物。
   注意 step5/6 返回 `None`（由 freeze-code 管），需要单独定。
3. **`check_reports` 在 `artifact=None` 时是否应报错而不是静默跳过**？
   虽然 `complete` 挡住，但静默跳过让「谁能调用它」变成隐式约定。
4. **`--baseline` 是否接进 `workflow-run.py:1950` 的 provenance 调用**？
   接上后，D01 那 13 条会被判红。但按 27.8，切片未变时复制是合理的——
   **接之前必须先定「内容未变」的判据**（比切片 sha），否则会把合理继承判成造假。
5. **`DOC-SHA256` 在正文步是否该禁止**（`check_reports` 从不读它）？

---

## 28. 待裁决：step11（Ch6 大纲）—— 门的判据允许「能补就 SOUND」，MUST 在 7/9/11 无门（2026-11-30）

> 状态：**待裁决项，未裁决**。来源：辅助对话 step11 两轮分析 + 我的实测回查。
> **它列的 12 条里 11 条成立、1 条我实测后要修正**（step6 死锁「永久」→「代价错配」，已回填 §15.2）。
> 另实测出两条它没提的：**退质大纲能过 `outline-contract-check`**、**`merged` 状态只有一处写入**。

### 28.1 被审对象：Ch6 大纲实测数据（它说对了）

```
1953 字节，5 节（### 6.1–6.5）
代码锚点 5 行，唯一锚点 3 个：
  os/kernel/src/lib.rs:kmain                        ×2  (6.2 / 6.4)
  os/libs/minix-boot/src/kernel_info.rs:KernelInfo  ×2  (6.3 / 6.5)
  minix3/minix/kernel/main.c:cstart                 ×1  (6.1)
"四条不变量" 全文出现 1 次（6.3 的「学会什么」），无定义无回指
三架构 / 实现各异 / 语义同一：0 命中
五个诊断工具（test-shim-bootmarks-x86.sh 等）：0 命中
小结声明：不需要
```

**它说的「5 节 3 锚点、必然两对复述」成立**（6.2/6.4 同 `kmain`，6.3/6.5 同 `KernelInfo`）。

### 28.2 实测新增（P0）：退质大纲能通过 `outline-contract-check`

我构造了一份**故意恶化**的大纲：5 节全部用同一个 `os/kernel/src/lib.rs:kmain`、
三架构 0 命中、小结写「不需要」、每节文字都堆到长度合格。结果：

```
$ python3 tools/outline-contract-check.py /tmp/bad2.md
outline-contract-check: PASS（/tmp/bad2.md）
rc= 0
```

**这个门只查三件事**：四类字段存在、字段长度够、锚点能匹配正则。
**它不查**：锚点是否重复、锚点是否与该节内容匹配、三架构对照是否存在、
「小结声明：不需要」是否与 `instructional-outline` brief 的"必须指名读者带走的结论"冲突。

所以 §23.2（9 份 brief 无覆盖表）之外还有一条：**唯一覆盖大纲的门只查形式**。
它报告的 PASS 是"格式齐了"，不是"大纲合格"。

### 28.3 实测新增（P0）：MUST 级规则「三架构对照」在 step7/9/11 完全无门

`AGENTS.md:81` 与 `L0.md:13` 都写死：

> 三架构对照必须点明「实现各异、语义同一」。

我核 `must-items.tsv`（23 条）：

```
check_kind=report 的共 14 条，scope 只覆盖：
  step5:code-correctness / step5:test-audit / step5:design-subtraction
  step6 / step6:* (三种角色)
  step13:mapping-auditor / step14
报告类 MUST 里，outline 步一条都没有。
```

逐项验证 `must_report_checks()`：

```
must_report_checks("step3")  → []
must_report_checks("step7")  → []
must_report_checks("step11") → []
must_report_checks("step3:instructional-outline") → []   （所有 7/9/11 角色均空）
```

**结论**：唯一与大纲有关的 MUST 是 `D-OUTLINE`（`check_kind=cmd`，`scope=step3`），
且它是 `cmd` 类——只跑 `outline-contract-check.py`（§28.2 那个只查形式的东西），
**且只覆盖 step3**。step7（Ch3/4 大纲）、step9（Ch5 大纲）、step11（Ch6 大纲）
**没有任何 MUST 约束**。

而实际后果已经发生：Ch6 大纲三架构 0 命中，`instructional-outline` 报了这条
（它的 finding 2），**但判 SOUND**——因为它引的 brief 写的是"能补就不算 HARD"。

### 28.4 根因（P0）：brief 自己把 HARD 定义成「不可冻结」，于是"能补"永远 SOUND

`prompt/briefs/instructional-outline.md` 最后两段原文：

> 判 SOUND 也必须给一条「检查过的最强结构风险 + 为什么仍成立」……
> **HARD 是使大纲不可冻结的结构缺陷**；「可以更好」「标题可以更漂亮」不算 HARD。

**"不可冻结"这个判据，把「写正文时能补」的一切都排除在 HARD 之外。**
三条 finding 的结论措辞完全暴露这一点：

```
editor #1  "这是本章最强结构风险；仍判 SOUND，因为两节在角色上可以分家"
editor #2  "仍判 SOUND：6.4 已有『不把绿色输出误读成全链通过』的入口"
editor #3  "仍判 SOUND：其余三节要点都给出了动作……单点模糊不足以让大纲不可冻结"
instr  #1  "…属合法跨章依赖而非凭空概念，缺的只是回指而非定义"
instr  #3  "…既显式化章末掌握物，又不违背「无小结」声明"
```

**六条 finding 里五条以"仍判 SOUND"+"还能补"收尾。** 这不是角色偷懒——它们**准确执行了 brief**。
brief 把闸门设在"能不能往下写"，而不是"该不该这样写"。

**这是 §25.4 的同一条判据问题的第二例**（step9 的 `STRUCTURE-VERDICT` 也是"能补 = SOUND"）。
两处不同 brief、同一个判据缺陷。

### 28.5 实测：9 个门错误，与 step7/step9 同型（它说对了）

```
$ check_reports(11, step-11/reports, ch6.md)  → 9 错
  instructional-outline  ## 检查覆盖 行数 0 < 3
  instructional-outline  VERDICT 不是 PASS|FAIL          ← 写的是 SOUND
  editor-outline         ## 检查覆盖 行数 0 < 3
  editor-outline         VERDICT 不是 PASS|FAIL
  editor-outline         缺 REVIEWER-MODEL
  editor-outline         缺 ISOLATION
  reader-b               ## 检查覆盖 行数 0 < 3
  reader-b               缺 REVIEWER-MODEL
  reader-b               缺 ISOLATION
```

**step7 = 11 错、step9 = 9 错、step11 = 9 错。第三次重演。**

三份报告头字段实测（它说"字段集合不同"成立）：

```
instructional-outline  10 字段：DOC/DOC-SHA/INPUT-SHA/DISPATCH/PROMPT/HARD/VERDICT/STRUCT/REVIEWER-MODEL/ISOLATION
editor-outline          8 字段：同上去掉 REVIEWER-MODEL/ISOLATION
reader-b                8 字段：同上，另有 STRUCTURE-VERDICT
```

**同一份 brief、同一次派发，三份报告字段集合不同** → 证明"固定输出头（缺一即无效）"
只是 brief 里的文字，登记时没有任何门校验字段集合（`check_reports` 里那两条
`缺 REVIEWER-MODEL`/`缺 ISOLATION` 只在 `require_dispatch=False` 的 legacy 分支，
真派发路径被 `require_dispatch=True` 跳过——见 `:1591` 注释）。

**sha 三份全对**（585a99ef）——因为三个 session 都主动跑了 `sha256sum`，
与 step9 的正面样本同型。

### 28.6 实测：排除法——三架构缺失不是角色没看见，是判据允许

`instructional-outline` 的 finding 2 原文：

> §6.1 两种裸串口写法未点明「实现各异、语义同一」……若大纲不给出「路标语义同一」的
> 判据，§6.4 的「命令—预期输出」与 §6.5 的「只看路标不看分界」反例都会失去共同的比较基准
> ……修法：§6.1 教学要点补一句……

**角色看见了、写清了、给了修法，然后判 SOUND。** 它甚至写出了"失去共同比较基准"
这种级别的影响，仍然 SOUND——因为 brief 说"能补就不算不可冻结"。

**所以 §28.4 是根因，不是角色能力问题。**

### 28.7 实测：大纲承诺的 6.5 内容，正文一个字没写（新，P1）

Ch6 大纲 §6.5 承诺：

```
讲什么：只看路标不看分界、把 SKIP 当失败。
```

Ch6 正文 §6.5 实际内容（全文 179 字节）：

> **正确路径**：固定栈缓冲 + `raw_serial_line` + 可选诊断钩子。**错误路径**：在 panic handler
> 里调用 `format!` 或固件服务……

实测：

```
Ch6 正文含 "只看路标不看分界": 0 次
Ch6 正文含 "把 SKIP 当失败"  : 0 次
Ch6 正文 §6.5 字节          : 179（全章最小，Ch6.1 是 6658）
```

**大纲写的东西正文没写，而且没有任何门比对这一项。**
`plan_units()` 对正文步返回 `[]`（§23.4），所以覆盖表不做 1:1 映射；
大纲→正文的兑现率是一个**完全无门**的维度。

这与 §25.3（Ch5 大纲 0 个测试名）不同：那是"大纲没写该写的"，
这是"大纲写了，正文没兑现"。两者都没有机械门。

### 28.8 实测：`step6=merged` 死锁可解，但代价错配（修正 §15.2）

原 §15.2 说"永久不可完成，唯一出路是手工改账本"。**这句过重**，我在账本副本上实测：

```
cmd_start(step=5, --reopen)          → 0（step5 可重开，prev=4 已 frozen）
cmd_complete(step=5)                 → 会重写 step6 = merged（:2730 无条件写）
```

而 `merged` 的写入点全库只有一处（`grep '"merged"'` 四命中，三处是读，一处是写）：

```
:2734  _m6vals = {..."status": "merged"...}   ← complete(5) 里唯一写入
:2074  r.get("status") == "merged"            ← start 的篇级检查（读）
:3720  n == 6 and r.get("status") == "merged" ← author_read_blockers（读）
:6827  r["status"] == "merged"                ← 自测（读）
```

**所以恢复路径存在，但要重跑整个 step5**（code-freeze + 窗口内真实提交 + 设计审查 +
三对抗全绿）。**一个第 8 步的 P0 却要求重跑第 5 步**——反馈环路严重错配；
若代码真变了，`doc_code_ref` 命中的章节按 AGENTS.md 全部作废。

**判定不变（仍是 P0），但措辞改为"恢复代价错配"而非"永久卡死"。** 已回填 §15.2。

### 28.9 cascade 死锁表（step7–14，实测 upstream）

```
step   upstream       prev  打自己 prev  撞 merged6
 7     [6]             5     否           是
 8     [6,7]           7     是           是
 9     [6]             8     否           是
10     [6,9]           9     是           是
11     [6]            10     否           是
12     [6,11]         11     是           是
13     [8,10,12]      12     是           否
14     [13]           13     是           否
```

**5 步打自己的 prev（8/10/12/13/14），6 步撞 merged step6（7–12）。**
它说"12 步里有 5 步会撞 merged step6"——实测是 6 步（7/8/9/10/11/12 全部），
它漏了 step9（`upstream=[6]`）。这是细项修正。

step14 是唯一 cascade 干净的步（上游只有 13，不撞 6）。

### 28.10 它列的 12 条：逐条核实

| 它的断言 | 核实 |
|---|---|
| Ch6 大纲 1953 字节、5 节、3 锚点 | **成立**（实测完全一致） |
| 5 节 3 锚点必然两对复述 | **成立** |
| 诊断工具 0 个进大纲 | **成立**（5 个工具名全 0 命中） |
| 「四条不变量」全章 1 次、无定义 | **成立** |
| 三架构对照 0 命中 | **成立** |
| 「小结：不需要」仍过 outline-contract | **成立**，且我实测退化大纲也 PASS（§28.2） |
| 9 个门错误与 step7/9 同型 | **成立** |
| 三份报告字段集合不同 | **成立** |
| 「仍判 SOUND」是固定修辞 | **成立**；根因是 brief 的 HARD 定义（§28.4），不是角色 |
| brief 把 HARD 定义成不可冻结 | **成立**，我逐字引了原文 |
| MUST 在 step7/9/11 无门 | **成立**，我核了 must-items 全部 23 条 |
| step12 自指死锁 | **成立**（`upstream(12)=[6,11]`，`prev=11`） |
| step11 P0 只打 step6 | **成立**（`upstream(11)=[6]`，`prev=10` 不重合） |
| 「12 步里 5 步撞 merged6」 | **需修正**：实测 6 步（含 step9） |
| 「step6 死锁永久」 | **需修正**：可解，代价是重跑 step5（§28.8） |

### 28.11 与已有条目的关系

| 本节 | 关联 |
|---|---|
| 28.2 退质大纲过门 | **新增，P0**；`outline-contract-check` 只查形式 |
| 28.3 MUST 在 7/9/11 无门 | **新增，P0**；MUST 未落表 = 规则空转 |
| 28.4 brief 把 HARD 定义成"不可冻结" | **= §25.4 第二例**；两处不同 brief、同一判据缺陷 |
| 28.5 9 个门错误 | **= §23.2 / §25.2 第三例** |
| 28.5 报告字段集合不同 | 补 §22.1 证据 |
| 28.7 大纲承诺/正文兑现 0 比对 | **新增，P1**；与 §25.3 互补（一个是大纲缺，一个是正文缺） |
| 28.8 死锁可解但代价错配 | **修正 §15.2** |
| 28.9 cascade 表 | 修正它的计数（6 步不是 5 步） |

### 28.12 需要作者裁决

1. **`outline-contract-check` 是否增加「锚点唯一率」下限**（如唯一锚点数 ≥ 节数 × 0.6）？
   现在 5 节 1 锚点也 PASS。
2. **「三架构对照」从 MUST 降为 SHOULD，还是给它补机械门**？
   现在它在 `AGENTS.md` / `L0.md` 是 MUST，在 `must-items.tsv` 是 0 条 —— 规则与门脱节。
   若补门，挂在哪：`outline-contract-check`（查关键词）还是 `check_reports`（查报告覆盖）？
3. **`outline brief` 的 HARD 定义是否从「使大纲不可冻结」改成「使大纲不合格」**？
   这是 §28.4 的直接修法。改后"能补"不再等于 SOUND。
   但要防反向：把一切可改进都判 HARD 会让大纲永远不可冻结。需要一个中间判据
   （如"缺核心判据/缺锚点唯一性/违反 MUST"三类才算 HARD）。
4. **大纲→正文兑现率是否进 `plan_units`**（正文步也做 1:1 映射）？
   现在 `plan_units(正文步) = []`（§23.4），这是 §28.7 无门的机制原因。
5. **`must-items.tsv` 是否补齐 step2/7/8/9/11 的条目**？
   现在 14 步里 5 步零 MUST（step2/7/8/9/11）。

---

## 29. 待裁决：step12（Ch6 正文）+ step13/14 推演 —— 机械门最弱、角色发现最硬（2026-11-30）

> 状态：**待裁决项，未裁决**。来源：辅助对话 step12 两轮分析 + 我的实测回查。
> **它列的 14 条里 13 条成立、1 条需修正**（`ch6-repro-check` 数命令的粒度为 17 条不是 18 条）。
> 另实测出三条它没提的：**行号硬约束的完整空转链**、**step14 的 INPUT-SHA256 三方硬矛盾**、
> **`seam_ok` 最小通过只需一句白话**。

### 29.1 `ch6-repro-check --strict` 实测：45 行围栏算 1 条命令，且从不执行

```
$ python3 tools/ch6-repro-check.py rewrite-notes/01-stage-kernel/01-boot-shim-bootstrap.md --strict
ch6-repro-check: commands=1 failures=0 warnings=0
rc=0
```

工具视角的"1 条命令"= **整个 bash 围栏**（`cmd = m.group(2).strip()`，`tools/ch6-repro-check.py:50`）。
我逐行数了那个围栏：**45 行，含 17 条 `$ ...` 开头的命令**。

```
$ bash os/qemu-tests/test-shim-bootmarks-x86.sh
$ bash os/qemu-tests/test-shim-bootmarks-aarch64.sh
$ bash os/qemu-tests/test-riscv64-uboot.sh
$ bash os/qemu-tests/test-riscv64-uboot-shim.sh
$ bash os/qemu-tests/test-kernel-image-riscv64-bootface.sh
$ cp <OVMF_VARS.fd> vars-x86.fd                     ← 占位符，不是路径
$ qemu-system-x86_64 -machine q35 -m 512M ...
$ cp <AAVMF_VARS.fd> vars-a64.fd                    ← 占位符
$ qemu-system-aarch64 -machine virt,gic-version=3 ...
$ qemu-system-riscv64 -machine virt -nographic ...
$ qemu-system-riscv64 ... -d int,mmu,cpu_reset -D qemu.log
$ qemu-system-riscv64 ... -s -S
...（共 17 条）
```

**判据只有一条**：围栏后 5 行内有没有 `预期：`/`EXPECT:`。实测两处都有
（围栏内首行注释 `# EXPECT: ...`、围栏后第 2 行 `预期：...`），所以 PASS。

**两条命令含 `<OVMF_VARS.fd>` 之类的占位符**，`grep -c '<' ` 能数出来，但工具不查。

### 29.2 实测：`--strict` 不执行命令（`cmd_complete` 从不传 `--run`）

工具 docstring：

> 执行：`--run` 才真正执行命令（默认不执行）

`tools/workflow-run.py:2531`：

```python
if run_gate(args, [sys.executable, str(CH6), str(artifact), "--strict"]) != 0:
```

**没有 `--run`。** 所以 step12 的"命令可复现性门"从建立至今**从未执行过任何命令**。

而 checklist S12-1 写的是：

```
S12-1 命令可复现，输出与正文一致 | 结论：门+六视角+发现处置
```

**"门"通过 ≠ 命令可跑。** 门只证明"有一个 bash 围栏 + 附近有预期标注"。

### 29.3 实测新增（P0）：行号硬约束的完整空转链

`AGENTS.md:83` / `L0.md:14`：

> 行号只允许工具派生，不手写。

`tools/anchor-resolve.sh` 头注释（`:13`）也写：

> 行号：只允许工具派生后缀 `（Lnnn，工具生成）`，禁止手工维护

**而正文里有 4 处手写的 `path:行号`**（不是工具派生的 `（Lnnn）` 后缀形态）：

```
行  386  os/servers/rs/src/trap_api.rs:223-230
行 1312  os/boot-shim/src/ebs_pair.rs:219-221
行 1313  os/boot-shim/src/uefi_helpers.rs:1251-1256   ← navigator 报：实际起点 1249
行 1324  os/kernel/src/lib.rs:5238                    ← navigator 报：实际 5223
```

我逐条核：

```
$ grep -n 'entering scheduler' os/kernel/src/lib.rs
5223:    boot_stage!("entering scheduler\n");     ← 文档写 5238，差 15 行

$ grep -n 'boot-shim: \[raw\] arena=' os/boot-shim/src/uefi_helpers.rs
1249:    crate::raw_serial("boot-shim: [raw] arena=");   ← 文档写 1251，差 2 行
```

**2/4 是错的（50% 错误率）。** 而 `anchor-resolve.sh --check` 的结果：

```
$ bash tools/anchor-resolve.sh --check rewrite-notes/01-stage-kernel/01-boot-shim-bootstrap.md
anchors=76 resolved=76 zero-def=0 multi-def=0
rc=0
```

**76/76 全过**——因为 `--extract` 里 grep `5238`/`1251` **0 命中**：
`[path:5238](path)` 这种形态**根本不进 anchor-resolve 的解析范围**（它认 `path:fn NAME`
或 `[symbol](path)`，不认 `path:1234`）。

**所以"行号只允许工具派生"这条硬约束，在全流程没有任何机械门**：
- `anchor-resolve` 认不出 `path:1234` 形态 → 不检查；
- 没有别的门查"行号是否指向正确内容"；
- 正文手写了，写错了，`check_reports` 只看 sha 和覆盖表，不看行号。

### 29.4 实测：六份报告无一读切片，四份从越界 offset 读

从运行时 `session_part` 逐 session 审计（6 个 subagent）：

| 角色 | 读 chapter-slice | 实际读法 |
|---|---|---|
| beginner-me | ❌ | plan.json + `01-boot-shim-bootstrap.md@1533` |
| editor | ❌ | plan.json + 整篇 + `@1533` |
| g18 | ❌ | plan.json + `@1533` + 若干 grep |
| instructional | ❌ | plan.json + `@338/@635/@879/@1246/@1610` |
| navigator | ❌ | plan.json + `@338/@1533` + **源码**（lib.rs@5232 等） |
| reference | ❌ | plan.json + 整篇 + `@1533` |

**文档实测 1531 行**（`wc -l`），`offset=1533` 已越界。四份从 1533 起读。

但它们的 finding 全是 §6.x —— 说明**实际靠 grep 拿到的内容，read 那一步是失败的**。
`plan.slices.ch6` 与 `step-12/ch6.sha` 都是 `b3d7f7b3`（正确切片），
**`chapter-slice.md` 文件就在 run 目录里，六份没一份打开它。**

这不改 §26.7 的结论，但补了一个更硬的细节：**不是"读了整篇"，是"read 越界返回空 + grep 兜底"**。

### 29.5 实测新增（P0）：step14 的 `INPUT-SHA256` 三方硬矛盾

`check_reports(14)` 实测 19 错，其中 **6 条**是同一个：

```
6x 第 14 步不得出现章级 INPUT-SHA256（须用 DOC-SHA256/SCOPE）
```

六份报告全部同时写了 `DOC-SHA256` 和 `INPUT-SHA256`（同值 7ae26517）。三方要求对照：

| 来源 | 要求 |
|---|---|
| `check_reports(14)` (`:1868`) | **禁止** INPUT-SHA256 |
| `prompt/briefs/beginner-me.md:10` | `INPUT-SHA256: <本章切片 sha256>`（**要求写**） |
| `prompt/briefs/seam-review.md:7` | `DOC-SHA256: <当前正文 sha256>`（不要求 INPUT） |
| `step-14/plan.roles[*].required_headers` | 只有 `SCOPE: SEAM-ONLY` |

**关键**：step14 的 `BRIEFS_FOR_STEP[14] = ("seam-review",)`，即**正确派发只注入 seam-review**。
但实测 `step-14/injection.json` 里**只有 seam-review**，而六个角色名是
`beginner-me/g18/editor/navigator/reference/instructional`——**角色名与 brief 不匹配**。

所以出现这条矛盾的机制是：主 agent 按角色名去找 `briefs/beginner-me.md`（它要求 INPUT-SHA256），
而门按 step14 的 SEAM-ONLY 判据禁止 INPUT-SHA256。**brief 与门在同一个字段上要求相反。**

这不是 §26.4（DOC/INPUT 双写）的重复，是它的**第三次冲突点**：
正文步双写无害（门只读 INPUT），step14 双写**必被拒**（门只禁止 INPUT）。

### 29.6 实测：`instructional` 越界审了三章（P1，见 §29.4 的表）

三条 finding 的 location：`§4.8`、`§7.1`、`§3.6` —— **全部在 Ch6 之外**。

它的 brief（`instructional.md`）写：

> 只读本章切片、本章契约、上一章一页回顾、scope 本章条目、本篇主线声明；不读整篇、源码、其他面板、历史评审。

**而它读了 5 个区段跨 Ch2–Ch7。**

三条内容我核了都成立（是真问题）：
- §4.8 Direct Map 挂在未成篇主题，而 §3.6/§4.1/§4.4.1 都当它已消费 → 成立；
- §7.1 `alloc_lowest` 消费者指向"计划中"，三处指针都落空 → 成立；
- §3.6 外包给 `01-code-design.md` 的证据与权威表相反 → 成立。

**但它们属于 step8（Ch3/Ch4）与 step13（Ch7），不属于 step12。**
`finding.step` 记的是"发现步"，所以这三条挂在 step12；
修复要改 Ch3/Ch4/Ch7 —— 会触发 step8/step13 的 stale，而 step12 自己不动。

**这是 §16.5「跨步 finding 无法表达」的实例**：一条 finding 的"发现步"与"归属步"分离，
现有 schema 只有 `step` 一个字段。

### 29.7 实测新增（P0）：`seam_ok` 最小通过只需一句白话

`report-provenance-check.py:111` 的判据：

```
有接缝发现行（类别|ChN.M|ChM.K|证据≥6字|非模板句）
  或 SEAM-FINDINGS: 0 + SEAM-JUSTIFICATION 含 ≥2 个章坐标 + ≥6 个非空白字符 + 非模板句
```

我构造最小输入实测：

```
"SEAM-FINDINGS: 0\nSEAM-JUSTIFICATION: §1.1 §7.1 没问题\n"                    → seam_ok=True
"SEAM-FINDINGS: 0\nSEAM-JUSTIFICATION: 全篇衔接良好没有问题。\n"                → seam_ok=False（无坐标）
```

**「§1.1 §7.1 没问题」这 8 个字符就通过。** 两个坐标可以任意取（不必相邻、不必相关），
"≥6 非空白字符"拦不住任何一句白话。这与 §29.3 的行号问题同型：
**判据的存在与否是机械的，判据的质量是零。**

step14 又是**唯一 cascade 干净**的步（`upstream=[13]`），所以它是最后一关——
而这一关的准入判据是一句白话。

### 29.8 实测：step13 单角色 + MA-01/MA-02 是 `\S` 级正则

`roles_for_step(13) = ('mapping-auditor',)` —— 单角色，无交叉验证。
`must_report_checks("step13:mapping-auditor")` 有两条，正则是：

```
MA-01  (?m)^对账:\s*\S              ← "对账: 好" 就过
MA-02  (?m)^VERDICT:\s*(SOUND|UNSOUND)  ← 只需一个词
```

我实测：

```
"对账: 好"      → MA-01 过
"VERDICT: SOUND" → MA-02 过
```

**这两条 MUST 的实际强度是"有这一行且非空"。**

而 step13 现有的 `mapping-auditor.md` 报 `INPUT-SHA256=7ae26517`（整篇旧 sha），
正确切片是 `e010923c`；`check_reports(13)` 实测 2 错（sha + 缺覆盖表）。

**step13 是全流程唯一"单角色 + 空转 MUST + 三道门只查可解析"的步**，
而它的 P0 会一次打 8/10/12 三个正文步。

### 29.9 cascade：step12 自指（实测），step14 唯一干净

```
step   upstream       prev  打自己 prev  撞 merged6
12     [6,11]         11     是           是
13     [8,10,12]      12     是           否
14     [13]           13     是           否
```

`step12` 的 P0 打掉 11（自己的 prev）+ 6（merged）→ 双死锁。
step14 上游只有 13，不撞 6 —— **但 step14 的 P0 仍打掉自己的 prev（13）**，
所以"cascade 干净"只指"不撞 merged"，不指"不自指"。

**修正它说的"step14 是唯一 cascade 干净的步"**：准确说是"唯一不撞 merged 的步"，
自指问题它也有。全流程 8 步里**没有一步完全干净**。

### 29.10 它列的 14 条：逐条核实

| 它的断言 | 核实 |
|---|---|
| `commands=1`，18 条命令算 1 条 | **成立，但数字是 17 条**（我逐行数的） |
| 只认 bash/sh/console 三种围栏 | **成立** |
| 判据是"围栏后 5 行内有预期标注" | **成立**（`:50`） |
| `--strict` 不执行命令 | **成立**（`:2531` 无 `--run`） |
| `cp <OVMF_VARS.fd>` 占位符也通过 | **成立** |
| navigator 核出 5223 vs 5238 | **成立**（我 grep 核实） |
| navigator 核出 1249 vs 1251 | **成立**（我 grep 核实） |
| 两处行号错误无机械门 | **成立**，且我补了完整空转链（§29.3） |
| 六份没读切片 | **成立**，且我补了"offset=1533 越界"（§29.4） |
| 四份从 offset=1533 读 | **成立**（文档 1531 行） |
| instructional 三条全在 Ch6 外 | **成立**（§4.8/§7.1/§3.6） |
| `check_reports(12)` = 12 错 | **成立**（我实跑） |
| 六份报告头 sha 全错 | **成立**（7ae26517 vs b3d7f7b3） |
| navigator 唯一带 [P2] | **成立**（18 条里 1 条） |
| "step14 是唯一 cascade 干净的步" | **需修正**：只指不撞 merged，自指它也有 |
| "18 条命令" | **需修正**：17 条 |

### 29.11 与已有条目的关系

| 本节 | 关联 |
|---|---|
| 29.1/29.2 围栏=1 条 + 不执行 | **新增，P0**；`ch6-repro-check` 是全流程最弱机械门 |
| 29.3 行号空转链 | **新增，P0**；"行号只允许工具派生"零门 |
| 29.4 offset 越界 + 无一切片 | 补 §24.3/§26.7 的机制细节 |
| 29.5 step14 INPUT-SHA256 三方矛盾 | **= §26.4 第三冲突点**；brief 与门要求相反 |
| 29.6 instructional 越界审三章 | **= §16.5 实例**；`finding.step` 无法表达归属步 |
| 29.7 `seam_ok` 一句白话通过 | **新增，P0**；最后一关的准入判据 |
| 29.8 step13 单角色 + `\S` 级 MUST | **新增，P0**；单角色无交叉验证 |
| 29.9 step14 "干净"的准确含义 | 修正它 |

### 29.12 需要作者裁决

1. **`ch6-repro-check` 是否按 `$ ` 行拆分命令**（现在整围栏算 1 条）？
   拆了之后 17 条要各自有预期标注，Ch6.4 需重写。
2. **`--run` 是否接进 `cmd_complete`**？接上则 `docker run`/`qemu-system` 真跑，
   120s 超时大概率失败（§25.10 已推演）。**这是一个"接了就跑不动、不接就永远不验"的死结**，
   需要作者定：`--run` 只跑"本地可跑"的子集，还是全部不跑只做静态形状检查。
3. **「行号只允许工具派生」怎么落地**？
   现在四种可能：a) 写一个 `line-anchor-check.py`；b) 扩展 `anchor-resolve` 认 `path:1234`；
   c) 禁止正文出现手写行号（`doc-style-lint` 拦截）；d) 允许手写但必须由工具重算。
   **先要定"行号在正文里是否允许存在"**，再谈怎么查。
4. **step14 的 INPUT-SHA256 矛盾怎么解**？
   a) `check_reports(14)` 放开（允许双写）；b) 六个角色改注入 seam-review（角色名与 brief 对齐）；
   c) 允许 step14 也写 `INPUT-SHA256` 但值必须等于 DOC-SHA256。
   现在 `BRIEFS_FOR_STEP[14]` 只有 seam-review，而角色名是六视角——这是 ① 的根。
5. **`finding.step` 是否加 `owner_step` 字段**（发现步 vs 归属步）？
   §29.6 的三条 finding 现在就卡在这：挂 step12，修复要动 Ch3/4/7。
6. **step13 单角色是否补第二角色**？现在是 `mapping-auditor` 一个，判 SOUND 就 SOUND。

---

## 30. 待裁决：step13（Ch7 参见）+ step5–13 从没走完 —— 单角色报告含可证伪的不实陈述（2026-11-30）

> 状态：**待裁决项，未裁决**。来源：辅助对话 step13 两轮分析 + 我的实测回查。
> **它列的 16 条里 12 条成立、2 条需修正、2 条我实测推翻。**
> 最重要的不是它说的"单角色"，而是：**mapping-auditor 的 SOund 报告里有一条可以被 grep 证伪的陈述，
> 而三道门全绿、无人发现。**

### 30.1 三道门实测全绿，且都只查"可解析"

```
doc-code-map.sh --check  → 共 51 个文件；存在性 51/51 通过；rc=0
anchor-resolve.sh --check → anchors=76 resolved=76 zero-def=0 multi-def=0
notes-link-check.py       → 扫描 1 个文件；断链数 0
```

三条都是"存在性/可解析"，这一点它说对了。

### 30.2 实测新增（P0）：mapping-auditor 报告里有一条可证伪的不实陈述

它第 3 条 finding 原文（`step-13/reports/mapping-auditor.md`）：

> 反向——正文反复引用的 C 符号（…）与 Rust 结构（`KernelInfo`/`BootReport`/`BootStorage`/
> **`BootHandoffV1`/`VmBootHandoff`**）在 §7.5 **均有对位行**，正文 §4.7 的 C→Rust 落点表
> 与速查表措辞一致。

我逐符号 grep Ch7 切片（6157 B）：

```
VmBootHandoff        在 Ch7: NO      （Ch3/Ch4 出现 8 次）
BootHandoffV1        在 Ch7: NO      （Ch3/Ch4 出现 17 次，即 store_kernel_info 同一族）
BootStorage          在 Ch7: YES
KernelInfo           在 Ch7: YES
BootReport           在 Ch7: YES
```

**它点名说"均有对位行"，而两个里两个都不在 Ch7。**

这不是"判据不同"，是**陈述与事实相反**。而：

- `check_reports(13)` 只查 sha + 覆盖表 → 不查内容；
- 三道门只查可解析 → 不查陈述真伪；
- me 预审核了 §7.1 的 02/03/04/05 篇（有 evidence），但**没有核第 3 条 finding 的符号清单**。

**所以一条假陈述在三道机械门 + 一次 me 预审 + 单角色自审全绿的情况下通过了。**

### 30.3 它列的前 5 个符号：我实测 5/9 不在 Ch7

它给的表（9 个符号里 5 个不在 §7.5）我复核：

```
FreeRangeSet                      在Ch7 YES   Ch3/4 出现 3
alloc_module_pages                在Ch7 YES   Ch3/4 出现 2
jump_to_kmain                     在Ch7 YES   Ch3/4 出现 11
kern_stack_top                    在Ch7 YES   Ch3/4 出现 12
VmBootHandoff                     在Ch7 NO    Ch3/4 出现 8
build_bootstrap_root_and_enable   在Ch7 NO    Ch3/4 出现 3
decode_envelope                   在Ch7 NO    Ch3/4 出现 2
resume_additive                   在Ch7 NO    Ch3/4 出现 17
store_kernel_info                 在Ch7 NO    Ch3/4 出现 17
```

**9 个里 5 个不在 Ch7，成立。** 其中 `resume_additive` / `store_kernel_info` 在 Ch3/Ch4 各出现 17 次。

### 30.4 根因：§7.5 表头自己写「不保证穷举」，与 brief 的「反向漏映射 = FAIL」直接冲突

`§7.5` 原文（Ch7 切片）：

> 按符号查读用（跨篇符号在"相关章节"列标注篇名；这是**速查表**，不保证穷举）。
> 三张 C→Rust 表冲突时的完整优先序是：**源码 > 定义节（§3、§4 正文） > 速查表（§7.5）**；
> 速查表只做索引，不裁决落点。

`prompt/briefs/mapping-auditor.md:22` 原文：

> 反向：正文讲过的机制/符号，Ch7 都有条目吗——「漏映射」在
> 「零悬空链接」的机械门下完全隐形，只有对账能抓。

`:32`：

> FAIL 判据：漏映射 / 指错章 / 新事实，各给双侧坐标才计 HARD-REJECTIONS

**正文声明"不保证穷举、只做索引"，brief 要求"漏一个就是 FAIL"。**
mapping-auditor 选择相信正文表头，所以判 SOUND —— **这是它唯一能判 SOUND 的方式**。

**这是 §28.4 的同型问题第二次出现**：判据（brief）与产品自身的免责声明（正文）冲突，
角色被迫二选一，选宽松的那个。

### 30.5 实测新增（P0）：brief 规定的发现格式被机械门判「缺分级」

`prompt/briefs/mapping-auditor.md:26-29` 规定：

```
ChN.M ↔ ChM.K | <对账结论（漏/错/新/一致）> | [symbol](path)
```

我把这个格式喂给 `extract_findings` + `report_finding_errors`：

```
extract_findings → 3 条，但 title 被误解析成 "漏" / "错" / "新"（应为对账结论）
report_finding_errors → 3 条「发现行缺分级 [P0]–[P3]」
```

**brief 规定的格式，机械门判无效。** 报告作者（正确地）弃用了 brief 格式改用
`N. **标题** (锚点): 正文`，**结果还是 3 条 fmt 错误**（因为无 P 级）。

**所以 mapping-auditor 无论怎么写都过不了 `report_finding_errors`**：
- 按 brief 写 → title 错 + 缺分级；
- 按通用格式写 → 缺分级（因为没有 P 级模板）。

而 `dispatch-result` 会在 `_ferrs = report_finding_errors(text)` 处 `return 1`
（`:4736`）—— **这份报告根本无法登记**。这是 §25.7「step5–14 零事件」的又一个具体原因。

### 30.6 实测修正：`step-skip-gates` 不是"D11/D12 走了通过"，而是逃生出口的历史遗存

它说「step5–13 全部 0 事件，所以从没走完」。**这个结论对 D01 成立，但它用全库 seq 分布论证是错的**：

```
全库 seq 分布：1(49) 2(41) 3(116) 4(82) 5(6) 6(15) 7(26) 8(53) 9(23) 10(59) 11(18) 12(54) 13(6) 14(24)
D01 单独    ：1(43) 2(35) 3(94) 4(37) 5(0) … 14(0)      ← 只有 D01 是 0
```

按文档分：

```
01-stage-kernel/01-boot-shim-bootstrap      step1-4: 211   step5-14: 0
01-stage-kernel/11-scheduling-primitives    step1-4:  45   step5-14: 138
01-stage-kernel/12-ipc-core                 step1-4:  34   step5-14: 146
```

**D11/D12 有 138/146 条 step5–14 事件。** 但它们的 `doc_step` 状态是：

```
全库 476 行 doc_step：pending 434 / legacy-frozen 28 / stale 10 / frozen 2 / completed-waived 1 / provisional-frozen 1
D11/D12 全部 14 步 = legacy-frozen
```

而 `legacy-frozen` **不在** `DONE_STATUSES = ("frozen","completed-waived")`。
`migrate-legacy` 的 docstring 写明：

> 无 verified receipt 的 frozen 步 → legacy-frozen（诚实：账本不再声称旧快照是「已完成」）

**实测 `next` 对 D11 返回 `1`** —— 意味着它要从 step1 全部重做。

所以 D11/D12 的 138/146 条事件是**历史遗存**（含 28 条 `step-skip-gates`，
`--skip-gates` 参数现已删除，自测 `:7215` 明确验证"必须已是未知参数"），
**不是"这两篇真跑通了"的证据**。

**它说"step5–13 全部 0 事件"应修正为"只有 D01 是 0；D11/D12 有事件但状态全是 legacy-frozen（不算完成）"。**

### 30.7 实测成立：newinfo 的 `proxy_ok` 全 False，且闭环成立

7 个 newinfo 写的 FINDING id：

```
step7  FINDING: D01-S7-OUTLINE      step11 FINDING: D01-S11-OUTLINE
step8  FINDING: D01-S8-DOC34        step12 FINDING: D01-S12-CH6
step9  FINDING: D01-S9-OUTLINE      step13 FINDING: D01-S13-CH7
step10 FINDING: D01-S10-CH5
```

D01 的 finding 表按 step：

```
step 1: 18    step 2: 5    step 3: 127    step 4: 64    step 5-14: 0
```

实测 `proxy_ok("root_cause", newinfo, db, doc, step)`：

```
step7 → False    step12 → False    step13 → False
```

判据（`:910-920`）要求 `finding_id ∈ {同 doc 同 step 且 status≠historical}`。
**step5–14 一条 finding 都没有，所以必然 False。**

**闭环成立**：无 `dispatch-result` → 无 `register_report_findings` → finding 表空 →
newinfo 的 FINDING 引用不到 → `proxy_ok=False` → `complete --new-info-hit yes` 被拒
→ 永远 stale。

### 30.8 实测成立：me-13 引用了已删除的 `--delegated`

`step-13/me/me-13.md` 最后一行：

```
PROCEED 不构成已追认 PASS，须 ratify --delegated。
```

而 `case-13.md` 模板（注入给 me 的）结尾是：

```
PROCEED 只表示未发现阻断项，不构成已追认的 PASS。
```

**模板是对的，me 自己在后面加了一句错的。** `--delegated` 已于 2026-11-30 删除
（`cmd_ratify` 现在强制 `--author-evidence`）。`me_integrity_errors` 只校验
"报告 sha 未变 + verdict 与账本一致"，不校验内容。

这不是 me 的错——**模板里没有任何一句告诉 me「不要写命令建议」**，
而 me.md 鼓励给"回退动作"。

### 30.9 实测修正：step14「唯一 cascade 干净」不成立

它说「step14 P0 只打 step13，不撞 step6，所以是唯一 cascade 干净的步」。

```
upstream_steps(14) = [13]
prev_step(14) = 13          ← 打自己 prev！
```

**step14 的 P0 打掉 13，而 13 是它自己的 prev。** 只是它不撞 merged step6。

So 它说的"干净"只指"不撞 merged"，不指"不自指"。**全流程 8 步（7–14）没有一步完全干净。**

### 30.10 它列的 16 条：逐条核实

| 它的断言 | 核实 |
|---|---|
| 三道门全绿、只查存在性 | **成立**（我实跑三条） |
| 单角色无交叉验证 | **成立** |
| 3 条 finding 全是"双向命中" | **成立** |
| 9 个符号 5 个不在 §7.5 | **成立**（我逐符号 grep） |
| §7.5 表头"不保证穷举"与 brief 冲突 | **成立** |
| brief 格式被 extractor 误解析 | **成立**（我实测 title=漏/错/新 + 缺分级） |
| me 引用 `--delegated` | **成立** |
| 7 个 newinfo proxy_ok=False | **成立**（我实跑 3 个） |
| `check_reports(13)` = 2 错 | **成立** |
| 报告头 sha 旧（7ae26517 vs 当前） | **成立** |
| step13 P0 一次打 8/10/12 | **成立** |
| step14 P0 只打 step13 | **成立** |
| 「step5–13 全部 0 事件」 | **需修正**：只有 D01 是 0；D11/D12 有 138/146 条 |
| 「step14 是唯一 cascade 干净的步」 | **需修正**：只指不撞 merged，自指它也有 |
| 报告第 3 条说"措辞一致" | **它没说**，但我实测**该条含可证伪不实陈述**（§30.2） |
| 「单角色是 step13 真实问题」 | **推翻**：真实问题是假陈述无人抓 + brief/正文判据冲突 |

### 30.11 与已有条目的关系

| 本节 | 关联 |
|---|---|
| 30.2 假陈述全绿通过 | **新增，P0**；三道门 + me + 单角色都抓不到 |
| 30.4 表头免责 vs brief FAIL | **= §28.4 第二例**；判据与产品自述冲突 |
| 30.5 brief 格式被判无效 | **= §23.2/§26.7 第四例**；也是 §25.7 零事件的原因之一 |
| 30.6 legacy-frozen 真相 | **修正它**；D11/D12 的 138/146 条是历史遗存 |
| 30.7 proxy_ok 闭环 | 确认它 |
| 30.8 me 引用已删参数 | **新增，P1**；模板无"禁写命令"约束 |
| 30.9 step14 自指 | **修正它** |

### 30.12 需要作者裁决

1. **§7.5 是否必须穷举**？现在是正文自述"不保证穷举"，brief 要求"漏就是 FAIL"。
   要么让 §7.5 穷举（正文补 5 个符号），要么让 brief 承认速查表不穷举（改 FAIL 判据）。
2. **mapping-auditor 的 brief 发现格式是否改成通用格式**（`N. [P0|P1] **标题** (锚点): ...`）？
   现在 brief 的 `ChN.M ↔ ChM.K | 漏 | ...` 格式被判"缺分级"且 title 被误解析。
3. **单角色 step13 是否补第二角色**（如 `mapping-auditor` + 一个"内容兑现核查员"）？
   现在一条假陈述无人抓。
4. **`me.md` 是否加一句「不要给命令建议，尤其是已删除的参数」**？
   `me-13.md` 写了 `--delegated`。或者 `me_integrity_errors` 加一条"禁提已删参数"的检查。
5. **legacy-frozen 的 28 行怎么处置**？D11/D12 的 14 步全是 legacy-frozen，
   `next` 返回 1（要全部重做）。保留为"待重做"标记，还是批量转 `stale`？
6. **`proxy_ok` 的"同 step finding"要求是否太严**？newinfo 引用的根因可能来自更早的 step。
   现在 step7 的 newinfo 只能引用 step7 的 finding，引用 step3 的根因会被判 False。

---

## 31. 待裁决：step14（全篇 review）—— 24 份报告一份都进不了账本 + cascade 打错对象（2026-11-30）

> 状态：**待裁决项，未裁决**。来源：辅助对话 step14 三轮分析 + 我的实测回查。
> **它列的 11 条里 9 条成立、2 条需修正**（"brief 与登记门格式互斥"的确切机制我查清了，
> 它不是"无 P 级"那么简单；"seam_ok 是死锁原因"要缩小为"被上游遮蔽"）。

### 31.1 实测：4 轮 × 6 角色 = 24 份报告，24/24 被 `report_finding_errors` 拒

```
step-14      6/6 拒（每份 3 条错）
step-14-r2   6/6 拒（每份 2 条错）
step-14-r3   6/6 拒（每份 2–3 条错）
step-14-r4   6/6 拒（每份 2 条错）
```

`cmd_dispatch_result`（`:4736`）：

```python
_ferrs = report_finding_errors(text)
if _ferrs:
    for e in _ferrs: print(f"⛔ {e}", file=sys.stderr)
    return 1        # ← 事件不写
```

**账本实测：D01 step14 事件 = 0 条。** 这不是"没派发"，是"派发了但登记被拒"。

### 31.2 实测新增（P0）：失败的确切机制是「接缝行与散文编号行混排」

它的说法是「brief 要求接缝行无 P 级，登记门要 P 级，互斥」。**这个说法只对了一半。**
我逐层实测：

**A) 纯 brief 字面格式（无编号、无 P 级）——三方全过：**

```
指针落空 | §1.4 | §7.5 | 初学者跨篇参见路径在目标节实存，但需二次跳转
术语漂移 | §1.2 | §2.5.1 | 「来源」从 I2 严格定义改指数据档位
章间过渡 | §3.4 | §4.1 | 设计章末的表在实现章首未回引

SEAM_FINDING_RE: 2/3 命中
prov.seam_ok: True
report_finding_errors: 0 条   ✅
```

**B) 但实际报告的结构是「接缝行 + 散文编号行混排」**（`step-14-r4/reports/beginner-me.md` 原文）：

```
## 发现
指针落空 | §1.4 | §7.5 | 初学者跨篇参见路径在目标节实存        ← 合规接缝行

1. §1.4 的跨篇参见只写篇名（「具体流程见 02 篇与 04 篇」），不给节号；……  ← 被拒
2. §7.5 表头给了一条跨节衔接规则：「源码 > 定义节……」……                  ← 被拒
```

`report_finding_errors` 的两条：

```
发现行缺分级 [P0]–[P3]：1. §1.4 的跨篇参见只写篇名……
发现行缺分级 [P0]–[P3]：2. §7.5 表头给了一条跨节衔接规则……
```

**所以确切机制是**：`## 发现` 节里只要有一行以 `N. ` 开头（`report_finding_errors` 的
判定是 `re.match(r"^(?:[-*+]\s+)?\d+[.、)]", s)`，**只要求数字**），它就必须带 P 级。
而接缝审查的「补充说明」天然是散文编号段落——**它被当成"发现行"了**。

**为什么角色会写编号行**：`seam-review.md` 的「禁止」清单写了「禁止：按 ChN 分节重审、
章内问题清单……」——**它只禁止「按章分节」，没禁止「编号段落」**。角色为了把结论说清楚，
自然写了 `1. 2.` 段落。

### 31.3 实测：`SEAM_FINDING_RE` 与 brief 也有一处不一致（编号 vs 无编号）

```
SEAM_FINDING_RE = ^\s*(?:跨章重复定义|术语漂移|…)\s*\|\s*(?:Ch\d+\.\d+|§\d+\.\d+)\s*\|\s*…\s*\|\s*(\S.{5,})$
```

实测四种写法：

```
无编号 + 无 P 级（brief 字面）   → 命中 ✅
带 "1. " 编号                   → 不命中 ❌
带 "- " 列表                    → 不命中 ❌
带 "1. **加粗**"                → 不命中 ❌
```

**而 `prov.seam_ok()` 会先做 `re.sub(r"(?m)^\s*\d+[.)、]\s*", "", text)` 去掉编号再匹配**
（`report-provenance-check.py:120`）——**它接受编号，而 `check_reports` 用的
`SEAM_FINDING_RE` 不接受**。

两处同名判据、一个接受编号一个不接受。这是 §31.2 的第二个断点。

### 31.4 实测：只有两种写法能同时过三方，而 brief 教的是第三种

```
写法 A  无编号接缝行 + 无 P 级          → SEAM_FINDING_RE ✅  seam_ok ✅  finding_errors 0
写法 B  SEAM-FINDINGS: 0 + JUSTIFICATION → SEAM_FINDING_RE —  seam_ok ✅  finding_errors 0
写法 C  接缝行 + `1. ` 散文段落（实际）  → SEAM_FINDING_RE ✅  seam_ok ✅  finding_errors 2 ❌
```

**brief 教 A（无编号），但没禁止编号段落；角色写成 C，就被拒。**

### 31.5 实测成立：`HARD-REJECTIONS: 0` 与「默认落 P1」的静默矛盾

`register_report_findings`（`:4414`）：

```python
_sev = SEV_FOR_LEVEL.get(f.get("level", ""), "P1")   # level 空 → P1
...
"evidence": f"[found:{report_sha[:12]}]" + ("" if level else "[UNGRADED]") + ...
```

而 `check_reports` 的交叉校验（`:1747`）：

```python
_p01 = sum(1 for f in extract_findings(text) if str(f.get("level","")) in ("P0","P1"))
_hm = 报告头的 HARD-REJECTIONS
if _hm != _p01: errs.append(...)
```

**`_p01` 用 `extract_findings` 的 `level`，而 level 是空 → `_p01 = 0` → 与
`HARD-REJECTIONS: 0` 相等 → 校验通过。**

**但登记器会把同一条落成 P1。** 所以「报告自报 HARD=0、账本 P1」这两个口径，
工具**永远看不见矛盾**——因为校验用的是同一个空 level。

### 31.6 实测：`case-14.md` 的 8 条 `[P1]` 是历史快照，当前账本 step14 是 0 条

它的说法「me 卷记了 8 条 P1，报告头却写 HARD=0」**成立**，但来源需要说清：

```
case-14.md 生成时间：2026-11-29 08:38
其「## 未决 findings（8）」全部 [P1] report:<role> @ §x.y
当前 finding.csv：D01 step14 = 0 条
```

我查了 git 历史：

```
48d88295b  D01-step14 findings=14      ← 曾经存在
212c0813f  D01-step14 findings=0       ← "D01-D10 ledger reset (findings archived)" 清空
```

而这 14 条当时是 **P2**（不是 P1），且全部 `closed`：

```
[P2] closed report:beginner-me §1.4 / §7.1
[P2] closed report:g18 §1.2 / §1.3
[P2] closed report:editor §1.4 / §3.2
[P2] closed report:instructional §5.1 / §3.2
[P2] closed report:navigator §3.2 ×2
[P2] closed report:reference §5.5 ×2 / §6.3
```

**所以 `case-14.md` 里的 `[P1]` 与 git 历史里的 `[P2]` 也不一致。**
唯一能产生 `[P1]` 的是 `SEV_FOR_LEVEL.get(level,"P1")` 的默认值——即当时那些报告
**无 P 级**，登记器落了 P1，后来某轮又被重分级为 P2 并关闭。

**这条链条说明**：`case-14.md` 是**冻结快照**，不随 finding 表变化；
拿它当"当前未决 8 条 P1"读会误判。

### 31.7 实测（P0）：cascade 打错对象

在账本副本上实测：

```
健康态:              {4:frozen, 8:frozen, 10:frozen, 12:frozen, 13:frozen, 14:frozen}
step14 P0 之后:      {4:frozen, 8:frozen, 10:frozen, 12:frozen, 13:stale,  14:frozen}
```

`upstream_steps(14) = [13]`。而 step14 的发现定义上就是**跨章**的：

```
r4 g18: 「来源」在 §1.2 是 I2 的严格定义词，到 §2.5.1 改指「哪档数据」
        §1.2 属于 step4，§2.5.1 也在 step4 的产物内
r2 navigator: 「§2.4 那组断言」把读者引到 cstart 消费节，断言其实在 §2.5.2
        §2.4/§2.5.2 都在 step4
```

**问题在 step4，被打的是 step13。** 而 step13 的 mapping-auditor 只查 Ch7 的映射表，
**改不了 §1.2/§2.5.1**。

所以 step14 的 P0 是"打了一个改不了问题的步"，结果是：
step13 重跑 → Ch7 没变 → step14 再跑 → 同样发现 → 无限循环。

**这与 §29.9 的"自指"是两种不同的错误**：
- step8/10/12/13 的错误是「打自己的 prev」（打太近）；
- step14 的错误是「打了一个不相干的步」（打错对象）。

**两种都不是"打应该打的步"。**

### 31.8 实测：`seam_ok` 的位置要缩小——它是潜在通道，不是当前死锁点

```
"指针落空 | §1.4 | §7.5 | 初学者跨篇参见路径在目标节实存"  → prov.seam_ok = True
```

这一行说的是"路径实存（没问题）"，用"指针落空"这个类别词就过了。**潜在通道成立。**

**但它不是当前死锁点**：`dispatch-result` 在 `report_finding_errors` 就 `return 1` 了，
`seam_ok`（在 `check_reports` 的 step14 分支里）根本执行不到。

**所以准确表述**：`seam_ok` 是一条**被上游遮蔽**的假通过通道。修好 `report_finding_errors`
之后它会立刻变成主通道。**两处必须一起修，否则修一处只是把问题搬家。**

### 31.9 它列的 11 条：逐条核实

| 它的断言 | 核实 |
|---|---|
| 24 份报告全被 `report_finding_errors` 拒 | **成立**（我逐份实测） |
| D01 step14 账本 0 事件 | **成立** |
| brief 接缝行无 P 级、登记门要 P 级 | **成立，但不是失败的直接原因**：纯 brief 字面格式 0 错；失败是「散文编号行混排」（§31.2） |
| `extract_findings` 与 `report_finding_errors` 定义不一致 | **成立**：前者要 `N. **bold**`，后者只要 `N.` |
| 报告自报 HARD=0、登记器落 P1 | **成立**，且我补了「校验永远看不见」的机制（§31.5） |
| me 卷 8 条 P1 来源不明 | **成立**，我查到是 11-29 的历史快照，且当时是 P2（§31.6） |
| 4 轮 plan nonce/plan_sha 全不同 | **成立**（实测 4 个 nonce 各异），**修正它「复用同一 plan」的说法** |
| 4 轮 artifact_sha 全是 7ae26517 | **成立** |
| cascade 打 step13 打错对象 | **成立**（我实测复现） |
| r2→r3 改措辞重报、文档未改 | **成立** |
| `seam_ok` 只匹配格式不判结论方向 | **成立**，但需缩小为"潜在通道"（§31.8） |
| step14 是唯一不撞 merged 6 的步 | **成立** |

### 31.10 与已有条目的关系

| 本节 | 关联 |
|---|---|
| 31.2 散文编号行被当发现行 | **新增，P0**；这是 step14 四轮空转的直接原因 |
| 31.3 `SEAM_FINDING_RE` 不接受编号、`seam_ok` 接受 | **新增**；同名判据两处不一致 |
| 31.5 HARD=0 与默认 P1 静默矛盾 | **新增，P0**；`_p01` 用空 level 所以永远相等 |
| 31.6 case-14 是历史快照 | **新增**；`_case_dossier` 无时间戳/无 step 过滤 |
| 31.7 cascade 打错对象 | **= §17 总纲的第四种形态**（前面是打上游、打自己、打 prev、现在是打不相干） |
| 31.8 `seam_ok` 被遮蔽 | 修正 §29.7 的定位 |
| 31.9 nonce 各异 | 修正它的"复用 plan"说法 |

### 31.11 需要作者裁决

1. **`report_finding_errors` 是否只对 `## 发现` 节里的「接缝行」豁免 P 级检查**？
   即：在 step14（或 role=seam 类）下，`类别 | §A | §B | 证据` 形态的行不要求 P 级，
   但仍要求有锚点。
2. **`## 发现` 节里是否允许「散文编号段落」**？
   现在 `N. ` 开头即被判为发现行并要求 P 级。而接缝审查的补充说明必然需要散文段落。
   要么允许（`## 说明` 节），要么要求散文段落不带编号。
3. **`SEAM_FINDING_RE`（check_reports）与 `seam_ok`（provenance）是否合并成同一判据**？
   现在一个接受编号（先去号）一个不接受。
4. **`SEV_FOR_LEVEL.get(level,"P1")` 的默认值是否改为拒绝**？
   现在无 P 级 → P1 + `[UNGRADED]`，但 `check_reports` 的 `_p01` 用同一个空 level 算，
   所以永远看不见这个矛盾。应当：无 P 级 → 拒收（不落账）。
5. **step14 的 cascade 是否需要「按 location 定位归属步」**？
   这是 §17 总纲的具体化：step14 的发现带 `§1.2`/`§2.5.1`，应据此决定打 step4；
   而不该按 `step_dep` 打唯一的上级 step13。**这条与 §26.6 的自指死锁是同一个修法**：
   「按 location 定位 + 下游递归」。
6. **`_case_dossier` 是否加「step 过滤 + 生成时间戳 + 账本 sha」**？
   现在 `case-14.md` 的 8 条 P1 是 11-29 的快照，与当前 finding 表（step14 = 0 条）
   完全不一致，但没有一处在文件里标注这个时间差。
