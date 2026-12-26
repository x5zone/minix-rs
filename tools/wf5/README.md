# tools/wf5 — 一个计数器，一种轮

wf5 替换已归档的 `tools/wf`。规则只有六条（作者原话见 `prompt/WORKFLOW-V5-PLAN.md` §1）：

1. 一轮 = 这个单元的全部角色各自在干净上下文里通读整个单元，各交一份报告。
2. 一轮之后，把这一轮发现的所有问题一次修完、提交，不分 P 几。
3. 计数器：这一轮结束时没有 open 的 P0/P1/P2 就加一，否则归零；中间有实质改动也归零。
4. 计数器到 2：修掉这一轮的 P3，自查提交，门绿，即收敛，不再评审。
5. P3 必须修。阻断项由提出它的角色在下一轮确认，别人不能替它结清。
6. 每一轮之前必有真实提交，或这一轮是计数器要求的第二眼。轮数有预算，超出是移交。

## 快速开始

```bash
python3 -m tools.wf5 status --doc 01-stage-kernel/01-boot-shim-bootstrap
python3 -m tools.wf5 next   --doc 01-stage-kernel/01-boot-shim-bootstrap
```

`next` 的输出就是主对话该做的下一步：

| action | code | 做什么 |
|---|---|---|
| `fix` | `open_findings` | 按列出的 finding 改文件、提交；阻断项的提交说明写 `Refs: F-…`，P3 写 `P3: F-…` |
| `round` | `need_round` / `confirm_fixed` / `content_changed` / `rules_changed` / `upstream_changed` / `reopen_after_done` | 跑 `wf5 round --doc <篇> --unit <单元>`（默认 `magpie/group/coding-entry`；`--model` 可换） |
| `gates` | `gate_missing` / `gate_failed` | 先修因，再跑 `wf5 gates` 重跑门；门全绿后 `next` 会给 `round` 或 `done` |
| `done` | `done` / `converged` | 跑 `wf5 done --doc <篇> --unit <单元>` |
| `upstream` | `upstream_unfinished` | 先完成上游单元 |
| `author` | `evidence_broken` / `targets_three_rounds` / `artifact_missing` | 停下来交给作者（三种原因各不相同，按 `code` 分支） |
| `handoff` | `rounds_exhausted` / `late_convergence` / `handed_off` | 轮数用尽，如实移交（作者可用 `unhandoff` 恢复） |

主对话不需要读报告、不需要转述提示、不需要写报告。引擎自己起会话、自己验收、自己入库。

## 命令

```
next     --doc <篇> [--unit <单元>]        下一步做什么（唯一入口）
round    --doc <篇> --unit <单元> [--model <模型>] [--notes <说明>]
         [--granularity coarse|fine]
                                          跑快门 → 并行派发全部角色 → 接受 → 入库
done     --doc <篇> --unit <单元>          从 git 读最近两轮 plan 重做出处核验 → 全部门 → 写完成
gates    --doc <篇> --unit <单元>          只跑全部门并更新门记录（门失败后的恢复入口）
status   --doc <篇> [--unit <单元>] [--json]
                                          整篇或单单元一张表（含每轮与最近两轮干净轮的模型）
author   waive --doc <篇> --finding F-… --mid <消息号> --digest <原话片段>
author   edit  --doc <篇> --commit <sha> --mid <消息号> --digest <原话片段>
         （作者消息里必须点名 finding 编号 / 提交短 sha；否定语境不算授权）
audit    --doc <篇> [--unit <单元>]        重做全部报告的出处核验（含作者记录）
unhandoff --doc <篇> --unit <单元> --mid <消息号>
                                          作者显式恢复一个已移交的单元（消息里要有一行「恢复 <单元>」）
selftest                                   单元测试 + 各门工具自己的坏样本自测
```

模型不设白名单：`--model` 传什么就用什么；每次派发显式传，验收逐条核对每条有实际用量的回复是否就是本轮指定的模型。不传时默认 `magpie/group/coding-entry`。

## 位置粒度（§15.4）

- 按篇开关 `table.FINE_POSITION_DOCS`：D01/D02 不在集合内，历史轮重放恒为粗粒度（按节 `§N.M`、设计文档 5 节）；D03–D10 默认细粒度。`wf5 round --granularity coarse|fine` 可按轮覆盖，写入 `plan.json` 与报告头的 `position_granularity`。
- 细粒度切分由工具派生：文档按段落/表格行/代码块（`§1.1¶k` / `¶t…` / `¶c…`），代码集 `.rs` 文件按函数、方法、常量、静态、类型与 `global_asm!` 汇编段（`os/…#符号`、`os/…#Type::method`、`os/…#asm:label`），并保留设计文档段落块。
- OK 允许连续区间简写（`§1.1¶1..5`、`A~B`、逗号并列、`path#a..b`），OPEN/RESOLVED 仍一个位置一行。
- 漏位置不整份重写、只定点补漏（§16.5 条件二），但**入库硬门始终要求 100% 位置覆盖**：当报告唯一缺陷是部分位置漏 verdict 时，引擎循环发送定点补漏消息（`dispatch.missing_verdicts_followup`），让原会话用 Edit 只补齐缺失行且不消耗普通纠错预算；补齐 100% 覆盖才验收通过入库，专用补漏预算（8 轮）耗尽仍不补齐则判本轮失败重派/换模型，绝不把残缺报告放行成洁净轮。`waive-editorial` 只豁免 P3，不再按词表豁免 P2。
思考深度用 `provider/model#variant` 表达：开轮前按 `config.THINKING_VARIANTS` 依次探测，
不可用（`Variant unavailable`）换下一个；显式 `--variant` 优先。plan 记完整选择器，
验收核对模型与 variant；不支持变体的模型落到可用档。

## 证据（全部在 git 里，入库后只读）

```
rewrite-notes/meta/wf5/<篇>/<单元>/
  r<NN>-<角色>.md        评审报告：正文由评审会话写，一行 JSON 头部由引擎写
  r<NN>.plan.json        本轮事实：head、规则、上游、每个角色的派发号/报告路径/读回执哈希
  gates/<门>@<sha12>.json 门记录（内容绑定，旧内容的记录不会被当绿）
  done.json              完成记录（从证据重算，手写不算）
  handoff.json           移交记录
rewrite-notes/meta/wf5/<篇>/author.jsonl   作者豁免与作者编辑（每条带消息号与摘要串）
tmp/workflow-v5/runs/... 运行草稿（提示、切片、日志；不入库）
tmp/workflow-v5/intake/... 收货目录：评审者只写这里，引擎验收通过后自己写证据（不入库）
```

报告与 plan 都必须只由一个提交引入、且之后没被改过；被改过、被删除或被改名（含 `git mv`
成同目录别的名字）即证据损坏。`tmp/` 清掉也能从干净克隆复算状态；`done` 的在线核验会跳过
`tmp/` 下的提示与切片。引擎自己的证据提交用 `--no-verify`（证据不是教程正文；本地
`pre-commit` 的文档门只服务作者的内容提交）。

## 一轮里发生什么

0. 沙箱自检（`sandbox.canary`）：bwrap 里写仓库必须真的拿到 EROFS，且一个真
   `opencode run --standalone` 在沙箱里写仓库必须失败。任一条不成立就不派发——
   `--standalone` 是必须的：不带它的 `opencode run` 连的是常驻后台服务，命令在沙箱外执行
   （实测沙箱里的写入真的落到了宿主仓库）。
1. 工作区必须干净；快门（除 `cargo-test`/`qemu-tests` 外的门）先跑，不过不派发。
2. 引擎为每个角色生成派发号、任务说明（位置、上游结论、术语、已豁免项、未结 finding 与修复的 diff）、
   必读集，起 `opencode run --session <派发号> --model <本轮指定模型>`，并行等全部结束。
   `round` 是同步的：在它返回前不要改工作区——评审读的是本轮 plan 的 head，中途提交会在下一轮被当实质改动。
3. 接受：会话号与首条消息逐字核对；每条 assistant 回复的模型都必须是本轮指定的那个
   （没有 token 用量的回复也要核）；必读按行 100%（Read 只给首尾两行不算覆盖）；报告只能由该会话的
   `Write`/`Edit` 写成（严格重放，没有兜底）；只能写收货目录里的报告；只能碰
   `read/grep/glob/write/edit/bash` 六种工具（`execute`/`subagent`/未知工具直接拒收）；
   禁读集（别的报告、作者记录、旧账本、历史元数据：`meta/{wf5,wf,review,coordination,db}/`、
   `deputy-log.md`、`/reports/`）按路径段边界判定（`meta/wf/` 不再误命中 `meta/wf5/`）；
   格式、位置覆盖、处置行、引文、引用、MUST 探针都核对。
   报告正文最后一行必须是 `SUBAGENT WORK END`；缺了按「没写完」拒收。
4. 不合格当场向同一个会话发纠错消息（最多两条），仍不行换一个新会话重派一次，再不行移交。
5. 全过：写头部（含真实读回执）、写本轮 plan，与报告一起入库。工作区多出报告以外的改动即移交。

## 证据的信任边界

- 不允许假工作：没有开关可以跳门、复用旧报告、代写报告；报告与 plan 只读；完成从证据重算。
- 修复必须真的改：`Refs:` 提交必须**实质**改动该 finding 所在位置的文本（只差空白不算）；
  `P3:` 提交必须按条数计、改到每条被引用 P3 的位置；空提交、改在别处、合并/二进制提交都不算。
- RESOLVED 的引文必须是这次修复在**该位置**新写出来的：位置文本在两次提交之间要有实质变化，
  引文要在位置文本的实质新增行里（只差空白不算；纯删句允许引用幸存原文）。design 单元的
  finding 允许只改 `os/` 代码，此时引文只要求是当前位置文本，代码 diff 是修复证据。
- 必读集由引擎按单元/角色重新派生核对：任务说明、职责 brief、L0 与单元规则、被审内容、
  上游产物；doc/seam 的章切片用内容哈希的精确路径，plan 自报一份空的、缺 brief/规则的或
  用假 tmp 切片名冒充的 read_shas 都不算数。
- **沙箱是强制边界**（`sandbox.py`）：仓库与禁读目录以只读挂载进 bwrap，评审者一写就当场
  EROFS；可写的只有收货目录与 test-audit 的实验目录。它替代了「用正则猜这条 shell 是不是写」
  的老做法（那套补一个写法漏一个、误一个）。`shellparse.py` 仍保留一层结构化事后检查：
  只认命令位的写动词与引号外的重定向，认不出的程序一律按「会写」处理。
- **作者授权只认整行精确式**：作者消息里必须有一行恰好是 `豁免 F-<12hex>`
  （或 `批准豁免 F-…`）；`author edit` 是 `登记 <短 sha>`。否定、条件、疑问、引用一律不命中，
  因为「不同意豁免 F-…」这类句子在旧实现里被当成授权过。摘要串与消息号仍逐条核对。
- **历史不可改写**：`reset --hard` 丢弃一轮、`commit --amend` 改写一轮，都会让 `done` 拒绝
  （查 reflog 与 `--all` 里仍可达的 `wf5(review):` 提交）。
- 门记录与报告一样是证据：必须单提交引入且之后没被改过；完成记录里的 `gates` 不能是空表，
  记下的每个门都要能在完成 commit 上重算为绿。
- 收货失败（评审者产不出合格报告、写了报告以外的文件）**不是终态**：写 `attempts.jsonl`
  留痕，下一轮照常可以再开。只有轮数用尽才是 `handoff.json` 终态；作者可用
  `wf5 unhandoff` 显式恢复（写一条 `resume` 记录，不删除任何证据）。
- 同一 finding 三次仍成立，或同一位置三个不同轮次都报阻断，转作者。
- 规则指纹从 **HEAD 的 blob** 算，不读工作区：同一 HEAD 在任何克隆、任何时刻算出同一个状态。
  规则在单元完成之后变了：不重开已完成的单元（新规则只作用于未完成的单元）。
- code 单元的 `status`/`done` 会打印 `code_delta`（自本篇首轮起 `os/` 改动 +行/-行/文件数）。
  零改动不等于假完成（文档可能描述已有代码），但一眼可见；要不要处置由作者判断。
- 主对话和引擎是同一个系统用户：这套设计拿掉了所有「走近路」的开关，沙箱挡住评审进程的越界写，
  但挡不住主对话自己伪造证据（自己写 plan 与报告再提交）。每份证据都能按会话库复核，
  但「谁启动的会话」在这个用户模型下没有机械答案。要硬保证只有权限分离（见计划附录）。

## 开发与自测

```bash
python3 -m unittest discover -s tools/wf5/tests -t . -q   # 124 个测试，约 1.5 分钟
python3 -m tools.wf5 selftest                             # 上面的测试 + 14 个门工具自测
python3 tmp/workflow-v5/soak.py                           # 大 soak：20 个随机种子（会话产物，不入库）
```

回归测试里的假评审者是 `tools/wf5/tests/opencode`（shim）+ `fake_opencode.py`：
它按场景写报告、写工具调用、写临时会话库；六类伪造（骨架、模型不一致、没读全、写别的文件、
篡改报告、多一条用户消息）与三类新伪造（heredoc 写报告、shell 重定向写、`grep -v` 绕过禁读）
各有一条测试。
