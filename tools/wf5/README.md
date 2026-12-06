# tools/wf5 — 一个计数器，一种轮

wf5 替换 `tools/wf`。规则只有六条（作者原话见 `prompt/WORKFLOW-V5-PLAN.md` §1）：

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

| action | 做什么 |
|---|---|
| `fix` | 按列出的 finding 改文件、提交；阻断项的提交说明写 `Refs: F-…`，P3 写 `P3: F-…` |
| `round` | 跑 `wf5 round --doc <篇> --unit <单元> --model opencode-go/hy4-flash` |
| `done` | 跑 `wf5 done --doc <篇> --unit <单元>` |
| `upstream` | 先完成上游单元 |
| `author` | 停下来交给作者（证据损坏，或同一目标三次仍成立） |
| `handoff` | 轮数用尽，如实移交 |

主对话不需要读报告、不需要转述提示、不需要写报告。引擎自己起会话、自己验收、自己入库。

## 命令

```
next     --doc <篇> [--unit <单元>]        下一步做什么（唯一入口）
round    --doc <篇> --unit <单元> [--model <模型>] [--notes <说明>]
                                          跑快门 → 并行派发全部角色 → 接受 → 入库
done     --doc <篇> --unit <单元>          从 git 读最近两轮 plan 重做出处核验 → 全部门 → 写完成
status   --doc <篇> [--json]               整篇一张表
author   waive --doc <篇> --finding F-… --mid <消息号> --digest <原话片段>
author   edit  --doc <篇> --commit <sha> --mid <消息号> --digest <原话片段>
audit    --doc <篇> [--unit <单元>]        重做全部报告的出处核验（含作者记录）
selftest                                   单元测试 + 各门工具自己的坏样本自测
```

模型白名单：`opencode-go/hy4-flash`、`opencode-go/deepseek-v4.1-flash`。每次派发都显式传模型。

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
```

报告与 plan 都必须只由一个提交引入、且之后没被改过；被改过即证据损坏。
`tmp/` 清掉也能从干净克隆复算状态；`done` 的在线核验会跳过 `tmp/` 下的提示与切片。

## 一轮里发生什么

1. 工作区必须干净；快门（除 `cargo-test`/`qemu-tests` 外的门）先跑，不过不派发。
2. 引擎为每个角色生成派发号、任务说明（位置、上游结论、术语、已豁免项、未结 finding 与修复的 diff）、
   必读集，起 `opencode run --session <派发号> --model <白名单模型>`，并行等全部结束。
3. 接受：会话号与首条消息逐字核对；逐条回复的模型在白名单；必读按行 100%；报告只能由该会话的
   `Write`/`Edit` 写成（严格重放，没有兜底）；只能写报告路径；禁读集（别的报告、作者记录、
   旧账本、历史元数据）一次都不能碰；格式、位置覆盖、处置行、引文、引用、MUST 探针都核对。
4. 不合格当场向同一个会话发纠错消息（最多两次），仍不行换新会话重派（最多两次），再不行移交。
5. 全过：写头部（含真实读回执）、写本轮 plan，与报告一起入库。工作区多出报告以外的改动即移交。

## 证据的信任边界

- 不允许假工作：没有开关可以跳门、复用旧报告、代写报告；报告与 plan 只读；完成从证据重算。
- 修复必须真的改：`Refs:` 提交必须改动该 finding 所在位置的文本；`P3:` 提交必须按条数计、
  改到每条被引用 P3 的位置；空提交、改在别处、合并/二进制提交都不算。
- 作者编辑：`author edit` 的 `commit` 记的是那次编辑（可以事后补登），不算实质改动；
  消息号与摘要串会被核对（否定语境不算授权）。
- 同一 finding 三次仍成立，或同一位置三个不同轮次都报阻断，转作者。
- 规则在单元完成之后变了：不重开已完成的单元（新规则只作用于未完成的单元）。
- 主对话和引擎是同一个系统用户：这套设计拿掉了所有「走近路」的开关，但挡不住存心伪造证据。
  要硬保证只有权限分离（见计划附录）。

## 开发与自测

```bash
python3 -m unittest discover -s tools/wf5/tests -t . -q   # 76 个测试，约 1 分钟
python3 -m tools.wf5 selftest                             # 上面的测试 + 14 个门工具自测
python3 tmp/workflow-v5/soak.py                           # 大 soak：20 个随机种子（会话产物，不入库）
```

回归测试里的假评审者是 `tools/wf5/tests/opencode`（shim）+ `fake_opencode.py`：
它按场景写报告、写工具调用、写临时会话库；六类伪造（骨架、白名单外模型、没读全、写别的文件、
篡改报告、多一条用户消息）与三类新伪造（heredoc 写报告、shell 重定向写、`grep -v` 绕过禁读）
各有一条测试。
