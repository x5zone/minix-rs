<!-- wf5 {"body_sha": "a5a20b5a0c87c4ce780c8b044373407c804e344ac8d0a57b7997cac8cba9d369", "commit": "0d1a237fc0cf051cc67a720e1d8d802c9941f36a", "dispatch": "ses_wf501bootbodych308instruf2f260b4aba9", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r08-14915c16/artifact/body-ch34-756420ef.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r08-14915c16/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r08", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "f2c5e59355e2028cf9c5e32399b2f831ca1e497db7e0642d340ebcb15a138c2c"}} -->
## Findings
- [P1] §3.2 — 章首编号契约承诺「定义见 §3.2.1」，但 §3.2.1 没有给 I1–I4 定名；四条不变量的正式对照要到 §4.7，Ch3 内只能从 §3.7 的论证反推。 — 最小修法：在 §3.2.1 开头补四行定义（D-I1 值可跨镜像 / D-I2 来源可追溯 / D-I3 所有权明确 / D-I4 校验先于消费），或把章首指针改到 §3.7 并在 §3.2.1 一句带过。 — 依据: outline-ch34:§3.2
- [P2] §3.2 — 22 字段台账移回 §3.2.1 后，四处指路仍指向旧位置：§3.2.1 字段表「逐个去向见 §3.2.2」、§3.2.2「已删字段的去向见下表与 §3.4」「见下文「两种控制台」段」「下表列 22 个退场字段的去向」。 — 最小修法：字段表改指 §3.2.1；把 §3.2.2 开头的 10 字段段与 22 字段句移回 §3.2.1（「两种控制台」在其上方），或逐处改成对 §3.2.1 的定向引用。 — 依据: outline-ch34:§3.2
- [P3] §3.2 — 「这十处都落在 `GET_MONPARAMS` 的 wire 上可观察」与同节「合计十二处」口径不一致。 — 最小修法：「这十处」改为「主表十处」或「这十二处」。
- [P3] §4.1 — 「判定步 1–5 与十条参数分歧是节内局部编号」与 §3.2.2 的十二处口径不一致。 — 最小修法：改为「主表十条参数分歧」。
- [P3] §4.3 — 「本节“失败覆盖”指验证覆盖」在 §4.3 没有对应的覆盖表，同一句已在 §4.3A 出现。 — 最小修法：删去 §4.3 的这句，或改为「失败覆盖见 §4.3A」。

## Verdicts
- §3 RESOLVED — F-8c86ee6bf3f0 — "编号契约：本章 I1–I4 是**设计侧交接不变量**，与 §1.2 接收侧 I1–I4 同号不同义；正文用「设计侧 I1」或 `D-I1` 限定"
- §3.1 RESOLVED — F-5c4e5ab9a5ba — "三条 v1 路径 = 两条 UEFI 产线 + riscv64 U-Boot shim；两个直核面 = riscv64/aarch64 的 bootface。"
- §3.2 RESOLVED — F-4a1dd73aa481 — "#### 3.2.2 参数表语义规约化：十条主表 + 两处单列"
- §3.2 RESOLVED — F-532292aeb1c0 — "主表十处，表后另列前导空白与 `cttyline`/`cttybaud` 两处，合计十二处"
- §3.2 OPEN — 依据: outline-ch34:§3.2（新 finding：I1–I4 未在 §3.2.1 定义；台账引用失效）
- §3.3 OK — 对照 outline-ch34:§3.3、code:§Ch2. 四条不变量、fact:fact#F5
- §3.4 OK — 对照 outline-ch34:§3.4、code:§Ch3. 决策清单、fact:fact#F5
- §3.5 OK — 对照 outline-ch34:§3.5、code:§Ch3. 决策清单
- §3.6 OK — 对照 outline-ch34:§3.6、fact:fact#F3
- §3.7 OK — 对照 outline-ch34:§3.7、code:§Ch2. 四条不变量
- §3.8 OK — 对照 outline-ch34:§3.8、code:§Ch2. 四条不变量、fact:fact#F2
- §4 OK — 对照 outline-ch34:§Ch4 大纲（实现）、code:§Ch4. 衔接声明
- §4.1 OK — 对照 outline-ch34:§4.1、code:§Ch4. 衔接声明
- §4.2 OK — 对照 outline-ch34:§4.2、code:§Ch4. 衔接声明
- §4.3 OK — 对照 outline-ch34:§4.3、code:§Ch3. 决策清单
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 RESOLVED — F-f48e76e306bc — "**bump 与模块摆放**：`bump_alloc_pages` × 3 → `init_boot_pt_alloc` → `place_modules`。"
- §4.4 OK — 对照 outline-ch34:§4.4、code:§Ch4. 衔接声明
- §4.5 OK — 对照 outline-ch34:§4.5、code:§Ch3. 决策清单
- §4.6 OK — 对照 outline-ch34:§4.6、code:§Ch3. 决策清单
- §4.7 OK — 对照 outline-ch34:§4.7、fact:fact#F1、fact:fact#F2
- §4.8 OK — 对照 outline-ch34:§4.8、code:§Ch4. 衔接声明
- §4.9 OK — 对照 outline-ch34:§4.9、code:§Ch4. 衔接声明

## Probes
- 结构判定: 节序与大纲一致（§3.1→§3.8、§4.1→§4.9）；§3.6 放在 §3.5 之后是先抽象后路径，顺序可接受。
- 工作记忆峰值: §3.2 承担类型边界、字段台账、外部面、参数表与 wire 布局五组概念，是本章峰值；§3.2.1/§3.2.2/§3.2.3 的切分合理。
- 三架构对照: §3.3 与 §3.6 已明写「语义同一」；§3.4.3 只写「三支走同一个 trait 方法」，语义已点明，建议补「实现各异、语义同一」原句（不阻断）。
- 命名一致性: §3.6 同时用「三条生产链」与「三条 v1 路径」指同一组路径，二者是不同侧面的描述；若要统一，可在首次并列处写「三条 v1 路径（= 三条生产链）」。
- 可删句: §4.3 的「失败覆盖」说明与 §4.3A 重复（见 P3）。
- 回读: §3.2.2 开头的台账前言需要回读 §3.2.1 才能对上表（见 P2）。
- 未落地前置: §3.4.2 → §4.6 的 `BootAlloc`：§3.4.2 只用 `resume_boot_pt_alloc`（`BootAlloc::resume` 的全局包装）续游标，`BootAlloc` 类型本身到 §4.6 才定义；当节的括号释义足够支撑阅读。

SUBAGENT WORK END
