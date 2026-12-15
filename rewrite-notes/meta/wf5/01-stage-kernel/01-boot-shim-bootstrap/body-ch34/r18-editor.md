<!-- wf5 {"body_sha": "cacd578d3cda18c026deabd70878cd528ea02f7fdd9eec4a31f0dc70fc3edea1", "commit": "73ea1778377849db121dd8ca2adc605a1b2e4fe4", "dispatch": "ses_wf501bootbodych318editord5eec81742a3", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r18-cbeeb36c/artifact/body-ch34-29b86800.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r18-cbeeb36c/editor.prompt.md": 1.0}, "role": "editor", "round": "r18", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "3d430346d8b0d56c61434baeb129d9fe22137740f2297e15dea03ce9616a4ec2"}} -->
## Findings
- [P2] §3.3 — 判据段把 `reg` 长度拒绝、tag 1 拒绝、`UefiExcluded` 例外与两条 [ARCH] 差异压在同一个长句里。 — 拆成四条短项，每条一项判据。 — 依据: outline-ch34:§3.3
- [P3] §3.4 — 标题与正文五处用 `freepde_start 的旧 wire 名` 指代字段；它不是仓库里的符号，也把「旧名」这类过程信息带进正文。 — 统一写 `freepde_start`，删去「的旧 wire 名」。
- [P3] §3.2 — 23 字段表称这些字段「被删」「退场」，同节又说其中四个「仍是活字段」。 — 改称「不再进交接载荷的 23 个字段」。
- [P3] §3.2 — §3.2.4 末句「`test-kernel-map` 的 print-only 探针，不参与 PASS 判据」缺谓语。 — 改为「`test-kernel-map` 的探针只打印、不参与 PASS 判据」。

## Verdicts
- §3 OK — 对照 outline-ch34:§Ch3 大纲（设计决策）、code:§Ch3. 决策清单
- §3.1 OK — 对照 outline-ch34:§3.1、fact:fact#F4
- §3.2 OK — 对照 outline-ch34:§3.2、fact:fact#F1（P3 见 Findings）
- §3.3 OPEN — 依据: outline-ch34:§3.3
- §3.5 OK — 对照 outline-ch34:§3.5、code:§Ch3. 决策清单
- §3.6 OK — 对照 outline-ch34:§3.6、code:§Ch4. 衔接声明
- §3.7 OK — 对照 outline-ch34:§3.7、code:§Ch2. 四条不变量
- §3.8 OK — 对照 outline-ch34:§3.8、code:§Ch2. 四条不变量
- §4 OK — 对照 outline-ch34:§Ch4 大纲（实现）、code:§Ch4. 衔接声明
- §4.1 OK — 对照 outline-ch34:§4.1、code:§Ch4. 衔接声明
- §4.3 OK — 对照 outline-ch34:§4.3、fact:fact#F1
- §4.3A OK — 对照 outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖
- §4.4 OK — 对照 outline-ch34:§4.4、code:§Ch1. 核心抽象
- §4.5 OK — 对照 outline-ch34:§4.5
- §4.6 OK — 对照 outline-ch34:§4.6、code:§Ch4. 衔接声明
- §4.7 OK — 对照 outline-ch34:§4.7、fact:fact#F3
- §4.8 OK — 对照 outline-ch34:§4.8
- §4.9 OK — 对照 outline-ch34:§4.9
- §3.4 RESOLVED — F-af3c22713ef4 — "这里用一对起止符号而不是单一起点，是因为下游要的是半开区间 `[start, end)` 的长度"
- §4.2 RESOLVED — F-ee5ba3bf5bcb — "EBS 后 `cross_validate_config_dtb`、`assert_bootstrap_outside_memmap`、`report_memmap_source`，再建根、补运行期字段、跳转"

## Probes
- 可删句: §3.4 的「`bump` 是从物理区间起点向上取页、只前进不回收的线性游标」——§3.2.3.1 的 `bump_base` 行已定义并指向 §3.4.2，这里可删。
- 超载段落: §3.2.1「外部可见面的一条架构演进」段，单个 [ARCH] 括注里塞了五个判断。
- 读者操作指令: §4 开头的「阅读顺序」与 §4.1 的「读这张表先看 store 入口一列」共三处，属导航不属正文。
- 取证腔: §3.2.4 的 `[观测]`/`[预防性不变量]` 标签与 `res=127 zeroed=127` 读数，把设计段写成实验记录。
- 结构判定: Ch3 小结落在 §3.8、Ch4 小结落在 §4.9，与构件声明一致；§4.3A 的失败覆盖是验证覆盖，不是被禁的失败对照。

SUBAGENT WORK END
