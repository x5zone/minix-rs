<!-- wf5 {"body_sha": "78a256649fa27c1a4f95a2e5ee514b578bdeef2d267b4a60d332cce6512bc80e", "commit": "ff2bf3e1ffa0a9b8e017b11e8bfb6b7f4d6059d0", "dispatch": "ses_wf501bootoutline01editor36b13f561f00", "reads": {"prompt/briefs/editor-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch34/r01-4fb70d2c/editor-outline.prompt.md": 1.0}, "role": "editor-outline", "round": "r01", "rules": "cfea16e1578182cf", "unit": "outline-ch34", "upstream": {"code": "601c4a3bc94323beae1d5763c532457b75efb85195bd311433c0c4ad535ee128", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings

- [P1] §本质 / 大纲原则 — 「跨镜像腿」「直核腿」把 leg 直译成「腿」，属禁用词。 — 最小修法：改为「跨镜像通路」「直核通路」（或「面」）。 — 依据: §本质 / 大纲原则, §3.6
- [P1] §构件声明 — Ch4 术语候选的理由用「跨镜像腿」，属禁用词。 — 最小修法：改为「跨镜像通路」。 — 依据: §构件声明, §本质 / 大纲原则
- [P3] §构件声明 — Ch3 小结写「P-1–P-10」，但 01-design.v4 只有 P-1–P-8，读者无法核对。 — 最小修法：改为「P-1–P-8」。 — 依据: §构件声明, code:§Ch3. 决策清单
- [P1] §3.1 — 讲什么用「跨镜像腿」「直核腿」，属禁用词。 — 最小修法：统一改为「跨镜像通路」「直核通路」。 — 依据: §3.1, §本质 / 大纲原则
- [P0] §3.2 — 字段台账把 GET_KINFO 收窄写成「五个 used 字段 + 两个 C 布局占位」，与设计 P-7 的「五个字段 + 显式 4 B 尾部填充」以及 KinfoStruct 唯一的 `_padding: [u8; 4]` 矛盾。 — 最小修法：改为「五个字段 + 一个 4 B 尾部对齐填充」。 — 依据: code:§Ch3. 决策清单, fact:fact#F1
- [P1] §3.2 — 字段台账引用 P-9/P-10 两条决策，但 01-design.v4 只有 P-1–P-8。 — 最小修法：P-9 改引 P-7、P-10 改引 P-8。 — 依据: code:§Ch3. 决策清单
- [P1] §3.3 — 讲什么用「混合来源腿」，属禁用词。 — 最小修法：改为「混合来源通路」。 — 依据: §3.3, §本质 / 大纲原则
- [P1] §3.4 — 把分配器换手归到 P-6，但设计 P-6 是「三条生产链 + 两条直核辅助面按发送语义收敛」，不含分配器换手。 — 最小修法：删去 P-6 归属，改按 D-I3 的所有权说理或点明它是 01 的换手约定。 — 依据: code:§Ch3. 决策清单, code:§Ch2. 四条不变量
- [P1] §3.6 — 讲什么与代码锚点用「U-Boot shim 腿」「文件腿」「直核腿」，属禁用词。 — 最小修法：统一改为「通路」或「面」。 — 依据: §3.6, §本质 / 大纲原则
- [P0] §3.7 — 写「跨镜像接收面在解码时跑 validate_requiring_sources + check_boot_postconditions，再 store 与建表」，与设计 D-I4 的「decode/store 后、resume_boot_pt_alloc/消费前跑」以及 arch_boot_resume_v1 的实际顺序（先落 .bss 并构造 KernelInfo，再校验，再 resume_boot_pt_alloc）相反。 — 最小修法：改为「decode/store 之后、resume_boot_pt_alloc 之前跑两门」。 — 依据: code:§Ch2. 四条不变量, code:§Ch4. 衔接声明
- [P1] §4.1 — 讲什么与学会什么用「文件腿/直核腿」「哪条腿」「按腿分组」，属禁用词。 — 最小修法：统一改为「通路」或「面」。 — 依据: §4.1, §本质 / 大纲原则
- [P3] §4.1 — 跨镜像链从「构造 KernelInfo」直接跳到「resume_additive」，省略了 §3.7 的成对门与 resume_boot_pt_alloc，读者会以为构造后立即续接。 — 最小修法：在链中补「校验→换手」两步，或写明「校验与换手见 §3.7/§4.6」。 — 依据: §4.1, §3.7
- [P2] §4.3 — 讲什么重列「新增来源要改哪一层」，而学会什么自己说层选择判断归 §3.5，同一问题在 §3.5 已作为学会目标。 — 最小修法：从 §4.3 讲什么删去该问，只留两种实现的取件/复制差异。 — 依据: §3.5, §4.3
- [P1] §4.4 — 讲什么、学会什么与教学要点用「跨镜像腿」「直核腿」，属禁用词。 — 最小修法：统一改为「通路」或「面」。 — 依据: §4.4, §本质 / 大纲原则
- [P1] §4.7 — 用「接缝」与「直核腿」「跨镜像腿」，两词都属禁用词。 — 最小修法：「接缝」改「衔接」，「腿」改「通路」。 — 依据: §4.7, §本质 / 大纲原则
- [P1] §4.9 — 代码锚点用「跨镜像腿」「直核腿」，属禁用词。 — 最小修法：改为「跨镜像通路」「直核通路」。 — 依据: §4.9, §本质 / 大纲原则

## Verdicts

- §01-boot-shim-bootstrap OK — 对照 §本质 / 大纲原则、fact:pre
- §本质 / 大纲原则 OPEN — 依据: §本质 / 大纲原则, §3.6
- §构件声明 OPEN — 依据: §构件声明, code:§Ch3. 决策清单
- §Ch3 大纲（设计决策） OK — 对照 code:§Ch3. 决策清单、fact:fact#F1
- §3.1 OPEN — 依据: §3.1, §本质 / 大纲原则
- §3.2 OPEN — 依据: code:§Ch3. 决策清单, fact:fact#F1
- §3.3 OPEN — 依据: §3.3, §本质 / 大纲原则
- §3.4 OPEN — 依据: code:§Ch3. 决策清单, code:§Ch2. 四条不变量
- §3.5 OK — 对照 code:§Ch3. 决策清单、§4.3
- §3.6 OPEN — 依据: §3.6, §本质 / 大纲原则
- §3.7 OPEN — 依据: code:§Ch2. 四条不变量, code:§Ch4. 衔接声明
- §3.8 OK — 对照 code:§Ch2. 四条不变量、fact:fact#F2
- §Ch4 大纲（实现） OK — 对照 code:§Ch4. 衔接声明、fact:fact#F3
- §4.1 OPEN — 依据: §4.1, §本质 / 大纲原则
- §4.2 OK — 对照 code:§Ch4. 衔接声明、fact:fact#F4
- §4.3 OPEN — 依据: §3.5, §4.3
- §4.4 OPEN — 依据: §4.4, §本质 / 大纲原则
- §4.5 OK — 对照 code:§Ch2. 四条不变量、code:§Ch4. 衔接声明
- §4.6 OK — 对照 code:§Ch2. 四条不变量、code:§Ch4. 衔接声明
- §4.7 OPEN — 依据: §4.7, §本质 / 大纲原则
- §4.8 OK — 对照 code:§Ch4. 衔接声明、fact:fact#F3
- §4.9 OPEN — 依据: §4.9, §本质 / 大纲原则
- §审查 OK — 对照 §本质 / 大纲原则

## Probes

- 结构冗余: §4.8 与 §4.9 都复述 02 的 DM/页表边界；§3.1 的架构层/通用层分工与 §3.5 的依赖方向也部分重叠。
- 未读懂处: §3.3 直接用 RamAuthority，本节没有定义它与 InputObjectId 的区别；§3.4 的 P-6 归属与设计对不上（已记 P1）。
- 可删句: §3.1「架构层…与通用层…的分工是本节的落点」可由 §3.5 承担，删去后 §3.1 更聚焦 01/02 边界。
- 结构判定: 3.1→3.8 与 4.1→4.9 的节序无依赖倒置；主要风险是决策编号、门序与术语，而不是节序。

SUBAGENT WORK END
