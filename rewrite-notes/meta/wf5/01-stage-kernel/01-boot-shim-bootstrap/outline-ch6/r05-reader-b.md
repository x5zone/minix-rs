<!-- wf5 {"body_sha": "1f58d51b508ae38b21bd1cbda6bd4d6e4cd74dc22e712b61b7bae1c62118c9fe", "commit": "ba4ecbaf558b522d5f2d96d1fe625faf2ef52cb5", "dispatch": "ses_wf501bootoutline05readerd6d368358f47", "reads": {"prompt/briefs/reader-b.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch6/r05-cc580bbb/reader-b.prompt.md": 1.0}, "role": "reader-b", "round": "r05", "rules": "cfea16e1578182cf", "unit": "outline-ch6", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings

- [P2] §6.4 — 第二层预期 `riscv_cpu_do_interrupt`、第三层断点 `minix_kernel::arch_boot_resume_high_half` 都是单架构专属（后者只在 aarch64 上定义），而环境声明是「宿主 Linux，QEMU 三架构」，命令清单没标适用架构，读者照抄会在另两个架构上失败，不满足本单元 C1.5 的可复现要求。 — 每层标适用架构：第二层给出各架构的异常记录判据或限定 riscv64；第三层 aarch64 用 `arch_boot_resume_high_half`，x86_64/riscv64 改用 `arch_boot_resume_v1` / `resume_additive` 或 `kmain` 断点，并在环境行写明。 — 依据: §6.4, §审查
- [P3] §6.1 — 失败形态让读者按 `[raw] arena=…`、`kernel: v4 capability facts ok`、`kernel: step1+2 mappings ok` 三档读停点，但这三行不在里程碑表里，读者不知道每档证明到哪一步、在哪些路径出现。 — 把三档停点补进里程碑表并各给适用路径与能证明/不能证明，或表下加一句「未列中间路标按出现顺序读停点」并给三档各自的证明范围。 — 依据: §6.1, §本质 / 大纲原则
- [P3] §构件声明 — 术语候选把「路标」定义为「脚本与内核打印的阶段标记」，漏了 boot-shim（§6.1 表第一行就是 `boot-shim: kernel loaded (entry staged)`），读者会不知道 shim 的输出算不算路标。 — 改成「引导链各段（固件、boot-shim、内核镜像、内核、脚本）打印的阶段标记」。 — 依据: §构件声明, §6.1
- [P3] §6.5 — §6.5 写「SKIP 是宿主兼容缺口」，而 §6.4 的定义是「前置件缺失或宿主兼容缺口」，口径变窄后读者可能把缺前置件的 SKIP 当失败。 — 与 §6.4 同口径（前置件缺失或宿主兼容缺口，看原因），或直接回指 §6.4。 — 依据: §6.5, §6.4

## Verdicts

- §01-boot-shim-bootstrap — Ch6 大纲 OK — §01-boot-shim-bootstrap — Ch6 大纲, §本质 / 大纲原则
- §本质 / 大纲原则 OK — §本质 / 大纲原则, §6.1, §6.5
- §构件声明 OK — §构件声明, §6.1, §6.5
- §Ch6 大纲 OK — §Ch6 大纲, §6.1, §6.2, §6.3, §6.4, §6.5
- §6.1 OK — §6.1, §6.4, §本质 / 大纲原则
- §6.2 OK — §6.2, §6.3
- §6.3 OK — §6.3, code:§Ch2. 四条不变量, fact:fact#F2
- §6.4 OPEN — 依据: §6.4, §审查
- §6.5 OK — §6.5, §6.1, §6.2, §6.4
- §审查 OK — §审查, code:§Ch4. 衔接声明, §6.1, §6.4

## Probes

- 盲重建: 只按「本质 + 知识点」重建，预期的节序是「定分界与路标 → 读 panic → 现象映射不变量 → 命令与预期 → 反例、边界与路由表」，与实际 §6.1→§6.5 一一对应。
- 依赖边: 实际检验 Ch6.4 → Ch6.1（§6.4 的预期路标必须先在 §6.1 有定义）与 Ch6.5 → Ch6.1/Ch6.2（反例与路由表回指），两条都是定义在前、使用在后。
- 盲重建分歧: 无节序分歧；唯一回读点是 §6.5 的路由表在章末，带现象进章的读者要顺读到底才拿到索引（各节标题本身已按现象命名，未记为 finding）。
- 大纲读者问句: 逐节过 §6.1–§6.5，没有找到未豁免的「先用后给」依赖；§6.4 的预期路标取自 §6.1，§6.5 的反例与路由表回指 §6.1/§6.2，方向都是前→后。
- 越界: 未见新增越界；§6.3 的 C 原作两条只作 §2.1/§2.2 对照，§6.5 明说不重开 Ch3 的设计失败对照。
- 最强结构风险: §6.4 的三层命令在「QEMU 三架构」前提下混用 riscv 异常符号与 aarch64-only 断点，复制即失败；其余各节的依赖顺序完整，所以只记这一处。
- 可删句: §6.4 的环境行与 ⑤ 都写「riscv 直核脚本走 OpenSBI -bios default -kernel」，可只在命令条内保留一次。
- 结构判定: 节序合同成立（盲重建一致），无未豁免的依赖后置；OPEN 只在 §6.4。

SUBAGENT WORK END
