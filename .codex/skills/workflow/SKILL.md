---
name: workflow
description: Workflow v4 的 14 步编排入口。用于开始/完成/查看单篇的步骤，检查上游冻结、顺序、失效传播与 checklist 空项；也用于派发输入包校验与规则注入。用户说「推进 workflow」「跑 14 步」「开始某篇的某一步」时使用。
---
# Workflow v4 编排

## 先加载

1. `python3 tools/rule-inject.py --layer L0`（常驻五条）。
2. 按任务加载 L1：`--task doc-review|code-review|test-audit|outline-review`。
3. 命中条件时加载 L2：`--trigger p0-patterns|chapter-contract|publication|unsafe|fix`。
4. 大纲与章级 brief 在 `prompt/briefs/`；大纲模板在 `prompt/review-rules/outline-template.md`。

## 命令

```bash
python3 tools/workflow-run.py start --doc <rewrite-notes/.../NN-*.md> \
    --stage <stage> --step N --expected-new-info "本轮想拿到什么" \
    --new-info-proxy root_cause
python3 tools/workflow-run.py complete --doc ... --step N \
    --new-info-hit yes|partial|no --new-info-evidence <本轮新结论产物> \
    --artifact <产物> --reports <报告目录>
python3 tools/workflow-run.py status --doc ...
python3 tools/workflow-run.py next --doc ...
python3 tools/workflow-run.py invalidate --code-path <path>
python3 tools/workflow-run.py dispatch-plan --doc ... --step N --out <dir> [--artifact <path>]
python3 tools/workflow-run.py dispatch-result --plan <dir>/plan.json --role <role> \
    --report <dir>/reports/<role>.md --task-id <harness-task-id> \
    --session-id <subagent 的运行时 session id> \
    --transcript <harness 落盘的会话记录>
# dispatch-result 的 --transcript 必填：须含 PLAN-SHA 与 TOKENS-IN/OUT，缺则登记无效。
# 裁决 ②A：--session-id 必填于语义步——工具反查运行时库（真实 token/时间窗），
# 通过 → evidence=verified；语义步 complete 只认 verified（缺 session-id 上限 weak）。
# 顺序：me-case 生成案件卷与 me-plan → me-agent 冷启动写 me-NN.md（含 PREJUDGE + 逐项决策）
#       → me-result 登记：
python3 tools/workflow-run.py me-case --doc ... --step N --out <dir> [--reports <dir>] [--artifact <path>]
python3 tools/workflow-run.py me-result --doc ... --step N --verdict PROCEED|BLOCK|ESCALATE \
    --out <dir> --report <dir>/me-NN.md --task-id <harness-task-id> \
    --session-id <me-agent 的运行时 session id> \
    --transcript <me-agent 会话记录>
# 登记/关闭/降级 finding：关闭与降级须「署名 + 实质证据」两个半边——
# 证据 ≥20 字符的复核依据（复跑命令/锚点/实测输出），「已修复/没问题」类
# 空话被拒；带 --delegated 时同样受实质证据约束。
python3 tools/workflow-run.py finding --doc ... --step N --id <finding_id> \
    --status closed --evidence "<复核依据>" [--delegated | --author-evidence <…>]
# me 判 ESCALATE 时，me-NN.md 必含四个行内标签（逐字）：我的倾向： / 不判的原因： / 还缺的证据： / 已完成：
# ——me-result 机械校验，缺一拒绝登记。ESCALATE 的边界只认 me.md「我不允许代裁的范围」一节
# （me-case 会把该节逐字注入案件卷）；被拒的 ESCALATE 不得绕过：重派 me-agent 补齐，
# 或按该节改判 PROCEED/BLOCK。
# 二选一：--author-evidence <session:…>（作者亲签）或 --delegated（代签）
python3 tools/workflow-run.py ratify --doc ... --unit <unit> \
    [--author-evidence <session:<message-id>> | --delegated] \
    [--override-block --reason <理由>]
# 亲签/代签都落 completed-waived；亲签额外记 ratified-by-author 事件
# （作者签过以事件为准：亲签步骤从追认队列出队、skip-audit 消警）。
# --override-block 只能走亲签通道（BLOCK/ESCALATE 不得代签放行）。
# author-read pass/veto 必须带非空 --note（读者记录文件）；只在 14 步终态门通过后可用。
python3 tools/workflow-run.py author-read --doc ... --stage <stage> \
    --result pass|veto|not-read --author-evidence <session:<message-id>> \
    --note <读者记录文件>
```

## 纪律

- 14 步顺序不可跳；上游未冻结不得 start；一篇未完成不开下一篇（D00 用 `--d00`）。
- **第 1/2 步也有审查角色**（作者 2026-11-29）：`scope-auditor` 判边界与主线可落地，
  `fact-auditor` 逐条核对事实真伪（方向反了 / 主体错 / 范围过宽 / 越界冒充）。
  `complete` 要求「绑定当前产物 sha 的 dispatch-result」，缺派发即拒；
  scope/fact 的错会被 step3/4 原样继承，不许只靠机械门放行。
- **发现必须分级**：`## 发现` 下每条写 `N. [HARD] **标题** (锚点)：现象/后果/修法`
  或 `[SHOULD]`。`[HARD]` 落 P1、阻断冻结；`[SHOULD]` 落 P3、记欠账但由 step14 收口
  （不阻断）。缺分级或缺锚点的报告由 `dispatch-result` 直接拒收。
- `complete` 要求 checklist 每项「结论/证据/位置」齐全，证据必须覆盖本步 Gate 命令；
  未批准 defer 拒绝冻结；`new_info_hit=yes/partial` 必须带可复核的
  `--new-info-evidence`，且命中已登记的代理量；`new_info_hit=no` 写 `stopped`，
  阻断下一步，只能 `--reopen --reason` 继续。
- 第 5 步（代码撰写 + 审查收敛）是唯一代码步：产物是 `freeze-code` 生成的
  `code-freeze.json`，本步必须有窗口内真实提交（reuse 已删除）。同一步派发
  `design-review`（`MUST-ITEMS: 8/8`、`DESIGN-VERDICT: SOUND`）+ 三对抗角色
  （`code-correctness`/`test-audit`/`design-subtraction`）。**step6 已合并入 step5，
  不再单独开工；没有“沿用 step5 报告”的路径。** 三角色报告写 `CODE-ACTION: new`
  与各自探针（`反例:`/`变异:`/`删法:`）；cargo test/clippy 只是 hygiene 门，
  不构成设计通过的证据。
- 第 14 步六份报告必须写 `SCOPE: SEAM-ONLY`，只查衔接、不重审冻结章。
- **门禁没有豁免开关。** 机械门在 `complete` 时无条件执行；不存在
  「带署名/理由即可跳过」的参数。无人值守的合法路径是代签：
  `ratify --delegated`（落 `delegated-by-me-agent`，进 `tmp/delegated-review/`
  追认队列）；作者亲签用 `ratify --author-evidence <session:<message-id>>`
  （账本记 `ratified-by-author` 事件；`session:` 须命中本地会话库真实用户消息且正文含本次操作摘要串，查无即拒 fail-closed）。
  两者都保留全部机械门，只改变「谁验收」。
- **新增/删除门必须同步声明表。** `complete` / `dispatch-result` / `ratify` 里
  以错误列表/returncode 直接决定命令失败的判据函数登记在
  `tools/workflow-run.py` 的 `WIRE_GATES`；不以错误列表直接决定失败的辅助函数
  列入 `WIRE_NON_GATES` 并注明理由（它们须已有命令级或函数级专项用例）。
  `--self-test` 对每道门做行为级 liveness（命令入口真的走到调用点）与
  potency（注入一条错误，命令必须失败）。入口新增未分类的模块函数直接判红。
  「源码里还有这段文字」不算接线——只挡字面删除，挡不住把整块重新嵌回
  `args.reports and not GATE_STUB` 分支（实测形态）。
- 作者阅读是**最终终态**，不是任一步骤的前置。**禁止中途请求作者阅读或对半成品求 author-pass**；
  中途的读者验证由真实派发的 beginner-me / 编辑 / 学生报告承担。先跑
  `workflow-run author-read-eligibility --doc ... --stage ... --delegated`（只读自查）
  或带 `--author-evidence <…>`（作者亲签）通过，才允许
  `author-read --result pass|veto|not-read --author-evidence <…> --note <读者记录>`；
  未达终态时该命令机械拒绝
  （14 步全部处于完成态：frozen / completed-waived；全严重级 open=0；
  各语义步 dispatch-result + me 预审齐备）。
  `veto` 追加 open P0。
- 代码冻结：第 6 步后写 Ch3–Ch6 不得改代码；改代码只作废 `doc_code_ref` 命中的步骤。
- 修复与正文撰写留主对话；审查类 subagent 只做读/审/核对，输入包四项必填。
- **审查独立性必须是账本事实，不是报告里的字符串**（subagent P0）：语义步 3/4/5/6/7/8/
  9/10/11/12/13/14 必须先 `dispatch-plan`，由主 agent 用 harness Task **真派发**各角色，
  子 agent 读 plan.json 取 nonce、写 `DISPATCH-ID/PROMPT-SHA/角色探针`，再逐个
  `dispatch-result` 登记；缺登记的报告一律不计入收敛。`report-provenance-check.py`
  校验正文信息量 + 角色探针 + 发现句不重复，旧的 `REVIEWER-MODEL/ISOLATION`
  自报字段不再是独立性证据。
- me-agent 每语义步按 `me.md` 冷启动预审（`me-case`→`me-result`）；完成落
  `provisional-frozen`，按 unit `ratify` 后才转完成态（`--delegated`→`completed-waived`，
  `--author-evidence`→亲签事件），下游才放行。
  `ratify` 对 me 判 `BLOCK`/`ESCALATE` 会拒绝，除非 `--override-block --reason`（留 open P0，
  且只能走亲签通道）；缺 me 预审记录也 fail closed。me 的 verdict 本身不是冻结门，但能拦住作者注意力。
- 出版门 `--require-me-pass` 要求最终 unit 已追认且 me PREJUDGE=PROCEED。
- 没有命令与输出的「已完成」作废。
