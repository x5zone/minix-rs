<!-- wf5 {"body_sha": "dff07e25c9900a31c983bbf7a99bcbd1e62c432465cab4af5d3e533ea14c4080", "commit": "91a678acff4626eb69b6625b8b6dad2ff9a92ab6", "dispatch": "ses_wf502highebodych507beginnd5e08b09aca3", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r07-01d0c30f/artifact/body-ch5-0009a4fe.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r07-01d0c30f/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r07", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch5", "upstream": {"code": "179299e21d51b55fcc1b3949a35f0e1d9b821b4317f22c61040c6c5e9d947afc", "outline-ch5": "82011024ab9b78d8d1e7b6b61b4f0923f028c93d1ae6388a9dc20363b13d423a"}} -->
## Findings
- [P3] §5.2 — 「L4 保证前后两段共用同一平移量时二者相等」中「前后两段」指代不明（L4 约束所有 `PT_LOAD` 段共用同一平移量，决定 VMA 跨距与 LMA 跨度相等的是首末两段） — 最小修法：改为「L4 保证所有段共用同一平移量时二者相等」或「首末两段」 — 依据: §5.2, code:§Ch2. 四条不变量
- [P3] §5.3 — 开句「真机侧验证 §4.4 的产物是 `test-higher-half` 测试内核」主谓结构断裂，初学者会读成「验证的产物是内核」 — 最小修法：改为「真机侧用来验证 §4.4 产物的是 `test-higher-half` 测试内核」或把「产物」后的「是」改为冒号 — 依据: §5.3, outline-ch5:§5.3
- [P3] §5.3 — 「x86_64 与 aarch64 的载体用镜像自己的（低）链接地址进入」不准确：两者由 UEFI 把 PE 加载到运行期低地址（载体 `main.rs` 写明固件加载到运行期地址），并非链接地址 — 最小修法：改为「在低地址运行」或「由 UEFI 加载到低地址运行」 — 依据: §5.3
- [P3] §小结 — 第一条把 J4 与 J1/J2 并列为「有宿主测试或布局断言」，但 J4 的决定性证据是三架构真机载体（§5.0 J4 行主要证据为「真机门链分架构覆盖」），宿主侧只覆盖栈顶对齐预检与 Mock 签名 — 最小修法：把 J4 单列，写明由三架构真机载体覆盖、宿主只做对齐预检 — 依据: §5.0, §5.4, §小结
- [P3] §小结 — 「测试计数要按当前源码复算，不沿用历史读数」是面向维护者的写作提示，不是读者可带走的结论 — 最小修法：改为「测试计数随源码变化，本章数字以 §5.1 的复算命令为准」或删去 — 依据: §小结, §5.1

## Verdicts
- §5 OK — 对照 §5. 测试、outline-ch5:§本质 / 大纲原则、outline-ch5:§构件声明
- §5.0 OK — 对照 §5.0、§5.1、§5.2、§5.3、§5.4
- §5.1 OK — 对照 outline-ch5:§5.1、§5.4、§5.2
- §5.2 OK — 对照 outline-ch5:§5.2、§5.4、code:§Ch2. 四条不变量
- §5.3 OK — 对照 outline-ch5:§5.3、§5.0、§5.4
- §5.4 OK — 对照 outline-ch5:§5.4、§5.0、§5.1、§5.2、§5.3、code:§Ch2. 四条不变量、code:§Ch4. 衔接声明
- §小结 OK — 对照 §5.0、§5.4、outline-ch5:§构件声明
- §术语 OK — 对照 §5.0、§5.2、§5.3、§5.4、outline-ch5:§构件声明

## Probes
- 未读懂处: §5.4 M14 的「Step 2b/2c 设备窗口」在 §5.0 J3 行只写 Step 1→2→3，且未注明 Step 2b 仅 aarch64，需要回查 §4.3 才能对上。
- 回读: §5.3 开头「真机侧验证 §4.4 的产物是…」主谓断开，回读一次才确认主语是测试内核。
- 可删句: §小结「测试计数要按当前源码复算，不沿用历史读数」偏维护提示，已另列 P3。
- 结构判定: 三层证据 → J1–J4 → 反向核对 M 表的骨架完整，没有读不下去的段落。
- 复算核对: minix-elf 23、loader 47、默认特性 151、ElfError 12 变体与源码一致；四条复算命令与 §5.1/§5.2/§5.3 对应。

SUBAGENT WORK END
