<!-- wf5 {"body_sha": "78472d49475b889203291e344c181191e8bddbb3bc77511545cbeebee0d30d65", "commit": "f10c0dea38cd667bd60bc28984e16b95435c9beb", "dispatch": "ses_wf501bootch707mappin4df3c0a79e3c", "reads": {"prompt/briefs/mapping-auditor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/ch7/r07-d2d6cbd6/artifact/ch7-fd9cddb7.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/ch7/r07-d2d6cbd6/inputs/body-ch34-df717afb.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/ch7/r07-d2d6cbd6/inputs/body-ch5-19a2b48a.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/ch7/r07-d2d6cbd6/inputs/body-ch6-015281d9.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/ch7/r07-d2d6cbd6/mapping-auditor.prompt.md": 1.0}, "role": "mapping-auditor", "round": "r07", "rules": "cfea16e1578182cf", "unit": "ch7", "upstream": {"body-ch34": "df717afb4555b481084b0381f4fe7978542386ace941cee404098023e1d28d2d", "body-ch5": "19a2b48acdc298682433d12a0b3e863a42f7675393fcf33852fb46cc2815f6a0", "body-ch6": "015281d952974c1a1b7bf50f40aab3733c9b3be326c474d3aa25a46440a5985b"}} -->
## Findings
- [P1] §7.5 ↔ §4.4 — 漏映射：表自称以正文可解析符号为下限，但 `arch_boot_finish`（正文 13 处）、`boot_validate_and_prepare`（16 处）、`inherit_supervisor_half`、`uboot_main`、`validate_view`、`validate_before_tables` 等正文有锚点的核心符号都没有条目。 — 最小修法：为这些符号补行（C 侧列写「—（Rust 侧符号）」），或删去「下限」承诺、把表改名为「主干符号索引」。 — 依据: body-ch34:§4.4
- [P3] §7.3 ↔ §7.4 — 重复且归类不当：`os/kernel-image/check-layout.sh` 是 shell 脚本，却在「关联 Rust 源码清单」与「构建与回归入口」各列一次。 — 最小修法：从 §7.3 删去，只保留在 §7.4。
- [P3] §7.5 ↔ §4.7 — 术语不一致：`get_parameters` 行写 `ebs_pair` 与 `prepare_boot`，§4.7 同一行写 `pair_and_classify` 且未列 `prepare_boot`（U-Boot 落点只出现在 `pre_init` 行）。 — 最小修法：速查表改用 §4.7 的函数名，并让两处对 U-Boot 落点的口径一致。
- 对账: §7.5 ↔ §4.4，正文可解析符号与速查表求差集发现至少六个核心符号缺行；§7.2/§7.3/§7.4 所列路径逐条验证均存在。

## Verdicts
- §7 OK — 对照 §7.1 与 body-ch34:§4.7：C 真值三锚点（`cstart`/`get_parameters`/`multiboot_init`）都有正文落点，后续篇链接可解析。
- §7.1 OK — 对照 body-ch34:§4.8：Direct Map 概念入口的口径与 02 篇 §3.6/§4.5「跳转前完成」一致；02/03/04/05 四篇文件均存在。
- §7.2 OK — 对照 body-ch34:§3 与 body-ch34:§4.7：清单内 C 路径逐条存在，分类与正文引用一致。
- §7.3 OK — 对照 body-ch34:§4.6：所列 Rust 路径均存在；`check-layout.sh` 的重复见 Findings 的 [P3]。
- §7.4 OK — 对照 body-ch5:§5.4 与 body-ch6:§6.4：12 个脚本、`run_all.sh`、README、`check-layout.sh` 都在，`xtask` 的 `image`/`qemu` 子命令存在。
- §7.5 OPEN — 依据: body-ch34:§4.4（覆盖率下限未兑现，见 [P1]）。

## Probes
- 核对范围: §7–§7.5 全量；§7.5 表格 39 行逐项对照正文 §3–§6，路径清单逐条验证存在性。
- 对账方法: 提取正文 `[symbol](path)` 链接的可见符号，与 §7.5 符号列求差集。

SUBAGENT WORK END
