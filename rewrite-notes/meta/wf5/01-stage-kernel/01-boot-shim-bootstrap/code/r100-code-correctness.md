<!-- wf5 {"body_sha": "562291eaf053c54b626976a66258c88ffedd06f4b74dafb137a9092e1daac26e", "commit": "db35860717b2762ef7b46c3a5fc4d202a74f4188", "dispatch": "ses_wf501bootcode100codec019d1f08ab4b", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r100-124222c4/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r100-124222c4/inputs/body-ch12-ffb20015.md": 1.0}, "role": "code-correctness", "round": "r100", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "ffb2001595ae187ca42afe35be4ef8b3af6038989db57bf5134cdb2295a31f3c", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings

（无）

## Verdicts

- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明
- §Ch1. 核心抽象 OK — fact:fact#F1, fact:fact#F2, fact:fact#F5, body-ch12:§1.1
- §Ch2. 四条不变量 OK — fact:fact#F2, body-ch12:§1.2, body-ch12:§2.0, body-ch12:§2.1
- §Ch3. 决策清单 OK — fact:fact#F4, fact:fact#F5, body-ch12:§2.2, body-ch12:§2.3
- §Ch4. 衔接声明 OK — fact:fact#F3, fact:fact#F4, body-ch12:§1.3, body-ch12:§2.3

## Probes

- CE-01: PASS — evidence: 表：代码集 9 个 os/**/*.rs；failures=[]；warnings=CE-02/CE-05/CE-06/CE-08
- 反例: os/boot-shim/src/loader.rs:load_segments_into_phys_memory — 试图构造 paddr+filesz 回绕而 paddr+memsz 不回绕的段：minix_elf 迭代器的 filesz<=memsz 守卫先拒绝，segment_spans 的唯一 checked_add 又覆盖 memsz 端点，故 wrapping_add 没有可触发的回绕路径，copy_from_nonoverlapping 的文件长度与 BSS 长度都不下溢。
- 对齐前提: os/kernel-image/src/bootface_common.rs:run_self_boot — 裸解引用 `&*(table_pa as *const BootFileTable)` 的 8 字节对齐与整表范围由管线里的 select_boot_table/boot_table_addr_ok 先建立，magic 读取另经 table_magic_ok，unsafe 前提在调用顺序上成立。
- 回读: §Ch2 D-I2 的页对齐例子在 minix3/minix/kernel/arch/i386/pg_utils.c 与 memmap_source::push_span 两侧复算：C 对 addr=0x1001,len=0x1000 得 [0x2000,0x3000)，Rust 取 rounddown(addr+len)=0x2000 后 aligned_end<=aligned_start，整段丢弃，与设计文字一致。
- 结构判定: §Ch3 的 P-1（WIRE_MEMMAP_CAP=128、WIRE_RESERVED_CAP=256 且越界 fail-closed）、P-3（fill_map_tables 双表一次提交）、P-5（fill_* 二次调用 panic、report 只暴露已提交前缀）、P-6（load_segments_into_buffer 仅 cfg(test)）、P-7（KinfoStruct 32 B、五字段加 4 B 零填充）、P-9（elf_file_end 截到最后一个 PT_LOAD 文件末端）逐条与代码集对上，无误。
- 未读懂处: 无；run_self_boot 的 DTB/表与 bump 池重叠两条 assert 与 §Ch4「bump 池重叠两条 halt 臂只靠代码审阅兜底」的收口方式一致（panic handler 停机）。
- 范围疑问: os/libs/minix-boot/src/memmap_source.rs 的 DtbMemoryMap/collect_owned 不在本篇符号范围；其 struct 文档仍写「/reserved-memory uses path lookup with a visibility cross-check」，而 lookup_reserved_memory 实际按基名全树扫描，留给后续篇目处理。

SUBAGENT WORK END
