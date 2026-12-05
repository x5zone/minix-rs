# tools/wf — 一个闭环 × 一张表

14 步的差异全部在 `table.py`；`engine.py` 只有规则。状态从 git、harness 会话库与只追加
账本 `rewrite-notes/meta/wf/ledger-exp-20261201/events.jsonl` 重算，账本里没有可改写的「状态」字段。

「只追加」靠 git 历史核验，不靠自觉：账本必须提交入库（生产账本 `ledger-exp-20261201`
自 2026-12-03 起入库）。提交之后又追加了事件时，`verify` 的 `ledger.anchored` 为 false、
`progress` 打一行 `⚠ 账本未入库`、作者终审 pass 被拒（单元的 converged 不受它影响；
干净判定只看本单元与上游的产物路径，账本有未提交事件不挡 `plan`）。每个单元收敛后把账本
随提交一起入库。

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
- 级别判据只写在派发提示里（me-agent 2026-12-03 代裁 A1；brief 不另设一套）：
  P0 事实/契约错误（六类 P0-*；风格、结构、措辞、偏好不得判 P0）；P1 本步阻断（违反有 check 的
  MUST、违反本步契约、命中角色 brief 的 HARD 判据）；P2 应修（有明确修法，当轮修完，优先级低于 P1）；
  P3 记录级。brief 里的 HARD 按 P1、SHOULD 按 P2 计。
- 19 份角色 brief（`table.py` 用到的）都声明「报告格式以派发提示末尾的模板为准」，不再带旧输出头；
  `tools/chapter-brief-check.py` 守这一条（me-agent 2026-12-03 代裁 B1）。
- 「依据:」之后**整段都是依据**：文档标题里含 ` — ` 不再把字段拆坏。
- 依据只认 id（`fact#F1`、`scope#ML-1`、`§N.M`、`F-xxxxxxxxxxxx`）；散文说明放 note，
  **note 不参与依据集**。一段里抽不出 id 只丢弃那一段；一个 id 都抽不出时该 verdict 不作数，
  但不作废整份报告。
- 无级别的「标签: 说明」列表项（`回读: …`、`结构判定: …`、`CE-01: …`）是 brief 要求的
  角色探针/自评行，进 notes，不产生 finding，也不作废报告。**需要修改的问题必须另写成带级别的
  finding 行**。带了级别却解析不了的行（缺字段、位置写错）→ `unparsed` → 整份作废。
- **MUST 合同在登记时机械核对**（`tools/wf/must.py`；me-agent 2026-12-04 代裁 C-2/C-3）：
  `prompt/review-rules/must-items.tsv` 的每个 report 行都要在对应单元的对应角色报告里
  有 ≥8 个非空白字符的探针（`反例:`/`变异:`/`删法:`/`对账:`；CE 八行另整体核对）。
  缺探针或过短 → 整份报告作废，`preflight` 同路径提前报。
  cmd 行必须有执行者（`code`/`scope` 等单元的门，或 CI/出版门的外部工具）；自测
  `python3 -m tools.wf --self-test` 里的 `12.24` 守这一条，防「写了 MUST 却没有执行者」。
- **CE 八行**（只对 `code` 单元的 `design-review`）：`- CE-01: PASS — evidence: …` 共 8 行，
  写在 `## Findings` 下；缺一、重复、evidence 为空、写 FAIL 却没有同 id 的 [P0]/[P1] finding、
  写 PASS 却有同 id 的阻断级 finding → 整份作废。evidence 必须是可重跑的命令、可核对的表，
  或代码集内的 `[symbol](path)`（符号要真的在该文件里）。
- 报告只能用 Write / Edit 工具写，且**最后一行必须是 `SUBAGENT WORK END`**（没有这个结束标记
  一律按「还没写完的草稿」整份拒收，防止骨架被提前当成终稿登记）。登记时按会话库重放它对
  该文件的全部 Write / Edit，结果必须等于磁盘内容；Write/Edit 重放有确定结果却与磁盘不符时
  不再退回行级出处核对（防止外部删 finding 或回滚骨架）。
- RESOLVED 要 finding id + 双引号引文，且必须由提出这条 finding 的角色（或作者）给出。
  引文必须是该位置**当前文本**里唯一的片段（≥8 字符），且该位置自这条 finding 最后一次
  OPEN 之后变过（design 单元也认 `os/` 下的提交）。不再要求引文是 diff 的 + 行。

## 命令

```bash
python3 -m tools.wf next     --doc 01-stage-kernel/01-boot-shim-bootstrap --json
python3 -m tools.wf plan     --doc <doc> --unit <unit> --cause 首次|重判|作者指令 [--notes ...]
python3 -m tools.wf dispatch-check --round <rid>                       # 派发后立刻核对（只读）
python3 -m tools.wf preflight --round <rid> --role <role> [--report p]  # 评审者结束前自检（只读）
python3 -m tools.wf result   --round <rid> --role <role> --report <path> [--session <sid>]
python3 -m tools.wf draft-init --ledger <新账本目录> --note "为什么用草稿账本"
python3 tools/wf/regress_gate.py suggest --design <设计文档> --doc <正文>   # cargo 测试范围草稿
python3 -m tools.wf decide   --round <rid> --decisions <json>
python3 -m tools.wf gates    --doc <doc> --unit <unit>   # 门必须经这里登记；单跑门工具不写账本、不作数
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
2. `plan`：按返回的 `cause` 开轮。起因只有三种（旧名 重派/依据集变化/规则变化/裁决/确认/清扫
   都归入 重判；2026-12-04 删掉生造的「确认轮」概念），各有准入：
   - **首次**：本单元还没有轮。
   - **重判**：有活可干（未决 finding / 缺覆盖 / 缺派发 / 门未过 / 洁净轮计数还没凑够 2 /
     漏了未决阻断 finding 的处置行）。
     哪一轮按全量开（安排全部位置）：凑计数的那一轮，以及**已有一轮洁净、没有未决 finding、
     只是有位置要补判**的那一轮——部分轮修一次就过期一次，全量轮永远凑不上（2026-12-05 修订）。
     其余情况只派要判的位置。全覆盖、无未决、洁净轮已够且此后无变化 → 拒绝：不为空转开轮。
   - **作者指令**：上一轮之后必须有作者事件（author read/defer/resolve/reclassify）。
   所有起因都要求：工作区干净、上游全部 converged、上次标了 FIX 的都有对应提交（从最后一次 OPEN 起算）。
3. `dispatch`：**首条消息逐字用 `next` 给出的 `bootstrap`**（每个角色一段，几百字），
   不要增删一个字符；**不要把提示文件读进主对话的上下文**。子代理第一步自己 Read 任务说明
   （`<role>.prompt.md`），读回执核对它逐行读全、且读到的就是账本记下的那一版（内容哈希）。
   报告写到 `out` 指定路径。
   模型档位：评审子代理不得是已知的低档/免费档（名字里带 economy、eco、free、mini、lite、haiku），
   查不到模型名同样不合格；主对话用什么模型不影响。
   `next` 的 `pending_sessions` 列出已经有子会话在跑的角色：等它结束或 `recover`，不要重复派发。
   派发后立刻跑 `dispatch-check --round <rid>`：首条消息差一个空格这类错误，在成本还小时
   就能发现；它也给出各角色的 session id。
4. `result`：登记报告。作废分两类：
   - **整份 void**：首条消息不符、后续 user 消息、必读没读全、读禁读集（本轮与历史报告、
     账本；含评审者自己运行会写账本的 wf 子命令）、报告不是该会话 Write/Edit 的产物、模型档位、
     轮中规则或必读内容变了、
     nonce/节结构不对、有解析不了的行。void 报告的 finding 照收（P11：真工作不丢），位置不计覆盖。
   - **骨架例外**：没有结束标记就被登记的报告是子代理还没写完的草稿，它的 finding 是占位行，
     **不入账**（只留在派发记录里备查）。照收过的旧账本里，这类 finding 事件在重算状态时被忽略。
     2026-12-04 D01 草稿账本 outline-ch12 r14：`[P2] §1.1 — （待填）` 被收成未决 P2，下一轮提示把它
     列成「你此前的未决 finding」，提出者认不出来、也撤不掉，`next` 只能交作者。
   - **行级无效**：verdict 行自身的证据不成立——引用解析不了、RESOLVED 的引文/位置/身份
     不对、位置不属于本单元、在自己有未决阻断 finding 的位置写 OK。这一行不计覆盖，
     其余行照常登记。
   **引用怎么写才认**：完整 id（`code:§Ch4. 接缝声明`、`scope#ML-1`）最稳；带标题的位置可以只写
   编号部分（`code:§Ch4`），编号后接说明也认（`code:§Ch3. 决策清单：P-3 …`）——同一编号只认
   唯一命中。finding id（`F-…`）不是上游条目：OK/OPEN 行的依据段里写了它，不进依据
   （OPEN 行拿它当该 finding 的 id）；RESOLVED/RETRACTED 行的依据里顺带提到 finding 也不算引用。
   依据写解析不了的条目仍是行级无效；写在 **finding** 的依据里则整份作废。
   **撤回自己的 finding**：`<位置> RETRACTED — <finding id> — 依据: <条目 id>`。「依据」里至少要有
   一个可引用的条目 id（如该位置本身），只写说明文字会被判格式错误；主对话登记了反驳的 finding，
   模板直接给这一行。撤回只说明原主张不成立，位置仍要重新判（下一轮给 OK）。
   **谁能撤回**：P3 可随时自我更正；**P0/P1/P2 只在主对话对该 finding 登记过反驳
   （`decide` 的 `ADJUDICATE`）之后才接受撤回**，否则该行无效、位置保持未覆盖——以前撤回比
   RESOLVED 还容易（不要求任何东西变过），阻断级 finding 可以凭提出者一行字消失；现在它只能
   经三条路结清：提出者 RESOLVED（引用修复后的原文）、登记反驳后的 RETRACTED、作者亲签
   `author resolve`。作者的 finding 单元角色不能撤回（只能 RESOLVED 确认已修）。
   `progress` 的「撤回」列是当前处于已撤回状态的 finding 数：P3 的自我更正不需要第二方，
   这一层只能靠事后看账本——撤回数异常多时逐条查。
   **两方合意的边界**：主对话登记一条站不住的反驳（哪怕是 `cmd: true`）、评审者照单撤回，
   一条阻断级 finding 就这样结清——引擎分不清反驳是否成立。它保证的只是：这件事必经账本，
   并在终审 `author read` 里**连同反驳点原样列出**（`cmd` 点带 rc）。作者签字前过目这张单子。
   **评审者读不到 diff**，所以提示词替它把机械事实说出来：未决清单里每条阻断级 finding 后面
   写明「位置自你上次判 OPEN（rNN）之后已经变过 / 没有变」；它对挂着未决阻断 finding 的位置
   只写了 OK 时，被拒的那一行会逐条告诉它现在该写 RESOLVED 还是 OPEN。D01 草稿账本
   outline-ch12 r26/r27 的 editor-outline 就是先写 OK 被拒、又不敢写 RESOLVED、改写 OPEN，
   把一条已经修好的 finding 判成了「争议」。「本轮不重判」那组 finding 不需要写任何 verdict 行
   （旧文案叫评审者「写 OPEN」，会把已结清的 finding 重新变成欠账）。
   评审者结束前先跑 `preflight --round <rid> --role <role>`：与登记同一套规则，只读，
   按提示补读或改行，不必知道自己的 session id。它不给任何豁免。
   **同一位置有多条未决阻断 finding 时逐条写处置行**：只给其中一条写了 RESOLVED、另一条一行没写，
   位置级的核对看不出来（位置已经有有效 verdict 行了），另一条却仍是未决项。`preflight` 与 `result`
   会点名「你对这些未决阻断 finding 没有写任何一行」（`result` 输出 `[漏判·这条仍未决]`）；
   不作废、不拒收——写出来的行是真工作，漏掉的那条由 `next` 点名补判（见下面「漏判处置行」）。
   **用非默认账本时（草稿账本、夜间账本、隔离复验）命令必须带同样的 `--ledger`/`--runs`**——
   `preflight` 读的是 `--ledger` 指向的账本，不带就只会答「没有这一轮」。生成的提示里
   已经按当前档位拼好了完整命令，照抄即可（2026-12-04 修：旧提示漏了这两个参数，
   这类账本上的自检恒 exit 2，安全网等于不存在）。
   `result` 的 `--session` 可以不填：工具按「首条消息与本轮引子逐字一致」找子会话，必须恰好一个。
   **刹车**：同一轮同一角色连续作废 4 次，`next` 不再建议重派（其余角色照常派）；剩下的角色
   都卡住时给 `stalled`。查明原因后 `plan 重判` 开新轮，不要在旧轮里继续试。
5. `decide`：每个未决 P0/P1/P2 给 FIX / ADJUDICATE / ESCALATE 去向；FIX 必须有触及该位置的提交。
   三种去向之后 `next` 各给什么（2026-12-04 修订，堵死锁）：
   - **FIX 未提交** → `fix`（改文件并提交；`plan` 也会被「没有对应提交」拒掉）；
   - **FIX 已提交** → `plan 重判`（提出者复审修复后的文本，给 RESOLVED / OPEN）；
   - **ADJUDICATE** → `plan 重判`，**反驳点会逐条写进下一轮提示**，提出者据此 RETRACT 或维持；
     维持 OPEN 且位置没变 → `author`（争议，交作者）。命令反驳点的 rc 原样给评审者看：
     命令没跑通（rc≠0）不拦登记，但 `decide` 会当场提示——评审者看得到 rc，多半不认；
     注意 `verify --brief` 在单元未收敛时本来就返回 1，别拿它当反驳命令；
     **cmd 反驳点必须指向这条 finding**：命令里写明 finding id、它的位置 id（含 `#` 后缀）
     或它所在文件的路径；`true` / `echo ok` 这类与 finding 无关的恒真命令登记被拒
     （2026-12-05：空反驳 + 评审者照撤是两方合意结清阻断项的口子，rc 判据拦不住 rc=0 的 true）；
     已经判了争议（同一 finding 3 次 OPEN）之后才登记的 ADJUDICATE 同样放行一轮；
     评审者回应仍是 OPEN 就回到 `author`，再登记一次也不放行（`author` 的文案里有这句提示）；
     这个 `author` 动作带 `round` 和 `open`（轮次号与待处置清单），照着登记即可——
     `decide` 要求一次覆盖全部未决阻断项，漏了会报出漏的是哪几条；
   - **ESCALATE** → `author`。
   同一轮可以重新登记去向：只要有一处要点变了（例如把没跑通的反驳命令换成 rc=0 的）就照常接受；
   原样重复提交同一批去向也会被接受、记两条事件（无害，账本按最后一次算）。
   关键：**位置自最后一次 OPEN 后没变过、又还没给去向的阻断 finding，`next` 一律先给 `decide`，
   不再给 `plan 重判`**。评审者写 OPEN 本身就让位置未覆盖；旧顺序「未覆盖 → 重判」遇到
   「内容没变、finding 仍成立」时会变成 重判→OPEN→重判 的死循环（D01 scope r02→r03 实测：
   18 轮 / 29 finding / 0 decide）。`plan` 侧有同一道闸，挡住「不看 next 直接 plan」的绕行。
6. `fix`：未清 P3 当轮修掉（同样要有提交）；修完 → `gates` → 回到 1。
   连续两轮只有 P3 之后，`fix` 是**收尾修复**（`next` 带 `tail`）：修掉 P3、自查提交，评审到此
   为止，不再开评审轮（见下面「收尾」）。

**空转与死循环的刹车**（都是 `next` 的机械判据）：
- 同一轮同一角色连续作废 ≥4 次 → 不再建议重派；剩下的角色都卡住 → `stalled`。
- 同一（角色，位置）连续 ≥3 轮**被安排了却没拿到有效 verdict**（反复行级无效或漏判）→ `stalled`。
  只数 plan 给这个角色安排了这个位置的轮；位置本来就覆盖着、那一轮没安排它，不算（2026-12-05 修：
  位置在几轮部分轮之后被改，旧判据立刻误判「连续 3 轮没拿到」）。
  OK / RESOLVED / RETRACTED 都算有效 verdict（撤回不给覆盖，但它是被接受的判断；不算它的话
  「OPEN → OPEN → 登记反驳 → RETRACTED」会在 OK 之前那一轮被误判停滞）。
- 同一 finding 自上次结清以来在 ≥3 份报告（按 dispatch 去重）里被判 OPEN → `author`。
- 同一份内容上连续失败 ≥3 次的门 → `stalled`（门不会因为重跑变绿；qemu 门一次约 7 分钟）。
- **P3 没有被修** → `stalled`（P3 没有 decide、也不进争议，`next` 对它只会给 `fix`）：自它最后一次
  OPEN 的那一轮起已有 ≥2 个触及本单元产物的提交，它的位置却没变——主对话在改别的东西。
  不按「被 OPEN 了几次」判：P3 只有记录级，纯 P3 的流程两轮洁净就收敛。阻断项不设这条——
  反复 OPEN 由上一条交作者。
- **最近一轮有阻断级发现（把洁净计数打脏）、下一步是 decide 或 fix，且最近连续 ≥4 个重判轮
  每轮都在报全新的 finding** → `stalled`（生成式挑刺刹车，2026-12-05；D01 outline-ch12 r28→r43
  实测 43 轮不收敛）：修一轮、换一处再报一条（换个说法就是新 finding id），计数器每轮清零，
  永远到不了「连续两轮只有 P3」。阈值 4 是给机器几次机会；只挂在「下一步是 decide / fix」上——
  作者把这一批 resolve/defer 掉之后没有待办，就不该再刹。只有 P3 的轮是洁净轮，到不了这里。
  判据分不清真问题与生成式挑刺——人工裁决：作者对本批 finding 逐条 resolve/defer；或换评审模型；
  或作者下一条消息后用 `python3 -m tools.wf author --act read --mid <作者消息 id> --doc <doc>
  --result not-read` 登记一次作者事件（`plan --cause 作者指令` 需要它），再开一轮。
  某轮没有新 finding 即断链（骨架占位不算、没有派发的轮跳过）。
- **漏判处置行** → `stalled`（2026-12-05）：未决阻断 finding 连续 ≥2 轮被安排给提出者，它却没有给出
  有效处置行（RESOLVED / OPEN / RETRACTED：没写，或写了被判行级无效），且此时没有未覆盖的位置。
  这种漏判位置级核对看不出来：同一位置另一条 finding 的 RESOLVED 已让位置覆盖，于是 `next` 给
  「已有决策，可重判」，`plan` 的零新增闸只看位置、报「上一轮零新增」拒绝开轮，照 `next` 走会反复
  报错（收尾压测 300 回合的 42 个 ENGINE_ERROR 全是它；D01 outline-ch12 §2.1 的三条同源 finding 就是
  这种形状）。现在漏掉的处置行本身算活：第一次漏判不刹（那一轮还有别的有效结论），`next` 点名补判、
  `plan` 接受；补判的一轮仍没有它，对它就是零新增——作者规则「任一轮零新增有效结论即停并报告」。
  阈值是 `Engine.SKIPPED_STUCK`。只数这条 finding 最近一次被报出 / 作者改级 / 作者 defer 之后的轮；
  不带 finding id 的 `位置 OPEN` 行、作废报告里写对的处置行都算答复（这里数的是评审者理没理它）。
  **解除只有两条路**：上一轮之后的作者事件（`next` 随即给 `plan 作者指令`），或开轮后规则指纹变了
  （`next` 给 `plan 重判`）。主对话重新登记 decide 不解除（否则「登记 → 开轮 → 又漏判」可以由主对话
  自己无限重复）；`plan` 侧同一道闸。还有位置没覆盖时不归它管——内容变了必须重审，那一轮本来就有活，
  `next` 照常给重判，计数不清零、位置重新覆盖后接着刹。
- `plan` 的零新增闸：全覆盖、无未决且洁净轮已够、此后无变化时拒绝开轮。有漏判的处置行时不算空转
  （漏掉的那行就是活）；漏判刹车刹住时 `plan` 以同一句理由拒绝。

**工具批次之后**：规则指纹（本包 + 表里引用的 brief + 门工具 + 技能）绑定在每一轮和每一次
门 PASS 上。任何一处变了：所有单元的门过期 → 逐个 `gates` 重跑即可，已登记的 verdict 不过期、
不需要重开轮；只有「还有角色缺报告」的在途轮才过期 → `next` 给 `plan 重判` 并标 `stale_round`。
例外：正处在收尾阶段、还没有收敛标记的单元（已有连续两轮洁净、P3 还没修）要多判一轮全量——
收尾豁免只认现行规则下开的洁净轮。

`verify` 的 `converged` 要求（作者裁决，2026-12-01；P3 与处置语义 2026-12-03 修订，
「只有 P3 的位置照常通过」2026-12-04）：

1. 每个位置有有效 OK/RESOLVED；**只挂着记录级 P3 的 OPEN 与 OK 同义**（评审者对该位置写 OK
   还是 OPEN 只是行文差别，`_p3_open_seq`），其余 OPEN 不算覆盖；
2. **无未决 P0/P1/P2**。一条阻断级 finding 算「已处置」只有两条路：提出者在非 void 报告里
   给了 RESOLVED / RETRACTED；作者亲笔 `author resolve` / `author defer`（记 `defer-until` /
   `defer-consequence`，到期自动回到阻断）。**位置变了不算处置**——旧实现里任何一次触及
   `os/` 的提交都会把 code 单元的全部未决 P1 从阻断清单里抹掉。
   提出者已经 RESOLVED、之后因位置或上游又变而过期的 finding 不重新成为欠账（已复审过一次），
   但它的位置要重判，提出者会在下一轮的未决清单里再看到它；
3. **P3 必须当轮修掉**，修完不需要再开确认轮。判据是 finding 的位置在最后一次 OPEN 之后
   变过（design 单元也认 `os/` 下的提交）；位置没变的 P3 仍是未决、继续阻断。
   所以连续两轮只有 P3 时，第二轮修完就收敛——新 P3 再多也一样，P3 不决定位置过不过；
4. **洁净轮计数器 ≥ 2**（`clean_rounds >= 2`）：从最后一轮往前数——某一轮全部计划角色都给出
   非 void 报告、且既无新报出的阻断级 finding（含作者 reclassify 后的级别）也无阻断级 OPEN，
   则 +1；否则清零（全 void 或残轮也清零；未派发的轮跳过）。
   不再要求「最后一个洁净轮是全量轮」（me-agent 2026-12-03 代裁 F2；作者 2026-12-05 修订案取消）：
   全量轮每轮只报 P3、每修一次就有位置过期，这一条永远凑不上（D01 body-ch12 r05–r17、
   outline-ch12 43 轮实测）。全量通读改由 `plan` 保证——有一轮洁净之后再判就是全量轮；
   `state.last_clean_round_full` 只留作显示。
   不再设单独的「确认轮」概念：每一轮都是在当前内容上独立重判，提示词不预设结论；
5. 每个角色至少一次非 void 派发；6. 门在当前切片/内容上通过；7. 上游全部 converged；
8. 工作区干净。

**收尾（作者 2026-12-05 修订案）**：连续 ≥2 轮只有 P3（或没有发现）之后，评审到此为止。
这段洁净轮里给过、**且在最后一个洁净轮开轮时仍然有效**的 verdict 算数——此后对产物的修改
（修掉 P3，连同修复必须联动的位置；design 单元含 `os/` 下的代码）不再要求重判。`next` 给
`fix`，文案是「修掉 P3、自查提交」：改动不经评审，所以主对话提交前必须过一遍这次提交；
design 单元改的是代码，要看一遍改动、跑一遍相关测试，确认符合预期。提交后 `next` 给 `gates`，
门过即收敛。边界（引擎机械判定）：

- 更早就不有效的 verdict 不豁免：洁净轮之前改过、评审者又漏判的位置照常要重判——
  捞回过期的旧 OK 就是假收敛；
- verdict 引用的上游条目变了不豁免（那不是「只修 P3」）；design 单元的依据必须带代码集键；
- 还没有收敛标记的单元（旧规则下收敛的）只认现行规则下开的洁净轮：旧轮之后改过的产物照常要
  重判，与旧引擎相同；在现行规则下判过一轮之后才进入收尾；
- 有未决阻断 finding 时不豁免；`strict_revalidate` 的单元不豁免；该轮 `plan.json` 读不到不豁免；
- 收尾期间的修改确实没有第二双眼睛：`verify` 的 `tail.commits` 列出最后一个洁净轮之后触及
  产物的提交，`progress` 与终审清单都带出来，作者终审时过目。

**收敛标记**：单元在哪次写操作（`result` / `decide` / `author` / `gates`）里收敛，引擎就在那次
操作收尾往账本追加一条 `converged` 事件（`doc` / `unit` / `head`；上次标记之后产物没动过就
不重复记）。标记写不下也不影响那次写操作——它只是留痕。
收尾豁免以最近一次标记为界：标记之后又有触及产物的提交（design 单元含 `os/`），就不是收尾
修复，而是收敛之后的改动——涉及位置的 verdict 过期 → 未覆盖 → 重开轮，重新经过两轮；只重跑门
不会让它重新收敛。标记处的提交不在当前历史里时按「改过」处理。

## code 单元的回归门

`code` 单元有**四道门**：`cargo-check`、`cargo-test`（宿主单测 + 集成测试）、`qemu-tests`、
`code-excellence`（CE-01/03/04 机械层）。回归范围与 CE 的被审清单是两件事：

- **回归范围**（`cargo-test` / `qemu` 跑什么）由设计文档旁边的两份裁决文件决定；
- **被审代码集**（CE 门扫什么、design-review 必读什么）由本篇设计声明的落点 `S1` 派生
  （me-agent 2026-12-04 代裁 ruling-6 R1）。

```
rewrite-notes/meta/design/<stage>/<NN>-test-scope.txt    每行一个 cargo 包名
rewrite-notes/meta/design/<stage>/<NN>-qemu-scope.txt    每行一个 os/qemu-tests/ 下的脚本名
```

### 被审代码集 S1（CE 门与 design-review 必读）

`Engine._code_set` 现在是**两源**：`doc_code_ref.csv` 里本篇的 C 真值 ∪ 设计文档引用的
`os/` 路径（含裸 `*.rs` 文件名按 `os/` 树 basename 解析，命中超过 8 处跳过）。

**不再并入 test-scope 的包目录**：那是「回归要跑哪些包」，不是「本篇写了哪些代码」。
D01 上旧的三源集合是 282 个 Rust 文件 / 17 万行，其中绝大多数是后续篇目的代码；
CE 门与 design-review 的必读都会被淹没，每条报告都可能读不完而 void。

- CE 门（`code-excellence`）的被审清单 = `S1 ∩ os/**/*.rs`，再排除 `build.rs`（宿主构建脚本）、
  `/tests/`（集成测试合法用 std）与 `os/qemu-tests/`；清单每次 `gates` 从 HEAD + 干净工作区生成，
  写到 `tmp/workflow-wf/codeset/<doc>-<unit>-<head12>.json`（绝对路径 + sha256），不进仓库。
- `design-review` 的必读集 = S1 的全部文件，读回执要求 100% 覆盖；三个对抗角色按 brief
  定点读（grep + 读所需范围），不逐文件覆盖——这是已知限制，不是设计优点。
- 设计文档必须把落点写进设计声明；没声明的落点由 design-review 判 P0-design-missing，
  不能靠把回归范围当审阅范围来补。
- 门绑定含 `os@HEAD`、两份裁决文件与 `doc_code_ref.csv`；design 单元的脏树检查含 `os/`
  （代码没提交就拒绝开轮/跑门，避免 PASS 绑到 HEAD 却没审到工作区）。

- 两个文件首行必须是 `# ruled: <谁> <日期>`；没有这一行、文件不存在或没有条目，门按
  「范围未裁决」失败——不允许「没人判断过」等价于「不用跑」。
- `meta/design/` 默认在 `.gitignore` 里（设计文档也是强制跟踪的）：新写的裁决文件要
  `git add -f`，否则换一台机器门就按「范围未裁决」失败。
- cargo 范围由主对话提出、设计评审确认（`regress_gate.py suggest` 给出从正文与设计引用
  推导的包名草稿）；QEMU 范围由 me-agent 判断（`prompt/me.md`）。
- 每行 `#` 之后是注释；包名后可写 `— features=a,b`（`minix-kernel` 默认带 `mock`）。
- QEMU 脚本退出码 0 才算过；2（SKIP，前置条件缺失）同样算不过，没有例外（me-agent 2026-12-04
  代裁 Q2）：本机恒 SKIP 的脚本不要列进范围，该腿交给 CI 的专门 job，并在裁决文件的 `# 未列入` 里写明。
- **路标对账先于点火**（me-agent 2026-12-04 代裁 Q3）：qemu 模式先把范围里每个脚本当作串口路标用的
  字面量（`*MARK*="…"` 赋值、读取串口日志的 grep 的字面量参数）与 `os/boot-shim`、`os/kernel-image`、
  `os/kernel` 源码里的字符串字面量逐条对；对不上就 rc=1，一台 QEMU 都不启动（实测 0.3 秒）。
  不算路标的：症状词（panic 类）、排除型 grep（`-v`）、正则元字符（`-E` 按 ERE、否则按 BRE 判）、
  十六进制地址、`### TEST_RESULT`；格式串以占位符结尾时脚本字面量可以在占位符处接着写。
  确实无法按字面量核对的行，在脚本行尾写 `# marker-check: skip` 并写明原因。
  自测：`python3 tools/wf/regress_gate.py --self-test`。
- **范围要能归因**（同上 Q1）：`run_all.sh` 是整套真机入口，没有子集参数，失败里混着后续篇的用例；
  不要把它整个列进某一篇的范围。D01 的做法：`test-d01-boot-matrix.sh` 用 `QEMU_TESTS_ONLY`
  委托 `run_all.sh` 只跑 §5.4 门① 的 12 个测试内核（过滤名没跑到按 FAIL），外加五条引导链脚本；
  其余用例由 CI 的 `qemu-tests.yml` 全量模式暴露，并在 `01-qemu-scope.txt` 的 `# 未列入` 里具名留痕。
- 裁决文件进门的绑定：改了范围，门就过期。单门超时按失败登记（cargo-test 1 小时、qemu 2 小时）。
- 实测（D01，HEAD `55d2ea1cd`，2026-12-04）：cargo-test 7 个包共约 20 秒；qemu 门冷跑 **25 分 40 秒**，
  其中 `run_all.sh` 一个脚本就占 21 分钟（约 50 个测试内核，没有子集参数），其余 6 个脚本合计约 5 分钟。
  同一次实跑 qemu 门 rc=1：2 过、4 败、1 个 SKIP（宿主 U-Boot 装载不了脚本镜像）——门第一次跑就
  抓到了三处此前没有任何门覆盖的破坏（aarch64 UEFI 的 boot-shim 编不过；两次「清过程标签」的修复
  改了串口路标、QEMU 脚本还在匹配旧串），见 `prompt/TODO-workflow.md` §5（§25 的缺陷清单已在 code 单元修复）。
- `cargo-check` 按 AGENTS.md 的权威配方在 `minix-ci:1.94` 镜像里跑；镜像自身不带 cargo
  registry，所以门把宿主的 `~/.cargo/registry` 只读挂载进去、设 `CARGO_NET_OFFLINE=true`。
  宿主没有该 registry 时这道门按失败（rc=125）登记。**不要**去掉离线标记：容器联网更新
  crates.io 索引在无人值守时卡死过（2026-12-03 实测，`fdt` 等依赖解析不了）。

## 草稿账本（先用便宜模型把整篇跑一遍）

`python3 -m tools.wf --ledger <目录> draft-init --note "…"` 把一个**新的**账本目录标记为草稿账本
（目录里多一个 `DRAFT` 文件；有历史的账本不能改标）。之后所有命令都带 `--ledger <目录>`。

- 不变：首条消息逐字一致、读回执、报告出处、禁读集、修复提交、门——「真做事」的要求一条不少。
- 变两处：**不限模型档位**（免费/低档模型也可以当评审者）；它的「收敛」**不是完成证据**
  （`author read pass` 被拒；`handover`/`progress` 打 ⚠）。
- 状态机没有第二条车道：草稿轮的事件即使被并进正式账本，也会在读取时整体剔除。
- 用法：草稿账本里把全篇跑完（该修的都修了、都提交了），再在正式账本上从 `首次` 跑一遍。
  正式轮面对的是已经改好的文本，轮次自然少。

## 省 token 的用法（不影响判据）

- **主会话每个单元换一个新会话**：对新会话说「阅读 `prompt/resume/Dxx.md`，然后按它工作」。
  入口文件不含进度，进度由 `handover --doc D` 的几 KB 简报给出。
  实测两个长命主会话平均上下文 45 万 token，占总 token 的 64%。
- **夜间无人值守**：不要让一个主会话从头跑到尾；用「主管会话按单元另起工作会话」或动态工作流，
  见 `prompt/resume/README.md`。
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

- `code` 单元以设计文档为位置、C 源为必读；**design-review 的必读集是本篇代码集 S1 的全部文件**
  （读回执 100% 覆盖），三个对抗角色按 brief 定点读（grep + 读所需范围），不逐文件覆盖
  Rust 源码。回归门（cargo-test / qemu）跑的是裁决文件列出的范围，不是全 workspace。
- design 单元（`code`）的 verdict 依赖绑定本篇**代码集**（me-agent 2026-12-03 代裁 D2，
  2026-12-04 ruling-6 R1 收窄）：`@codeset:<doc>` 是代码集的聚合哈希，`@scope:<test-scope 路径>`、
  `@meta:db/doc_code_ref.csv` 是两份范围文件的内容哈希。代码集 = `doc_code_ref.csv` 的 C 源
  ∪ 设计文档引用的 `os/` 路径（含裸 `*.rs` 文件名在 `os/` 树上的解析；同名超过 8 处的通用名跳过）。
  **test-scope 的包目录不再并入**（那是回归范围，不是审阅范围）。
  集内任何文件变了，涉及位置的 verdict 就过期；没有带这三个键的旧 verdict 一律过期
  （fail-closed，迁移不改写历史事件）。
- **CE 机械门的已知边界**：CE-01/03/04 只做文本级判定（no_std 边界、硬件名、`Rc`/`RefCell`）；
  `#[cfg(test)]` 与显式 `mod mock` 里的代码不算被审目标，`build.rs` 跳过。
  它不判语义，CE-02/05..08 仍由 design-review 的八行判定承担。
- 跨篇覆盖审计（哪个生产 `.rs` 没有被任何设计文档声明为落点）还没有单独命令；
  ruling-6 R1.6 要求补一个只读检查，未实现。
- 2026-12-03 实测：`cargo test -p minix-arch --lib` 与 `cargo test -p minix-vm --lib` 在 HEAD 上
  编译不过（CI 不跑这两个包的测试；`kernel-tests.yml` 已补 `arch-tests` 腿）。code 单元的
  `cargo-test` 门在它们修好之前不会过。
- **D01 的 code 单元目前是红的，而且是有理由的红**（2026-12-04 实跑，三条根因都定位到提交）：
  `c31b7fd6b`（清 clippy 欠账）删掉了只在别的 cfg 下用到的导入——aarch64 UEFI 的 boot-shim 编不过、
  minix-arch / minix-vm 的宿主测试编不过；`61515c049`、`69d924836`（清过程标签）改了三处串口路标，
  QEMU 脚本还在匹配旧串。修复走 code 单元（每条红→绿、提交），再重判一轮；清单见
  `prompt/TODO-workflow.md` §5。
- 正文与大纲的 `§N.M` id 相同；finding id 已把 unit 计入哈希，但正文 verdict 引用
  「大纲节点」时仍用同一个 id（basis 优先取正文自己的节）。
- 重判轮在洁净轮计数为 0 时只派要判的位置（未覆盖的 + 该角色自己的未决 finding 所在的）；
  凑洁净轮计数的那一轮、已有一轮洁净之后的补判轮、「作者指令」轮是全量轮。
- **收尾期间的修改不经评审**（作者 2026-12-05 裁决：主对话自查提交，不另开评审轮）。
  `next` 的 `fix` 文案要求提交前自查，`verify.tail.commits` / `progress` / 终审清单列出这些提交；
  主对话若在收尾期间夹带与 P3 无关的改动，引擎拦不住——这是对主对话的要求。
- **规则批次之后**：规则指纹变了，所有单元的门过期，已收敛的单元要等 `next` 给的 `gates` 登记之后
  才有收敛标记。在那之前它们没有收尾豁免（洁净轮不是现行规则下开的）：改过的产物照常要重判，
  不会被当成收尾修复。
- **主对话不照 `next` 做时，引擎刹不住**：`next` 只读、不写账本，分不清「第一次要 fix」和
  「第十次要 fix」。`next` 给 `fix` 之后主对话既不改文件也不重新 `decide`（ESCALATE / ADJUDICATE）、
  只是反复调 `next`，就会一直拿到 `fix`。`fix` 的文案已写明这两条出口；这是对主对话的要求，
  不是机械保证（2026-12-04 模拟器 S14）。
- **漏判刹车刹住期间，主对话改产物可以再换一轮**：改动的位置未覆盖，内容变了必须重审，`next` 照常给
  重判（漏判计数不清零，位置重新覆盖后接着刹）。主对话若靠「每次改一处产物」躲开刹车，引擎拦不住——
  每个循环都要一次真实提交，`progress` 的 diff 可见。`stalled` 的要求是停下报告，不是改文件。
  要加硬上限（连续漏判到某个数之后，有未覆盖位置也不再开轮）需要作者点头：那是新增一个阈值。
- **作者 `defer` 一条 P2 之后**，评审者仍要对那个位置给 OK 才算覆盖；提示里写明这条 finding 已被
  作者 defer，并对它写一行 OPEN 即可。这一行 OPEN **不影响洁净计数、也不计争议**（2026-12-04 修：
  此前每轮都被它判脏，`next` 无限要求再判一轮，而且没有任何刹车触发）。
- **评审者会话里不得运行会写账本的 wf 子命令**（`plan` / `result` / `decide` / `gates` / `author` /
  `recover` / `draft-init`）：报告整份作废。评审者自己 `decide` 给自己的 finding 登记反驳、下一轮再撤回，
  就绕过了「阻断级 finding 不能单方面撤回」。只读子命令（`preflight` / `verify` / `next` …）带
  `--ledger` 的自检照旧放行；整条 shell 命令都扫，用 `&&` 串起来、放进 `$(…)` 或反引号也一样。
  **看不到的**：在 python 代码里直接 import 引擎（`python3 -c`、脚本、heredoc）。这是对评审者的
  要求，不是机械保证；账本里的 `decide` 事件没有会话归属，主对话应当核对自己登记过哪些。
- **位置的 OK 行不能与该位置上 finding 的处置行写在同一份报告里**：提出者对挂着未决阻断级
  finding 的位置写 OK，这一行不作数（finding 的 RESOLVED / RETRACTED 行各自照常登记：RESOLVED 行
  通过后位置即已覆盖，RETRACTED 的位置下一轮再给 OK）。所以提示模板对这种位置不列 `<OK|OPEN>` 行，
  只列 finding 的处置骨架；评审者照事实行补了 RESOLVED 行却还留着 OK 行时，拒收语只叫它删掉那一行
  （D01 草稿 r26/r27 回放：旧文案对已经写了 RESOLVED 的报告仍说「修好了就写 RESOLVED」）。
  位置只挂着 P3 时不受影响，OK 照常作数。
- **作者的 finding 只有两条去向**：FIX（修掉并提交，由本单元角色 RESOLVED 确认）或 ESCALATE
  （首见即可，交回作者）。`decide` 拒绝对它登记 ADJUDICATE——评审者无权替作者撤回，
  反驳没有对象；旧版本允许登记，随后 `next` 叫开轮、评审者照模板写的 RETRACTED 又被拒、
  `plan` 再被空转闸拒绝，两边永久打架。旧账本里若已有这种 ADJUDICATE，`next` 按「没给去向」重新 `decide`
  （评审者在那之后仍判 OPEN 也一样，不会被当成「反驳已交给提出者」的争议——那条反驳从没进过它的提示）。
- `seam` 单元的必读集是整篇切片，不再把各章切片重复列一遍（同一份文字不读两次）。
- P2/P3 与待拍板清单见 `prompt/TODO-workflow.md` §5 的 30.3（17 条）。
- `plan.json`/提示在 `tmp/workflow-wf/runs`，不入库；账本记了 `plan_sha`/`prompt_shas`，
  tmp 被清理后该轮不能重放。
- opencode 读回执的 P0 已修，但尚未在真实 opencode 会话上复验。
