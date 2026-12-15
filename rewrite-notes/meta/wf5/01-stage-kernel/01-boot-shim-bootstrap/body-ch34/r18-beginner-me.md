<!-- wf5 {"body_sha": "3d10147f789efe79922294126e55079ca38f913e92804894687e466952c94701", "commit": "73ea1778377849db121dd8ca2adc605a1b2e4fe4", "dispatch": "ses_wf501bootbodych318beginn59bd57cd8dd8", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r18-cbeeb36c/artifact/body-ch34-29b86800.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r18-cbeeb36c/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r18", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "3d430346d8b0d56c61434baeb129d9fe22137740f2297e15dea03ce9616a4ec2"}} -->
## Findings
- [P3] §3.4（§3.4.3）— 标题与四处正文反复用带反引号的 `freepde_start 的旧 wire 名` 指代字段，却始终没给出实际名字，读者分不清它是标识符还是描述。 — 首次出现处写清“`freepde_start` 在旧 wire 信封里的字段（wire 7→8 时删除）”，之后标题与正文只写 `freepde_start`。 — 依据: outline-ch34:§3.4
- [P3] §4.1 — “直核面的入口参数见本节与 §4.4（`a0`/`a1` 的来源在本节上文）”指向上文并不存在的说明，且上文 `a0` 是 v1 路径的 arena 基址，容易被读成同一含义。 — 删掉这个括注，保留紧随其后的 a0/a1 释义。 — 依据: outline-ch34:§4.1
- [P3] §4.6（另见 §3.4.1、§3.4.2、§4.1）— `scalars.bump_base`/`scalars.bump_next`/`scalars.bump_end` 直接使用 `scalars`，本章从未定义它是信封解码出的标量组。 — 首次出现处补一句括注“`scalars` 指 `decode_envelope` 返回的标量组”，后文沿用。 — 依据: outline-ch34:§4.6

## Verdicts
- §3 OK — 对照: outline-ch34:§构件声明、code:§Ch1. 核心抽象
- §3.1 OK — 对照: outline-ch34:§3.1、fact:fact#F4
- §3.2 OK — 对照: outline-ch34:§3.2、fact:fact#F1、fact:fact#F5
- §3.3 OK — 对照: outline-ch34:§3.3、fact:fact#F5、code:§Ch2. 四条不变量
- §3.5 OK — 对照: outline-ch34:§3.5、code:§Ch3. 决策清单
- §3.6 OK — 对照: outline-ch34:§3.6、fact:fact#F3、fact:fact#F4
- §3.7 OK — 对照: outline-ch34:§3.7、fact:fact#F2、code:§Ch2. 四条不变量
- §3.8 OK — 对照: outline-ch34:§3.8、code:§Ch2. 四条不变量
- §4 OK — 对照: outline-ch34:§构件声明、outline-ch34:§Ch4 大纲（实现）
- §4.1 OK — 对照: outline-ch34:§4.1、code:§Ch4. 衔接声明
- §4.3 OK — 对照: outline-ch34:§4.3、fact:fact#F5
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — 对照: outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖、code:§Ch4. 衔接声明
- §4.4 OK — 对照: outline-ch34:§4.4、code:§Ch1. 核心抽象
- §4.5 OK — 对照: outline-ch34:§4.5、code:§Ch3. 决策清单
- §4.6 OK — 对照: outline-ch34:§4.6、code:§Ch4. 衔接声明
- §4.7 OK — 对照: outline-ch34:§4.7、fact:fact#F1、fact:fact#F2、fact:fact#F3
- §4.8 OK — 对照: outline-ch34:§4.8、code:§Ch4. 衔接声明
- §4.9 OK — 对照: outline-ch34:§4.9、code:§Ch4. 衔接声明
- §3.4 RESOLVED — F-9fa39b1fe1ad — "下游要的是半开区间 `[start, end)` 的长度——回收接口 `add_memmap` 收 `(addr, len)`，只有起点算不出长度"
- §4.2 RESOLVED — F-be2f5d5cbd2f — "EBS 后 `cross_validate_config_dtb`、`assert_bootstrap_outside_memmap`、`report_memmap_source`，再建根、补运行期字段、跳转"

## Probes
- 未读懂处: §3.4.3 `freepde_start 的旧 wire 名` —— 括注只说“freepde_start 在 wire/KernelInfo 侧的字段名”，读者始终拿不到实际名字。
- 未读懂处: §4.6 `resume_after_v1_decode` —— 这个名字在 §4.1 的调用链表里没有出现，只能从名字判断它在 resume 之后。
- 回读: §3.4.1 链接脚本段读了第二遍才把 `AT(ADDR(...) - _kern_offset)` 与“执行地址在高处、装载地址在低处”对上。
- 可删句: §4.5 第二处“不是同址 no-op”与上一段的一次性守卫说明重复。
- 结构判定: §3.2.3 开头的“两层版本号 + source 两义”澄清放在协议小节起点，正好在 v10/source 首次密集出现之前。

SUBAGENT WORK END
