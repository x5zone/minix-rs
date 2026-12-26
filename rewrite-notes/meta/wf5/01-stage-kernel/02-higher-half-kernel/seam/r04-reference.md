<!-- wf5 {"body_sha": "36240dde6c103c6f2a433cf3374156586debc5800e741a2be82b4dd4296b3616", "commit": "6fa061456d74377fffd830d7d823e2331acfb64f", "dispatch": "ses_wf502higheseam04refere1b1ad1e66913", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/seam/r04-bc1df590/artifact/seam-35d5b3c4.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/seam/r04-bc1df590/inputs/body-ch12-077d9adc.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/seam/r04-bc1df590/inputs/body-ch34-a0cc79be.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/seam/r04-bc1df590/inputs/body-ch5-6d72a1c3.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/seam/r04-bc1df590/inputs/body-ch6-7cfa8669.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/seam/r04-bc1df590/inputs/ch7-55c1891b.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/seam/r04-bc1df590/reference.prompt.md": 1.0}, "role": "reference", "round": "r04", "rules": "bd09d2a4b7ff84ca", "unit": "seam", "upstream": {"body-ch12": "077d9adce7c1aba6efb168d022d9a9c9fc51005a1c43b6c22dffb94e59a5eefb", "body-ch34": "bb1cec5552e09850362f6e7e254351fa177323c51067f0db9f2d230cf49f201e", "body-ch5": "6d72a1c3d6621d2070f3eba5fcfa9dda793d6049909503accd2e32930fe82d5a", "body-ch6": "7cfa8669b67fb593b905fd549f75fbb2a36ad49643f6aaec05a45cf65d91c98e", "ch7": "55c1891b990a0ae6d9c8a7eb8dd64f04fc064c4973d0072ef9ce910b606f7a9f"}} -->
## Findings
- [P3] §4.5 — §4.5 末句承诺「4.5.1 小节补入口寄存器与构建产物」，但该小节的「架构 × 链」表只给交接值与内核入口，入口寄存器只两次转指 01 篇 4.1 节，读者按承诺进该小节查不到入口寄存器 — 把该句改为「4.5.1 小节补交接值与构建产物（入口寄存器见 01 篇 4.1 节）」 — 依据: §4.5, §4.6
- [P3] §6.1 — 三个故障时刻里「首次切地址空间后」只写「C 侧对照 §2.4/§2.3」，这两节都没有切地址空间的内容（本篇唯一落点是 §4.3 的 `switch_address_space`），行 2019 又重复同一指引 — 在该症状行与下方汇总都为本篇落点补指 §4.3 的 `switch_address_space`（C 侧对照可留，但不充当本篇落点） — 依据: §6.1, §4.3
- [P3] §7.5 — 速查表查不到路径 A 的发送侧入口 `prepare_and_enter_kernel_image`/`prepare_boot` 与 riscv64 自引导 `bootface`（只列了 `bootface_a64`），且 `derive_kern_stack_top` 行的相关章节错列 §5.2（该节只转指 §3.3，符号实际用在 §5.3） — 在 `BootHandoffV1 / enter_kernel_image_v1` 行与自引导行补齐这些入口符号，并把 `derive_kern_stack_top` 行的 §5.2 改为 §5.3 — 依据: §4.5, §5.3, §7.5
- [P3] §7 — 章首「前篇与后续篇」只列 01、03、04 三篇，漏掉 §7.1 与 §1.3 都列出的 05、07 两篇，读者按章首清单跳转会漏掉时钟中断与 Direct Map 两篇 — 在章首清单补 05 与 07 的链接，或改为「完整清单见 §7.1」 — 依据: §7, §7.1

## Verdicts
- §1 OK — 依据: §1.3, §1.4
- §2 OK — 依据: §2.0, §2.8
- §3 OK — 依据: §3.0, §3.8
- §4 OK — 依据: §4.0, §4.6
- §5 OK — 依据: §5.0, §5.4
- §6 OK — 依据: §6.0, §6.2
- §7 OK — 依据: §7.1, §7.5

## Probes
- 缺数字: §7.5 未收 §4.3 的页表预算常量 BOOT_PT_BUMP_PAGES=1024 与 PT_BUMP_PAGES=256，查这两个数值只能回读 §4.3。
- 回读: 读 §3.6/§4.5 的 Step 2c 设备窗口时须回跳 §4.3 区分 identity_device_windows 与 device_window_regions 两张表。
- 结构判定: 各章入口承接句与出口过渡句齐全，跨章链接到 01/03/04/05/07 与 07-pagetable-struct 均存在，未见断链。
- 速查判定: §7.5 覆盖主干符号；缺项与错列已记入 Findings，其余条目可按相关章节在合理跳转内查到。

SUBAGENT WORK END
