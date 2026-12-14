<!-- wf5 {"body_sha": "21d5de6e34cde7bbcb92018848c248adc5d5e63d486da30ca0b451fbe5c5fe8d", "commit": "f92d8f96304d66d805ad527a320487c833d8c6e9", "dispatch": "ses_wf501bootoutline29editorc99eb9bbd330", "reads": {"prompt/briefs/editor-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch34/r29-dc73cdaa/editor-outline.prompt.md": 1.0}, "role": "editor-outline", "round": "r29", "rules": "cfea16e1578182cf", "unit": "outline-ch34", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P2] §3.6 — 学会什么要求解释「为什么直核辅助面不等于生产链」，但教学要点只说「只给分组与路径名」，讲什么也只给 3+2 分组、共享 `run_self_boot` 与一个 `[ARCH]` 标签，没有给出判据；「所在行」还暗示一张本节并不存在的表。 — 最小修法：把「所在行」改成「只标在两条直核辅助面这两条路径上」，并在讲什么补一句判据（FW_PAYLOAD 直接交付、无固件引导服务），教学要点改成「分组 + 一句判据」。 — 依据: code:§Ch3. 决策清单, §3.1
- [P2] §4.9 — 讲什么承诺给「归章判据」，实际只列出三条内部边界条件（wire 固定宽度、arena 一次性、`.bss` landing 一次性），判据本身没有出现，学会什么「正确归章」只能回 §4.7 自行推断。 — 最小修法：补三行判据（01=载荷形状与来源覆盖；02=映像解释/映射/进入；03=cstart 内部），各带一个锚点。 — 依据: code:§Ch4. 衔接声明, §4.7
- [P3] §3.7 — 「门链共五道」没有说明计数轴：按执行位置是头门/直核发送/直核接收/跨镜像接收/`kmain` 五处，按检查函数又是 `check_header`/`validate_requiring_sources`/`validate_before_tables`/`check_boot_postconditions`/`authority_has_source_record` 五个，后文「每道门的检查对象」只在函数轴上展开。 — 最小修法：开头改为「五个检查函数、两条路径的执行顺序」，并分别给直核与跨镜像两条链。 — 依据: code:§Ch2. 四条不变量, §3.8
- [P3] §4.1 — 给出 `resume_additive` 的四步顺序后又写「`resume_additive` 见 §4.6」，而 §4.6 说「四步顺序见 §4.1」，两节互为出处。 — 最小修法：把 §4.1 的回指改成「`resume_additive` 的落点见 §4.6」，四步顺序只由 §4.1 拥有。 — 依据: §4.6, §3.4
- [P3] §4.6 — 说「四字段见 §3.4」，而 §3.4 写「`root_page`、`bump_base`、`bump_next`、`bump_end` 等标量」，两处对运行期 wire 字段数的口径不一致。 — 最小修法：统一为四字段并删「等」，或列出全部字段。 — 依据: §3.4, code:§Ch1. 核心抽象
- [P3] §4.3A — 表与正文用「失败覆盖」，与构件声明「Ch4 失败对照=无」及 §审查「失败对照只在 §3.8」字面冲突；虽有「这是验证覆盖」的解释，读者要先读解释才不误读。 — 最小修法：统一改称「验证覆盖」，并把 §审查 的自检改成「不变量对照只在 §3.8」。 — 依据: §构件声明, §审查
结构冗余: §4.1/§4.4/§4.5 — 「解码落 `.bss`、`store_kernel_info` 发布已校验快照」在三节各出现一次；§4.1 是调用链、§4.4 是两条接收路径的汇合、§4.5 是 store 清单，属摘要与细节，不构成重复教学。

## Verdicts
- §01-boot-shim-bootstrap — Ch3&&Ch4 大纲 OK — 对照 §本质 / 大纲原则、§构件声明、§审查
- §本质 / 大纲原则 OK — 对照 code:§Ch1. 核心抽象、code:§Ch3. 决策清单
- §构件声明 OK — 对照 code:§Ch3. 决策清单、§3.8
- §Ch3 大纲（设计决策） OK — 对照 code:§Ch3. 决策清单
- §3.1 OK — 对照 fact:fact#F4、fact:pre、§3.6
- §3.2 OK — 对照 code:§Ch2. 四条不变量、fact:fact#F1
- §3.3 OK — 对照 code:§Ch2. 四条不变量、fact:fact#F5
- §3.4 OK — 对照 code:§Ch2. 四条不变量、§4.6
- §3.5 OK — 对照 code:§Ch3. 决策清单
- §3.6 OPEN — 依据: code:§Ch3. 决策清单、§3.1
- §3.7 OK — 对照 code:§Ch2. 四条不变量、§3.8
- §3.8 OK — 对照 code:§Ch2. 四条不变量、§3.2
- §Ch4 大纲（实现） OK — 对照 code:§Ch4. 衔接声明、§4.1
- §4.1 OK — 对照 code:§Ch4. 衔接声明、§3.6
- §4.2 OK — 对照 code:§Ch4. 衔接声明、§4.3
- §4.3 OK — 对照 code:§Ch3. 决策清单、§3.5
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — 对照 code:§Ch4. 衔接声明、§3.8
- §4.4 OK — 对照 code:§Ch1. 核心抽象、§4.5
- §4.5 OK — 对照 §4.4、§4.1
- §4.6 OK — 对照 §3.4、§4.1
- §4.7 OK — 对照 fact:fact#F1、fact:fact#F2、code:§Ch4. 衔接声明
- §4.8 OK — 对照 code:§Ch4. 衔接声明、§4.6
- §4.9 OPEN — 依据: code:§Ch4. 衔接声明、§4.7
- §审查 OK — 对照 §3.3、§3.6、§3.8、§4.5

## Probes
- 结构判定: 最强结构风险是 §3.6 的辅助面判据与 §4.9 的归章判据都只隐含在上下文里；两处的修法明确（见 Findings 的两条 P2），且 §4.7 的归属表仍可兜底，其余章节结构成立。
- 回读: §3.7 的门链段落需要回读两次才能分清「五道」是检查函数还是执行位置。

SUBAGENT WORK END
