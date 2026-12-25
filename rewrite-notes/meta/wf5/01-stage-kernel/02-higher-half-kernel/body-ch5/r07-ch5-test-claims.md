<!-- wf5 {"body_sha": "7baf17d102d0e06ccc2b58e78c6b5a6881f87f3e7a4ce44f9f26e25a08e607fe", "commit": "91a678acff4626eb69b6625b8b6dad2ff9a92ab6", "dispatch": "ses_wf502highebodych507ch5te539d425ed484", "reads": {"prompt/briefs/ch5-test-claims.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r07-01d0c30f/artifact/body-ch5-0009a4fe.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r07-01d0c30f/ch5-test-claims.prompt.md": 1.0}, "role": "ch5-test-claims", "round": "r07", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch5", "upstream": {"code": "179299e21d51b55fcc1b3949a35f0e1d9b821b4317f22c61040c6c5e9d947afc", "outline-ch5": "82011024ab9b78d8d1e7b6b61b4f0923f028c93d1ae6388a9dc20363b13d423a"}} -->
## Findings
- [P3] §5.4 — M14 行标题与「需要证明什么」都含「建 DM / DM 在跳转前建立」，但「现有证据」只列 Step 1–3 与 2c 的宿主断言，漏掉覆盖 `establish_boot_dm` 的宿主测试 `test_establish_boot_dm_reserved_is_kernel_window_only`（及 dm_coverage 的候选测试），读者会以为建 DM 没有宿主断言。 — 在 M14「现有证据」补列该测试（并注明 Step 1→2→3→DM→跳转的次序/DM 在跳转前仍无独立断言）。 — 依据: §5.4, code:§Ch2. 四条不变量
- [P3] §5.1 — 「真机链才验证真实目标地址」与 §5.4 M7「真实物理目标地址由真机链验证」没有点名任何真机门，而 §5.3 唯一的真机门 `test-higher-half` 合成 `BootReport`、不调用装载器，读者按本章找不到验证者。 — 点名生产镜像的真机装载门（如 CI 的 `os/qemu-tests/test-riscv64-uboot-shim.sh` 经 boot-shim 装载器加载 kernel，或 `test-shim-bootmarks-x86.sh`），或删去「真机链验证」的断言。 — 依据: §5.1, §5.3, §5.4
- [P3] §5.4 — M14 的机制列写「Step 2b/2c 设备窗口」，未注明 Step 2b 仅 aarch64（设计 Ch2 J3 写明其余两架构无此步），读者会以为三架构都有 2b。 — 改为「Step 2b（仅 aarch64）/2c 设备窗口」，并注明 Step 2b 在宿主不可测。 — 依据: §5.4, code:§Ch2. 四条不变量
- [P3] §5.4 — M9 的现有证据说 `test-higher-half`「不区分入口路径」，但该载体只调用直核 `arch_boot`、不经过 v1 接收腿；v1 接收腿已有 CI 真机门 `test-riscv64-uboot-shim.sh`（6/6 路标含 `entering scheduler`），读者会以为 v1 入口没有运行时证据。 — 写明 `test-higher-half` 只覆盖直核路径，并补列 `test-riscv64-uboot-shim.sh` 的链尾证据，保留「到达 `kmain` 本身无独立断言」。 — 依据: §5.3, §5.4, code:§Ch2. 四条不变量
- [P3] §小结 — 小结列「其余部分覆盖项（M1/M3/M4/M7/M9/M11）」，漏掉 §5.4 已登记为部分覆盖的 M14，与 §5.4 的完整列表不一致。 — 在括号内补上 M14。 — 依据: §小结, §5.4

## Verdicts
- §5 OK — §5. 测试, outline-ch5:§Ch5 大纲（测试）, outline-ch5:§本质 / 大纲原则
- §5.0 OK — §5.0, outline-ch5:§构件声明, code:§Ch2. 四条不变量
- §5.1 OK — §5.1, outline-ch5:§5.1
- §5.2 OK — §5.2, outline-ch5:§5.2
- §5.3 OK — §5.3, outline-ch5:§5.3, code:§Ch4. 衔接声明
- §5.4 OK — §5.4, outline-ch5:§5.4, code:§Ch2. 四条不变量
- §小结 OK — §小结, outline-ch5:§构件声明
- §术语 OK — §术语, outline-ch5:§构件声明

## Probes
- 机械层: `tools/test-claim-check.py --doc <切片> --root .` 报 claims=25 failures=0；25 条测试名均实存且函数体有断言。
- 未读懂处: §5.2 L7 的「数组顶」在本章没有定义，按链接脚本只能推断为预留栈区顶。
- 回读: §5.4 J2 的「可证/部分可证」并列两值，需回读 M 表（M4 部分覆盖）才能判定档位。
- 结构判定: 章首段、§5.0–§5.4、小结、术语齐全；三架构差异在 §5.3 判据表与 §5.4 M8 有交代。

SUBAGENT WORK END
