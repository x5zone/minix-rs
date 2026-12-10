<!-- wf5 {"body_sha": "98562230d702bb446241396c7e23aadf9d0125982d9c513cd7a3d2f8ec9b40bf", "commit": "2d9986806f5ffed8832a5ef4fee88075d72bc7f4", "dispatch": "ses_wf501bootcode58testa6aede563ad9b", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/test-audit.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r58-a17c7a4b/inputs/body-ch12-0839851b.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r58-a17c7a4b/test-audit.prompt.md": 1.0}, "role": "test-audit", "round": "r58", "rules": "7b2b2c4b62d88b8b", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P1] §Ch3. 决策清单 — 无效空转：`test_dispatch_getinfo_kinfo_wired_to_data_copy_vmcheck` 的注释声称「replacing the `&info` argument with a different payload ... must fail here」，但把 [getinfo_kinfo](os/kernel/src/misc.rs) 的 `let info = kinfo_payload();` 改成 `let info = KinfoStruct::default();` 后，`cargo test --target-dir tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r58-a17c7a4b/audit/target -p minix-kernel --features mock --lib kinfo` 仍是 2 passed，该测试与 [kinfo_payload](os/kernel/src/misc.rs) 的字段映射测试都没有变红，GET_KINFO 的 user_sp、nr_procs、nr_tasks、release、version 与 4 B padding 可以整体变成零值而宿主测试全绿，用户态 IS 的 `dump_kernel` 与 RS 的 trap 入口会读到全零内核身份 — 最小修法：给 `copy_struct_to_caller` 增加测试配置下的记录型 sink（或把 `getinfo_kinfo` 的载荷选择抽成可注入入口），新增一个断言 `getinfo_kinfo` 实际交出的 `KinfoStruct` 等于 `kinfo_payload()` 的测试，使上述改动变红 — 依据: §Ch3. 决策清单, §Ch1. 核心抽象
- [P3] §Ch3. 决策清单 — 完备性：[is_printable_ascii](os/libs/minix-boot/src/boot_params.rs) 的「printable ASCII」上下界没有夹具，把上限 `0x7e` 改成 `0x7f` 后 `cargo test --target-dir tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r58-a17c7a4b/audit/target -p minix-boot boot_params` 仍 11 passed，`K=\x7f`（DEL）这样的记录会被接受并写进 `param_buf`，下限 `0x20` 同样只靠既有字母数字输入间接覆盖 — 最小修法：在 `rejects_malformed_and_non_ascii` 里补 `K=\x1f` 与 `K=\x7f` 两条拒绝断言（或新增一个边界测试），把上下界各钉一次 — 依据: §Ch3. 决策清单

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch2. 四条不变量
- §Ch1. 核心抽象 OK — 依据: §Ch1. 核心抽象, body-ch12:§1.1
- §Ch2. 四条不变量 OK — 依据: §Ch2. 四条不变量, body-ch12:§1.2
- §Ch3. 决策清单 OPEN — 依据: §Ch3. 决策清单, §Ch1. 核心抽象
- §Ch4. 衔接声明 OK — 依据: §Ch4. 衔接声明, §Ch2. 四条不变量

## Probes
- CE-01: PASS — evidence: 引擎表 failures 为空（warnings: CE-02、CE-05、CE-06、CE-08）
- 变异: §Ch3. 决策清单 — getinfo_kinfo 的载荷来源改为 KinfoStruct::default() 后两个 kinfo 测试仍绿（存活变异，见 finding）
- 变异演练: [validate_view](os/libs/minix-boot/src/kernel_info.rs) 把 strict 判定从 authority.is_some() 改坏为 true → cargo test --target-dir tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r58-a17c7a4b/audit/target -p minix-boot → exit 1（红；cargo 实返 101），8 个 kernel_info 测试失败；还原后 254 passed
- 回读: 必读 20 件全部读完；misc、kernel_info、kinfo 三个文件按全量审，其余按 01-code-scope.txt 的符号范围
- 未读懂处: kernel-image 是 bin-only（01-test-scope.txt），run_self_boot 的失败分支只由 QEMU 门与 kernel_image_gates 间接覆盖
- 判据对照: D-I1 由 handoff_v1 的编译期布局守卫与两组 round-trip 测试覆盖，D-I2 由 memmap_source 的覆盖审计、authority 过滤与 reg 长度拒绝测试覆盖，D-I3 由 BootStorage 的二次 fill 拒绝与已提交前缀测试覆盖，D-I4 由 kernel_info 的宽松/严格两级校验测试与 store_before_alloc_pin 的顺序钉覆盖
- 结构判定: 其余四维（完备性总览、测试正确性、冗余、失败路径）在本篇符号范围内未见新的阻断项

SUBAGENT WORK END
