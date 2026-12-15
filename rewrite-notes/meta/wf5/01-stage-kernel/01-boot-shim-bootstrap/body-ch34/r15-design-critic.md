<!-- wf5 {"body_sha": "337c901507436ca2f9cc62ad945ab267c29bdae531039c0d00c60f86dc2b0901", "commit": "f72514296d1f5c6e3b3d77ad328a97590a23a25e", "dispatch": "ses_wf501bootbodych315design4166f26c0e29", "reads": {"prompt/briefs/design-critic.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r15-d6a1b4c1/artifact/body-ch34-35b659f2.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r15-d6a1b4c1/design-critic.prompt.md": 1.0}, "role": "design-critic", "round": "r15", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "3d430346d8b0d56c61434baeb129d9fe22137740f2297e15dea03ce9616a4ec2"}} -->
## Findings
- [P2] §3.3 — 来源记录身份组只写了 `id` 是 `local_source` 的 72 B 布局别名，没有交代解码拒绝 `id != local_source`，也没有交代语义身份只用 `(input_object, local_source)`，读者无法知道这条别名在 wire 上被强制。 — 在身份组一行补一句“解码拒绝 `id != local_source`，跨输入引用只用 `(input_object, local_source)`”。 — 依据: outline-ch34:§3.3, code:§Ch3. 决策清单
- [P2] §3.3 — `StartupObjects` 这个名字在冻结代码与设计里都找不到对应，代码只有 “startup-object partition” 概念与 tag 2 保留的注释，无法核实它是 v10 前的第三个输入对象标签。 — 删去该名，或改成可核实的说法：“v10 前的 startup-object 输入标签（tag 2）已删除，tag 2 保留不复用”。 — 依据: code:§Ch3. 决策清单, fact:pre

## Verdicts
- §3 OK — 对照 outline-ch34:§Ch3 大纲（设计决策）、code:§Ch3. 决策清单、fact:fact#F1；Multiboot/bootargs 边界与 minix3 源一致。
- §3.1 OK — 对照 outline-ch34:§3.1、code:§Ch3. 决策清单、fact:fact#F4；rustc 1.94.1 的 target 列表确无 riscv64 UEFI 目标。
- §3.2 RESOLVED — F-477e4dad50b3 — "C 的 VM `pt_init` 用它定位内核物理段；Rust 由 `kern_phys_base`/`kern_size` 表达"
- §3.3 OPEN — 依据: outline-ch34:§3.3、code:§Ch3. 决策清单
- §3.4 RESOLVED — F-f71473ee59ac — "当前 v10 为 128 B；早期版本大小不在代码冻结断言内"
- §3.5 OK — 对照 outline-ch34:§3.5、code:§Ch3. 决策清单；7 处 feature 属性、10 处 qemu-test-kernels 与四份依赖表均与源码一致。
- §3.6 OK — 对照 outline-ch34:§3.6、code:§Ch3. 决策清单、fact:fact#F3；五条路径与 3+2 分组和接线状态表一致。
- §3.7 RESOLVED — F-8423d21ba4cc — "是否声明 RAM 权威决定 `Some` 严格、`None` 宽松，`authority_has_source_record` 只比对 `input_object`"
- §3.8 OK — 对照 outline-ch34:§3.8、code:§Ch2. 四条不变量；四类反例与 D-I1–D-I4 对位，代码落点存在。
- §4 OK — 对照 outline-ch34:§Ch4 大纲（实现）、code:§Ch4. 衔接声明
- §4.1 RESOLVED — F-b2b2430b8090 — "文件超出 staged 槽位时由 `staged_elf_used_len` 截断并串口告警"
- §4.2 RESOLVED — F-d1a11f53464b — "UEFI 2.10 与 2.11 两套官方文本对同一位置命名冲突的位"
- §4.3 OK — 对照 outline-ch34:§4.3、code:§Ch4. 衔接声明；裁剪测试与 `should_panic` 文案在 loader.rs 中均存在。
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — 对照 outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖、fact:fact#F4；四步与覆盖表均有 gates.rs/bootface_common.rs 落点。
- §4.4 OK — 对照 outline-ch34:§4.4、code:§Ch4. 衔接声明；`arch_boot_finish` 五行、九字段校验体与落地区写入者一致。
- §4.5 OK — 对照 outline-ch34:§4.5、code:§Ch4. 衔接声明；六个 store 容量与 globals.rs 逐一相等，名字池两种截断行为与源码一致。
- §4.6 OK — 对照 outline-ch34:§4.6、code:§Ch4. 衔接声明；信封偏移 48/56/64/72、bump 续接与 arena 生命周期合同均有源码与测试支撑。
- §4.7 RESOLVED — F-7e06160192fa — "D-I4 校验顺序对应 C 在覆盖 `boot_procs` 与 `cstart` 之前的 `sizeof` 断言"
- §4.7 RESOLVED — F-e108f93eb9ef — "64 位侧的直接对应机制已在后续实现中移除（`AP_GO` 停车邮箱已删，当前为非当选核本地 `wfi`）"
- §4.8 OK — 对照 outline-ch34:§4.8、code:§Ch4. 衔接声明；`establish_boot_dm` 在活动根上追加、v1 面不调 `arch_boot_impl` 与源码注释一致。
- §4.9 OK — 对照 outline-ch34:§4.9、code:§Ch4. 衔接声明；四组归属与三条内部边界条件齐全。

## Probes
- 已读全文: 九个必读文件全量读完（artifact 863 行、outline 188 行、design 64 行、fact 93 行），未用 offset 截断。
- C 真值抽查: `kern_mod`/`mods_with_kernel` 的 VM 读者、`mem_high_phys`、`PG_PAGETABLES` 6/24、`freepde_start` 两次自增、`mb_set_param` 的删后追加与大小写语义均在 minix3 源核对一致。
- 冻结代码抽查: wire 布局（128 B 信封、各分区容量、WIRE_END/WIRE_SOURCES_END/ARENA_CAP）、`BOOT_HANDOFF_V1_VERSION = 10`、`InputObjectId` 两变体、store 容量与名字池行为均与源码一致。
- 版本基线: rustc 1.94.1 的 target 列表只有 x86_64/i686/aarch64 UEFI，riscv64 UEFI shim 未接线的原因属实。
- 未读懂处: 无；`StartupObjects` 的历史名与 `id != local_source` 的拒绝叙述是仅有的两处对不上。

SUBAGENT WORK END
