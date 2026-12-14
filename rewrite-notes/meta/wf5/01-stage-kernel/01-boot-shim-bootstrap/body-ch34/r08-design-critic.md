<!-- wf5 {"body_sha": "046aa796c99038e0f066dd528cf5fad161e30f339ed861e1cec8b98d0f8d1787", "commit": "0d1a237fc0cf051cc67a720e1d8d802c9941f36a", "dispatch": "ses_wf501bootbodych308design11c33cbbc180", "reads": {"prompt/briefs/design-critic.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r08-14915c16/artifact/body-ch34-756420ef.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r08-14915c16/design-critic.prompt.md": 1.0}, "role": "design-critic", "round": "r08", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "f2c5e59355e2028cf9c5e32399b2f831ca1e497db7e0642d340ebcb15a138c2c"}} -->
## Findings
- [P1] §3.2 — 本章的 D-I1–D-I4 没有在承诺的位置定义：编号契约把定义指到字段台账一节，但该节只有字段台账，四个名字只在 §3.3/§3.7/§4.7 零散出现。 — 在字段台账一节开头补四行定义（D-I1 值可跨镜像、D-I2 来源可追溯、D-I3 所有权明确、D-I4 校验先于消费），§4.7 的 C 对照保留。 — 依据: outline-ch34:§3.2、code:§Ch2. 四条不变量
- [P2] §3.2 — 参数表一节开头两段仍属于字段台账一节：它们说「下表列 22 个退场字段」并让读者「见下文『两种控制台』段」，而那张表与那段都在本节之前。 — 把这两段挪回字段台账一节的 22 字段表之后、控制台段之前（或删去重复只留一次），并修正「下表/下文」的指向。 — 依据: outline-ch34:§3.2、code:§Ch2. 四条不变量

## Verdicts
- §3 OK — 对照 outline-ch34:§本质 / 大纲原则、code:§Ch2. 四条不变量
- §3.1 OK — 对照 outline-ch34:§3.1、fact:fact#F4、code:§Ch1. 核心抽象
- §3.2 OPEN — 依据: outline-ch34:§3.2、code:§Ch2. 四条不变量
- §3.3 OK — 对照 outline-ch34:§3.3、fact:fact#F5、code:§Ch2. 四条不变量
- §3.4 OK — 对照 outline-ch34:§3.4、fact:fact#F5
- §3.5 OK — 对照 outline-ch34:§3.5、code:§Ch3. 决策清单
- §3.6 OK — 对照 outline-ch34:§3.6、code:§Ch3. 决策清单
- §3.7 OK — 对照 outline-ch34:§3.7、fact:fact#F2、code:§Ch2. 四条不变量
- §3.8 OK — 对照 outline-ch34:§3.8、code:§Ch2. 四条不变量
- §4 OK — 对照 outline-ch34:§Ch4 大纲（实现）、code:§Ch4. 衔接声明
- §4.2 OK — 对照 outline-ch34:§4.2、fact:fact#F1
- §4.3 OK — 对照 outline-ch34:§4.3、code:§Ch3. 决策清单
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — 对照 outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖、code:§Ch4. 衔接声明
- §4.5 OK — 对照 outline-ch34:§4.5、fact:fact#F1
- §4.6 OK — 对照 outline-ch34:§4.6、code:§Ch3. 决策清单
- §4.7 OK — 对照 outline-ch34:§4.7、fact:fact#F1、fact:fact#F2
- §4.8 OK — 对照 outline-ch34:§4.8、code:§Ch4. 衔接声明
- §4.9 OK — 对照 outline-ch34:§4.9、code:§Ch4. 衔接声明
- §4.4 RESOLVED — F-ce4d56c358f4 — "覆盖 `memmap`、`reserved_regions`、`boot_modules`、`platform_sources`、`param_buf`、`source_records` 与 `kern_size`/`kern_phys_base` 两个跨度字段；`kern_virt_base > u32::MAX` 的下界由 `check_boot_postconditions` 单独检查"
- §4.1 RESOLVED — F-e724e395b810 — "`resume_additive` 的内部顺序是 DM 规划 → `store_kernel_info` → `establish_boot_dm` → `jump_to_kmain`"

## Probes
- 必读集: 9 份材料全部读完（任务说明、design-critic brief、L0、doc-review、style、本章切片 860 行、outline-ch34、design v4、fact）
- 结构判定: 参数表一节开头两段仍在指字段台账一节的表与控制台段（「下表」「见下文」），已作为 P2 单列
- 回读: 参数表一节写「合计十二处」而 P-8 的 [ARCH] 标签写「十条」；正文已把两处单列，不判 finding，建议与设计标签的措辞对齐
- 未读懂处: 本轮没有读不懂的材料

SUBAGENT WORK END
