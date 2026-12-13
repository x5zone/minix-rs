<!-- wf5 {"body_sha": "ff207390da09651cf3f44a30051ed7427ba99515c62ed06ae4a8cbab3da6cae1", "commit": "cc3e90ecfba7d8e9a7c2619fe070cac014f15931", "dispatch": "ses_wf501bootoutline14design56a3862d12cc", "reads": {"prompt/briefs/design-critic.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch34/r14-67d48288/design-critic.prompt.md": 1.0}, "role": "design-critic", "round": "r14", "rules": "cfea16e1578182cf", "unit": "outline-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P3] §3.3 — 「UEFI 面构造 `RamAuthority::UEFI`」在冻结代码里没有对应：UEFI 与 U-Boot shim 发送面传给 `Serializer::new` 的都是 `InputObjectId`，信封的 authority 字节来自它的 tag（UEFI=1、DTB=0），`RamAuthority::UEFI` 只在接收侧解码时构造。 — 改为「跨镜像发送面按来源写 tag（UEFI=1、DTB=0），接收侧解码为 `RamAuthority::UEFI`/`DTB`；直核辅助面直接传 `RamAuthority::DTB`」。 — 依据: code:§Ch3. 决策清单, code:§Ch2. 四条不变量

## Verdicts
- §01-boot-shim-bootstrap — Ch3&&Ch4 大纲 OK — code:§Ch3. 决策清单, code:§Ch4. 衔接声明, fact:fact#F1
- §本质 / 大纲原则 OK — code:§Ch1. 核心抽象, code:§Ch2. 四条不变量
- §构件声明 OK — code:§Ch3. 决策清单, code:§Ch4. 衔接声明
- §Ch3 大纲（设计决策） OK — code:§Ch3. 决策清单
- §3.1 OK — code:§Ch1. 核心抽象, fact:fact#F4
- §3.2 OK — code:§Ch3. 决策清单, fact:fact#F1
- §3.3 OK — code:§Ch1. 核心抽象, code:§Ch2. 四条不变量, fact:fact#F5
- §3.4 OK — code:§Ch2. 四条不变量, code:§Ch4. 衔接声明
- §3.5 OK — code:§Ch3. 决策清单
- §3.6 OK — code:§Ch3. 决策清单, fact:fact#F4
- §3.7 OK — code:§Ch2. 四条不变量
- §3.8 OK — code:§Ch2. 四条不变量, fact:fact#F1
- §Ch4 大纲（实现） OK — code:§Ch4. 衔接声明
- §4.1 OK — code:§Ch4. 衔接声明, fact:fact#F3
- §4.2 OK — code:§Ch4. 衔接声明
- §4.3 OK — code:§Ch3. 决策清单, code:§Ch4. 衔接声明
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — code:§Ch4. 衔接声明
- §4.4 OK — code:§Ch1. 核心抽象, code:§Ch4. 衔接声明
- §4.5 OK — code:§Ch1. 核心抽象, code:§Ch4. 衔接声明
- §4.6 OK — code:§Ch2. 四条不变量, code:§Ch4. 衔接声明
- §4.7 OK — fact:fact#F1, fact:fact#F2, fact:fact#F3, code:§Ch4. 衔接声明
- §4.8 OK — code:§Ch4. 衔接声明
- §4.9 OK — code:§Ch4. 衔接声明, fact:fact#F3
- §审查 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲

## Probes
- 必读覆盖: prompt、brief、L0、outline-review、style、大纲、design v4、fact 八份全部从头读完
- 代码核对: run_self_boot 准备段与失败覆盖表、prepare_and_enter_kernel_image 九动作、arch_boot_finish 门序、六个 landing store、qemu neg_case 均已对照源码
- 回读: §3.3 的 authority 表述与 handoff_v1_write.rs 的 Serializer::new 对照，记为 P3 措辞
- 结构判定: 不判（六视角职责）；本报告只判设计陈述是否有 C 源、冻结代码、设计契约与 decision 表支持
- 未读懂处: 无

SUBAGENT WORK END
