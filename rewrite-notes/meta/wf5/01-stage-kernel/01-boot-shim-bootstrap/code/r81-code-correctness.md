<!-- wf5 {"body_sha": "a0df77b990995435745171f5b49ceaa49b8aea37202410c00d198d0472b6aec2", "commit": "2ecc38f904cd2869469c1ce0789b8b3a9a6eae45", "dispatch": "ses_wf501bootcode81codec0e82dbe09fc0", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r81-1d80cdd6/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r81-1d80cdd6/inputs/body-ch12-0839851b.md": 1.0}, "role": "code-correctness", "round": "r81", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
（无）

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch1. 核心抽象 RESOLVED — F-65337788e043 — "`memmap` 是 conventional（可用 RAM）的投影，未按消费者预裁剪"
- §Ch2. 四条不变量 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch3. 决策清单 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch4. 衔接声明 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象

## Probes
- CE-01: PASS — evidence: 表：failures 为空，CE-01 不在 warnings（CE-02/CE-05/CE-06/CE-08）之列
- 反例: §Ch2 D-I2 的取整规则：`/memory` 声明 [0x1001, 0x2001) 时 C 的 add_memmap 先 roundup 起点再 rounddown 长度，会投影出越过声明末端的 [0x2000,0x3000)；`push_span` 改以 rounddown(addr+len) 为末端，同一输入投影为空（不把未声明的页交给分配器）。该分歧已在设计里以 [ARCH] 标注，并由 dtb_unaligned_memory_range_without_a_whole_page_projects_to_nothing 钉住，不是 finding。
- 范围疑问: `normalize_param_buf` 的重复键判定按字节精确比较（与 C 的 strcmp 一致），属性测试却断言输出键在 eq_ignore_ascii_case 下唯一：输入 `K=1 k=2` 会同时保留两条，字母表不含大小写混合故未触发；属 test-audit 轴，未写成 finding。
- 结构判定: 五个位置逐一对照代码集与 C 对位：Ch1 的三份数据/一条衔接、Ch2 的 D-I1–D-I4、Ch3 的 P-1–P-8 落点、Ch4 的 01/02 分界与 `run_self_boot` halt 臂都能在 os/ 与 minix3/ 中找到依据，未发现设计-代码矛盾；`run_self_boot` 的 40 字节头 SAFETY 已按上轮修法改为「固件契约提供 DTB + dtb_bounded 另证范围」。

SUBAGENT WORK END
