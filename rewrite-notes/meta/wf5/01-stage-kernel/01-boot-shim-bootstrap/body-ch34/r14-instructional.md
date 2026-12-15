<!-- wf5 {"body_sha": "0ae1a96cf74c658de3a93062a4e415fe9e3e07d521f02376939097718196a034", "commit": "b35ebc4b177db0132eeb40edd5cebbfa5c79076c", "dispatch": "ses_wf501bootbodych314instru267156a71eb3", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r14-1df52b09/artifact/body-ch34-1ba5cf01.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r14-1df52b09/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r14", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "3d430346d8b0d56c61434baeb129d9fe22137740f2297e15dea03ce9616a4ec2"}} -->
## Findings
- [P2] §3.2 — 同一句先说 nr_procs/nr_tasks/release/version 的“接管者”是 KernelInfo 侧去向，又说它们不在 KernelInfo 结构里。 — 首句的 KernelInfo 改为 KinfoStruct（GET_KINFO）。 — 依据: outline-ch34:§3.2, code:§Ch3. 决策清单
- [P3] §3.2 — cttyline/cttybaud 一处说 C 有专用字段、Rust 才当普通记录，另一处说两边都写普通记录进 param_buf。 — 统一为“C 另写专用字段，两侧 param_buf 记录相同”。
- [P3] §3.3 — [ARCH] 段末有连续两个句号（“语义同一。。”）。 — 删去一个句号。

## Verdicts
- §3 OK — outline-ch34:§Ch3 大纲（设计决策）, code:§Ch3. 决策清单
- §3.1 OK — outline-ch34:§3.1, fact:fact#F4
- §3.2 OPEN — 依据: outline-ch34:§3.2, code:§Ch1. 核心抽象
- §3.3 OK — outline-ch34:§3.3, fact:fact#F5
- §3.4 OK — outline-ch34:§3.4, code:§Ch3. 决策清单
- §3.5 OK — outline-ch34:§3.5, code:§Ch4. 衔接声明
- §3.6 OK — outline-ch34:§3.6, fact:fact#F3
- §3.7 OK — outline-ch34:§3.7, code:§Ch2. 四条不变量
- §3.8 OK — outline-ch34:§3.8, code:§Ch2. 四条不变量
- §4 OK — outline-ch34:§Ch4 大纲（实现）, code:§Ch4. 衔接声明
- §4.1 OK — outline-ch34:§4.1, code:§Ch4. 衔接声明
- §4.2 OK — outline-ch34:§4.2
- §4.3 OK — outline-ch34:§4.3
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖
- §4.4 OK — outline-ch34:§4.4
- §4.5 OK — outline-ch34:§4.5
- §4.6 OK — outline-ch34:§4.6
- §4.7 OK — outline-ch34:§4.7
- §4.8 OK — outline-ch34:§4.8
- §4.9 OK — outline-ch34:§4.9

## Probes
- 未落地前置: §3.2 的“P-9”在本切片没有定义，读者不知道它指模块长度按最后一个 PT_LOAD 裁剪。
- 概念依赖: Ch3 类型分工（§3.2）→字段/参数/wire/深拷（§3.2）→两表与来源（§3.3）→分配器换手（§3.4）→取件与依赖（§3.5）→五路径（§3.6）→门链（§3.7）→失败对照与小结（§3.8）；Ch4 入口（§4.1）→UEFI（§4.2）→取件（§4.3）→直核（§4.3A）→接收（§4.4）→落地区（§4.5）→换手（§4.6）→C 对照（§4.7）→DM（§4.8）→边界（§4.9）。
- 结构判定: 节序与概念依赖一致，无重排建议；两章小结分别落在 §3.8 与 §4.9。
- 构件声明: Ch3 小结与 §3.8 失败对照、Ch4 小结都在；Ch4 未以别的名字保留不变量失败对照（§4.3A 是验证覆盖，大纲已声明）。
- 三架构对照: §3.3、§3.4、§3.6 与 §4.1 寄存器表都先给共同语义再列架构差异，未判“堆细节”。
- 工作记忆: 两章都先给主线/阅读顺序再展开；§3.1 三张状态表最重，但其余各节统一回指它，暂未判阻断。

SUBAGENT WORK END
