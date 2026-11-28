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

### 终态
- 全部提交落 workflow-refactor-v4 分支（7f71429f2 起共 14 个提交）；六套自测 + 十项门禁全绿。
- dry-run 产物（三报告、me 卷、transcript、副本账本）在 tmp/loop3/，不入库。
- 已知边界：freeze_integrity_errors 的条目-sha 分支无独立自测（逻辑内联于 complete，
  由 P1-5 手改场景的正/负例间接覆盖）；Task 子代理的 transcript 依赖
  sess_subagent_agent_* 会话记录在 zcode 库中存在（本机实测可用，跨环境需验证）。
