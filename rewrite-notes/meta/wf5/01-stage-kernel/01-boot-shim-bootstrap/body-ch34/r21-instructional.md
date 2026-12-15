<!-- wf5 {"body_sha": "a5d823046a4c359be7515e50332d35ed4dd93967235d770e73bbaa5d0eb0d9f8", "commit": "89a4bd4d4b8043bb29695dfa0bae03a458cc6b73", "dispatch": "ses_wf501bootbodych321instrue864fc26a6e7", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r21-086f4516/artifact/body-ch34-df717afb.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r21-086f4516/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r21", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "6c4e8ea4b6966d420d5131c9449ff4317bd513425e93382c6a68ff809e55fcce"}} -->
## Findings
（无）

未落地前置: §4.5「启动路径在 BKL/SMP 之前的单线程前提」 — BKL 的展开与临界区规则不在本单元，读者要从内核执行模型的前置章节带入。

## Verdicts
- §3 OK — outline-ch34:§Ch3 大纲（设计决策）, code:§Ch3. 决策清单
- §3.1 OK — outline-ch34:§3.1, fact:fact#F4
- §3.2 OK — outline-ch34:§3.2, code:§Ch1. 核心抽象, fact:fact#F1
- §3.3 OK — outline-ch34:§3.3, code:§Ch2. 四条不变量, fact:fact#F5
- §3.4 OK — outline-ch34:§3.4, code:§Ch3. 决策清单
- §3.5 OK — outline-ch34:§3.5, code:§Ch3. 决策清单
- §3.6 OK — outline-ch34:§3.6, code:§Ch3. 决策清单, fact:fact#F3
- §3.7 OK — outline-ch34:§3.7, code:§Ch2. 四条不变量
- §3.8 OK — outline-ch34:§3.8, code:§Ch2. 四条不变量
- §4 OK — outline-ch34:§Ch4 大纲（实现）, code:§Ch4. 衔接声明
- §4.1 OK — outline-ch34:§4.1, code:§Ch4. 衔接声明
- §4.2 OK — outline-ch34:§4.2, code:§Ch4. 衔接声明
- §4.3 OK — outline-ch34:§4.3, code:§Ch3. 决策清单
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖, code:§Ch4. 衔接声明
- §4.4 OK — outline-ch34:§4.4, code:§Ch1. 核心抽象
- §4.5 OK — outline-ch34:§4.5, code:§Ch2. 四条不变量
- §4.6 OK — outline-ch34:§4.6, code:§Ch3. 决策清单
- §4.7 OK — outline-ch34:§4.7, code:§Ch4. 衔接声明, fact:fact#F1
- §4.8 OK — outline-ch34:§4.8, code:§Ch4. 衔接声明
- §4.9 OK — outline-ch34:§4.9, code:§Ch4. 衔接声明

## Probes
- 概念依赖: Ch3 的主干顺序是 类型与台账（§3.2）→ 两张表与来源（§3.3）→ bump 与换手（§3.4）→ 取件与依赖（§3.5）→ 五条路径（§3.6）→ 门链（§3.7）→ 失败对照（§3.8），后一节只引用前节已定义的名字。
- 引入顺序: Ch4 章首给出十站阅读序（入口链 → UEFI 九动作 → 取件 → 直核准备 → 发送视图与接收构造 → 落地区 → 换手 → C 对照 → Direct Map → 边界），与 §4.1–§4.9 的实际节序一一对应。
- 章末掌握物: Ch3 的小结收在 §3.8（四个设计决策加四类失败对照），Ch4 的小结收在 §4.9（五条发送侧、六个落地区、两条接收路径汇合于 kmain），与大纲的小结落点一致。
- 工作记忆: 长节都有读法提示（§3.2 的五行主线、§3.4 的三条结论、§4.6 的四个名字）；负荷最高的是 §3.2.1 的 23 字段台账与 §4.2.1 的五步判定，两处都由表格承载、可回查。
- 悬空与幽灵: 前向引用的名字（authority_has_source_record、validate_requiring_sources、store_kernel_info）都在 §3.7 或 §4.4 有定义与门序落点，未发现只出现一次而无落点的概念。
- 节序建议: 现有节序与依赖一致，没有需要移动的节；§4.3A 夹在 §4.3 与 §4.4 之间，保留了 UEFI 九动作的连续段。
- 三架构: §3.3、§3.4.3、§3.6 的对照段都有共同语义句；§3.4.3 以「三架构都实现 inherit_supervisor_half，把源根的高半条目复制进新进程根」点明，未只并列机制。
- 构件声明: Ch3 保留 §3.8 的失败对照与小结，Ch4 无失败对照、§4.9 有小结；§4.3A 的「失败覆盖」自称验证覆盖表，不承担不变量失败对照。

SUBAGENT WORK END
