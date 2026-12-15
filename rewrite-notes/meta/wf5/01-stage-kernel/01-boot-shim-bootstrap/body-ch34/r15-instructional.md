<!-- wf5 {"body_sha": "1c935ecae57319cab2fc8b064556bd99cf2c51b4d3999f432ebc0aac00f0bc44", "commit": "f72514296d1f5c6e3b3d77ad328a97590a23a25e", "dispatch": "ses_wf501bootbodych315instru72e7fac548a5", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r15-d6a1b4c1/artifact/body-ch34-35b659f2.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r15-d6a1b4c1/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r15", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "3d430346d8b0d56c61434baeb129d9fe22137740f2297e15dea03ce9616a4ec2"}} -->
## Findings
- [P2] §3.1 — 「现状标注」自称是本篇接线状态的权威表，同表 x86_64/aarch64 UEFI 行却写「接线状态见 02 篇的 4.5 节」，同一事实指向两处权威，读者无法判断以哪处为准。 — 把该行的「接线状态见」改为「高半入口的接收细节见」。 — 依据: fact:fact#F4, outline-ch34:§3.1
- [P2] §4.3 — P-9 与 CE-08 在正文从未定义（CE-08 还是评审项编号），读者遇到两个无指涉的编号。 — 改为「模块长度的裁剪由带 `#[test]` 的集成测试 `test_load_boot_modules_into_trims_elf_to_file_end` 钉住」，删去 P-9 与 CE-08。 — 依据: outline-ch34:§4.3, code:§Ch3. 决策清单
- [P2] §4.7 — alloc_lowest 一行称低地址拷贝端「已有 install_at」，本节末段又说「64 位侧的直接对应机制已在后续实现中移除」，对同一机制给出两种相反说法。 — 在末段点名被移除的是 `AP_GO` 停车邮箱，并说明 `install_at` 仍在 SMP 启动中使用。 — 依据: fact:fact#非主线, outline-ch34:§4.7
- [P3] §3.2 — 「按三档术语纪律统一标注 `[ARCH: …]`」是写作策略元注释，且「三档术语纪律」在正文没有定义，[ARCH] 标注成了被引用的字符串而不是正文标注。 — 删去「按三档术语纪律统一标注」，让 `[ARCH: 参数表语义规约化；主表十条可观察分歧见本节]` 直接跟在「合计十二处」之后。
- [P3] §3.2 — 「当前只有 `KinfoStruct.user_sp`」缺谓语，读者无法判断它是在与已删除的 `KernelInfo.user_sp` 对比还是在列现役字段。 — 补成「当前同名只剩 `KinfoStruct.user_sp` 一处：`KernelInfo.user_sp` 是已删除的交接字段……」。
- [P3] §4.5 — 「`kmain` 不再调用 `store_kernel_info`」用「不再」带出迭代叙事，暗示旧版实现。 — 改为「`kmain` 不调用 `store_kernel_info`：它通过 `kernel_info()` 读同一 `.bss` 槽」。
- 未落地前置: §4.1 的建根五步编号（Step 0–4）到 §4.1 才总列，而 §3.4.2 已用「Step 0」指代建根第一步；读者在 §3.4.2 只能凭上下文推断编号含义。

## Verdicts
- §3 OK — outline-ch34:§Ch3 大纲（设计决策）, code:§Ch1. 核心抽象
- §3.1 OPEN — 依据: fact:fact#F4, outline-ch34:§3.1
- §3.2 RESOLVED — F-4598a3c9b6ed — "这四个字段在 `GET_KINFO` 的 `KinfoStruct` 里仍是活字段"
- §3.3 OK — outline-ch34:§3.3, fact:fact#F5
- §3.4 OK — outline-ch34:§3.4, fact:fact#F5
- §3.5 OK — outline-ch34:§3.5
- §3.6 OK — outline-ch34:§3.6
- §3.7 OK — outline-ch34:§3.7, code:§Ch2. 四条不变量
- §3.8 OK — outline-ch34:§3.8, code:§Ch2. 四条不变量
- §4 OK — outline-ch34:§Ch4 大纲（实现）, code:§Ch4. 衔接声明
- §4.1 OK — outline-ch34:§4.1, code:§Ch4. 衔接声明
- §4.2 OK — outline-ch34:§4.2
- §4.3 OPEN — 依据: outline-ch34:§4.3, code:§Ch3. 决策清单
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖, code:§Ch4. 衔接声明
- §4.4 OK — outline-ch34:§4.4
- §4.5 OK — outline-ch34:§4.5
- §4.6 OK — outline-ch34:§4.6
- §4.7 OPEN — 依据: fact:fact#非主线, outline-ch34:§4.7
- §4.8 OK — outline-ch34:§4.8
- §4.9 OK — outline-ch34:§4.9, code:§Ch4. 衔接声明

## Probes
- 结构判定: 章节序合理（§3 设计 → §4 实现），但 §3.2.1 一节承担 D-I 命名、四类型分工、23 字段台账、GET_KINFO 收窄与两种控制台五件事；建议把「两种控制台」整段移到 §4.5 落地区附近，降低单节概念切换。
- 工作记忆: 跨节编号有五套（设计侧 D-I、接收侧 I、Step 0–4、UEFI 动作 1–9、防线 A–D）；正文只声明后三套为稳定编号，读者每遇 I1–I4 仍要先判是设计侧还是接收侧。
- 回读: 信封运行期字段的 48/56/64/72 四个偏移在 §3.2.3.1 与 §4.6 各列一次，读者需回读两处才能确认是同一组数。

SUBAGENT WORK END
