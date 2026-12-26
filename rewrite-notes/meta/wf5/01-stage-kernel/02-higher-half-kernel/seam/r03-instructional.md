<!-- wf5 {"body_sha": "af672e90aa0f56f9b4c958a357337540b8f1a394706f10972f17828ca2f0e995", "commit": "ad2833dd3c983a2186a191254ce2762841158654", "dispatch": "ses_wf502higheseam03instrufb558b85a559", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/seam/r03-ca9237f9/artifact/seam-9757ca77.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/seam/r03-ca9237f9/inputs/body-ch12-077d9adc.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/seam/r03-ca9237f9/inputs/body-ch34-bb1cec55.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/seam/r03-ca9237f9/inputs/body-ch5-6d72a1c3.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/seam/r03-ca9237f9/inputs/body-ch6-7cfa8669.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/seam/r03-ca9237f9/inputs/ch7-55c1891b.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/seam/r03-ca9237f9/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r03", "rules": "bd09d2a4b7ff84ca", "unit": "seam", "upstream": {"body-ch12": "077d9adce7c1aba6efb168d022d9a9c9fc51005a1c43b6c22dffb94e59a5eefb", "body-ch34": "bb1cec5552e09850362f6e7e254351fa177323c51067f0db9f2d230cf49f201e", "body-ch5": "6d72a1c3d6621d2070f3eba5fcfa9dda793d6049909503accd2e32930fe82d5a", "body-ch6": "7cfa8669b67fb593b905fd549f75fbb2a36ad49643f6aaec05a45cf65d91c98e", "ch7": "55c1891b990a0ae6d9c8a7eb8dd64f04fc064c4973d0072ef9ce910b606f7a9f"}} -->
## Findings
- [P2] §4 — §4.5 状态表仍把测试载体的程序计数器写成「测试载体：x86_64/aarch64 低地址、riscv64 高半 VMA」，与 §3.1 登记表第 4 行的 VMA=LMA 平铺载体（`delta` 为零、PC 同址）及 §4.4 的两类划分冲突 — 最小修法：该格补「平铺载体同址」，或限定为 test-higher-half 载体 — 依据: §3.1、§4.5
- [P3] §4 — §4.5 自引导段末句「自引导镜像的早期代码在物理视图下靠 PC 相对寻址自洽（`la` 算出的值与当前 PC 同侧），只有最后跳 `kmain` 需要按 direct leg 加视图差值 `delta`」紧接「两个自引导面」，会把 aarch64 direct-core 也读成 delta 路径，而 §4.4/§3.1 的 aarch64 direct-core 用 `ldr` 取绝对值、不加 `delta` — 最小修法：主语限定为 riscv64 自引导镜像，并补 aarch64 direct-core 的 `ldr` 绝对值半句 — 依据: §4.4、§3.1
- [P3] §6 — §6.2 第五组两处「是boot-shim 镜像」中英文之间缺空格（对应 §4.4 的 boot-shim 写法） — 最小修法：改为「是 boot-shim 镜像」 — 依据: §6.2、§4.4

## Verdicts
- §1 OK — 依据: §1.1、§1.2、§1.3、body-ch12:§1
- §2 OK — 依据: §2.1、§2.2、§2.3、§2.4、§2.5、body-ch12:§2
- §3 OK — 依据: §3.1、§3.5、§3.6、§3.8、body-ch34:§3
- §6 OK — 依据: §6.1、§6.2、body-ch6:§6
- §7 OK — 依据: §7.1、§7.5、ch7:§7
- §4 RESOLVED — F-00b690d8ab86 — "riscv64 测试载体不是这种：它们直接调 `arch_boot`，其中低装高进的一类仍按 direct leg 加 `delta`，VMA=LMA 平铺的一类 `delta` 为零、PC 同址"
- §4 OPEN — 依据: §3.1、§4.5
- §5 RESOLVED — F-a68f837adfd9 — "其余部分覆盖项（M1/M3/M4/M7/M9/M11/M14）见 §5.4"

## Probes
- 未落地前置: §4.4 视图表只列 riscv64 两腿与 aarch64 跨镜像/高半视图，未单列 aarch64 direct-core 的「低地址进入→高半跳转」
- 结构判定: §1→§7 的「四时刻→C 源→设计→实现→测试→诊断→参见」逐章承接，章首承诺均可在小结回收
- 回读: §4.5 状态表与 §3.1 第 4 行对平铺载体的 PC 读数仍不一致

SUBAGENT WORK END
