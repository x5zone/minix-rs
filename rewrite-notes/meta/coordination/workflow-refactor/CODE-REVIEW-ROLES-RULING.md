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

## 回归记录（三轮，改完即补）

（待三轮回归 review 完成后回填）
