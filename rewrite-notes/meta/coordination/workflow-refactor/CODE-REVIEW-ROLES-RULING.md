# RULING: 代码步对抗式审查强化 + 证据链收紧（w4-code-review / w4-reuse / w4-ev1-3）

日期：2026-11-28　版本轴：prompt/VERSION 4.0 → 4.1
裁定人：作者（经 AskUserQuestion 三问确认：四条全做 / step5=三角色复审 / session: fail-closed）
输入：四线 bagging 对话（reuse 免检性 / 代码步角色缺口 / completed-verified / session: 伪造点）

## 裁定一：代码步三对抗角色（唯一新增装置）

**缺口**（实测）：`roles_for_step(6)=("design-review",)` 一个「判 CE-01..08 合规」角色；
`REPORT_STEPS` 不含 5；`reviewer=test-audit` 账本计数 0；13/13 design-review 全 SOUND、
FAIL 行 0。测试门只守「能跑」，设计质量与教学可读零独立视角。

**裁定**：三个互斥轴各成一个角色，不合成一个（合成即退回「判合规」）：

| 角色 | 探针 | 问什么 | FAIL 判据 |
|---|---|---|---|
| code-correctness | `反例:` | unsafe 前提/ordering/errno 对位/执行模型/FFI | 具体反例（锚点+触发条件+后果） |
| test-audit | `变异:` | 五维+每报告 ≥1 次真变异演练（先红后还原） | 具体反例（断言原文/命令/对账） |
| design-subtraction | `删法:` | 删整层抽象/内联单实现 trait/新概念账/[ARCH] 三处一致 | 具体替代方案（语义覆盖不减） |

无具体反例的「感觉可更优雅」一律 SHOULD，不进门（防安全剧场，合 me.md 原则）。

**布置**（作者裁决）：`REPORT_STEPS += 5`，step5 与文档步「写完即审」同构
（本步冻结 code-freeze.json + 三角色真派发 + me 预审）；step6 = design-review +
三角色复审，aggregate_sha 与 step5 相等可沿用 step5 报告（`carried_code_report`：
plan5 产物 aggregate 绑定 + 报告文件新鲜 + step6 无该角色派发），收敛期改代码必须重派。

**三处同改清单**（少一处即重演「规则写了、装置没接」）：
roles_for_step / REPORT_STEPS / BRIEFS_FOR_STEP / EXTRA_TASKS / PROBE_FIELDS /
check_reports（trio 断言 + CE 块限定 design-review + CODE_STEPS sha 绑定）/
report-provenance-check（三探针 + 沿用证据链）/ rule-inject TASK_BRIEFS /
must-items.tsv（CR/TA/DS × step5/6，marker 落 brief）/ checklists S05-7+S06-12 /
workflow SKILL.md 语义步列表 / 变异自测（删角色→roles_for_step 精确元组断言红）。

## 裁定二：reuse 诚实化（不删机制，剥夺免检性）

**事实链**：D02 的 `code_step_action=reuse` 是冻结后手改进 code-freeze.json 的
（freeze-code 从不写该字段）——声明面不受完整性保护，比「没落账」更深一层。
doc_step.csv 无此列，账本看不见零改动。

**裁定**：
- 复用声明是 `freeze-code --reuse-decl` 的输入：reason + `reuse_anchor`
  （真实 decision id 或可解析 `[symbol](path)`）经校验写入冻结条目；re-freeze 冲掉手改。
- doc_step 新增 `code_action`/`code_action_reason` 两列（惰性列迁移），complete 真写。
- 三角色以复用模式审「复用代码凭什么继续适配本篇契约」——零代码改动可承认，
  零设计审查不可承认。
- 不新增「本篇无代码」第三态（作者此前已表态：先不开）。

## 裁定三：session: 证据存在性核验（fail-closed）

`session:<message-id>` 原先任意 ≥8 字符即过。现改为：引用必须命中本地会话库
`~/.zcode/cli/db/db.sqlite` 的 message 表且 `role=user`（查 no-harness-transcript.py
同款先例），查无即拒。A4 哲学不变：不宣称证明「作者打字」，只保证引用不是编造的。
自测经 `_SESSION_DB_OVERRIDE`（进程内开关，CLI 不可达）注入 stub 库。

## 裁定四：删 completed-verified，「作者签过」是事件不是状态

verified=0 步使用、与 waived 在全部门上等价。删除后：
- `DONE_STATUSES = (frozen, completed-waived)`；ratify 两通道都落 waived，
  区分留在 `unit-ratify.reviewer=ratified-by-author` 事件（唯一口径）。
- pending-review 出队、skip-audit 消警均按亲签事件覆盖判断（逐 (doc,step) 核对保留）。
- 真实账本 smoke：119 个语义步如实报警待追认——设计行为。

## 附带修复

- `me_integrity_errors` 同秒并列时 `max(key=_at)` 取先插入者，会把已被
  me-XX-rereview 取代的旧报告当最新而误判篡改（预存 flaky，C1 时序扰动暴露）；
  并列改按账本插入序取后者。
- `schema.sql` 的 review_event 补 notes 列（14 vs 15 列实测漂移）。
- finding 关闭/降级补齐「证据」半边：≥20 字符复核依据，拒空话模板句（F1-C 已有署名）。
- author-read `--note` 加读者记录实质下限（≥30 字符、拒模板句）。
- 夹具日期 2999→2099（git approxidate 对超远年份解析异常，实测返回了今日提交）。

## 方法论底稿（prompt/resources L6.5 消费协议：借原则不抄文本）

- 正确性 ← fresh-eyes-sarthib7（Refute 姿态、证据不给结论）+ adversarial-rust
  （异质心智模型残留分类学）。
- 测试有效性 ← fresh-eyes-review-dely0（反向前置、先红后绿、防伪造证据的机械门）
  + graham-code-review（行为覆盖 > 行覆盖）。
- 减法教学 ← thermo-nuclear（code judo：删整层而非少几行）+ bellard-review
  （最小实现哲学、单人维护者清晰度）。

## 回滚出口

- 三角色：`roles_for_step` 回退为单角色 + REPORT_STEPS 去掉 5 即恢复旧门；
  brief/must-items 留档不影响判定（marker 校验会红，需同步回退 must-items.tsv）。
- reuse 列：code_action 列读取方仅 complete/pending-review/status；置空即旧行为。
- session: 核验：`_SESSION_DB_OVERRIDE` 之外无旁路；回退需恢复旧 len>=8 分支（不建议）。
- verified 删除：状态值不再被产生；若需恢复，从 unit-ratify 事件重算即可（事件是全量真值）。

## 回归记录（三轮，全部在真实数据/副本账本上进行）

### Loop 1 机械回归（自跑）
- 十项门禁全绿：workflow-run / workflow-ledger / provenance / skip-audit / rule-inject --check /
  ratchet / rule-citation / check-review-rules / lint-review-rules / 派生副本 --check。
- 变异演练抓到**本轮回归自身的真 bug**：roles_for_step(5) 与 ROLE_CODE 常量互比是同义反复
  （删常量成员两边一起变、自测仍绿）——改为字面量期望元组，复测确认还原绿/删角色红/删探针红。
  即「删掉门调用自测仍绿」的同型失效，在自测自身上发生并被演练程序抓住。
- 版本轴升 4.1 后两个 lint 的硬编码断言未跟（同型：门改了自测没跟）→ 修复。
- 真实账本 smoke：status/pending-review/skip-audit 按新口径工作（119 语义步如实报警待追认）。

### Loop 2 一致性回归（派 1 独立 subagent，8 项全覆盖）
- 0 P0；3 P1（me.md 语义步清单缺 5 / finding 证据规则零文档 / AGENTS.md 派发段口径）+
  8 P2（注释 verified 残留、案件卷标题硬编码六视角、CI 缺 provenance 自测等）——全部修复提交。
- 结论：装置层自洽，问题集中在文档面滞后于装置——「规则写了装置没接」的反向同型。

### Loop 3 对抗回归（派 4 个真派发 subagent + 1 冷读 subagent）
- **三对抗角色真派发（D02 真实冻结代码，副本账本）**：三份报告全部 UNSOUND 亮红——
  code-correctness HARD=1（`place_modules` 源侧镜像跨距 disjointness 门缺失），
  test-audit HARD=1（ImageBump 分配契约全仓零断言主张 + 宿主 `cargo test -p kernel-image`
  空转绿；真变异演练 ×2 先红后还原），design-subtraction HARD=3（`say_hex` 22 行双份拷贝
  可收编等）。**「跑绿了但设计差」第一次由流程抓住，而非人工抽样。**
- 三报告全过 provenance 链（DISPATCH-ID/PROMPT-SHA/探针/真 transcript 来自 zcode 用量库，
  sess_subagent_agent_* 口径）→ me-case → **me-agent 真预审判 BLOCK**（ImageBump 零断言、
  place_modules 缺源侧门给修法；say_hex 判无证据重开已记录决定）→ me-result → 终态门
  残余恰为 3 亮红 HARD，ratify 被 sticky BLOCK 拦——作者注意力被正确吸引。
- **冷读 diff（P0-2/P1-x）**：2 P0 全闭合——
  P0-1 reuse 声明手改冻结 JSON 仍过 C1（声明面无完整性对账）→ code_file 加三列落账 +
  C1 账本对账；**用 D02 当年真实通过旧门的手改 JSON 复测：现被拒**。
  P0-2 `gpg:--help` 经 verify-commit exit 0 判真（零签名获亲签事件）→ 对象名十六进制白名单。
  4 P1（skip-audit 漏 5 / steps= notes 注入 / 陈旧冻结当 step6 产物 / finding 证据黑名单空话）
  + 2 P2（坐标收紧、session docstring 口径）全闭合。
- 门适配三处（真派发暴露）：代码步发现坐标接受事实/契约条目号（§01.Ch2.I4 形态，两门同步）；
  代码角色探针只须一句实质内容（坐标义务归发现行）；me A3 坐标集接受「判决-N」连字形态。

## 交叉评审（四份外部模型评审，tmp/workflow-cross-review-20261128/）

四份评审（Iceman/HungerG/HY/deepseekv4.1f）对本轮 14 提交的对抗审计，采纳/反驳记录：

**已闭合（四轮 fix commit 705be50ba..cc44c990 区域）**
- M-01/deepseek-D-01（P0，我们引入的生产回归）：SCHEMAS 加列未迁移真实 CSV，
  check rc=2 且 complete 的 ledger_check 前置形成鸡生蛋死锁 → migrate_headers。
- D-06/deepseek（P0，我的设计失误）：trio 的 UNSOUND+HARD≥1 被「缺 HARD: 0」判为
  格式非法——合法亮红的输出空间是空集。修：亮红 first-class（格式合法）+ complete 层
  UNSOUND 阻断门 + HARD 行首锚定。我此前误把「拒得对」当正确。
- Iceman-D-07 同上源；P1 评级不接受（阻断结果相同），按 P2 语义分层采纳。
- D-01/HY-D-01（P0）：session: 裸存在性可被任意旧消息满足 → digest 绑定
  （消息正文须含本次操作摘要串，三亲签口全部绑定；工具生成消息无法充当亲签）。
- HungerG-M-03（P1）：证据重放走 bash -c，`bash -c <token> 参数` 空转 → 黑名单。
- HungerG-M-08（P1）：code_file 声明列不保护 + re-freeze 残留 → 保护集 + 清列。
- HungerG-M-05（P1）：completed-invalid 毒化 check → 入枚举。
- HungerG-M-07（P1）：delegated_ratio/rushed 计入 total_alarms → advisory 降级。
- HY-A-02（P1，我的死代码）：must_report_checks 漏 step 前缀，六条 MUST 从未执行 → 修。
- HY-A-4（P0）：ledger check 三查询硬编码 frozen，waived 行逃检 → 扩两完成态。
- HY-A-5：publish-gate steps= 注入（c74562fda 漏的消费者）→ 首段加固。
- HY-A-7：author-read 本体补 skip-audit 消费（PASS 不得先登记）。
- deepseek-D-08（P0）：doc-publication-check 仍接受 author:<git-user>（176 次事故的
  原始自填手法）→ 删除，只认 ratified-by-author。
- deepseek-D-06c（P0）：ledger check 对代码产物做 assertion-set 豁免（.rs 新增
  backdoor 漂移不可见）→ 代码产物直接比 sha；freeze-code 加未提交改动拒绝。
- deepseek-D-09（P1）：「没有豁免开关」与两条存量基线矛盾 → process.md 如实列出。
- deepseek-D-06（P0，与 Iceman 同源）：见上 D-06。

**反驳/不接受**
- HungerG 硬拒（HARD-REJECT）与「装置只提高伪造成本没有改变信任根」的定性：
  A4 裁定（作者亲笔）明确同账号即同权限、审计屏障不是对抗屏障——四份评审的
  「harness 签名 receipt」方向一致且正确，但那是信任模型升级（成本：高），
  不是本轮四条线的缺陷。已在裁定中如实分级，不冒充「不可伪造」。
- HungerG-D-02「收敛规则迫使制造发现」：零欠账（全严重级 open=0）与
  「零新增有效结论即停」是作者亲笔裁定，不是缺陷；其「converged-frozen」建议
  与作者哲学冲突，不采纳（干净首轮的可达性由「真派发+处置留痕也算新增」保障）。
- Iceman-D-07 评级（见上）；HY-A-3「CODE_COORD 两工具口径不一致」：实测已一致
  （loop3c 同步收紧），评审引用的是旧状态。

**待作者裁决清单（真实缺口，按影响排序；不在本轮擅断）**
1. deepseek-D-06c 后半：freeze 前置提交改变了操作顺序（冻结=已提交指纹），
   现行 D01–D12 的操作习惯需确认。
2. Iceman-D-01/HungerG-D-01/deepseek-D-06b：dispatch receipt 升级为 harness
   运行时身份绑定（sess_subagent_agent_* 用量记录已在库中，可反查）——成本高，
   是信任模型的下一级台阶。
3. deepseek-D-10 后半：gpg: 只验「有签名」不验「签名者=作者」→ 作者公钥集合
   白名单（需作者配钥）。
4. deepseek-D-10c：step13 无审查门（REPORT_STEPS 不含 13，roles_for_step(13)
   定义了却没人消费）→ 加 13 或删六视角定义，二选一。
5. deepseek-D-03：大纲构件声明（小结=需要）→ 正文落地无门（可机械化）。
6. deepseek-D-05：pending-review 对被新鲜度过滤的旧 me 判决显示「(旧判决，需重派)」
   而非「(缺)」（D01 s3 / D02 s8 两条假阴性）。
7. Iceman-D-05：step4/8/12 的非阻断 author checkpoint（不叫 PASS/VETO）。
8. Iceman-D-06：waived 的运营 badge（待追认 vs 已亲签）在 status 强分列。
9. 147 frozen 的 legacy 迁移/视图方案（四份评审一致指出，涉及 389 篇的完成度口径）。
10. me A3 的「判决-N」放宽后空心报告可注水（HY route5）→ 判决行须带锚点的收紧。

## 九条裁决的落地（作者逐条裁决，2026-11-28）

| # | 裁决 | 实现 |
|---|---|---|
| ① | 提交先于冻结（选A） | freeze-code 脏树守卫（未跟踪新文件/夹具豁免）；作者确认 worktree 机制是早期并发时代的产物，重跑从 D01 开始即自然迁移 |
| ② | receipt 升级（选A 窄版） | dispatch-result/me-result 增 --session-id：反查运行时库（zcode turn_usage / opencode session_v2 双源）→ evidence=verified；语义步 complete 只认 verified；runtime stub 走 _RECEIPT_DB_OVERRIDE |
| ③ | 删 gpg: 密码学分支 | A4 之下同账号即同钥权限，密码学身份不在目标内；亲签唯一 = session:<msg-id> + 操作摘要绑定；deepseek-D-10 的造钥实验作为删除依据 |
| ④ | step13 = mapping-auditor（单角色） | REPORT_STEPS += 13；STEP_CHAPTERS[13]=(7,)；probe「对账:」；六视角对查找表无的放矢（作者：Ch7 从未认真读过，一扫而过） |
| ⑤ | 构件三件套（选A） | 声明逐章表格化 + 落地门（outline-landing-check，step4/8/10/12）+ editor/instructional 功能级清单；「需要→落地」机械，「不需要→不保留」语义 |
| ⑥ | me 三态 + 防分裂 | pending-review 三态显示（PROCEED/旧判决需重派/缺）；me-result 注册时校验 me-plan 的 artifact_sha == 当前步骤 sha |
| ⑦ | checkpoint（A+B） | 案件卷指针索引 + status 可见行；反馈走 author finding（有牙）；不请求不阻断不看无成本 |
| ⑧ | X 分叉（记录制） | skip-audit 拆 STRUCTURAL（total_alarms）/INFORMATIONAL（legacy+运营）；eligibility/author-read 的 skip-audit 降为信息；badge 措辞去逼迫化 |
| ⑨ | legacy 迁移（选A） | migrate-legacy：147 frozen → legacy-frozen（无 verified receipt 者）；38 条占位 open finding → historical；完成度口径 = verified receipt 步数；出版门删亲签要求 |

②B（harness 运行时签名 receipt）与 gpg 公钥白名单不采纳：A4 之下同账号即同钥权限，
密码学身份区分不出「作者签」与「AI 签」；信任根 = 真实留存的输入输出与运行时记录
（receipt），不是密码学。作者原话：「subagent 的输入是什么，输出是什么，发生在哪篇
文档哪个步骤的第几次迭代，对应的 commit 版本号，甚至可以复现现场——这才是最强的证据。」

### Loop B 一致性回归（九裁决落地后，派独立 subagent）

- P0×3 全修：REPORT_STEPS 漏 13（I5 heredoc 部分应用——STEP_CHAPTERS 已加但
  REPORT_STEPS 漏，mapping-auditor 定义了没人消费）；publish-gate --require-me-pass
  的 rat NameError（X 编辑删了 rat 行留了引用，永不通过）；parse_decl_table 表头
  带注解即 FAIL（照模板写的大纲在自己门口死锁）。
- P1×4 全修：verified receipt 口径入 SKILL.md 命令模板；S05-7 冻结前提交措辞；
  pending-review 逼迫性措辞收尾；cmd_ratify docstring 的 gpg 残留。
- P2×4：status 的 legacy 计数口径；EXECUTION 裁决计数 9；INFORMATIONAL_CATS
  入 process.md；裁定文档锚点勘误（outline-contract-check.py 而非 workflow-ledger.py）。
- 教训：heredoc 大段替换在断言失败时静默留下半应用状态——后续补丁用 Edit 工具
  精确锚定 + 每步 grep 验证。三轮回归的机械化（heredoc 断言 + grep）本身也会
  静默失败，最终以独立 subagent 扫描兜底。

### Loop C（对抗回归，两轮）

- C-1（全量攻击者）：2 P0 + 3 P1 全部修复——P0-1 receipt 反查的生产 NameError
  （_RECEIPT_DB_OVERRIDE 只在 self_test 赋值，生产 CLI 崩溃）；P0-2 carried 洗旧
  （原地重 freeze 覆盖 plan 文件 aggregate → agg5==agg6 洗白；修：plan 事件登记时
  的 doc_sha 与当前冻结文件比对）；P1-1 receipt 无内容绑定（修：transcript 声称
  token 与运行时记录交叉核对 + session 一次性消费）；P1-2 me-plan 手改绕防分裂
  （修：plan_sha 必须有对应 me-case 事件）；P1-3 落地门 fail-open（修：git 历史
  存在过 = 被删 = FAIL，从未入库 = WARN）。P2：INFORMATIONAL_CATS 自测钉住、
  role-scope 死代码复发检测（rule-inject --check）、me-case/me-result 补 --runs。
- C-2（补充面攻击者，被额度掐断但留下关键遗产）：**ReDoS**——EVIDENCE_RE 的
  `^.*(...)$` 包裹在长行上 O(n²) 回溯（n=20k→1.2s、n=200k→挂死 complete）。
  三段修复：去包裹 → containment 后前导贪婪类仍平方 → 终解 = 负向后行断言
  `(?<![\w./-])` + 贪婪类（回溯只在词元起点一次，其余起点 O(1) 跳过；
  n=1M → 0.024s，语义三例全对，路径捕获从词元起点开始更正确）。
  同修 CE_PATH/CE_LINK/FINDING_CLOSE_EVIDENCE/SEAM_ANCHOR/provenance ANCHOR
  五个扫报告文本的正则。教训：原子组只断指数、断不了逐位重扫——
  「修了还想当然线性」被复测打脸，量化必须跑到底。

### Loop C-2（恢复后的补充攻击，新供应商额度下完成）

四条攻击面实测完毕（/tmp/sec2 副本，真实账本零改动）：
- P1×2 修复：MUST 正则列不设防（恒真 `.*` 空转门 + 嵌套量词 ReDoS 挂死
  complete → unsafe_must_rx 双端同判据）；migrate TOCTOU（竞态覆写
  provisional-frozen → where 条件更新）。P2：checkpoint 索引清理后提示。
- 确认守住：me-plan 三重伪造（A4 边界，workflow-run.py 如实标注）；
  carried 新 doc_sha 绑定（合法放行/洗白全拦/报告改写 fail-closed）；
  digest 挪用（跨 doc 摘要不匹配即拒）；gpg 全仓清零（拒绝信息如实）；
  三态显示不误导（旧 ESCALATE 显示「旧判决需重派」，sticky BLOCK 不受影响）。
- 方法论脚注：C-2 是被额度掐断一次后用 SendMessage 原上下文恢复的——
  恢复时收窄范围（已修面不重复攻击）+ 要求先 git log 对齐 HEAD，
  避免攻击已移动的代码。

### v2 交叉评审（四模型定向 bagging，tmp/workflow-cross-review-v2/）

九裁决落地批（fdae05722..HEAD）的四份独立评审（Iceman/HungerG/HY4/deepseekv4.1f），
四家一致 P0 与多数 P1 已修（一个采纳批 commit）：

- **receipt 消费门判据分裂**（四家一致 P0）：complete 只匹配字符串，
  手写 7 行 CSV 即绕。修：_receipt_event_verified 回验（session 运行时反查，
  非密码学——与作者反密码学的立场一致：真实的留存记录 + 可重放，不是密钥）。
  同时解除 carried 死锁（step6 三对抗接受 step5 verified）。
- **mapping-auditor 亮红不可表达**（Iceman D-P0）：D-06 在新角色复发——
  ROLE_BRIGHT_RED 全集化，complete 阻断泛化。教训：每加一个亮红角色，
  必须同时改四处（roles/PROBE/provenance/亮红集），已在 brief 注释钉住。
- **构件声明表 csv 预切死锁**（Iceman/HungerG 双 P0）：照模板写的表在自己
  门口 FAIL——端到端复测解除。
- **zcode 聚合行非 None**（HY4-P0）：opencode 兜底死代码——多 harness
  支持的关键 bug（主会话 30 亿 token 记录能 verified、opencode 子代理反而
  拿不到，方向完全反了）。
- **publish-gate me-pass 纯子串**（四家一致）：改 sticky 口径 + 绑当前
  doc_sha + verified 回验。
- 其余：me-result receipt 同规格、eligibility X 收口、provenance 探针补 13、
  me.md 清单补 13、skip-audit 双向钉住、role-scope 真集校验、注释纪律消费、
  landing 小结锚点代理。

**反驳/不采纳**：
- Iceman「carried 绑定错对象」：aggregate 相等即「审过的代码未变」的定义本身；
  其 /tmp 复现（改 plan5 JSON）不改变 aggregate，不构成绕过。plan_integrity
  加固记录为可选加固，未做。
- deepseek P0-C1「drift 无阻断」：X 口径设计使然。代码漂移在 step≥7 start
  已硬拦 + invalidate 传播；complete 注册即当前 sha（own-drift 不存在）；
  文档漂移消费面 = status 显示 + 作者 checkpoint。非缺陷。
- HungerG 总判 HARD-REJECT：其 P1-7 竞态已被条件更新修复（其探针构造的
  frozen 行在窗口内变 provisional 时条件更新 no-op，无丢失）；P1-6 大纲
  未注入 editor 属 brief 路径问题（已补路径模板）。
- HY4 P2-2「--author-sign 与 X 矛盾」（Iceman 同）：--author-sign 是出版者
  身份元数据（谁跑了门），不是 author-pass。保留。

### 终态
- 全部提交落 workflow-refactor-v4 分支（7f71429f2 起共 14 个提交）；六套自测 + 十项门禁全绿。
- dry-run 产物（三报告、me 卷、transcript、副本账本）在 tmp/loop3/，不入库。
- 已知边界：freeze_integrity_errors 的条目-sha 分支无独立自测（逻辑内联于 complete，
  由 P1-5 手改场景的正/负例间接覆盖）；Task 子代理的 transcript 依赖
  sess_subagent_agent_* 会话记录在 zcode 库中存在（本机实测可用，跨环境需验证）。
