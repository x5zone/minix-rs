<!-- wf5 {"body_sha": "f30a1b9d162324c4a86c622dd4b86364baff1223ab537db1dd3d02dc57fa8d36", "commit": "73ea1778377849db121dd8ca2adc605a1b2e4fe4", "dispatch": "ses_wf501bootbodych318navigae6d33a4d8850", "reads": {"prompt/briefs/navigator.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r18-cbeeb36c/artifact/body-ch34-29b86800.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r18-cbeeb36c/navigator.prompt.md": 1.0}, "role": "navigator", "round": "r18", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "3d430346d8b0d56c61434baeb129d9fe22137740f2297e15dea03ce9616a4ec2"}} -->
## Findings
- [P2] §4.1 — 「`a0`/`a1` 的来源在本节上文」落空：§4.1 上文只有 U-Boot shim 的 `a0` = arena 基址，没有直核面的 hart id 与 DTB 地址来源，§4.4 也不讲入口寄存器。 — 删掉该括注并直接写明来源，或指向 [bootface.rs](os/kernel-image/src/bootface.rs) 的入口。 — 依据: outline-ch34:§4.1
- [P3] §3.4 — §3.4.3 的标题与正文反复用 `freepde_start 的旧 wire 名` 指代字段，括注又说它就是 `freepde_start`，该标签不是任何代码符号，读者无法检索或对应。 — 统一用真名 `freepde_start`；若确有旧别名，先在一处写明旧名与现名，小节标题同步。 — 依据: outline-ch34:§3.4

## Verdicts
- §3 OK — outline-ch34:§Ch3 大纲（设计决策）、code:§Ch3. 决策清单
- §3.1 OK — outline-ch34:§3.1、code:§Ch3. 决策清单
- §3.2 OK — outline-ch34:§3.2、code:§Ch1. 核心抽象
- §3.3 OK — outline-ch34:§3.3、code:§Ch2. 四条不变量
- §3.5 OK — outline-ch34:§3.5
- §3.6 OK — outline-ch34:§3.6
- §3.7 OK — outline-ch34:§3.7、code:§Ch2. 四条不变量
- §3.8 OK — outline-ch34:§3.8
- §4 OK — outline-ch34:§Ch4 大纲（实现）、code:§Ch4. 衔接声明
- §4.1 OPEN — 依据: outline-ch34:§4.1
- §4.3 OK — outline-ch34:§4.3
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖
- §4.4 OK — outline-ch34:§4.4
- §4.5 OK — outline-ch34:§4.5
- §4.6 OK — outline-ch34:§4.6
- §4.7 OK — outline-ch34:§4.7
- §4.8 OK — outline-ch34:§4.8
- §4.9 OK — outline-ch34:§4.9
- §3.4 RESOLVED — F-0566e8f13c30 — "wire 版本 7→8：它们释放 16 字节"
- §4.2 RESOLVED — F-7b90146f45c4 — "| 9 | EBS 后 `cross_validate_config_dtb`、`assert_bootstrap_outside_memmap`、`report_memmap_source`"
- §3.4 RESOLVED — F-be841daf3dd9 — "下游要的是半开区间 `[start, end)` 的长度"

## Probes
- 跳读点: §3.2.3.1 wire 布局两表与 §4.5 落地区容量表 —— 两张表分别是 wire 侧与进程内落地区容量的权威口径，其余段落可按表回查。
- 结构判定: Ch3 可用 §3.2 的五行主线作骨架跳读；Ch4 章首的十节阅读顺序与各节标题一致，门链细节集中在 §3.7 与 §4.4.1。
- 回读: §3.4.2 的换手与 §3.7 的门链在 §4.1/§4.4/§4.6 按编号回指，读者不必重复读整节。

SUBAGENT WORK END
