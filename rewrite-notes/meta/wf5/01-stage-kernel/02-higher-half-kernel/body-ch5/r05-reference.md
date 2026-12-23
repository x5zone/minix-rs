<!-- wf5 {"body_sha": "91af20660e8677b1955bbb7ef303d9b0d752824e885801b330740f80d9cfbf2e", "commit": "c9c8fe57aa4d4091e5191ad741cdad449dfd528b", "dispatch": "ses_wf502highebodych505referebede19757a39", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r05-fe2e17e0/artifact/body-ch5-9ed63a29.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r05-fe2e17e0/reference.prompt.md": 1.0}, "role": "reference", "round": "r05", "rules": "96a31eba71f10e3f", "unit": "body-ch5", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "outline-ch5": "82011024ab9b78d8d1e7b6b61b4f0923f028c93d1ae6388a9dc20363b13d423a"}} -->
## Findings
- [P3] §5.0 — J 表的列混了机制与证据：J2 的机制清单比 §5.4 少 M4，主要证据只写「见测试列」；J3 的测试列引用 §4.3 的次序而非证据。最小修法：机制以 §5.4 为准，测试列只放测试或断言的落点。依据: §5.0, §5.4
- [P3] §5.0 — J3 行「再建 DM」的 DM 全章没有展开，读者不知道指 Direct Map。最小修法：首次出现写成「建 Direct Map（DM）」。依据: §5.0
- [P3] §5.1 — 「文件头五道校验」族含 test_parse_ehdr_valid，但「证明什么」只写畸形输入各返回对应变体，合法 ELF 通过校验没有交代。最小修法：补一句合法 ELF 五道校验全过。依据: §5.1, outline-ch5:§5.1
- [P3] §5.2 — 「可复制命令」块带 $ 提示符，整段复制会把 $ 送进 shell。最小修法：去掉 $，或把说明改成「示例命令」。依据: §5.2
- [P3] §5.3 — 单条复跑写「路径见 os/qemu-tests/README.md」，该 README 不列任何 EFI 路径，按指引查不到。最小修法：改指 run_all.sh 的 run_test 调用，或直接给 os/target/x86_64-unknown-uefi/release/test-higher-half.efi。依据: §5.3
- [P3] §5.3 — 失败输出表只列 FAIL 串，正文称没有其他输出；kmain_verify 还回显 arch/SP/PC/FP/kern_virt_base、打印 PASS/FAIL 结果行，且 FAIL 打印序与表序不同。最小修法：补固定回显与结果行，并按源码顺序排表。依据: §5.3
- [P3] §5.3 — 三架构 × 三寄存器的传参指令挤在一句里，查「aarch64 的 PC 用哪条指令」要回读全句。最小修法：改成 3×3 表（行=架构，列=FP/PC/SP）。依据: §5.3
- [P3] §5.4 — 两张表同用「覆盖状态」却分用「可证/部分可证」与「已覆盖/部分覆盖」，J2 并列两个值，J4 部分可证而 M8/M13 已覆盖，读者判断不了证到哪档。最小修法：统一档位词或加对照句，J2/J4 各写单一值。依据: §5.4, §5.0
- [P3] §5.4 — M 表没有回指 J1–J4 的列，M7、M11 也不在任何 J 行的机制清单里，从机制查不变量会漏。最小修法：加 J 归属列，或注明 M7/M11 不属任一 J。依据: §5.4, §5.0
- [P3] §5.4 — 「失败现场」「复算命令」是 H4，挂在 §5.4 下，但前者讲 J3、后者覆盖全章，扫目录会以为它们只服务 M 表。最小修法：提到章级 H3，或写清只属 §5.4。依据: §5.4
- [P3] §5.4 — 证据注记混入过程记录与误导括注：M12 的「手工复跑三架构全 PASS」不可复算；run_all.sh 注释说「含三条」，实际跑整套 QEMU 门。最小修法：删手工复跑，注释改为「整套真机门，其中含三架构 test-higher-half」。依据: §5.4
- [P3] §术语 — 没有「反向核对」条目，而 §5.4 的标题与正文反复用它（还出现「反向面」）。最小修法：补一条，或统一到一个词。依据: §术语, outline-ch5:§构件声明

## Verdicts
- §5 OK — §5.0, outline-ch5:§本质 / 大纲原则
- §5.0 OK — §5.1, §5.2, §5.4, code:§Ch2. 四条不变量
- §5.1 OK — §5.0, outline-ch5:§5.1
- §5.2 OK — §5.0, outline-ch5:§5.2, code:§Ch4. 衔接声明
- §5.3 OK — §5.0, outline-ch5:§5.3
- §5.4 OK — §5.0, outline-ch5:§5.4, code:§Ch2. 四条不变量
- §小结 OK — §5.4, outline-ch5:§构件声明
- §术语 OK — §5.3, outline-ch5:§构件声明

## Probes
- 缺数字: §5.2 的 L 表只写对账对象，不写各架构预期基址（x86_64 物理基址 0x200000、aarch64 0x40200000、riscv64 0x80200000；x86_64/aarch64 高基址 0xffff800000000000、riscv64 0xffffffc000000000，都在 check-layout.sh 的 arch_expect 表里），查具体常量必须离开本章。
- 结构判定: §5.0 的「证据地图」下同时放 J 表和两条阅读基础，标题只覆盖前者。
- 回读: §5.3 的 sp_exact 只给「§3.3 的算式在测试形态下的取值」，查 kern_stack_top 的定义要回第 3 章。

SUBAGENT WORK END
