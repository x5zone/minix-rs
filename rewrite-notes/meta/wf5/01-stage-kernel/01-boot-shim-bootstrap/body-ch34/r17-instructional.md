<!-- wf5 {"body_sha": "b4ef49abf2976b63f35aa377846b7c4f619dcb59f1951ef7cd350297e4110f43", "commit": "c85f91b9f58992470be263dba32ec52ff67d5550", "dispatch": "ses_wf501bootbodych317instru74aa4c33177f", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r17-24754e5e/artifact/body-ch34-f459df14.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r17-24754e5e/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r17", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "3d430346d8b0d56c61434baeb129d9fe22137740f2297e15dea03ce9616a4ec2"}} -->
## Findings
- [P1] §4.2 — 九动作表只剩动作 1 与截断的动作 2：第 2 行产出列混入 `adjudicate` 段落文字后表就结束，动作 3–9 没有动作/产出/归属/失败出口，而 §4.1 与 §4.9 仍按编号引用「UEFI 发送动作 1–9」与「§4.2 动作 4」；最小修法：按冻结代码顺序补齐动作 2–9 的四列，把混入的判据句移回下面的分类段；依据: outline-ch34:§4.2、code:§Ch4. 衔接声明
- [P2] §3.4 — 小节编号从 3.4.1 直接跳到 3.4.3，没有 §3.4.2（三条结论里的 bump 换手也没有对应小节），而 §3.2.3.1 的 `bump_base` 注与 §4.6 的 Step 0 说明都写「见 §3.4.2」；最小修法：补回 §3.4.2 讲分配器换手，或把两处引用改指实际承载该内容的小节并把 3.4.3 顺编为 3.4.2；依据: outline-ch34:§3.4
- [P2] §3.4（§3.4.1） — 「半开区间」一处把 `register`/`alloc_pt_page` 两个链接写进区间括注，且 `[` 前的反引号未闭合，后文被吞成代码段；最小修法：改成「半开区间 `[start, end)`」（指 `_kern_unpaged_start`/`_kern_unpaged_end`），两个链接的指涉留到下方注册槽段；依据: outline-ch34:§3.4、code:§Ch4. 衔接声明
- [P3] §3.2（§3.2.4） — 「`test-kernel-map` 的 N-5 探针」用了未定义的探针编号，读者无从查证；最小修法：写出探针所属测试名，或删编号写成「print-only 探针不参与 PASS 判据」；依据: outline-ch34:§3.2

## Verdicts
- §3 OK — 对照 outline-ch34:§Ch3 大纲（设计决策）、code:§Ch3. 决策清单
- §3.1 OK — 对照 outline-ch34:§3.1、code:§Ch4. 衔接声明、fact:pre
- §3.2 OK — 对照 outline-ch34:§3.2、code:§Ch1. 核心抽象
- §3.3 OK — 对照 outline-ch34:§3.3、fact:fact#F5、code:§Ch2. 四条不变量
- §3.4 OPEN — 依据: outline-ch34:§3.4（§3.4.2 缺失；§3.2.3.1 与 §4.6 的引用落空）
- §3.5 OK — 对照 outline-ch34:§3.5、code:§Ch4. 衔接声明
- §3.6 OK — 对照 outline-ch34:§3.6、code:§Ch4. 衔接声明
- §3.7 OK — 对照 outline-ch34:§3.7、code:§Ch2. 四条不变量
- §3.8 OK — 对照 outline-ch34:§3.8、code:§Ch2. 四条不变量
- §4 OK — 对照 outline-ch34:§Ch4 大纲（实现）、code:§Ch4. 衔接声明
- §4.1 OK — 对照 outline-ch34:§4.1、code:§Ch4. 衔接声明
- §4.2 OPEN — 依据: outline-ch34:§4.2（九动作表缺动作 3–9，第 2 行截断）
- §4.3 RESOLVED — F-d5571a07a319 — "模块长度的裁剪由带 `#[test]` 的集成测试 `test_load_boot_modules_into_trims_elf_to_file_end` 钉住"
- §4.3 RESOLVED — F-f45e111926c2 — "模块长度的裁剪由带 `#[test]` 的集成测试 `test_load_boot_modules_into_trims_elf_to_file_end` 钉住"
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — 对照 outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖、code:§Ch4. 衔接声明
- §4.4 OK — 对照 outline-ch34:§4.4、code:§Ch1. 核心抽象
- §4.5 OK — 对照 outline-ch34:§4.5、§4.9
- §4.6 OK — 对照 outline-ch34:§4.6、outline-ch34:§3.4
- §4.7 OK — 对照 outline-ch34:§4.7、fact:fact#F1、fact:fact#F2
- §4.8 OK — 对照 outline-ch34:§4.8、code:§Ch4. 衔接声明
- §4.9 OK — 对照 outline-ch34:§4.9、code:§Ch4. 衔接声明

## Probes
- 未落地前置: §3.4（§3.4.2）——§3.2.3.1 与 §4.6 都回指一个正文不存在的小节，bump 游标与 Step 0 fail-closed 的说明没有落点。
- 结构判定: 三架构对照段（§3.3、§3.6、§3.4.3、§4.1）都点明了共同语义，未按「堆细节」判；节序不需要调整。
- 回读: §3.2.1 的 23 字段去向表与 10 语义字段表要回读才能对上，但正文给了「只按现役 10 个语义字段核对」的读法，负荷可接受。

SUBAGENT WORK END
