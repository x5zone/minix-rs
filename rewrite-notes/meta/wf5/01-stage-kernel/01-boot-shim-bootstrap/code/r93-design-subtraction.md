<!-- wf5 {"body_sha": "4fddb33110c7aa7cf37c63b989a3a4bca8d29d394bec010d783dc8c7b06deaf6", "commit": "b1bf18bf8f7b432cc4526e9ea9b52579a62a948a", "dispatch": "ses_wf501bootcode93design45a89fbd6f4c", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r93-e5c8ca66/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r93-e5c8ca66/inputs/body-ch12-ffb20015.md": 1.0}, "role": "design-subtraction", "round": "r93", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "ffb2001595ae187ca42afe35be4ef8b3af6038989db57bf5134cdb2295a31f3c", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings

（无）

## Verdicts

- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 对照: §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明, fact:fact#F1, fact:fact#F5, body-ch12:§1.1, body-ch12:§2.2
- §Ch1. 核心抽象 OK — 对照: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, fact:fact#F1, fact:pre, body-ch12:§1.0, body-ch12:§1.1
- §Ch2. 四条不变量 OK — 对照: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, fact:fact#F5, fact:pre, body-ch12:§1.2, body-ch12:§2.2
- §Ch3. 决策清单 OK — 对照: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch2. 四条不变量, fact:fact#F5, body-ch12:§1.1
- §Ch4. 衔接声明 OK — 对照: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象, fact:fact#F3, fact:fact#F4, body-ch12:§1.3

## Probes

- 删法: §Ch1/§Ch3 的 P-2、P-6-A、P-6-B — 逐项核过 RamAuthority 并入 InputObjectId、FileBytes 换 Cow、删 AddressDomain::Virtual 三个删除替代，均已有作者裁决（F-cbb008bef456 / F-a7e8dcc1f1a1 / F-c94f91ec00f1），本轮不重报；其余新增类型（MemoryRegion、SourceRange、ParamStats、MapCounts）各自承载 wire/ABI 宽度、取整语义或计数诊断，删去会改变接收形状或可观察输出，判保留。
- 结构判定: §Ch2/D-I3 — BootStorage 是五个发送面共用的一套 fill/提交形状；两条直核面虽多一次「投影→存储」复制，删掉会在 bootface 内多出并行的 BootReport 构造路径，语义覆盖不减但形状分裂，判保留。
- 记录: §Ch4 末段「三条可合成负例」是 qemu 脚本负例集合的真子集（脚本 B5 另有 DTB magic 的 qemu 负例），句子本身仍为真；按记录级观察留档，不立 finding。
- 回读: §Ch1 第 3 条与 kernel_info.rs、boot_storage.rs — KernelInfo{report,authority} 的 report 九字段、report() 只收三个标量、KernelInfo 以 &self.report 进唯一校验体，三处与设计逐项对上。
- 未读懂处: 无 — 五节的位置、落点符号与 scope 清单内的代码都能一一对上，wire 常量、32 B 载荷、审计取整和双表容量未发现第二套口径。

SUBAGENT WORK END
