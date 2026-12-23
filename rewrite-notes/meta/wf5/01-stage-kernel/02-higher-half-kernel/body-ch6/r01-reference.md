<!-- wf5 {"body_sha": "0a73c98443039c308e032bd85c11e06f479d462190a6aaba352d9b76c1e6493a", "commit": "d82c7e8be28d37823e063aba955f979f3f1d8c4c", "dispatch": "ses_wf502highebodych601refereed560790c8f8", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch6/r01-d9e393fd/artifact/body-ch6-8eb36685.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch6/r01-d9e393fd/reference.prompt.md": 1.0}, "role": "reference", "round": "r01", "rules": "96a31eba71f10e3f", "unit": "body-ch6", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "outline-ch6": "1507ddc678490ced0bde12abd68d210ba3e9575e0e158caddea4940c3819040c"}} -->
## Findings
- [P2] §6.2 — 五组命令的可复制性不完整：没有运行环境前提（仓库根、QEMU/GDB、固件、已构建工件），`$` 前缀只出现在第五组、`(gdb)` 交互行又混在 bash 围栏里，按 `$` 拆条时前四组无法分条、也没有逐组状态行；第一组注释称“任何架构的工件都能查”，命令却只写 x86_64 路径。 — 补一段运行环境前提；统一 `$` 前缀，GDB 行另设 `gdb` 围栏；每组末尾给一行预期状态（退出码或 PASS 标记）；第一组注明“其他架构替换 target 三元组”。 — 依据: outline-ch6:§6.2
- [P2] §6.2 第四组 — `<test-efi>` 占位符没有来历，读者不知道从哪里取得它（本篇 §5.3 的同一命令写的是“路径见 `os/qemu-tests/README.md`”）。 — 补该指路，并说明工件需先构建。 — 依据: outline-ch6:§6.2
- [P2] §6.2 第三组 — L3b/L4/L5/L9（§6.1 也用到）没有指向唯一清单 §5.2；本篇 §3.0/§3.1 在用到 L 编号时都给出该指路，本章只给编号，读者看到 `[L5] FAIL` 无法查到断言含义。 — 首次出现处加“（L0–L10 清单见 §5.2）”。 — 依据: outline-ch6:§6.2
- [P2] §小结 — 不是结构判据要求的“现象→小节路由表”，只有三条要点，重入本章时无法从现象找回 §6.1 的行或 §6.2 的组。 — 保留三层顺序一句，补一张 4–6 行的路由表（现象 → §6.1 行 / §6.2 组）。 — 依据: outline-ch6:§构件声明
- [P3] §6.1 表 — “确认动作”列没有指向 §6.2 的命令组（大纲的讲什么承诺了“指向 §6.2 命令组”），第 4/7 行只有“打印 SP 与 `kern_stack_top`”“检查 asm 块”这类描述。 — 各行末尾补组号（如“见 §6.2 第四/五组”）。 — 依据: outline-ch6:§6.1
- [P3] §6.2 失败现场 — 这一段没有标题，夹在 §6.2 与 §小结 之间（本篇 Ch3/Ch5 的失败现场都是小节标题），重入时只能靠搜索。 — 加 `#### 失败现场` 标题，或明写“§6.2 的失败现场示例”。 — 依据: outline-ch6:§6.2
- [P3] §6.0 — “阅读本节前需要以下基础”说的是本章（应为“阅读本章前”）；EBS 括注在本章没有第二次出现。 — 改“本节”为“本章”；EBS 括注删去，或落进 §6.1 的具体症状。 — 依据: §6.0

## Verdicts
- §6 OK — §6. 诊断, §6.0
- §6.0 OK — §6.0, §6.1
- §6.1 OK — 对照 §6.1、outline-ch6:§6.1：七类症状与故障时刻都在表内；仅记录级 P3。
- §6.2 OPEN — 依据: outline-ch6:§6.2
- §小结 OPEN — 依据: outline-ch6:§构件声明
- §术语 OK — §术语, §6.1

## Probes
- 缺数字: §6.2 第五组：x86_64/aarch64 的 `kern_stack_top` 只给 `0xffff8000…` 前缀，没有可核对的整值或取数命令（riscv64 给了 `0xffffffc000400000`）；建议补 `nm` 符号或 `kern_virt_base + kern_size` 的派生值。
- 回读: §6.1 第 1 行区分三个故障时刻要回读 §4.3、§4.4 与 §2.3/§2.4 四处；坐标齐全，属可接受的多跳。

SUBAGENT WORK END
