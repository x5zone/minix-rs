<!-- wf5 {"body_sha": "112e9d4d4fbb856b55c066aebfab090e5eb1281bc22c6b6be548ac08a8a30b5e", "commit": "f17d0f5f012ce056b62cf3aee081f906eba1f93b", "dispatch": "ses_wf501bootcode92design1e6d038c6015", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r92-7e06812e/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r92-7e06812e/inputs/body-ch12-ffb20015.md": 1.0}, "role": "design-subtraction", "round": "r92", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "ffb2001595ae187ca42afe35be4ef8b3af6038989db57bf5134cdb2295a31f3c", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
（无）

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明, fact:fact#F1, fact:fact#F5, body-ch12:§1.1
- §Ch1. 核心抽象 OK — 依据: fact:fact#F1, fact:fact#F5, body-ch12:§1.1, body-ch12:§1.3
- §Ch2. 四条不变量 OK — 依据: fact:fact#F2, fact:fact#F3, body-ch12:§1.2, body-ch12:§2.0, body-ch12:§2.1
- §Ch3. 决策清单 OK — 依据: fact:fact#F5, body-ch12:§2.2, §Ch1. 核心抽象, §Ch2. 四条不变量
- §Ch4. 衔接声明 OK — 依据: fact:fact#F3, fact:fact#F4, body-ch12:§1.3, body-ch12:§2.3

## Probes
- CE-01: PASS — evidence: 表：failures=[]；warnings=CE-02/CE-05/CE-06/CE-08（无 FAIL）
- 删法: §Ch3 P-6/§Ch1.3 — FileLoader 有两个生产实现（UefiFileLoader、UbootFileLoader）和两个通用入口，不能内联；BootReport 与 KernelInfo 的校验体已收敛到唯一的 validate_view，KernelInfo 只多 authority 一字段，删掉会让 report/authority 变成可错配的两参数；FileBytes、RamAuthority、AddressDomain::Virtual 是作者已裁决项（P-6-A/P-2/P-6-B），不再重报。
- 可删句: §Ch3 P-4 — SourceRecord.id 与 local_source 在所有生产写入点同值（DTB 记录序号、UEFI 描述符索引），decode 也在两个输入类上强制相等；因 v1 wire 的 72 B 布局已冻结，本轮只记 note、不作 finding；下次升版可只保留一个本地身份字段。
- 结构判定: §Ch1. 核心抽象 — 三件套（KernelInfo、BootReport、BootHandoffV1）各守一个边界，未发现可整块删除且语义覆盖不减的层；MapCounts 不在本篇符号范围，未判。
- 未读懂处: 必读集与代码落点全部读完，无未读懂处。
- 范围疑问: MapCounts 与 PlatformDescSource 不在本篇符号范围；前者只是 fill_map_tables 的具名计数返回，未写 finding。

SUBAGENT WORK END
